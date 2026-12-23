"""Servidor MCP mínimo por stdio para las mismas consultas del CLI."""

from __future__ import annotations

import json
import sys
from typing import Any

from grafo.analysis import architecture, calls, change_impact, dead_code, outline, routes, schema, snippet
from grafo.paths import find_root
from grafo.query import impact, path_between, query_graph
from grafo.refresh import ensure_fresh, refresh
from grafo.store import load_graph, load_manifest

TOOLS = [
    {"name": "status", "description": "Estado y frescura del grafo"},
    {"name": "query", "description": "Busca en el grafo", "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}},
    {"name": "path", "description": "Camino entre dos nodos", "inputSchema": {"type": "object", "properties": {"start": {"type": "string"}, "goal": {"type": "string"}}, "required": ["start", "goal"]}},
    {"name": "impact", "description": "Vecinos de un símbolo", "inputSchema": {"type": "object", "properties": {"symbol": {"type": "string"}}, "required": ["symbol"]}},
    {"name": "calls", "description": "Llamadores y llamados", "inputSchema": {"type": "object", "properties": {"symbol": {"type": "string"}}, "required": ["symbol"]}},
    {"name": "dead", "description": "Candidatos a código muerto"},
    {"name": "routes", "description": "Rutas HTTP indexadas"},
    {"name": "outline", "description": "Esquema de un archivo", "inputSchema": {"type": "object", "properties": {"file": {"type": "string"}}, "required": ["file"]}},
    {"name": "snippet", "description": "Relee el original alrededor de un símbolo", "inputSchema": {"type": "object", "properties": {"symbol": {"type": "string"}}, "required": ["symbol"]}},
    {"name": "architecture", "description": "Resumen de arquitectura"},
    {"name": "schema", "description": "Conteo de nodos y aristas"},
    {"name": "changes", "description": "Impacto de los archivos reindexados en esta consulta"},
]


def _fresh_graph() -> tuple[Any, dict[str, Any], dict[str, Any]]:
    root = find_root()
    freshness = ensure_fresh(root)
    return root, freshness, load_graph(root)


def call_tool(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    root, freshness, graph = _fresh_graph()
    if name == "status":
        manifest = load_manifest(root)
        return {
            "fresh": freshness.get("fresh"),
            "updated": freshness.get("updated") or [],
            "file_count": len(manifest.get("files") or {}),
            "node_count": len(graph.get("nodes") or []),
            "edge_count": len(graph.get("edges") or []),
        }
    if name == "query":
        return query_graph(graph, str(arguments.get("text") or ""))
    if name == "path":
        return path_between(graph, str(arguments.get("start") or ""), str(arguments.get("goal") or ""))
    if name == "impact":
        return impact(graph, str(arguments.get("symbol") or ""))
    if name == "calls":
        return calls(graph, str(arguments.get("symbol") or ""))
    if name == "dead":
        return dead_code(graph)
    if name == "routes":
        return routes(graph)
    if name == "outline":
        return outline(graph, str(arguments.get("file") or ""))
    if name == "snippet":
        return snippet(root, graph, str(arguments.get("symbol") or ""))
    if name == "architecture":
        return architecture(graph)
    if name == "schema":
        return schema(graph)
    if name == "changes":
        return change_impact(graph, list(freshness.get("updated") or freshness.get("changed") or []))
    if name == "build":
        return refresh(root, semantic=bool(arguments.get("semantic")))
    raise RuntimeError(f"herramienta desconocida: {name}")


def _reply(message_id: Any, result: dict[str, Any]) -> None:
    sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": message_id, "result": result}, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def serve() -> int:
    for raw in sys.stdin:
        line = raw.strip()
        if not line:
            continue
        message = json.loads(line)
        method = message.get("method")
        message_id = message.get("id")
        if method == "initialize":
            _reply(
                message_id,
                {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "grafo", "version": "1.1.0"},
                },
            )
        elif method == "notifications/initialized":
            continue
        elif method == "tools/list":
            _reply(message_id, {"tools": TOOLS})
        elif method == "tools/call":
            params = message.get("params") or {}
            try:
                payload = call_tool(str(params.get("name") or ""), dict(params.get("arguments") or {}))
                _reply(message_id, {"content": [{"type": "text", "text": json.dumps(payload, ensure_ascii=False)}]})
            except Exception as exc:
                _reply(message_id, {"content": [{"type": "text", "text": str(exc)}], "isError": True})
        elif message_id is not None:
            _reply(message_id, {})
    return 0
