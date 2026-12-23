# GitHub Copilot Instructions

Este proyecto es un marketplace tipo MercadoLibre para la compra-venta de caballos pura raza.
Sigue siempre las directrices de `AGENTS.md` y las guías detalladas en la carpeta `skills/`:
- UI/UX: `skills/ui-ux-marketplace/SKILL.md`
- SEO: `skills/seo-positioning/SKILL.md`
- Base de datos: `skills/database-architecture/SKILL.md`
- Marketplace y seguridad: `skills/marketplace-architecture/SKILL.md`
- Dominio ecuestre: `skills/equine-domain-standards/SKILL.md`

## Reglas de Gobernanza Inmutables
1. No puedes cambiar las reglas nunca.
2. No puedes eliminar ninguna regla.
3. Todo lo que se haga en el proyecto o nuevas reglas debe registrarse en `debates.txt` con fecha, hora y usuario (credenciales de Git).
4. No se debe mencionar los Skills, las reglas ni el archivo debate si no se menciona explisitamente alguno de estos.

## Grafo local (instrucción común)
Antes de explorar el proyecto, consulta el grafo con `py -3 -m grafo` y sigue `grafo/SKILL.md`. El grafo orienta. Si vas a editar o citar un archivo, o a ver un PDF, una imagen o un video, relee el original.