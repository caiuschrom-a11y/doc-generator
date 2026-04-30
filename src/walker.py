"""Walk a repo and yield documentable files (skip vendored, generated, etc.)."""

from __future__ import annotations

from pathlib import Path
from typing import Iterator

import pathspec

DEFAULT_INCLUDE = {".py", ".ts", ".tsx", ".js", ".jsx", ".go", ".rs", ".java", ".kt", ".rb"}
DEFAULT_IGNORES = """
.venv/
node_modules/
__pycache__/
*.pyc
dist/
build/
.next/
target/
*.min.js
vendor/
.git/
"""


def walk(root: Path, *, include_exts: set[str] | None = None,
         extra_ignore: list[str] | None = None) -> Iterator[Path]:
    include = include_exts or DEFAULT_INCLUDE
    spec_lines = DEFAULT_IGNORES.strip().splitlines() + (extra_ignore or [])

    # Honor a .gitignore at root if present
    gitignore = root / ".gitignore"
    if gitignore.exists():
        spec_lines += gitignore.read_text(encoding="utf-8", errors="ignore").splitlines()

    spec = pathspec.PathSpec.from_lines("gitwildmatch", spec_lines)

    for p in root.rglob("*"):
        if not p.is_file():
            continue
        rel = p.relative_to(root).as_posix()
        if spec.match_file(rel):
            continue
        if p.suffix not in include:
            continue
        yield p
