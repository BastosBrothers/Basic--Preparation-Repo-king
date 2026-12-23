---
name: seo-audit
description: Audits any website or repository for technical, on-page, architecture, schema, and content SEO issues using evidence. Use when the user asks for an SEO audit, why a page is not indexed, or a prioritized search visibility review.
---

# Auditoría SEO

Audita el proyecto que tengas delante. Sirve para un sitio publicado y para un repositorio todavía sin dominio.

## Antes de concluir

1. Identifica el tipo de sitio: contenido, catálogo, aplicación, documentación o mixto.
2. Lista las plantillas públicas, no solo la home.
3. Si hay URL pública, ejecuta:

```text
py -3 Skills/SEO/seo-audit/scripts/audit_page.py https://example.com/
```

4. El HTML estático no demuestra el schema inyectado por JavaScript. Para eso hace falta la página renderizada, Rich Results Test o el código fuente de la plantilla.
5. `web_fetch` puede omitir JSON-LD. No declares «no hay schema» solo con esa lectura.

## Orden de prioridad

1. Rastreo e indexación.
2. Canonical, redirecciones y códigos de estado.
3. Renderizado: el contenido principal tiene que existir sin depender de un clic.
4. Arquitectura y enlaces internos.
5. Títulos, descripciones y encabezados.
6. Schema alineado con lo visible.
7. Calidad y unicidad del contenido.
8. Autoridad y menciones, solo con evidencia.

## Qué revisar

- `robots.txt`, sitemap, `noindex`, canonical y cadenas de redirección.
- Páginas huérfanas, duplicadas o con parámetros que multiplican URLs.
- Título, descripción, H1 e idioma del documento.
- Imágenes sin texto alternativo cuando aportan información.
- Coherencia entre lo visible y el JSON-LD.
- Contenido fino, repetido o que no responde a la intención de la página.
- Versión móvil usable y estabilidad visual, enlazando la medición de `seo-measure`.

## Informe

```markdown
# Auditoría SEO

## Alcance
Sitio, plantillas y fecha.

## Bloqueos
Hallazgos que impiden rastreo o indexación, con evidencia.

## Mejoras
Hallazgos importantes que no bloquean la indexación.

## No medido
Lo que no se pudo comprobar.

## Plan
1. Primero los bloqueos.
2. Después las mejoras de mayor alcance.
```

No asignes una nota de ranking. Un puntaje de Lighthouse SEO no predice la posición.
