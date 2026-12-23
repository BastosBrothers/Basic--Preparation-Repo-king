"""README de aviso. No toca las skills instaladas."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPORT_NAME = "skills_watch/SKILLS-UPDATES.md"


def render_report(result: dict[str, Any]) -> str:
    summary = result["summary"]
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# Actualizaciones de skills",
        "",
        "Este informe lo genera `skills_watch`. No actualiza las skills por su cuenta.",
        "Lee la lista y decide si actualizar, posponer o ignorar cada elemento.",
        "",
        f"- Generado: {now}",
        f"- Elementos revisados: {summary['total']}",
        f"- Al día: {summary['al_dia']}",
        f"- Con actualización disponible: {summary['actualizacion_disponible']}",
        f"- Sin comparar: {summary['problemas']}",
        "",
        "Para aplicar solo cuando lo decidas:",
        "",
        "```text",
        "py -3 -m skills_watch apply --skill <nombre>",
        "py -3 -m skills_watch apply --all",
        "```",
        "",
        "`--all` actualiza todo lo que está dentro de `Skills/` y tiene origen conocido.",
        "El bot de la rama solo reescribe este archivo.",
        "",
    ]
    updates = [item for item in result["items"] if item["status"] == "actualizacion-disponible"]
    problems = [item for item in result["items"] if item["status"] not in {"al-dia", "actualizacion-disponible"}]
    current = [item for item in result["items"] if item["status"] == "al-dia"]

    lines.append("## Actualizaciones disponibles")
    lines.append("")
    if not updates:
        lines.append("No hay actualizaciones pendientes.")
        lines.append("")
    for item in updates:
        lines.append(f"### {item['id']}")
        lines.append("")
        lines.append(f"- Ruta local: `{item['path']}`")
        lines.append(f"- Origen: [{item.get('repo')}]({item.get('remote_url')})")
        source = item.get("source_path") or "(raíz del repositorio)"
        lines.append(f"- Ruta de origen: `{source}`")
        lines.append(f"- Commit remoto: `{item.get('remote_commit', '')[:12]}`")
        changed = item.get("changed_files") or []
        missing = item.get("missing_files") or []
        extra = item.get("extra_files") or []
        if changed:
            lines.append("- Archivos distintos: " + ", ".join(f"`{name}`" for name in changed[:20]))
        if missing:
            lines.append("- Faltan en local: " + ", ".join(f"`{name}`" for name in missing[:12]))
        if extra:
            lines.append("- Solo en local: " + ", ".join(f"`{name}`" for name in extra[:12]))
        lines.append("")

    lines.append("## Sin comparar")
    lines.append("")
    if not problems:
        lines.append("Todos los elementos tienen origen y se pudieron comparar.")
        lines.append("")
    for item in problems:
        detail = item.get("error") or item["status"]
        lines.append(f"- `{item['id']}` ({item['path']}): {detail}")
    if problems:
        lines.append("")

    lines.append("## Al día")
    lines.append("")
    if not current:
        lines.append("Ningún elemento coincide ahora mismo con su origen.")
    else:
        lines.append(", ".join(f"`{item['id']}`" for item in current))
    lines.append("")
    return "\n".join(lines)


def write_report(root: Path, result: dict[str, Any]) -> Path:
    path = root / REPORT_NAME
    path.write_text(render_report(result), encoding="utf-8")
    return path
