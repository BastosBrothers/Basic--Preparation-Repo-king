"""Aplica actualizaciones solo cuando el usuario lo pide."""

from __future__ import annotations

import shutil
import tempfile
from pathlib import Path
from typing import Any

from skills_watch.github import repo_head
from skills_watch.compare import inspect_all


def _clone(repo: str, dest: Path) -> None:
    import subprocess

    subprocess.run(
        ["git", "clone", "--depth", "1", "--quiet", f"https://github.com/{repo}.git", str(dest)],
        check=True,
    )


def apply_updates(root: Path, skill: str | None, apply_all: bool) -> dict[str, Any]:
    result = inspect_all(root)
    selected = []
    for item in result["items"]:
        if item["status"] != "actualizacion-disponible":
            continue
        if apply_all or item["id"] == skill:
            selected.append(item)
    if not apply_all and not skill:
        raise RuntimeError("indica --skill <nombre> o --all")
    if skill and not selected:
        raise RuntimeError(f"no hay actualización pendiente para {skill}")

    applied: list[str] = []
    with tempfile.TemporaryDirectory(prefix="skills-watch-") as tmp:
        tmp_path = Path(tmp)
        clones: dict[str, Path] = {}
        for item in selected:
            repo = item["repo"]
            if repo not in clones:
                dest = tmp_path / repo.replace("/", "__")
                _clone(repo, dest)
                clones[repo] = dest
            repo_dir = clones[repo]
            source_path = item.get("source_path") or ""
            source = repo_dir if not source_path else repo_dir / source_path
            target = root / item["path"]
            if item["kind"] == "file":
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)
            else:
                if target.exists():
                    shutil.rmtree(target)
                shutil.copytree(source, target, ignore=shutil.ignore_patterns(".git"))
                license_dest = target / "LICENSE"
                if not license_dest.exists():
                    licenses = [path for path in repo_dir.iterdir() if path.is_file() and path.name.upper().startswith("LICENSE")]
                    if licenses:
                        shutil.copy2(licenses[0], target / licenses[0].name)
            applied.append(item["id"])
            repo_head(repo)
    return {"applied": applied, "count": len(applied)}
