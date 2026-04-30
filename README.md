# doc-generator

Auto-generate (and maintain) documentation from a codebase. Walks
files, Qwen-summarizes each, builds a searchable index + Markdown
output. Drop-in alternative to Mintlify / GitBook AI features for repos
that don't want to send code to cloud LLMs.

## Pricing

- **One-shot generation** $499 for repos < 500 files
- **Subscription / per-PR docs maintenance** $99-499/mo per repo
- **Self-host** $0 (open the code; user runs Qwen locally)
- **Privacy-tier** $1,499/mo on-prem managed (financial / legal / gov)

## Why local Qwen wins here

Big repos = big token volume = expensive on cloud. A 1000-file repo at
8K input + 500 output per file = $30-50 on Claude. Free on local Qwen.
Plus, privacy-conscious clients (gov, fintech, legal) won't send code
to cloud APIs at all.

## Run

```powershell
cd C:\openclaw-products\doc-generator
python -m venv .venv
.\.venv\Scripts\activate
pip install -e .

docgen build C:\path\to\repo --limit 20    # smoke test on 20 files
docgen build C:\path\to\repo               # full
docgen render docs/index.json --out docs/SUMMARY.md
```

## Roadmap
- [ ] Per-package overview generation (synthesize across files)
- [ ] Diagram synthesis (mermaid)
- [ ] PR-bot mode (refresh affected docs on each merge)
- [ ] Search index (Lunr / Algolia)
- [ ] Mintlify / Docusaurus output formats
- [ ] AST-based dependency-graph (instead of LLM-inferred)
