"""doc-generator CLI."""

from __future__ import annotations

import json
from pathlib import Path

import click

from .summarize import summarize_file
from .walker import walk


@click.group()
def cli() -> None:
    """Auto-generate codebase docs."""


@cli.command()
@click.argument("repo", type=click.Path(exists=True, path_type=Path))
@click.option("--out", type=click.Path(path_type=Path), default=Path("docs/index.json"), show_default=True)
@click.option("--limit", type=int, help="Cap file count (smoke test)")
def build(repo: Path, out: Path, limit: int | None) -> None:
    """Walk REPO; summarize each source file; write JSON index."""
    files = list(walk(repo))
    if limit:
        files = files[:limit]

    summaries: list[dict] = []
    for f in files:
        try:
            s = summarize_file(path=str(f.relative_to(repo)), content=f.read_text(encoding="utf-8", errors="ignore"))
        except Exception as e:
            click.echo(f"  ERROR {f}: {e}", err=True)
            continue
        if s.one_line.lower() == "(skip)":
            continue
        summaries.append(s.__dict__)
        click.echo(f"  {s.path}: {s.one_line}")

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"files": summaries}, indent=2), encoding="utf-8")
    click.echo(f"\nwrote {len(summaries)} summaries → {out}")


@cli.command()
@click.argument("index_json", type=click.Path(exists=True, path_type=Path))
@click.option("--out", type=click.Path(path_type=Path), default=Path("docs/SUMMARY.md"))
def render(index_json: Path, out: Path) -> None:
    """Render the JSON index to a human-readable Markdown."""
    data = json.loads(index_json.read_text(encoding="utf-8"))
    lines = ["# Codebase Documentation\n"]
    for s in data["files"]:
        lines.append(f"## `{s['path']}`\n")
        lines.append(f"_{s['one_line']}_\n")
        lines.append(s["purpose"] + "\n")
        if s["key_symbols"]:
            lines.append("**Symbols**: " + ", ".join(f"`{x}`" for x in s["key_symbols"]) + "\n")
        if s["dependencies"]:
            lines.append("**Dependencies**: " + ", ".join(f"`{x}`" for x in s["dependencies"]) + "\n")
        lines.append("")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")
    click.echo(f"wrote {out}")


if __name__ == "__main__":
    cli()
