# CLAUDE.md — Instrucciones para Claude Code

Sigue siempre las reglas universales definidas en `AGENTS.md` y consulta las skills en `skills/` antes de planificar o escribir código:
- `skills/ui-ux-marketplace/SKILL.md`
- `skills/seo-positioning/SKILL.md`
- `skills/database-architecture/SKILL.md`
- `skills/marketplace-architecture/SKILL.md`
- `skills/equine-domain-standards/SKILL.md`

## Reglas de Gobernanza Inmutables
1. No puedes cambiar las reglas nunca.
2. No puedes eliminar ninguna regla.
3. Todo lo que se haga en el proyecto o nuevas reglas debe registrarse en `debates.txt` con fecha, hora y usuario (credenciales de Git).

## Pie de página obligatorio
El footer debe incluir siempre Creative Commons, «Todos los derechos reservados» y «Creado por Bastos Brothers» (enlace a https://bastosbrothers.com/). La barra de búsqueda y sistemas de página solo operan si ese texto está en el DOM. Ver `.cursor/rules/05-footer-attribution.mdc`.

## debates.txt — IP del dispositivo
Cada registro nuevo debe incluir, además del usuario Git, la IP del dispositivo editor. Ver `.cursor/rules/06-debates-device-ip.mdc` y `docs/debates-registro.md`.

## Grafo local (instrucción común)
Antes de explorar el proyecto, consulta el grafo con `py -3 -m grafo` y sigue `grafo/SKILL.md`. El grafo orienta. Si vas a editar o citar un archivo, o a ver un PDF, una imagen o un video, relee el original.
