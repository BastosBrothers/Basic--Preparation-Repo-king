---
name: seo-international
description: Implements international SEO for multilingual or multi-regional sites, including locale URLs, hreflang reciprocity, and canonical alignment. Use when a site has more than one language or region, or when hreflang errors are suspected.
---

# SEO internacional

Aplica esta skill solo si el sitio publica más de un idioma o región.

## URLs

- Cada versión tiene una URL propia y estable.
- No cambies el idioma solo con una cookie o una redirección por IP. El rastreador tiene que poder pedir cada versión.
- El canonical de cada versión apunta a sí misma, no a otro idioma.

## hreflang

- Cada página declara sus alternativas y se incluye a sí misma.
- Si A apunta a B, B apunta a A.
- Los códigos son de idioma, o de idioma y región, sin mezclar criterios incompatibles en el mismo grupo.
- `x-default` señala la página de elección cuando exista esa página.
- Las alternativas también pueden ir en el sitemap. Tienen que coincidir con las del HTML.

## Contenido

- Cada versión está traducida en el contenido principal, no solo en el menú.
- Títulos, descripciones y schema usan el idioma de esa URL.

## Verificar

Arma la matriz de URLs y marca autorreferencias faltantes, retornos faltantes y canonicals que cruzan idiomas. Un grupo incompleto puede hacer que el buscador ignore las alternativas.
