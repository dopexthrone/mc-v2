from __future__ import annotations

import hashlib
from pathlib import Path

from semantic_compiler.models import EnglishSource


def load_english_source(source_dir: Path) -> EnglishSource:
    """Load the natural-language compiler program."""

    if not source_dir.exists():
        raise FileNotFoundError(f"semantic source directory not found: {source_dir}")
    files: dict[str, str] = {}
    for path in sorted(source_dir.glob("*.md")):
        files[path.name] = path.read_text(encoding="utf-8")
    if not files:
        raise ValueError(f"semantic source directory has no markdown files: {source_dir}")
    digest_input = "\n".join(f"{name}\n{content}" for name, content in files.items())
    digest = hashlib.sha256(digest_input.encode("utf-8")).hexdigest()[:16]
    return EnglishSource(root=str(source_dir), files=files, digest=digest)
