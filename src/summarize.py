"""Summarize a single source file via Qwen."""

from __future__ import annotations

import json
from dataclasses import dataclass

from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

DEFAULT_BASE_URL = "http://localhost:11434/v1"
DEFAULT_MODEL = "qwen3-30b"


@dataclass
class FileSummary:
    path: str
    one_line: str            # 1-line for the index
    purpose: str             # 1 paragraph
    key_symbols: list[str]   # public functions / classes
    dependencies: list[str]  # internal imports


PROMPT = """You produce documentation summaries for a single source file.

Output STRICT JSON:
{
  "one_line": "<= 80 chars; what this file is for, NOT what it imports",
  "purpose": "1 paragraph (60-140 words)",
  "key_symbols": ["public functions/classes/types worth documenting"],
  "dependencies": ["internal modules this file imports"]
}

Rules:
- Skip private symbols (_underscore-prefixed by Python convention).
- Skip third-party imports — only include workspace-internal dependencies.
- If the file is generated/trivial/test fixture, set one_line = "(skip)".
"""


@retry(stop=stop_after_attempt(2), wait=wait_exponential(min=1, max=4))
def summarize_file(*, path: str, content: str, client: OpenAI | None = None) -> FileSummary:
    c = client or OpenAI(base_url=DEFAULT_BASE_URL, api_key="lm-studio")
    snippet = content[:8000]
    resp = c.chat.completions.create(
        model=DEFAULT_MODEL,
        messages=[
            {"role": "system", "content": PROMPT},
            {"role": "user", "content": f"Path: {path}\n\nContent:\n```\n{snippet}\n```"},
        ],
        max_tokens=800, temperature=0.0,
        response_format={"type": "json_object"},
    )
    text = (resp.choices[0].message.content or "").strip()
    if text.startswith("```"):
        text = text.strip("`").lstrip("json").strip()
    data = json.loads(text)
    return FileSummary(
        path=path,
        one_line=str(data.get("one_line", ""))[:120],
        purpose=str(data.get("purpose", ""))[:1000],
        key_symbols=list(data.get("key_symbols", []))[:30],
        dependencies=list(data.get("dependencies", []))[:30],
    )
