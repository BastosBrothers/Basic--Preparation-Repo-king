# Actualizador automático — `Basic--Preparation-Repo-king`

Permite que cualquier repositorio que integre `Basic--Preparation-Repo-king` (reglas, `Skills/`, `skills_watch/`, `grafo/` con **Bastos Graph Memory**, configuración MCP y documentación de gobernanza) se mantenga actualizado automáticamente con la versión más reciente de `BastosBrothers/Basic--Preparation-Repo-king`.

## Instalar en un proyecto destino

Desde la raíz de `Basic--Preparation-Repo-king`:

```text
py -3 -m repo_king install C:\ruta\a\tu-proyecto
```

Qué hace:
- Copia `repo_king/`, `grafo/` (**Bastos Graph Memory**), `Skills/`, `skills_watch/`, `docs/debates-registro.md`, `.cursor/rules/`, `reglas/`, `reglas-respaldo.lock.md` y los workflows de actualización automática en `.github/workflows/`.
- Anexa únicamente las secciones nuevas en `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.windsurfrules` y `.github/copilot-instructions.md` sin editar ni borrar reglas previas del proyecto destino.
- Fusiona `.mcp.json`, `.cursor/mcp.json`, `.vscode/mcp.json` y `.gitignore` sin borrar configuraciones existentes.
- No toca código propio del proyecto destino ni sobrescribe su `debates.txt`.
- Elimina cualquier artefacto generado del grafo (`grafo/out/`, `grafo-out/`, `__pycache__/`) y registra la versión instalada en `repo_king/version.json`.

## Comprobar o actualizar manualmente desde un proyecto destino

```text
py -3 -m repo_king status --text
py -3 -m repo_king update --check --text
py -3 -m repo_king update --text
```

## Actualización automática en GitHub Actions

Al instalar en un proyecto destino se incluye `.github/workflows/repo-king-update.yml`:
- Se ejecuta **todos los días a las 12:00 UTC** y bajo demanda (`workflow_dispatch`).
- Si existe un commit nuevo en `BastosBrothers/Basic--Preparation-Repo-king@main`, aplica la actualización, publica la rama `repo-king/update`, abre o actualiza un Pull Request y habilita el auto-merge si el repositorio destino lo permite.
- **Si `BastosBrothers/Basic--Preparation-Repo-king` es privado**: agrega el secret `REPO_KING_TOKEN` (a nivel de organización `BastosBrothers` o en el repositorio destino) con permiso `Contents: Read` sobre `Basic--Preparation-Repo-king`. Si el repositorio se vuelve público, funciona sin secrets adicionales usando `github.token`.
- En el repositorio destino, asegúrate de tener habilitado **Settings → Actions → General → Allow GitHub Actions to create and approve pull requests**.
