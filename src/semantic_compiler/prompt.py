from __future__ import annotations

import json
from typing import Any

from semantic_compiler.models import EnglishSource


def build_compile_prompt(
    *,
    source: EnglishSource,
    raw_intent: str,
    metadata: dict[str, Any],
) -> str:
    """Build the only prompt shape the harness owns."""

    metadata_json = json.dumps(metadata, indent=2, sort_keys=True)
    return f"""You are the LLM CPU executing the Semantic Compiler's natural-language source.

The harness is deterministic. The source code is English. Your job is to execute that source over
the supplied intent and return exactly one valid JSON object.

Do not wrap the JSON in markdown. Do not add commentary before or after it.

## Harness Metadata

```json
{metadata_json}
```

## Semantic Compiler English Source

{source.text}

## Intent To Compile

{raw_intent.strip()}

## Required Response

Return one JSON object following the contract in `02_compile_contract.md`.
"""
