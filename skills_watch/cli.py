"""CLI para informar o aplicar actualizaciones de skills."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from skills_watch.apply import apply_updates
from skills_watch.compare import inspect_all
from skills_watch.report import write_report


def find_root() -> Path:
    current = Path.cwd().resolve()
    for candidate in (current, *current.parents):
        if (candidate / "Skills").is_dir() and (candidate / "skills_watch").is_dir():
            return candidate
    return current


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(prog="skills_watch", description="Avisa actualizaciones de skills sin aplicarlas solo.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("report", help="Compara Skills con sus orígenes y reescribe SKILLS-UPDATES.md")
    apply_cmd = sub.add_parser("apply", help="Actualiza skills solo cuando el usuario lo pide")
    apply_cmd.add_argument("--skill", default=None)
    apply_cmd.add_argument("--all", action="store_true")
    args = parser.parse_args(argv)
    root = find_root()
    try:
        if args.command == "report":
            result = inspect_all(root)
            path = write_report(root, result)
            payload = {"report": path.relative_to(root).as_posix(), "summary": result["summary"]}
            json.dump(payload, sys.stdout, ensure_ascii=False, indent=2)
            sys.stdout.write("\n")
            return 0
        if args.command == "apply":
            payload = apply_updates(root, args.skill, args.all)
            json.dump(payload, sys.stdout, ensure_ascii=False, indent=2)
            sys.stdout.write("\n")
            return 0
    except Exception as exc:
        json.dump({"ok": False, "error": str(exc)}, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
        return 1
    return 1
