# Frontend UI/UX Skill

A [Claude Code Agent Skill](https://docs.claude.com/en/docs/claude-code) encoding a serious, evidence-based UI/UX and frontend-engineering doctrine — for any agent, any framework, any project. Not a style guide of opinions; every rule traces back to a usability heuristic, an accessibility standard, a performance metric, or a named piece of HCI research.

## What's inside

- **`SKILL.md`** — the core doctrine, organized as five pillars an agent applies to any frontend task:
  1. Interaction & information design (Nielsen's 10 heuristics, Fitts's/Hick's/Miller's/Jakob's laws)
  2. Visual system (typography, color, layout, motion — with a checklist against generic/AI-default tells)
  3. Architecture (semantic HTML, component boundaries, design tokens, CSS methodology, responsive defaults)
  4. Accessibility (WCAG 2.2 AA as the floor, not an afterthought)
  5. Performance (Core Web Vitals: LCP, INP, CLS)

  It closes with a **Definition of Done** — a concrete checklist to run before calling any UI work finished.

- **`references/`** — deeper material loaded on demand, not upfront, so a small task doesn't pay the context cost of the whole doctrine:
  - `hci-foundations.md` — the original citations behind Pillar 1 (Nielsen & Molich 1990/1994, Fitts 1954, Hick 1952/Hyman 1953, Miller 1956, Card/Moran/Newell 1983)
  - `accessibility.md` — the full WCAG 2.2 AA checklist organized by Perceivable/Operable/Understandable/Robust, plus a manual verification method
  - `performance.md` — Core Web Vitals thresholds and a per-mechanism breakdown of what causes each one to regress
  - `anti-patterns.md` — tell → why it's a problem → do instead, for both visual and engineering anti-patterns
  - `component-architecture.md` — component boundaries, state placement, CSS methodology comparison

## Install

**Personal (all projects on your machine):**

```bash
git clone https://github.com/overseek944/frontend-ui-ux-skill.git ~/.claude/skills/frontend-ui-ux
```

**Project-only (this repo only):**

```bash
git clone https://github.com/overseek944/frontend-ui-ux-skill.git <your-project>/.claude/skills/frontend-ui-ux
```

Claude Code discovers skills under `.claude/skills/<name>/SKILL.md` (personal, at `~/.claude/skills/`, or project-level, inside a repo) and lists them as available. Once installed, it's invoked automatically whenever frontend/UI work comes up, or explicitly via `/frontend-ui-ux`.

## Why this exists

Most "AI-assisted" frontend output clusters around a small set of defaults — the same font, the same gradient, the same three-column card grid, the same missing focus states — because nothing in the loop is pushing back with an actual standard. This skill is that pushback: a condensed, cited operating doctrine so an agent's UI decisions are defensible, not just plausible-looking.

## License

MIT — see `LICENSE`.
