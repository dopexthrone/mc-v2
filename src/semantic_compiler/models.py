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
class EnglishSource:
    """Natural-language compiler source loaded from semantic_source/."""

    root: str
    files: dict[str, str]
    digest: str

    @property
    def text(self) -> str:
        chunks = []
        for path, content in self.files.items():
            chunks.append(f"--- {path} ---\n{content.strip()}\n")
        return "\n".join(chunks).strip() + "\n"


@dataclass(frozen=True)
class CPUConfig:
    """Model CPU configuration for one compile invocation."""

    mode: str = "diagnostic"
    model: str | None = None
    command: str | None = None
    timeout_seconds: int = 900

    @property
    def identity(self) -> str:
        if self.mode == "command":
            return f"command:{self.command or 'unset'}"
        if self.model:
            return f"{self.mode}:{self.model}"
        return self.mode


@dataclass(frozen=True)
class CPUResult:
    """Result returned by the LLM CPU adapter."""

    mode: str
    model: str | None
    raw_text: str
    parsed: JsonMap | None = None
    error: str | None = None
    validation_errors: list[str] = field(default_factory=list)

    @property
    def valid(self) -> bool:
        return self.parsed is not None and not self.validation_errors and self.error is None


@dataclass(frozen=True)
class CompileResult:
    """Compiler output in both machine and renderable artifact form."""

    manifest: JsonMap
    semantic_ir: JsonMap
    artifacts: dict[str, str] = field(default_factory=dict)
    payload: JsonMap | None = None

    @property
    def digest(self) -> str:
        return str(self.manifest["compile_digest"])
