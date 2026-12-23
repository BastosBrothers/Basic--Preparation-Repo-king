---
name: frontend-a11y
description: Apply accessibility patterns aligned with WCAG 2.2 AA and EN 301 549 (EU accessibility standard) to every frontend page or flow. Use when adding or editing pages, forms, async actions, or interactive components.
tags: [frontend, a11y, web]
scope: agent-guidance
version: 0.2.0
status: stable
---

## Goal

Meet **WCAG 2.2 AA** and **EN 301 549** requirements wherever reasonably possible in this app. Every new or updated frontend page or flow should follow the rules below.

## When to use

- When adding or editing any **frontend page**, **view**, or **layout**.
- When implementing or refactoring **forms**, **inputs**, or **validation flows**.
- When adding or updating **async actions** and **status messages** (loading, success, error).
- When introducing or changing **icons**, **images**, or other decorative UI elements.

## Rules / guidelines

### 1. Skip link and main content

- First focusable element on the page: a skip link with text.
- `href="#main-content"`; `<main id="main-content" tabIndex={-1}>`.
- Skip link is visually hidden by default and becomes visible on focus, e.g. using Tailwind:

```tsx
className="sr-only focus:not-sr-only focus:absolute focus:left-4 focus:top-4 ..."
```

This pattern helps keyboard and screen reader users quickly jump to main content, which is expected by EU accessibility guidance.

---

### 2. Landmarks

- Use semantic landmarks: `<header>`, `<main id="main-content">`, `<footer role="contentinfo">` according to the layout of the page.
- For sections, provide a heading with a unique `id`, and set `aria-labelledby="that-heading-id"` on the section container.

This gives assistive technologies a clear, structured outline of the page, which is critical for WCAG’s navigability requirements.

---

### 3. Forms and inputs

- The `<form>` element should have an accessible name:
  - Prefer a visible heading near the form, or
  - Use `aria-label` with a description from translations when no visible label is suitable.
- Every input must have either:
  - A properly associated `<label>` (visible or visually hidden), or
  - A clear `aria-label` from translations.
- Add `autoComplete` where appropriate (email, name, new-password, organization, etc.) to support browser and assistive technology hints.
- Submit / primary action buttons must be `disabled` while loading (to prevent double submits and confusion).

These rules address multiple WCAG and EN 301 549 success criteria around form labels, instructions, and error prevention.

---

### 4. Live regions (changing status)

- The container where async status messages appear (success, loading, error) should have:
  - `role="status"`,
  - `aria-live="polite"`,
  - `aria-atomic="true"`.
- While an async operation is in progress, set `aria-busy={true}` on this container.

This ensures that screen readers announce loading states and results without being overly disruptive, matching EU accessibility expectations for dynamic content.

---

### 5. Decorative elements

- Icons and images that are purely decorative (do not convey information not already in text) must have `aria-hidden="true"`.
- If an icon or image is meaningful, provide an accessible name via:
  - Nearby text, or
  - `aria-label`, or
  - `alt` text on `<img>`.

---

### 6. Lists

- Where a group of items is logically a list, use semantic lists:
  - Prefer `<ul>` / `<ol>` with `<li>` items.
  - If using generic containers, ensure:
    - The wrapper has `role="list"`,
    - Each item has `role="listitem"`.

This helps assistive technologies announce item counts and relationships.

---

### 7. Headings

- Maintain a proper heading hierarchy: `h1` → `h2` → `h3` → `h4` without skipping levels.
- Each major section should have a clear heading; avoid styling generic elements to “look like” headings without using actual `h*` tags.

Correct heading structure is an explicit requirement for perceivable and navigable content under WCAG / EN 301 549.

---

### 8. Project formatting convention

- For JSX/TSX elements with multiple props, put **each prop on its own line**. This is enforced by ESLint and also keeps accessibility-related attributes (like `aria-*`) easy to spot and review.

---

### 9. Links vs buttons

