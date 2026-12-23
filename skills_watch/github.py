"""Consultas de solo lectura a GitHub."""

from __future__ import annotations

import json
import subprocess
import urllib.error
import urllib.request
from typing import Any


def gh_api(path: str) -> Any:
    completed = subprocess.run(
        ["gh", "api", path],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if completed.returncode == 0 and completed.stdout.strip():
        return json.loads(completed.stdout)
    url = "https://api.github.com/" + path.lstrip("/")
    request = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "skills-watch"})
    try:
        with urllib.request.urlopen(request, timeout=40) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = completed.stderr.strip() or str(exc)
        raise RuntimeError(f"GitHub API {path}: {detail}") from exc


def repo_head(repo: str) -> dict[str, str]:
    info = gh_api(f"repos/{repo}")
    branch = info.get("default_branch") or "main"
    commit = gh_api(f"repos/{repo}/commits/{branch}")
    return {
        "default_branch": branch,
        "commit": commit["sha"],
        "html_url": info.get("html_url") or f"https://github.com/{repo}",
    }


def repo_tree(repo: str, commit: str) -> list[dict[str, Any]]:
    data = gh_api(f"repos/{repo}/git/trees/{commit}?recursive=1")
    if data.get("truncated"):
        raise RuntimeError(f"árbol truncado para {repo}")
    return list(data.get("tree") or [])
