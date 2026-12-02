"""Parse JSON out of LLM replies."""

from __future__ import annotations

import json
import re


def extract_json(text: str):
    """Parse JSON from an LLM reply, tolerating ```json fences and surrounding prose."""
    text = re.sub(r"```(?:json)?", "", text).strip()
    for open_ch, close_ch in (("[", "]"), ("{", "}")):
        start, end = text.find(open_ch), text.rfind(close_ch)
        if start != -1 and end > start:
            try:
                return json.loads(text[start : end + 1])
            except json.JSONDecodeError:
                continue
    raise ValueError(f"No JSON found in model output: {text[:200]!r}")
