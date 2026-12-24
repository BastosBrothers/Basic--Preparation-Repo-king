"""Instalador idempotente y actualizador automático para proyectos que integran Basic--Preparation-Repo-king."""

from __future__ import annotations

import io
import json
import os
import re
import shutil
import stat
import subprocess
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path
from typing import Any

from repo_king import __author__, __project__, __version__

DEFAULT_REPO = "BastosBrothers/Basic--Preparation-Repo-king"
DEFAULT_BRANCH = "main"
VERSION_FILE = "version.json"
REPO_SLUG_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
BRANCH_RE = re.compile(r"^[A-Za-z0-9_./-]+$")

SYNC_DIRS = (
    ("repo_king", ("__pycache__", "*.pyc", "*.pyo", "tests", VERSION_FILE)),
    ("grafo", ("out", "__pycache__", "*.pyc", "*.pyo", "tests")),
    ("Skills", ("__pycache__", "*.pyc", "*.pyo")),
    ("skills_watch", ("__pycache__", "*.pyc", "*.pyo")),
)

SYNC_SINGLE_FILES = (
    "docs/debates-registro.md",
)

AGENT_FILES = (
    "AGENTS.md",
    "CLAUDE.md",
    "GEMINI.md",
    ".windsurfrules",
    ".github/copilot-instructions.md",
)

REGLAS_COPIES = (
    "AGENTS.md",
    "CLAUDE.md",
    "GEMINI.md",
    ".windsurfrules",
)

WORKFLOW_FILES = (
    ".github/workflows/repo-king-update.yml",
    ".github/workflows/bastos-graph-memory-update.yml",
    ".github/workflows/skills-updates.yml",
)

MCP_SPECS = (
    (".mcp.json", "mcpServers"),
    (".cursor/mcp.json", "mcpServers"),
    (".vscode/mcp.json", "servers"),
)

GITIGNORE_ENTRIES = (
    "grafo-out/",
    "grafo/out/",
    "grafo/__pycache__/",
    "repo_king/__pycache__/",
    "__pycache__/",
    "*.pyc",
)

BACKUP_LOCK_FILE = "reglas-respaldo.lock.md"


