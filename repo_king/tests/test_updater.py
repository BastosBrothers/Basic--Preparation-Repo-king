"""Tests unitarios para el instalador y actualizador automático repo_king."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from repo_king.updater import _validate_branch, _validate_repo, apply_archive, install_into, read_installed_meta


def _build_zip_from_dict(files: dict[str, str], prefix: str = "Basic--Preparation-Repo-king-abc1234/") -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel, content in files.items():
            zf.writestr(prefix + rel, content.encode("utf-8"))
    return buf.getvalue()


class RepoKingUpdaterTests(unittest.TestCase):
    def _create_fake_source(self, root: Path) -> None:
        (root / "repo_king").mkdir(parents=True)
        (root / "repo_king" / "__init__.py").write_text('__version__ = "1.0.0"\n', encoding="utf-8")
        (root / "repo_king" / "updater.py").write_text("# updater v1\n", encoding="utf-8")
        (root / "grafo").mkdir()
        (root / "grafo" / "__init__.py").write_text('__project__ = "Bastos Graph Memory"\n', encoding="utf-8")
        (root / "grafo" / "out").mkdir()
        (root / "grafo" / "out" / "graph.json").write_text("{}", encoding="utf-8")
        (root / "Skills" / "Front").mkdir(parents=True)
        (root / "Skills" / "Front" / "demo.md").write_text("# Demo skill\n", encoding="utf-8")
        (root / "skills_watch").mkdir()
        (root / "skills_watch" / "__init__.py").write_text("", encoding="utf-8")
        (root / "docs").mkdir()
        (root / "docs" / "debates-registro.md").write_text("# Registro\n", encoding="utf-8")
        (root / ".cursor" / "rules").mkdir(parents=True)
        (root / ".cursor" / "rules" / "00-core.mdc").write_text("# Regla 00\n", encoding="utf-8")
        (root / ".cursor" / "mcp.json").write_text(
            json.dumps({"mcpServers": {"bastos-graph-memory": {"command": "py", "args": ["-3", "-m", "grafo", "mcp"]}}}),
            encoding="utf-8",
        )
        (root / ".mcp.json").write_text(
            json.dumps({"mcpServers": {"bastos-graph-memory": {"command": "py", "args": ["-3", "-m", "grafo", "mcp"]}}}),
            encoding="utf-8",
        )
        (root / ".vscode").mkdir()
        (root / ".vscode" / "mcp.json").write_text(
            json.dumps({"servers": {"bastos-graph-memory": {"type": "stdio", "command": "py", "args": ["-3", "-m", "grafo", "mcp"]}}}),
            encoding="utf-8",
        )
        (root / ".github" / "workflows").mkdir(parents=True)
        (root / ".github" / "workflows" / "repo-king-update.yml").write_text("name: repo-king\n", encoding="utf-8")
        (root / ".github" / "copilot-instructions.md").write_text(
            "# Copilot\n\n## Regla A\nContenido A.\n", encoding="utf-8"
        )
        for name in ("AGENTS.md", "CLAUDE.md", "GEMINI.md", ".windsurfrules"):
            content = f"# {name}\n\n## Regla A\nContenido A.\n\n## Regla B\nContenido B.\n"
            (root / name).write_text(content, encoding="utf-8")
            (root / "reglas").mkdir(exist_ok=True)
            (root / "reglas" / name).write_text(content, encoding="utf-8")
        (root / "reglas-respaldo.lock.md").write_text("# Lock\n", encoding="utf-8")

    def test_install_preserves_target_code_rules_and_cleans_graph_out(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            src = base / "src"
            dst = base / "dst"
            src.mkdir()
            dst.mkdir()
            self._create_fake_source(src)

            # Archivos propios del proyecto destino que NO deben perderse
            (dst / "app.py").write_text("print('mi app')\n", encoding="utf-8")
            (dst / "debates.txt").write_text("Historial propio\n", encoding="utf-8")
            (dst / "AGENTS.md").write_text("# Proyecto destino\n\n## Regla Propia\nNo tocar.\n", encoding="utf-8")
            (dst / ".mcp.json").write_text(
                json.dumps({"mcpServers": {"custom-tool": {"command": "node", "args": ["tool.js"]}}}),
                encoding="utf-8",
            )
            (dst / "grafo" / "out").mkdir(parents=True)
            (dst / "grafo" / "out" / "stale.json").write_text("{}", encoding="utf-8")

            res = install_into(src, dst)
            self.assertEqual(res["repo"], "BastosBrothers/Basic--Preparation-Repo-king")
            self.assertTrue((dst / "app.py").is_file())
            self.assertEqual((dst / "debates.txt").read_text(encoding="utf-8"), "Historial propio\n")

            agents = (dst / "AGENTS.md").read_text(encoding="utf-8")
            self.assertIn("## Regla Propia\nNo tocar.", agents)
            self.assertIn("## Regla A", agents)
            self.assertIn("## Regla B", agents)

            mcp = json.loads((dst / ".mcp.json").read_text(encoding="utf-8"))
            self.assertIn("custom-tool", mcp["mcpServers"])
            self.assertIn("bastos-graph-memory", mcp["mcpServers"])

            # Nunca debe quedar grafo/out/ en el destino
            self.assertFalse((dst / "grafo" / "out").exists())
            self.assertTrue((dst / ".github" / "workflows" / "repo-king-update.yml").is_file())

            # Idempotencia: segunda instalación no duplica encabezados
            install_into(src, dst)
            agents_second = (dst / "AGENTS.md").read_text(encoding="utf-8")
            self.assertEqual(agents_second.count("## Regla A"), 1)
            self.assertEqual(agents_second.count("## Regla B"), 1)

    def test_apply_archive_updates_version_and_respects_no_workflows(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dst = Path(tmp) / "dst"
            dst.mkdir()
            (dst / "app.py").write_text("keep\n", encoding="utf-8")
            archive = _build_zip_from_dict(
                {
                    "repo_king/__init__.py": '__version__ = "1.1.0"\n',
                    "repo_king/updater.py": "# v2\n",
                    "grafo/__init__.py": '__project__ = "Bastos Graph Memory"\n',
                    "Skills/Front/new.md": "# Nueva skill\n",
                    ".cursor/rules/13-new.mdc": "# Nueva regla\n",
                    ".github/workflows/repo-king-update.yml": "name: v2\n",
                    "AGENTS.md": "# Base\n\n## Nueva Seccion\nDetalle.\n",
                }
            )
            res = apply_archive(
                dst,
                archive,
                commit="1234567890abcdef",
                include_workflows=False,
            )
            self.assertTrue(res["updated"])
            self.assertEqual(read_installed_meta(dst)["commit"], "1234567890abcdef")
            self.assertEqual((dst / "Skills" / "Front" / "new.md").read_text(encoding="utf-8"), "# Nueva skill\n")
            self.assertFalse((dst / ".github" / "workflows" / "repo-king-update.yml").exists())
            self.assertEqual((dst / "app.py").read_text(encoding="utf-8"), "keep\n")

    def test_zip_slip_and_input_validation_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dst = Path(tmp) / "dst"
            dst.mkdir()
            malicious = _build_zip_from_dict({"../../evil.txt": "pwn"}, prefix="")
            with self.assertRaises(RuntimeError):
                apply_archive(dst, malicious)

        with self.assertRaises(ValueError):
            _validate_repo("invalid repo/with spaces")
        with self.assertRaises(ValueError):
            _validate_branch("../main")
        with self.assertRaises(ValueError):
            _validate_branch("/main")


if __name__ == "__main__":
    unittest.main()
