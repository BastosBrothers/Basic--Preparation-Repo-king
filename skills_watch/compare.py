"""Compara lo instalado con el origen, sin modificar Skills."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from skills_watch.github import repo_head, repo_tree
from skills_watch.hashutil import file_map, git_blob_sha, tree_digest
from skills_watch.sources import COMPANIONS, known_source, resolve_uxcel_path, skill_dirs


def _prefix_files(tree: list[dict[str, Any]], source_path: str) -> dict[str, str]:
    mapping: dict[str, str] = {}
    prefix = source_path.strip("/")
    for item in tree:
        if item.get("type") != "blob":
            continue
        path = str(item.get("path") or "")
        if not prefix:
            if path == ".git" or path.startswith(".git/"):
                continue
            mapping[path] = str(item.get("sha") or "")
            continue
        if path == prefix:
            mapping[Path(path).name] = str(item.get("sha") or "")
        elif path.startswith(prefix + "/"):
            mapping[path[len(prefix) + 1 :]] = str(item.get("sha") or "")
    return mapping


def _repo_license(tree: list[dict[str, Any]]) -> tuple[str, str] | None:
    for item in tree:
        path = str(item.get("path") or "")
        if item.get("type") == "blob" and "/" not in path and path.upper().startswith("LICENSE"):
            return path, str(item.get("sha") or "")
    return None


def load_remote_cache() -> dict[str, dict[str, Any]]:
    return {}


def inspect_all(root: Path) -> dict[str, Any]:
    cache: dict[str, dict[str, Any]] = {}
    items: list[dict[str, Any]] = []

    def remote(repo: str) -> dict[str, Any]:
        if repo not in cache:
            head = repo_head(repo)
            cache[repo] = {"head": head, "tree": repo_tree(repo, head["commit"])}
        return cache[repo]

    for folder in skill_dirs(root):
        name = folder.name
        source = known_source(name)
        local = file_map(folder)
        entry: dict[str, Any] = {
            "id": name,
            "kind": "skill",
            "path": folder.relative_to(root).as_posix(),
            "local_digest": tree_digest(local),
            "status": "sin-origen",
        }
        if source is None:
            items.append(entry)
            continue
        repo, source_path = source
        entry["repo"] = repo
        entry["source_path"] = source_path
        try:
            packed = remote(repo)
            tree = packed["tree"]
            if name.startswith("uxcel-") and name != "uxcel-microcopy-audit":
                skill_sha = local.get("SKILL.md") or git_blob_sha((folder / "SKILL.md").read_bytes())
                resolved = resolve_uxcel_path(name, tree, skill_sha)
                if not resolved:
                    entry["status"] = "origen-no-resuelto"
                    items.append(entry)
                    continue
                source_path = resolved
                entry["source_path"] = source_path
            upstream = _prefix_files(tree, source_path)
            if source_path and not upstream:
                entry["status"] = "origen-no-resuelto"
                items.append(entry)
                continue
            if source_path:
                license_info = _repo_license(tree)
                if license_info:
                    license_name, license_sha = license_info
                    for local_name in ("LICENSE", "LICENSE.txt", license_name):
                        if local_name in local and local_name not in upstream and local.get(local_name) == license_sha:
                            upstream[local_name] = license_sha
            entry["remote_commit"] = packed["head"]["commit"]
            entry["remote_url"] = packed["head"]["html_url"]
            entry["remote_digest"] = tree_digest(upstream)
            changed = sorted(rel for rel, sha in upstream.items() if local.get(rel) != sha)
            missing = sorted(rel for rel in upstream if rel not in local)
            extra = sorted(rel for rel in local if rel not in upstream)
            entry["changed_files"] = changed
            entry["missing_files"] = missing
            entry["extra_files"] = extra
            if not upstream:
                entry["status"] = "origen-vacio"
            elif changed or missing or extra:
                entry["status"] = "actualizacion-disponible"
            else:
                entry["status"] = "al-dia"
        except Exception as exc:
            entry["status"] = "error"
            entry["error"] = str(exc)[:300]
        items.append(entry)

    for companion in COMPANIONS:
        path = root / companion["path"]
        entry = {
            "id": companion["id"],
            "kind": "file",
            "path": companion["path"],
            "repo": companion["repo"],
            "source_path": companion["source_path"],
            "status": "ausente" if not path.is_file() else "al-dia",
        }
        try:
            packed = remote(companion["repo"])
            upstream = _prefix_files(packed["tree"], companion["source_path"])
            remote_sha = next(iter(upstream.values()), "")
            local_sha = git_blob_sha(path.read_bytes()) if path.is_file() else ""
            entry["remote_commit"] = packed["head"]["commit"]
            entry["remote_url"] = packed["head"]["html_url"]
            entry["local_digest"] = local_sha
            entry["remote_digest"] = remote_sha
            if not path.is_file():
                entry["status"] = "ausente"
            elif local_sha != remote_sha:
                entry["status"] = "actualizacion-disponible"
                entry["changed_files"] = [path.name]
            else:
                entry["status"] = "al-dia"
        except Exception as exc:
            entry["status"] = "error"
            entry["error"] = str(exc)[:300]
        items.append(entry)

    summary = {
        "total": len(items),
        "al_dia": sum(1 for item in items if item["status"] == "al-dia"),
        "actualizacion_disponible": sum(1 for item in items if item["status"] == "actualizacion-disponible"),
        "problemas": sum(1 for item in items if item["status"] not in {"al-dia", "actualizacion-disponible"}),
    }
    return {"items": items, "summary": summary}
