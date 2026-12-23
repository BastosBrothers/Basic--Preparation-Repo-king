---
name: seo-schema
description: Adds and validates JSON-LD structured data that matches visible page content. Use when implementing schema.org, Product, Article, BreadcrumbList, Organization, or when structured data is missing or inconsistent.
---

# Datos estructurados

El JSON-LD describe lo que la página ya muestra. No crea un resultado enriquecido por sí solo.

## Reglas

- Usa JSON-LD.
- El `@type` corresponde al contenido principal de esa URL.
- Los datos coinciden con el texto, el precio, la disponibilidad y las migas visibles.
- No marques reseñas, precios o preguntas que no están en la página.
- Varias entidades pueden ir en `@graph`.
- El schema tiene que estar en el HTML que recibe el rastreador, o renderizarse de forma comprobable.

## Tipos habituales

| Página | Tipo |
| --- | --- |
| Sitio | `Organization` o la entidad real, y `WebSite` |
| Cualquier página interna | `BreadcrumbList` |
| Artículo | `Article` o el tipo editorial que corresponda |
| Ficha de producto | `Product` con `Offer` |
| Negocio con sede | `LocalBusiness` solo si los datos son reales |

Antes de implementar un tipo por un resultado enriquecido, confirma que el buscador todavía ofrece esa apariencia. Si una función fue retirada, el marcado puede seguir describiendo el contenido, pero no se promete ese resultado.

## Verificar

1. Extrae el JSON-LD de la página renderizada.
2. Valida sintaxis y campos obligatorios del tipo.
3. Compara con lo visible.
4. Si hay URL pública, contrasta con Rich Results Test cuando la herramienta esté disponible.
5. Informa elegibilidad, no garantía de aparición.