- Navigation is a **link** (`<a>` / router `<Link>`), an action is a **button**. Never use `<button onClick={() => navigate(...)}>` for a CTA: it is announced as "button", cannot be opened in a new tab or via the context menu, and crawlers do not follow it.
- Style a link as a button with a polymorphic component (`asChild`, `render`/`as` prop) instead of changing the element.
- Links with `target="_blank"` must say so in their accessible name (visible or visually hidden text). A card that is one big link gets a short `aria-label`, not its whole text.
- Internal links use the router `<Link>`, not a plain `<a href>` (which forces a full reload).

---

### 10. Non-text contrast and focus (WCAG 1.4.11, 2.4.7, 2.4.13)

- The boundary of a form control (border, or background when there is no border), slider tracks, and icon-only controls need **>= 3:1** against the surface. Subtle "hairline" tokens used for dividers (often ~1.3-1.5:1) are **not** valid field borders; define a separate stronger token (e.g. `--color-field-border`).
- Never ship `outline-none` / `outline: 0` on an interactive element without a replacement that is at least as visible. A colour change of a 1px border is not enough. Do not let a field-level `outline-none` override a shared `FOCUS` utility; prefer `:focus-visible` with a 2px outline + offset.
- Do not rely on axe for the above: it does not measure control borders or text over canvas/images. Compute contrast from design tokens in a unit test and spot-check on the rendered page, in every theme.
- Light text on the brand/accent colour and accent colour used as text often fail 4.5:1 in one theme. Provide dedicated tokens (`on-accent`, `accent-ink`) and use them instead of reusing the fill colour as text.
- Code/syntax highlighting themes count: use a high-contrast theme variant and check comments and keywords in both themes.

---

### 11. Honest submit state and focus management

- Status messages must reflect reality. Do not show "sent" for a `mailto:` navigation, a fire-and-forget request, or any step whose success cannot be observed. Send for real (server function / API), show the error state on failure, and keep a visible fallback (address as text).
- The live region from rule 4 must be **mounted from the start** and only its content changes; a region inserted together with its text is often not announced.
- Error text must live **outside** the `<label>` (so it does not become part of the accessible name) and be linked via `aria-describedby`; set `aria-invalid` on the field. Use `role="alert"` only for the error that just appeared.
- On a failed submit, move focus to the first invalid field or an error summary. On success, if the form is removed from the DOM, move focus to the confirmation heading (`tabIndex={-1}`); otherwise focus falls back to `<body>`.
- `autoComplete` must match the field meaning (do not tag a "tech stack" field as `organization`; use `off`). Honeypot fields: off-screen with `tabIndex={-1}` and `aria-hidden`, not `display:none` only.

---

### 12. SPA route changes

- Client-side navigation does not reload the document, so assistive tech gets no signal. Add a route announcer: an always-mounted `role="status"` `aria-live="polite"` `aria-atomic` visually hidden element, whose text is set after the router resolves to the new `document.title` (small delay so the title has updated; skip the initial load and navigations where the path did not change).
- Alternatively move focus to the new page `<h1>` / `#main-content` (`tabIndex={-1}`). Pick one strategy and apply it app-wide.
- Set `<html lang>` per locale, and `lang` on inline foreign-language fragments and language-switcher links (`hrefLang`).

---

### 13. Keyboard order, targets and overlays

- Keep the primary action of a page early in the tab order. Decorative or secondary widgets (canvas controls, sliders, toggles) go after it in the DOM or are grouped as one `role="toolbar"` with roving `tabindex`.
- Interactive targets are **>= 24x24 CSS px** (WCAG 2.5.8) unless spacing compensates; check library-styled controls such as `input[type=range]`, whose CSS height often overrides utility classes.
- Modal dialogs: prefer `<dialog>` + `showModal()`, or set `inert` on the rest of the page; trap focus, close on Escape, restore focus to the trigger.
- Respect `prefers-reduced-motion` globally in CSS (`animation`/`transition: none`, `scroll-behavior: auto`) and in JS animation, smooth-scroll and canvas loops; the site must stay fully usable without motion.
- Set `color-scheme: dark|light` with the theme so native controls and scrollbars match. Apply the saved theme in an inline boot script in `<head>` before first paint (no flash of the wrong theme); keep a fallback when `localStorage` throws.

