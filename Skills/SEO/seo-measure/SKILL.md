---
name: seo-measure
description: Measures search visibility with evidence from Search Console, Bing Webmaster Tools, rendered pages, and Core Web Vitals. Use when establishing an SEO baseline, checking indexation, or verifying whether a fix changed crawl or performance.
---

# Medición SEO

Sin medición no hay diagnóstico de posicionamiento. Esta skill registra evidencia y no inventa métricas.

## Línea base

Recoge solo lo que puedas observar:

- URLs indexadas o excluidas, si hay acceso a Search Console o Bing Webmaster.
- Consultas, clics e impresiones, si el usuario aporta esos datos.
- Estado HTTP, canonical y `noindex` de las plantillas clave.
- Core Web Vitals de campo si existen. Si solo hay laboratorio, dilo.
- Errores de sitemap, cobertura y datos estructurados cuando la herramienta esté disponible.

## Cómo medir

1. Usa los datos que el usuario ya tenga. No pidas claves en el chat.
2. Si hay URL pública, ejecuta `py -3 Skills/SEO/seo-audit/scripts/audit_page.py` sobre la home y una URL de cada plantilla.
3. Distingue laboratorio y campo. Una prueba local no sustituye los datos de usuarios reales.
4. Después de un cambio, repite las mismas comprobaciones.

## Informe

```markdown
# Medición SEO

## Fuente
Qué herramienta o URL se usó, y qué no estaba disponible.

## Línea base
Datos observados, con fecha.

## Después del cambio
Las mismas comprobaciones.

## Pendiente del buscador
Indexación, apariencia o posición que todavía no se puede confirmar.
```

No conviertas una mejora técnica en una promesa de puesto. El número 1 no se puede asegurar desde el repositorio.
