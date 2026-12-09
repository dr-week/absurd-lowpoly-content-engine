"""Automatic Modular Codebase Indexer for Absurd Low-Poly Content Engine.

Scans `src/absurd_engine/**/*.py` (via AST) and `web/src/**/*.{ts,scss}` to produce
a structured JSON index and `docs/CODEBASE_INDEX.md`.
"""

from __future__ import annotations

import ast
import re
from pathlib import Path
from typing import Any


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _scan_python_file(path: Path, root: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    lines = text.splitlines()
    symbols: list[str] = []
    doc = ""
    try:
        tree = ast.parse(text)
        doc = (ast.get_docstring(tree) or "").splitlines()[0] if ast.get_docstring(tree) else ""
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                if not node.name.startswith("_"):
                    symbols.append(node.name)
    except SyntaxError:
        pass
    return {
        "path": str(path.relative_to(root)),
        "kind": "python",
        "lines": len(lines),
        "summary": doc[:100],
        "symbols": symbols[:12],
    }


def _scan_ts_file(path: Path, root: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    lines = text.splitlines()
    exports = re.findall(r"export\s+(?:async\s+)?(?:function|class|const|interface|type)\s+([A-Za-z0-9_]+)", text)
    return {
        "path": str(path.relative_to(root)),
        "kind": "typescript",
        "lines": len(lines),
        "summary": "",
        "symbols": exports[:12],
    }


def build_codebase_index(root: Path | None = None) -> dict[str, Any]:
    """Scan backend and frontend modules and return a structured codebase index."""
    base = root or _repo_root()
    py_files = sorted((base / "src" / "absurd_engine").rglob("*.py"))
    ts_files = sorted((base / "web" / "src").rglob("*.ts"))
    scss_files = sorted((base / "web" / "src" / "styles").glob("*.scss"))

    backend = [_scan_python_file(p, base) for p in py_files if "__pycache__" not in p.parts]
    frontend = [_scan_ts_file(p, base) for p in ts_files]
    styles = [
        {"path": str(p.relative_to(base)), "kind": "scss", "lines": len(p.read_text(encoding="utf-8").splitlines())}
        for p in scss_files
    ]

    test_files = sorted((base / "tests").glob("test_*.py"))

    return {
        "counts": {
            "backend_modules": len(backend),
            "frontend_modules": len(frontend),
            "stylesheets": len(styles),
            "test_files": len(test_files),
            "total_files": len(backend) + len(frontend) + len(styles),
        },
        "backend": backend,
        "frontend": frontend,
        "styles": styles,
    }


def render_codebase_markdown(index: dict[str, Any]) -> str:
    c = index["counts"]
    lines = [
        "# Modular Codebase Index (Auto-Generated)",
        "",
        f"- **Backend Python Modules:** `{c['backend_modules']}`",
        f"- **Frontend TypeScript Modules:** `{c['frontend_modules']}`",
        f"- **SCSS Stylesheets:** `{c['stylesheets']}`",
        f"- **Backend Test Suites:** `{c.get('test_files', 0)}`",
        f"- **Total Indexed Files:** `{c['total_files']}`",
        "",
        "Run `uv run python -m absurd_engine.code_indexer` to refresh this index automatically.",
        "",
        "## Backend (`src/absurd_engine/`)",
        "",
        "| Module | Lines | <150 | Key Symbols | Purpose |",
        "| :--- | :---: | :---: | :--- | :--- |",
    ]
    for m in index["backend"]:
        syms = ", ".join(f"`{s}`" for s in m["symbols"][:5]) or "—"
        flag = "OK" if m["lines"] < 150 else "LARGE"
        lines.append(f"| `{m['path']}` | {m['lines']} | {flag} | {syms} | {m['summary'] or '—'} |")

    lines.extend([
        "",
        "## Frontend (`web/src/`)",
        "",
        "| Module | Lines | <150 | Exported Symbols |",
        "| :--- | :---: | :---: | :--- |",
    ])
    for m in index["frontend"]:
        syms = ", ".join(f"`{s}`" for s in m["symbols"][:6]) or "—"
        flag = "OK" if m["lines"] < 150 else "LARGE"
        lines.append(f"| `{m['path']}` | {m['lines']} | {flag} | {syms} |")

    lines.extend(["", "## Stylesheets (`web/src/styles/`)", "", "| File | Lines |", "| :--- | :---: |"])
    for s in index["styles"]:
        lines.append(f"| `{s['path']}` | {s['lines']} |")
    lines.append("")
    return "\n".join(lines)


def write_codebase_index_doc(root: Path | None = None) -> Path:
    base = root or _repo_root()
    idx = build_codebase_index(base)
    out = base / "docs" / "CODEBASE_INDEX.md"
    out.write_text(render_codebase_markdown(idx), encoding="utf-8")
    return out


if __name__ == "__main__":
    written = write_codebase_index_doc()
    print(f"Indexed codebase -> {written}")
