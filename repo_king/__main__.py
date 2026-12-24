"""CLI para instalar y actualizar Basic--Preparation-Repo-king en proyectos destino."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from repo_king.updater import DEFAULT_BRANCH, DEFAULT_REPO, install_into, read_installed_meta, run_update


def _emit(payload: dict[str, Any], as_text: bool) -> None:
    if not as_text:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return
    for key, value in payload.items():
        if isinstance(value, list):
            rendered = ", ".join(str(v) for v in value) if value else "(ninguno)"
            print(f"{key}: {rendered}")
        else:
            print(f"{key}: {value}")


def main(argv: list[str] | None = None) -> int:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--root", default=".", help="Raíz del proyecto destino (por defecto: directorio actual)")
    common.add_argument("--text", action="store_true", help="Salida en texto plano legible")

    parser = argparse.ArgumentParser(
        prog="repo_king",
        parents=[common],
        description="Instalador y actualizador automático de Basic--Preparation-Repo-king (BastosBrothers.sa).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_status = sub.add_parser("status", parents=[common], help="Muestra la versión instalada localmente")
    p_status.set_defaults(command="status")

    p_install = sub.add_parser("install", parents=[common], help="Instala Basic--Preparation-Repo-king en otro proyecto")
    p_install.add_argument("target", help="Ruta al repositorio destino")
    p_install.add_argument("--repo", default=DEFAULT_REPO, help="Repositorio origen dueño/nombre")
    p_install.add_argument("--branch", default=DEFAULT_BRANCH, help="Rama origen")
    p_install.add_argument("--no-workflows", action="store_true", help="No copiar workflows de GitHub Actions")

    p_update = sub.add_parser("update", parents=[common], help="Revisa y aplica la versión más reciente desde GitHub")
    p_update.add_argument("--check", action="store_true", help="Solo comprobar si hay actualización disponible")
    p_update.add_argument("--force", action="store_true", help="Forzar actualización aunque coincida el commit")
    p_update.add_argument("--repo", default=None, help="Repositorio origen dueño/nombre")
    p_update.add_argument("--branch", default=None, help="Rama origen")
    p_update.add_argument("--no-workflows", action="store_true", help="No actualizar archivos en .github/workflows/")

    args = parser.parse_args(argv)
    root = Path(args.root).resolve()

    try:
        if args.command == "status":
            _emit(read_installed_meta(root), args.text)
            return 0
        if args.command == "install":
            source_root = Path(__file__).resolve().parent.parent
            res = install_into(
                source_root,
                Path(args.target),
                repo=args.repo,
                branch=args.branch,
                include_workflows=not args.no_workflows,
            )
            _emit(res, args.text)
            return 0
        if args.command == "update":
            res = run_update(
                root,
                check_only=args.check,
                repo=args.repo,
                branch=args.branch,
                force=args.force,
                include_workflows=not args.no_workflows,
            )
            _emit(res, args.text)
            return 0
    except (RuntimeError, ValueError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
