"""Origen de cada skill que ya está dentro del repositorio."""

from __future__ import annotations

from pathlib import Path
from typing import Any

# dest folder -> repo, source path inside the repo. Empty source means the repo root.
EXPLICIT: dict[str, tuple[str, str]] = {
    "unslop": ("heydamir/unslop", "skills/unslop"),
    "unslop-anything": ("erkamyaman/unslop-anything", "skills/unslop-anything"),
    "accessibility": ("addyosmani/web-quality-skills", "skills/accessibility"),
    "web-quality-audit": ("addyosmani/web-quality-skills", "skills/web-quality-audit"),
    "performance": ("addyosmani/web-quality-skills", "skills/performance"),
    "core-web-vitals": ("addyosmani/web-quality-skills", "skills/core-web-vitals"),
    "seo": ("addyosmani/web-quality-skills", "skills/seo"),
    "best-practices": ("addyosmani/web-quality-skills", "skills/best-practices"),
    "accessibility-engineering": ("addyosmani/agent-skills", "skills/accessibility-engineering"),
    "frontend-ui-engineering": ("addyosmani/agent-skills", "skills/frontend-ui-engineering"),
    "building-accessible-ui": ("microsoft/a11y-llm-eval", "config/skills/building-accessible-ui"),
    "web-design-guidelines": ("vercel-labs/agent-skills", "skills/web-design-guidelines"),
    "accessibility-review": ("anthropics/knowledge-work-plugins", "design/skills/accessibility-review"),
    "design-critique": ("anthropics/knowledge-work-plugins", "design/skills/design-critique"),
    "design-system": ("anthropics/knowledge-work-plugins", "design/skills/design-system"),
    "ux-copy": ("anthropics/knowledge-work-plugins", "design/skills/ux-copy"),
    "frontend-design": ("anthropics/skills", "skills/frontend-design"),
    "nielsen-heuristics-audit": ("mastepanoski/claude-skills", "skills/nielsen-heuristics-audit"),
    "wcag-accessibility-audit": ("mastepanoski/claude-skills", "skills/wcag-accessibility-audit"),
    "don-norman-principles-audit": ("mastepanoski/claude-skills", "skills/don-norman-principles-audit"),
    "cognitive-walkthrough": ("mastepanoski/claude-skills", "skills/cognitive-walkthrough"),
    "ui-design-review": ("mastepanoski/claude-skills", "skills/ui-design-review"),
    "information-architecture-audit": ("mastepanoski/claude-skills", "skills/information-architecture-audit"),
    "ux-audit-rethink": ("mastepanoski/claude-skills", "skills/ux-audit-rethink"),
    "wcag-accessibility": ("dembrandt/dembrandt-skills", "skills/wcag-accessibility"),
    "nielsen-usability-heuristics": ("dembrandt/dembrandt-skills", "skills/nielsen-usability-heuristics"),
    "ux-heuristics": ("sanmidable/ux-heuristics", ""),
    "ux-principles": ("sanmidable/ux-principles", ""),
    "ux-heuristic": ("asgard-ai-platform/skills", "ux-heuristic"),
    "ux-review": ("RoleModel/skills", "skills/ux-review"),
    "ux-audit": ("EliaAlberti/ux-audit-skill", ""),
    "heuristic-evaluation": ("nvlabs/skill2env", "SkillHub/skills/heuristic-evaluation"),
    "accessibility-audit": ("nvlabs/skill2env", "SkillHub/skills/accessibility-audit"),
    "impeccable": ("pbakaus/impeccable", ".cursor/skills/impeccable"),
    "ui-ux-pro-max": ("nextlevelbuilder/ui-ux-pro-max-skill", ".claude/skills/ui-ux-pro-max"),
    "frontend-ui-ux": ("overseek944/frontend-ui-ux-skill", ""),
    "check-fix-accessibility": ("neha/check-fix-accessibility", "check-fix-accessibility"),
    "wcag-accessibility-skill": ("mrKanoh/wcag-accessibility-audit-skill", ""),
    "claude-wcag-skill": ("84emllc/claude-wcag-skill", ""),
    "frontend-a11y": ("janszotkowski/skills", "a11y"),
    "frontend-accessibility": ("j4flmao/agent-skills", "skills/frontend/universal/accessibility"),
    "a11y": ("jacob-balslev/skills", "skills/quality-assurance/a11y"),
    "form-ux-architecture": ("jacob-balslev/skills", "skills/design/form-ux-architecture"),
    "uxcel-microcopy-audit": ("Uxcel-Lab/product-skills", "ux/audits/microcopy"),
    "mobile-native": ("emilkowalski/skills", "skills/mobile-native"),
    "gestures": ("emilkowalski/skills", "skills/gestures"),
    "apple-design": ("emilkowalski/skills", "skills/apple-design"),
    "animate-expo": ("emilkowalski/skills", "skills/animate-expo"),
    "animate": ("emilkowalski/skills", "skills/animate"),
    "review-animations": ("emilkowalski/skills", "skills/review-animations"),
    "animation-performance": ("emilkowalski/skills", "skills/animation-performance"),
    "pick-ui-library": ("emilkowalski/skills", "skills/pick-ui-library"),
    "choreograph": ("emilkowalski/skills", "skills/choreograph"),
    "react-native-skills": ("vercel-labs/agent-skills", "skills/react-native-skills"),
    "react-native-best-practices": ("callstackincubator/agent-skills", "skills/react-native-best-practices"),
    "react-navigation": ("callstackincubator/agent-skills", "skills/react-navigation"),
    "design-mobile-first": ("kensaurus/skills", "skills/design-mobile-first"),
    "audit-responsive": ("kensaurus/skills", "skills/audit-responsive"),
    "enhance-pwa": ("kensaurus/skills", "skills/enhance-pwa"),
    "enhance-mobile-native-feel": ("kensaurus/skills", "skills/enhance-mobile-native-feel"),
    "mobile-rn-screen": ("kensaurus/skills", "skills/mobile-rn-screen"),
    "mobile-rn-performance": ("kensaurus/skills", "skills/mobile-rn-performance"),
    "enhance-capacitor-ui": ("kensaurus/skills", "skills/enhance-capacitor-ui"),
    "mobile-capacitor-platform": ("kensaurus/skills", "skills/mobile-capacitor-platform"),
    "mobile-emulator-start": ("kensaurus/skills", "skills/mobile-emulator-start"),
    "mobile-emulator-test": ("kensaurus/skills", "skills/mobile-emulator-test"),
}