class _StripAuthOnCrossHostRedirect(urllib.request.HTTPRedirectHandler):
    """Evita reenviar Authorization a hosts distintos (ej. redirección firmada de GitHub)."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        new_req = super().redirect_request(req, fp, code, msg, headers, newurl)
        if new_req is None:
            return None
        old_host = urllib.parse.urlparse(req.full_url).hostname
        new_host = urllib.parse.urlparse(newurl).hostname
        if old_host != new_host:
            new_req.remove_header("Authorization")
            new_req.remove_unredirected_header("Authorization")
        return new_req


def _validate_repo(repo: str) -> str:
    clean = repo.strip()
    if not REPO_SLUG_RE.match(clean):
        raise ValueError(f"repositorio inválido: {repo!r} (usa el formato dueño/repositorio)")
    return clean


def _validate_branch(branch: str) -> str:
    clean = branch.strip()
    if not clean or ".." in clean or clean.startswith("/") or clean.endswith("/") or not BRANCH_RE.match(clean):
        raise ValueError(f"rama inválida: {branch!r}")
    return clean


def _version_path(root: Path) -> Path:
    return root / "repo_king" / VERSION_FILE


def read_installed_meta(root: Path) -> dict[str, Any]:
    path = _version_path(root)
    if path.is_file():
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
        except (OSError, json.JSONDecodeError):
            pass
    return {
        "project": __project__,
        "vendor": __author__,
        "version": __version__,
        "repo": DEFAULT_REPO,
        "branch": DEFAULT_BRANCH,
        "commit": "",
    }


def _resolve_token() -> str:
    for var in ("REPO_KING_TOKEN", "GH_TOKEN", "GITHUB_TOKEN"):
        value = os.environ.get(var, "").strip()
        if value:
            return value
    return ""


def _http_headers() -> dict[str, str]:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{__project__}/{__version__} ({__author__})",
    }
    token = _resolve_token()
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def _urlopen(req: urllib.request.Request, timeout: int):
    opener = urllib.request.build_opener(_StripAuthOnCrossHostRedirect())
    return opener.open(req, timeout=timeout)


def _git_head_commit(root: Path) -> str:
    try:
        proc = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        if proc.returncode == 0:
            return proc.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        pass
    return ""


def fetch_latest_commit(repo: str = DEFAULT_REPO, branch: str = DEFAULT_BRANCH, timeout: int = 15) -> dict[str, Any]:
    clean_repo = _validate_repo(repo)
    clean_branch = _validate_branch(branch)
    url = f"https://api.github.com/repos/{clean_repo}/commits/{urllib.parse.quote(clean_branch, safe='')}"
    req = urllib.request.Request(url, headers=_http_headers())
    try:
        with _urlopen(req, timeout=timeout) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        hint = ""
        if exc.code in (401, 403, 404):
            hint = " (si el repositorio es privado, configura REPO_KING_TOKEN con permiso Contents: Read)"
        raise RuntimeError(
            f"GitHub respondió HTTP {exc.code} al consultar {clean_repo}@{clean_branch}{hint}"
        ) from exc
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"No se pudo consultar {clean_repo}@{clean_branch}: {exc}") from exc

    sha = str(payload.get("sha") or "")
    commit_info = payload.get("commit") or {}
    message = str(commit_info.get("message") or "").splitlines()[0] if commit_info.get("message") else ""
    date = str(((commit_info.get("committer") or {}).get("date")) or "")
    if not sha:
        raise RuntimeError("Respuesta de GitHub sin SHA de commit.")
    return {
        "repo": clean_repo,
        "branch": clean_branch,
        "commit": sha,
        "short_commit": sha[:7],
        "date": date,
        "message": message,
    }


def download_archive(repo: str = DEFAULT_REPO, branch: str = DEFAULT_BRANCH, timeout: int = 60) -> bytes:
    clean_repo = _validate_repo(repo)
    clean_branch = _validate_branch(branch)
    url = f"https://api.github.com/repos/{clean_repo}/zipball/{urllib.parse.quote(clean_branch, safe='')}"
    req = urllib.request.Request(url, headers=_http_headers())
    try:
        with _urlopen(req, timeout=timeout) as resp:
            return resp.read()
    except urllib.error.HTTPError as exc:
        hint = ""
        if exc.code in (401, 403, 404):
            hint = " (si el repositorio es privado, configura REPO_KING_TOKEN con permiso Contents: Read)"
        raise RuntimeError(
            f"GitHub respondió HTTP {exc.code} al descargar {clean_repo}@{clean_branch}{hint}"
        ) from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        raise RuntimeError(f"No se pudo descargar {clean_repo}@{clean_branch}: {exc}") from exc


def _safe_extract_zip(archive_bytes: bytes, dest: Path) -> Path:
    dest_resolved = dest.resolve()
    with zipfile.ZipFile(io.BytesIO(archive_bytes)) as zf:
        for member in zf.infolist():
            member_path = (dest_resolved / member.filename).resolve()
            try:
                member_path.relative_to(dest_resolved)
            except ValueError as exc:
                raise RuntimeError(f"Ruta insegura en el archivo descargado: {member.filename}") from exc
            if member.is_dir():
                member_path.mkdir(parents=True, exist_ok=True)
            else:
                member_path.parent.mkdir(parents=True, exist_ok=True)
                with zf.open(member, "r") as src, member_path.open("wb") as dst:
                    shutil.copyfileobj(src, dst)
    roots = [entry for entry in dest_resolved.iterdir() if entry.is_dir()]
    if len(roots) == 1 and (roots[0] / "repo_king").is_dir():
        return roots[0]
    if (dest_resolved / "repo_king").is_dir():
        return dest_resolved
    raise RuntimeError("El archivo descargado no contiene una carpeta repo_king/ válida.")


def _set_readonly(path: Path) -> None:
    try:
        os.chmod(path, stat.S_IREAD | stat.S_IRGRP | stat.S_IROTH)
    except OSError:
        pass


def _set_writable(path: Path) -> None:
    try:
        os.chmod(path, stat.S_IREAD | stat.S_IWRITE)
    except OSError:
        pass


def _split_markdown_sections(text: str) -> list[tuple[str, str]]:
    """Separa bloques encabezados por `## ...` para anexar solo los faltantes sin alterar los previos."""
    lines = text.splitlines(keepends=True)
    sections: list[tuple[str, str]] = []
    current_heading: str | None = None
    buffer: list[str] = []
    for line in lines:
        if line.startswith("## "):
            if current_heading is not None:
                sections.append((current_heading, "".join(buffer).strip() + "\n"))
            current_heading = line.strip()
            buffer = [line]
        elif current_heading is not None:
            buffer.append(line)
    if current_heading is not None:
        sections.append((current_heading, "".join(buffer).strip() + "\n"))
    return sections


def _merge_agent_file(src_path: Path, dst_path: Path) -> bool:
    if not src_path.is_file():
        return False
    src_text = src_path.read_text(encoding="utf-8", errors="replace")
    if not dst_path.is_file():
        dst_path.parent.mkdir(parents=True, exist_ok=True)
        dst_path.write_text(src_text, encoding="utf-8")
        return True

    existing = dst_path.read_text(encoding="utf-8", errors="replace")
    missing_blocks = [
        body for heading, body in _split_markdown_sections(src_text) if heading not in existing
    ]
    if not missing_blocks:
        return False
    prefix = "" if not existing or existing.endswith("\n") else "\n"
    sep = "\n" if existing.strip() else ""
    dst_path.write_text(existing + prefix + sep + "\n".join(missing_blocks), encoding="utf-8")
    return True


def _merge_mcp_file(src_path: Path, dst_path: Path, root_key: str, warnings: list[str]) -> bool:
    if not src_path.is_file():
        return False
    try:
        src_data = json.loads(src_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        warnings.append(f"Omitido {src_path.name} origen: JSON inválido ({exc}).")
        return False
    src_servers = src_data.get(root_key) if isinstance(src_data, dict) else None
    if not isinstance(src_servers, dict):
        return False

    dst_data: dict[str, Any] = {}
    if dst_path.is_file():
        try:
            loaded = json.loads(dst_path.read_text(encoding="utf-8"))
            if not isinstance(loaded, dict):
                warnings.append(f"Omitido {dst_path}: no es un objeto JSON.")
                return False
            dst_data = loaded
        except (OSError, json.JSONDecodeError) as exc:
            warnings.append(f"Omitido {dst_path}: JSON inválido ({exc}).")
            return False

    dst_servers = dst_data.setdefault(root_key, {})
    if not isinstance(dst_servers, dict):
        warnings.append(f"Omitido {dst_path}: '{root_key}' no es un objeto.")
        return False

    changed = False
    for name, config in src_servers.items():
        if dst_servers.get(name) != config:
            dst_servers[name] = config
            changed = True
    if not changed:
        return False

    dst_path.parent.mkdir(parents=True, exist_ok=True)
    dst_path.write_text(json.dumps(dst_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return True


def _update_gitignore(dst_gitignore: Path) -> bool:
    existing = dst_gitignore.read_text(encoding="utf-8", errors="replace") if dst_gitignore.is_file() else ""
    lines = {line.strip() for line in existing.splitlines()}
    missing = [entry for entry in GITIGNORE_ENTRIES if entry not in lines]
    if not missing:
        return False
    prefix = "" if not existing or existing.endswith("\n") else "\n"
    dst_gitignore.write_text(existing + prefix + "\n".join(missing) + "\n", encoding="utf-8")
    return True


def _clean_generated_graph_artifacts(root: Path) -> list[str]:
    removed: list[str] = []
    for rel in ("grafo/out", "grafo-out", "grafo/__pycache__", "repo_king/__pycache__"):
        candidate = root / rel
        if candidate.is_dir():
            shutil.rmtree(candidate, ignore_errors=True)
            removed.append(rel)
    for base in ("grafo", "repo_king", "skills_watch"):
        base_dir = root / base
        if base_dir.is_dir():
            for pycache in base_dir.rglob("__pycache__"):
                if pycache.is_dir():
                    shutil.rmtree(pycache, ignore_errors=True)
                    removed.append(pycache.relative_to(root).as_posix())
    return removed


def apply_from_dir(
    source_root: Path,
    target_root: Path,
    *,
    repo: str = DEFAULT_REPO,
    branch: str = DEFAULT_BRANCH,
    commit: str = "",
    include_workflows: bool = True,
) -> dict[str, Any]:
    src = source_root.resolve()
    dst = target_root.resolve()
    if not dst.is_dir():
        raise ValueError(f"El destino no existe o no es una carpeta: {dst}")
    if dst == src:
        raise ValueError("El destino no puede ser el mismo repositorio origen.")

    synced_dirs: list[str] = []
    for rel_dir, ignore_patterns in SYNC_DIRS:
        src_dir = src / rel_dir
        if src_dir.is_dir():
            dst_dir = dst / rel_dir
            shutil.copytree(
                src_dir,
                dst_dir,
                dirs_exist_ok=True,
                ignore=shutil.ignore_patterns(*ignore_patterns),
            )
            synced_dirs.append(rel_dir)

    synced_files: list[str] = []
    for rel_file in SYNC_SINGLE_FILES:
        src_file = src / rel_file
        if src_file.is_file():
            dst_file = dst / rel_file
            dst_file.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src_file, dst_file)
            synced_files.append(rel_file)

    rules_updated: list[str] = []
    src_rules = src / ".cursor" / "rules"
    if src_rules.is_dir():
        dst_rules = dst / ".cursor" / "rules"
        dst_rules.mkdir(parents=True, exist_ok=True)
        for rule_file in sorted(src_rules.glob("*.mdc")):
            dst_rule = dst_rules / rule_file.name
            new_text = rule_file.read_text(encoding="utf-8", errors="replace")
            if not dst_rule.is_file() or dst_rule.read_text(encoding="utf-8", errors="replace") != new_text:
                dst_rule.write_text(new_text, encoding="utf-8")
                rules_updated.append(f".cursor/rules/{rule_file.name}")

    agent_files_updated: list[str] = []
    for rel in AGENT_FILES:
        if _merge_agent_file(src / rel, dst / rel):
            agent_files_updated.append(rel)

    for rel in REGLAS_COPIES:
        src_copy = src / "reglas" / rel
        dst_copy = dst / "reglas" / rel
        if _merge_agent_file(src_copy, dst_copy):
            agent_files_updated.append(f"reglas/{rel}")

    backup_updated = False
    src_backup = src / BACKUP_LOCK_FILE
    if src_backup.is_file():
        dst_backup = dst / BACKUP_LOCK_FILE
        expected = src_backup.read_text(encoding="utf-8", errors="replace")
        current = dst_backup.read_text(encoding="utf-8", errors="replace") if dst_backup.is_file() else ""
        if current != expected:
            if dst_backup.exists():
                _set_writable(dst_backup)
            dst_backup.write_text(expected, encoding="utf-8")
            _set_readonly(dst_backup)
            backup_updated = True

    warnings: list[str] = []
    mcp_updated: list[str] = []
    for rel, root_key in MCP_SPECS:
        if _merge_mcp_file(src / rel, dst / rel, root_key, warnings):
            mcp_updated.append(rel)

    workflows_updated: list[str] = []
    if include_workflows:
        for rel in WORKFLOW_FILES:
            src_wf = src / rel
            if src_wf.is_file():
                dst_wf = dst / rel
                dst_wf.parent.mkdir(parents=True, exist_ok=True)
                wf_text = src_wf.read_text(encoding="utf-8", errors="replace")
                if not dst_wf.is_file() or dst_wf.read_text(encoding="utf-8", errors="replace") != wf_text:
                    dst_wf.write_text(wf_text, encoding="utf-8")
                    workflows_updated.append(rel)

    gitignore_updated = _update_gitignore(dst / ".gitignore")
    cleaned = _clean_generated_graph_artifacts(dst)

    resolved_commit = commit or _git_head_commit(src)
    meta = {
        "project": __project__,
        "vendor": __author__,
        "version": __version__,
        "repo": _validate_repo(repo),
        "branch": _validate_branch(branch),
        "commit": resolved_commit,
    }
    ver_path = _version_path(dst)
    ver_path.parent.mkdir(parents=True, exist_ok=True)
    ver_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    return {
        "project": __project__,
        "vendor": __author__,
        "target": str(dst),
        "repo": meta["repo"],
        "branch": meta["branch"],
        "commit": resolved_commit,
        "synced_dirs": synced_dirs,
        "synced_files": synced_files,
        "rules_updated": rules_updated,
        "agent_files_updated": agent_files_updated,
        "backup_updated": backup_updated,
        "mcp_updated": mcp_updated,
        "workflows_updated": workflows_updated,
        "gitignore_updated": gitignore_updated,
        "cleaned_artifacts": cleaned,
        "warnings": warnings,
    }


def install_into(
    source_root: Path,
    target_root: Path,
    *,
    repo: str = DEFAULT_REPO,
    branch: str = DEFAULT_BRANCH,
    include_workflows: bool = True,
) -> dict[str, Any]:
    return apply_from_dir(
        source_root,
        target_root,
        repo=repo,
        branch=branch,
        commit=_git_head_commit(source_root),
        include_workflows=include_workflows,
    )


def check_update(root: Path, repo: str | None = None, branch: str | None = None) -> dict[str, Any]:
    installed = read_installed_meta(root)
    use_repo = _validate_repo(repo or str(installed.get("repo") or DEFAULT_REPO))
    use_branch = _validate_branch(branch or str(installed.get("branch") or DEFAULT_BRANCH))
    remote = fetch_latest_commit(use_repo, use_branch)
    current_commit = str(installed.get("commit") or "")
    return {
        "project": __project__,
        "vendor": __author__,
        "repo": use_repo,
        "branch": use_branch,
        "installed_version": installed.get("version") or __version__,
        "installed_commit": current_commit or "desconocido",
        "latest_commit": remote["commit"],
        "latest_short": remote["short_commit"],
        "latest_date": remote["date"],
        "latest_message": remote["message"],
        "update_available": current_commit != remote["commit"],
    }


def apply_archive(
    root: Path,
    archive_bytes: bytes,
    *,
    repo: str = DEFAULT_REPO,
    branch: str = DEFAULT_BRANCH,
    commit: str = "",
    include_workflows: bool = True,
) -> dict[str, Any]:
    with tempfile.TemporaryDirectory() as tmp:
        extracted_root = _safe_extract_zip(archive_bytes, Path(tmp))
        result = apply_from_dir(
            extracted_root,
            root,
            repo=repo,
            branch=branch,
            commit=commit,
            include_workflows=include_workflows,
        )
        result["updated"] = True
        return result


def run_update(
    root: Path,
    *,
    check_only: bool = False,
    repo: str | None = None,
    branch: str | None = None,
    force: bool = False,
    include_workflows: bool = True,
) -> dict[str, Any]:
    status = check_update(root, repo=repo, branch=branch)
    if check_only or (not status["update_available"] and not force):
        status["applied"] = False
        return status
    archive = download_archive(status["repo"], status["branch"])
    applied = apply_archive(
        root,
        archive,
        repo=status["repo"],
        branch=status["branch"],
        commit=status["latest_commit"],
        include_workflows=include_workflows,
    )
    status.update(applied)
    status["applied"] = True
    return status