---

### 14. Text size and reflow

- No horizontal scrolling at **320 CSS px** width (equivalent to 400% zoom on 1280 px); content must reflow without loss, including the longest locale (translations are often ~10-30% longer).
- Use `rem` for text; avoid UI text below ~12px (`text-[10px]` uppercase mono is a readability problem even if contrast passes). Do not disable user zoom in the viewport meta.
- Exactly one `<h1>` per page in the DOM. Do not render two `<h1>` and hide one with CSS (`display:none` still counts for crawlers and tooling); render one and change its layout.
- Embedded media (`iframe`) need a descriptive `title`; Markdown/CMS images need `alt` enforced by the pipeline.

## Checklist

- [ ] Page has a working skip link that jumps to `<main id="main-content">`.
- [ ] Landmarks use semantic elements (`header`, `main`, `footer`) and sections use `aria-labelledby` where appropriate.
- [ ] All forms and inputs have accessible labels (`label` or `aria-label`), and primary buttons are disabled during loading.
- [ ] Async status area uses `role="status"`, `aria-live="polite"`, and `aria-busy` while loading.
- [ ] Decorative icons/images are marked `aria-hidden="true"`, and meaningful graphics have accessible names.
- [ ] Headings follow a logical `h1 → h2 → …` order, without skipping levels.
- [ ] Navigation CTAs are links (not buttons with `navigate()`); `_blank` links announce it.
- [ ] Control borders and slider tracks are >= 3:1 in every theme; no focusable element has `outline: none` without an equally visible replacement.
- [ ] Submit state is truthful (real send, error state), live region is always mounted, errors are outside `<label>`, focus moves to error/confirmation.
- [ ] SPA route changes are announced (route announcer) or focus moves to the new heading.
- [ ] Primary action is early in tab order; targets are >= 24x24 px; modals make the rest of the page `inert`.
- [ ] No horizontal scroll at 320px / 400% zoom in all locales; exactly one `<h1>`.
- [ ] `prefers-reduced-motion` honoured; `color-scheme` set; theme applied before first paint.
- [ ] Automated axe run passes across routes x locales x themes x viewports (see Verification).
- [ ] Implementation choices are consistent with WCAG 2.2 AA and EN 301 549 where applicable.

## Verification

Automated checks catch roughly a third of issues; run them, then do the manual pass.

- **axe-core via Playwright** (`@axe-core/playwright`): loop over **all routes x all locales x light/dark x desktop (1440px) and mobile (375px)**, plus the 404 page. Always set the tags explicitly, otherwise WCAG 2.2 rules such as `target-size` are skipped:

```ts
const results = await new AxeBuilder({ page })
    .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa', 'best-practice'])
    .analyze();
expect(results.violations.map((v) => ({ id: v.id, targets: v.nodes.map((n) => n.target.join(' ')) }))).toEqual([]);
```

  Set the theme with `page.addInitScript(() => localStorage.setItem('<theme-key>', 'light'))` and the size with `page.setViewportSize`.
- **Targeted e2e assertions** for what axe cannot see: `document.documentElement.lang` per locale; first `Tab` lands on the skip link and `Enter` focuses `#main-content`; `getComputedStyle(document.activeElement)` has `outlineStyle !== 'none'` and `outlineWidth !== '0px'`; exactly one `h1`; primary CTAs are `getByRole('link')`, not `button`; `document.documentElement.scrollWidth <= innerWidth` at 320px.
- **Token contrast unit test** (Vitest): parse colour tokens from the CSS, compute WCAG luminance ratios for every text/surface and control-border/surface pair in both themes, and fail below 4.5 (text) / 3 (non-text).
- **Manual**: Tab through every page (order, visible focus, no traps); zoom to 200% and 400%; enable "reduce motion"; test with VoiceOver (macOS) or NVDA (Windows) on forms, dialogs and route changes; check text over canvas/image backgrounds by eye.
- **CLI/browser tools**: `npx playwright test e2e/a11y.spec.ts`, Lighthouse accessibility category, browser DevTools "Accessibility" tree and contrast picker.
