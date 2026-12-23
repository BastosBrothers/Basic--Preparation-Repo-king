---
name: seo-architecture
description: Designs crawlable site architecture for any project, including URL hierarchy, breadcrumbs, pagination, facets, and internal links. Use when planning URLs, navigation, orphan pages, or internal linking for search.
---

# Arquitectura para buscadores

La estructura tiene que servir a la persona y dejar cada URL importante a pocos clics, con un enlace rastreable.

## URLs

- Minúsculas, guiones y palabras legibles.
- Una sola forma canónica: host, barra final y protocolo.
- La ruta refleja la jerarquía. Evita identificadores opacos cuando exista un slug estable.
- No cambies una URL indexada sin redirección 301 al destino equivalente.
- Los parámetros no crean una URL nueva para el mismo contenido, salvo que esa vista merezca indexarse.

## Jerarquía

- Home, secciones, listados y fichas.
- Migas visibles que coinciden con la ruta.
- Ninguna página importante queda huérfana.
- El sitemap y los enlaces internos apuntan a las mismas URLs canónicas.

## Listados y filtros

- Cada listado indexable tiene texto propio, no solo una cuadrícula vacía.
- La paginación usa enlaces reales.
- Las combinaciones de filtros que no aportan una búsqueda distinta no se indexan.
- El orden y la vista no deben generar duplicados indexables.

## Enlaces internos

- El ancla describe el destino.
- Las páginas prioritarias reciben más enlaces internos.
- Los listados enlazan a sus fichas y las fichas vuelven a su listado.
- Un contenido relacionado enlaza a la página principal del tema, sin repetir el mismo ancla en todo el sitio.

## Entrega

Devuelve el árbol de URLs, las reglas de indexación de filtros y la lista de páginas huérfanas encontradas.
