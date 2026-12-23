---
name: seo-technical
description: Implements and verifies technical SEO for any project, including crawl access, indexation, canonicals, redirects, robots.txt, sitemaps, and status codes. Use when pages are not indexed, canonicals conflict, or the user asks for technical SEO.
---

# SEO técnico

El buscador tiene que descubrir la URL, recibir una respuesta estable y ver el contenido principal.

## Comprobar

1. Cada URL pública responde 200, o redirige una sola vez al destino final.
2. Las URLs retiradas responden 404 o 410, salvo que exista un sustituto claro con 301.
3. Hay un canonical absoluto y coherente con la URL indexable.
4. `noindex` solo aparece donde la página no debe entrar al índice.
5. `robots.txt` no bloquea CSS, JS ni imágenes necesarias para renderizar.
6. El sitemap lista URLs canónicas, indexables y con respuesta 200.
7. HTTP redirige a HTTPS. El host preferido es uno solo.
8. El contenido principal está en el HTML o se renderiza de forma que el buscador pueda verlo.
9. No hay cadenas de redirección ni bucles.

## Implementar

- Canonical por plantilla, no uno fijo para todo el sitio.
- Sitemap generado desde las mismas fuentes que las páginas públicas.
- `lastmod` solo si refleja un cambio real.
- Parámetros de seguimiento fuera del canonical.
- Paginación con URLs rastreables. No escondas el listado solo detrás de un botón si esas páginas deben indexarse.
- Filtros y combinaciones infinitas: canonical a la vista principal o `noindex, follow`.
- Cabecera `X-Robots-Tag` cuando la respuesta no es HTML.

## Verificar

Vuelve a pedir la URL y confirma estado, canonical, robots y presencia en el sitemap. Si el cambio aún no fue rastreado, dilo: la corrección técnica no equivale a indexación confirmada.
