# Grafo local

CLI y servidor MCP que indexan el proyecto para que cualquier agente consulte un grafo fresco y relea el archivo original cuando haga falta.

Todo el código, la skill, el lanzador y el índice generado viven en esta carpeta.

## Requisitos

- Python 3.12 o superior
- `py -3 -m pip install -r grafo/requirements.txt`
- `faster-whisper` para transcribir audio y video en local; `ffmpeg` ayuda a extraer el audio del video
- Opcional: un modelo vía `GRAFO_BACKEND` (`gemini`, `claude`, `openai`, `ollama`) o una clave `GEMINI_API_KEY`, `ANTHROPIC_API_KEY` u `OPENAI_API_KEY`
- Si no hay modelo, o el modelo no acepta imágenes, esos nodos quedan en `semantic: pending` y hay que releer el original

## Comandos

```text
py -3 -m grafo build
py -3 -m grafo build --semantic
py -3 -m grafo status
py -3 -m grafo query "texto"
py -3 -m grafo path A B
py -3 -m grafo impact simbolo
py -3 -m grafo calls simbolo
py -3 -m grafo dead
py -3 -m grafo routes
py -3 -m grafo outline archivo
py -3 -m grafo snippet simbolo
py -3 -m grafo architecture
py -3 -m grafo schema
py -3 -m grafo changes
py -3 -m grafo mcp
```

La salida por defecto es JSON. `--text` la vuelve legible.

Antes de cada consulta, el CLI compara hashes y reindexa lo que cambió. El manifiesto guarda ruta, hash y tamaño. La fecha del archivo no decide la frescura.

`grafo/out/` se regenera y está en `.gitignore`.
