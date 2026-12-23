"""CLI único para todos los agentes."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from grafo.analysis import architecture, calls, change_impact, dead_code, outline, routes, schema, snippet
from grafo.mcp import serve
from grafo.paths import find_root
from grafo.query import impact, path_between, query_graph
from grafo.refresh import ensure_fresh, refresh
from grafo.semantic import detect_backend
from grafo.store import load_graph, load_manifest


def _print(data: dict[str, Any], as_text: bool) -> None:
    if not as_text:
        json.dump(data, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
        return
    sys.stdout.write(_as_text(data) + "\n")


def _as_text(data: dict[str, Any]) -> str:
    lines = [f"fresh: {data.get('fresh')}"]
    updated = data.get("updated") or []
    if updated:
        lines.append("updated: " + ", ".join(updated))
    if "hits" in data:
        lines.append(f"hits: {len(data['hits'])}")
        for hit in data["hits"]:
            lines.append(f"- {hit.get('path')}:{hit.get('line')} {hit.get('kind')} {hit.get('label')}")
        pending = data.get("semantic_pending") or []
        if pending:
            lines.append("semantic pending: " + ", ".join(pending[:8]))
    elif isinstance(data.get("path"), list) and "found" in data:
        lines.append("found: " + str(data.get("found")))
        for step in data.get("path") or []:
            lines.append(f"- {step.get('path')} {step.get('label')}")
    elif "matches" in data and data.get("command") == "calls":
        lines.append(f"matches: {len(data['matches'])}")
        for match in data["matches"]:
            lines.append(f"- {match.get('path')} {match.get('label')}")
            for caller in match.get("callers") or []:
                lines.append(f"  caller: {caller.get('path')} {caller.get('label')}")
            for callee in match.get("callees") or []:
                lines.append(f"  callee: {callee.get('path')} {callee.get('label')}")
    elif "matches" in data:
        lines.append(f"matches: {len(data['matches'])}")
        for match in data["matches"]:
            lines.append(f"- {match.get('path')} {match.get('label')} deps={len(match.get('dependents') or [])}")
    elif "dead" in data:
        lines.append(f"dead: {data.get('count')}")
        for item in data.get("dead") or []:
            lines.append(f"- {item.get('path')}:{item.get('line')} {item.get('kind')} {item.get('label')}")
    elif "routes" in data and isinstance(data.get("routes"), list):
        lines.append(f"routes: {data.get('count')}")
        for item in data.get("routes") or []:
            lines.append(f"- {item.get('path')}:{item.get('line')} {item.get('label')}")
    elif "items" in data:
        lines.append(f"items: {len(data['items'])}")
        for item in data["items"]:
            lines.append(f"- {item.get('line')} {item.get('kind')} {item.get('label')}")
    elif "text" in data:
        lines.append(f"found: {data.get('found')}")
        lines.append(f"path: {data.get('path')}:{data.get('line')}")
        lines.append(str(data.get("text") or ""))
    elif "hotspots" in data:
        lines.append(f"files: {data.get('files')}")
        lines.append(f"routes: {data.get('routes')}")
        lines.append(f"dead: {data.get('dead_candidates')}")
        for item in data.get("hotspots") or []:
            lines.append(f"- {item.get('path')} {item.get('label')} callers={item.get('callers')}")
    elif "nodes" in data and isinstance(data.get("nodes"), dict):
        lines.append(f"nodes: {data.get('node_count')}")
        lines.append(f"edges: {data.get('edge_count')}")
    elif "affected" in data:
        lines.append(f"changed: {', '.join(data.get('changed') or []) or '-'}")
        lines.append(f"affected: {data.get('count')}")
        for item in data.get("affected") or []:
            lines.append(f"- {item.get('path')} {item.get('label')} risk={item.get('risk')}")
    else:
        for key in ("file_count", "node_count", "edge_count", "semantic_enabled", "backend"):
            if key in data:
                lines.append(f"{key}: {data[key]}")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    shared = argparse.ArgumentParser(add_help=False)
    shared.add_argument("--root", type=Path, default=None, help="Raíz del proyecto")
    shared.add_argument("--text", action="store_true", help="Salida legible en lugar de JSON")

    parser = argparse.ArgumentParser(prog="grafo", description="Grafo local del proyecto para agentes.", parents=[shared])
    sub = parser.add_subparsers(dest="command", required=True)

    build = sub.add_parser("build", help="Reconstruye el grafo", parents=[shared])
    build.add_argument("--semantic", action="store_true", help="Pasada semántica de lo cambiado")
    build.add_argument("--force", action="store_true", help="Reindexa todo")

    sub.add_parser("status", help="Estado y frescura", parents=[shared])
    query = sub.add_parser("query", help="Busca en el grafo", parents=[shared])
    query.add_argument("query_text")
    query.add_argument("--limit", type=int, default=12)
    path = sub.add_parser("path", help="Camino entre dos nodos", parents=[shared])
    path.add_argument("start")
    path.add_argument("goal")
    impact_cmd = sub.add_parser("impact", help="Impacto de un símbolo o archivo", parents=[shared])
    impact_cmd.add_argument("symbol")
    calls_cmd = sub.add_parser("calls", help="Llamadores y llamados de un símbolo", parents=[shared])
    calls_cmd.add_argument("symbol")
    sub.add_parser("dead", help="Candidatos a código muerto", parents=[shared])
    sub.add_parser("routes", help="Rutas HTTP indexadas", parents=[shared])
    outline_cmd = sub.add_parser("outline", help="Esquema de un archivo", parents=[shared])
    outline_cmd.add_argument("file")
    snippet_cmd = sub.add_parser("snippet", help="Relee el original alrededor de un símbolo", parents=[shared])
    snippet_cmd.add_argument("symbol")
    sub.add_parser("architecture", help="Resumen de arquitectura", parents=[shared])
    sub.add_parser("schema", help="Conteo de nodos y aristas", parents=[shared])
    sub.add_parser("changes", help="Impacto de los archivos que acaban de cambiar", parents=[shared])
    sub.add_parser("mcp", help="Servidor MCP por stdin/stdout", parents=[shared])
    return parser


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = build_parser()
    args = parser.parse_args(argv)
    root = (args.root or find_root()).resolve()
    try:
        if args.command == "build":
            report = refresh(root, semantic=args.semantic, force=args.force)
            report["command"] = "build"
            report["backend"] = detect_backend()
            _print(report, args.text)
            return 0
        if args.command == "mcp":
            return serve()
        freshness = ensure_fresh(root)
        graph = load_graph(root)
        manifest = load_manifest(root)
        if args.command == "status":
            pending = sorted(
                rel
                for rel, meta in (manifest.get("files") or {}).items()
                if meta.get("semantic") == "pending"
            )
            report = {
                "command": "status",
                "fresh": freshness.get("fresh"),
                "updated": freshness.get("updated") or [],
                "file_count": len(manifest.get("files") or {}),
                "node_count": len(graph.get("nodes") or []),
                "edge_count": len(graph.get("edges") or []),
                "semantic_enabled": bool(manifest.get("semantic_enabled")),
                "semantic_pending": pending,
                "backend": detect_backend(),
            }
            _print(report, args.text)
            return 0
        if args.command == "query":
            report = query_graph(graph, args.query_text, limit=args.limit)
            report.update({"command": "query", "fresh": freshness.get("fresh"), "updated": freshness.get("updated") or []})
            _print(report, args.text)
            return 0
        if args.command == "path":
            report = path_between(graph, args.start, args.goal)
            report.update({"command": "path", "fresh": freshness.get("fresh"), "updated": freshness.get("updated") or []})
            _print(report, args.text)
            return 0 if report.get("found") else 2
        if args.command == "impact":
            report = impact(graph, args.symbol)
            report.update({"command": "impact", "fresh": freshness.get("fresh"), "updated": freshness.get("updated") or []})
            _print(report, args.text)
            return 0
        if args.command == "calls":
            report = calls(graph, args.symbol)
        elif args.command == "dead":
            report = dead_code(graph)
        elif args.command == "routes":
            report = routes(graph)
        elif args.command == "outline":
            report = outline(graph, args.file)
        elif args.command == "snippet":
            report = snippet(root, graph, args.symbol)
        elif args.command == "architecture":
            report = architecture(graph)
        elif args.command == "schema":
            report = schema(graph)
        elif args.command == "changes":
            report = change_impact(graph, list(freshness.get("updated") or freshness.get("changed") or []))
        else:
            parser.error("comando desconocido")
            return 1
        report.update({"command": args.command, "fresh": freshness.get("fresh"), "updated": freshness.get("updated") or []})
        _print(report, args.text)
        return 0
    except Exception as exc:
        _print({"ok": False, "error": str(exc), "fresh": False}, args.text)
        return 1
    parser.error("comando desconocido")
    return 1
