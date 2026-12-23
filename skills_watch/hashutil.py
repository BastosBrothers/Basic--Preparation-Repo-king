"""Hashes compatibles con los blobs de Git."""

from __future__ import annotations

import hashlib
from pathlib import Path

SKIP_NAMES = {".git", ".DS_Store", "Thumbs.db"}


def normalize_bytes(data: bytes) -> bytes:
    """Git guarda texto con LF. En Windows el checkout puede dejar CRLF."""
    if b"\0" in data:
        return data
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        return data
    return data.replace(b"\r\n", b"\n").replace(b"\r", b"\n")


def git_blob_sha(data: bytes) -> str:
    data = normalize_bytes(data)
    header = f"blob {len(data)}\0".encode("utf-8")
    return hashlib.sha1(header + data).hexdigest()


def iter_files(root: Path) -> list[Path]:
    files: list[Path] = []
    if not root.exists():
        return files
    if root.is_file():
        return [root]
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if any(part in SKIP_NAMES for part in path.parts):
            continue
        files.append(path)
    return sorted(files)


def file_map(root: Path) -> dict[str, str]:
    mapping: dict[str, str] = {}
    if root.is_file():
        mapping[root.name] = git_blob_sha(root.read_bytes())
        return mapping
    for path in iter_files(root):
        rel = path.relative_to(root).as_posix()
        mapping[rel] = git_blob_sha(path.read_bytes())
    return mapping


def tree_digest(mapping: dict[str, str]) -> str:
    digest = hashlib.sha256()
    for rel in sorted(mapping):
        digest.update(rel.encode("utf-8"))
        digest.update(b"\0")
        digest.update(mapping[rel].encode("ascii"))
        digest.update(b"\n")
    return digest.hexdigest()
