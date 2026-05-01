from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

JsonMap = dict[str, Any]


@dataclass(frozen=True)
class CompileInput:
    """Raw intent plus source metadata."""

    raw_intent: str
    source_name: str = "inline"
    profile: str = "autonomous-safe"


@dataclass(frozen=True)
class CompileResult:
    """Compiler output in both machine and renderable artifact form."""

    manifest: JsonMap
    semantic_ir: JsonMap
    artifacts: dict[str, str] = field(default_factory=dict)

    @property
    def digest(self) -> str:
        return str(self.manifest["intent_digest"])