HUEY = {
    "accessibility-inclusive-design",
    "design-systems-frontend-architecture",
    "forms-inputs-checkout",
    "information-architecture-navigation",
    "interaction-patterns-components",
    "ui-visual-composition",
    "ux-research-discovery-testing",
    "ux-usability-foundations",
    "ux-writing-content-design",
}

COMPANIONS = [
    {
        "id": "connectors",
        "path": "Skills/CONNECTORS.md",
        "repo": "anthropics/knowledge-work-plugins",
        "source_path": "design/CONNECTORS.md",
        "kind": "file",
    },
    {
        "id": "accessibility-auditor",
        "path": "Skills/agents/accessibility-auditor.md",
        "repo": "addyosmani/agent-skills",
        "source_path": "agents/accessibility-auditor.md",
        "kind": "file",
    },
]


def skill_dirs(root: Path) -> list[Path]:
    front = root / "Skills" / "Front"
    found: list[Path] = []
    if not front.is_dir():
        return found
    for path in sorted(front.iterdir()):
        if path.is_dir() and (path / "SKILL.md").is_file():
            found.append(path)
    return found


# Skills propias del repositorio. No tienen origen remoto y no se pisan con apply.
LOCAL = {
    "estetica-bastos",
}


def known_source(name: str) -> tuple[str, str] | None:
    if name in LOCAL:
        return None
    if name in EXPLICIT:
        return EXPLICIT[name]
    if name in HUEY:
        return ("hueyexe/frontend-agent-skills", name)
    if name.startswith("uxcel-"):
        return ("Uxcel-Lab/product-skills", "")
    return ("dembrandt/dembrandt-skills", f"skills/{name}")


def resolve_uxcel_path(name: str, tree: list[dict[str, Any]], local_skill_sha: str) -> str | None:
    suffix = name.removeprefix("uxcel-")
    candidates: list[str] = []
    for item in tree:
        path = str(item.get("path") or "")
        if item.get("type") == "blob" and path.endswith("/SKILL.md") and Path(path).parent.name == suffix:
            candidates.append(str(Path(path).parent.as_posix()))
    if name == "uxcel-microcopy":
        preferred = [path for path in candidates if path.endswith("foundations/microcopy") or "/foundations/" in path]
        if preferred:
            return preferred[0]
    if len(candidates) == 1:
        return candidates[0]
    matches = []
    for item in tree:
        path = str(item.get("path") or "")
        if item.get("type") == "blob" and path.endswith("/SKILL.md") and item.get("sha") == local_skill_sha:
            parent = str(Path(path).parent.as_posix())
            if parent in candidates or Path(parent).name == suffix:
                matches.append(parent)
    if len(matches) == 1:
        return matches[0]
    return candidates[0] if candidates else None
