---
name: grafo-local
description: Consulta el grafo local del proyecto antes de releer el repositorio entero. Relee el archivo original cuando hay que editarlo, citarlo o ver un PDF, una imagen o un video.
---

# Grafo local para agentes

Usa este grafo para orientarte. No sustituye la lectura del archivo cuando vas a cambiarlo o citarlo.

Todo lo de esta herramienta vive en `grafo/`. El índice generado queda en `grafo/out/` y no se versiona.

## Cuándo consultar

Antes de explorar el proyecto, ejecuta desde la raíz:

```text
py -3 -m grafo status
py -3 -m grafo query "lo que buscas"
py -3 -m grafo path "origen" "destino"
py -3 -m grafo impact "simbolo-o-archivo"
py -3 -m grafo calls "simbolo"
py -3 -m grafo dead
py -3 -m grafo routes
py -3 -m grafo outline "archivo"
py -3 -m grafo snippet "simbolo"
py -3 -m grafo architecture
py -3 -m grafo schema
py -3 -m grafo changes
```

En Windows también sirve `grafo/grafo.cmd` con los mismos argumentos.
El servidor MCP se abre con `py -3 -m grafo mcp`.

Cada consulta recalcula hashes. Si un archivo cambió, aunque no haya commit, el CLI reindexa solo ese archivo y responde con `fresh` y `updated`.

## Cuándo releer el original

Abre el archivo, la página del PDF, la imagen o el tramo de video cuando:

- vas a editarlo;
- necesitas citar una línea, un literal, un error o una clave de configuración;
- el grafo y el disco no coinciden;
- la consulta falla o el archivo no está indexado;
- `semantic` está en `pending` o el resumen contradice el original;
- hace falta ver la imagen, la página o el video, no solo su texto extraído;
- el usuario pide inspeccionar un archivo;
- `snippet` ya relee el original, y esa lectura es la fuente para citar.

El grafo indica la ruta. La lectura del original sigue disponible y es obligatoria en esos casos.

## Construcción

```text
py -3 -m grafo build
py -3 -m grafo build --semantic
```

`build` arma el índice estructural, incluidas funciones, clases, métodos, llamadas, imports y rutas. `--semantic` interpreta solo los PDF, imágenes, audio, video y documentos cuyo hash cambió. Si no hay modelo, esos nodos quedan en `semantic: pending` y hay que releer el original.
