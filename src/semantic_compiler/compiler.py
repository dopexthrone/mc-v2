from __future__ import annotations

import hashlib
import re
from datetime import UTC, datetime
from typing import Any

from semantic_compiler import __version__
from semantic_compiler.artifacts import build_artifacts
from semantic_compiler.models import CompileInput, CompileResult


class SemanticCompiler:
    """Deterministic first compiler pass from vague intent to agentic-system IR."""

    def __init__(self, profile: str = "autonomous-safe") -> None:
        self.profile = profile

    def compile(self, raw_intent: str, source_name: str = "inline") -> CompileResult:
        compile_input = CompileInput(
            raw_intent=raw_intent.strip(),
            source_name=source_name,
            profile=self.profile,
        )
        normalized = _normalize(compile_input.raw_intent)
        digest = hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:16]
        generated_at = datetime.now(UTC).isoformat()
        signals = self._extract_signals(normalized)

        semantic_ir = {
            "schema": "semantic-compiler.ir/v1",
            "compiler_version": __version__,
            "generated_at": generated_at,
            "source_name": compile_input.source_name,
            "intent_digest": digest,
            "title": "Semantic Compiler for Agentic Systems",
            "mission": self._mission(signals),
            "first_principles": self._first_principles(),
            "abstraction_ladder": self._abstraction_ladder(),
            "invariants": self._invariants(),
            "constraints": self._constraints(signals),
            "capabilities": self._capabilities(signals),
            "interfaces": self._interfaces(),
            "agent_team": self._agent_team(),
            "toolchain": self._toolchain(),
            "build_graph": self._build_graph(),
            "autonomy_policy": self._autonomy_policy(),
            "token_strategy": self._token_strategy(),
            "release_loop": self._release_loop(),
            "evaluations": self._evaluations(),
            "adapters": self._adapters(),
            "risk_register": self._risk_register(),
        }
        manifest = {
            "schema": "semantic-compiler.manifest/v1",
            "compiler_version": __version__,
            "generated_at": generated_at,
            "source_name": compile_input.source_name,
            "intent_digest": digest,
            "profile": compile_input.profile,
            "artifact_count": 0,
            "entrypoints": {
                "human": "human/brief.md",
                "agent": "agent/context.md",
                "machine": "ir/semantic_ir.json",
                "runbook": "ops/runbook.md",
            },
        }
        artifacts = build_artifacts(manifest, semantic_ir, compile_input.raw_intent)
        manifest["artifact_count"] = len(artifacts)
        artifacts["manifest.json"] = _stable_json(manifest)
        return CompileResult(manifest=manifest, semantic_ir=semantic_ir, artifacts=artifacts)

    def _extract_signals(self, text: str) -> dict[str, bool]:
        return {
            "self_bootstrap": _has_any(text, ["self", "bootstrap", "recursive", "compile itself"]),
            "tui": _has_any(text, ["tui", "human facing", "human"]),
            "openclaw": _has_any(text, ["openclaw"]),
            "github": _has_any(text, ["github", "repo"]),
            "runtime_247": _has_any(text, ["24/7", "runtime", "keep it compiling"]),
            "token_efficiency": _has_any(text, ["token", "low entropy", "shannon"]),
            "agent_team": _has_any(text, ["team", "agent"]),
            "website": _has_any(text, ["website", "web"]),
            "autonomy": _has_any(text, ["autonomous", "no human intervention", "self-sustain"]),
        }

    def _mission(self, signals: dict[str, bool]) -> dict[str, Any]:
        return {
            "one_sentence": (
                "Compile ambiguous agentic-system intent into low-entropy, executable, "
                "human-readable and agent-readable build artifacts."
            ),
            "success_definition": [
                "A vague request becomes a typed semantic IR, build graph, agent team, tools, evals, and release loop.",
                "Every unattended run leaves inspectable artifacts and machine-readable state.",
                "The system can target local agents first and adapter-based runtimes such as OpenClaw later.",
                "Self-improvement is constrained to tested patches, generated plans, and reversible releases.",
            ],
            "signals": signals,
        }

    def _first_principles(self) -> list[dict[str, str]]:
        return [
            {
                "name": "Entropy reduction",
                "rule": "Turn ambiguous prose into a small number of stable nouns, verbs, contracts, and tests.",
            },
            {
                "name": "Structural realism",
                "rule": "Represent the real system boundaries: humans, agents, tools, state, time, cost, and failure.",
            },
            {
                "name": "Executable truth",
                "rule": "Prefer artifacts that can be run, checked, diffed, or imported by another agent.",
            },
            {
                "name": "Bounded recursion",
                "rule": "Recursive improvement must pass policy, tests, and release checks before "
                "becoming runtime behavior.",
            },
            {
                "name": "Token leverage",
                "rule": "Agents receive compact context capsules and path references instead of repeated long prompts.",
            },
        ]

    def _abstraction_ladder(self) -> list[dict[str, Any]]:
        return [
            {
                "level": 0,
                "name": "Intent",
                "artifact": "Original vague request plus source metadata.",
                "human_use": "Say what should exist without knowing the implementation.",
                "agent_use": "Treat this as the root requirement, not the execution plan.",
            },
            {
                "level": 1,
                "name": "Semantic IR",
                "artifact": "Typed objectives, invariants, capabilities, and constraints.",
                "human_use": "Review the shape of the system.",
                "agent_use": "Anchor implementation and avoid prompt drift.",
            },
            {
                "level": 2,
                "name": "Build Graph",
                "artifact": "Ordered milestones with dependencies and acceptance checks.",
                "human_use": "See progress without reading the code.",
                "agent_use": "Select the next safe task.",
            },
            {
                "level": 3,
                "name": "Runtime Contracts",
                "artifact": "Policy, state, tool, adapter, and release contracts.",
                "human_use": "Understand what autonomy may and may not do.",
                "agent_use": "Run unattended loops inside explicit boundaries.",
            },
            {
                "level": 4,
                "name": "Self-Compilation",
                "artifact": "The compiler consumes its own intent and emits its own next tasks.",
                "human_use": "Observe recursive growth through diffs and releases.",
                "agent_use": "Bootstrap the next version with minimal context.",
            },
        ]

    def _invariants(self) -> list[str]:
        return [
            "Every compile emits both human-facing and agent-facing artifacts.",
            "Every autonomous action is reproducible from an intent digest and profile.",
            "No release is promoted without tests, policy checks, and artifact manifests.",
            "Agents never need the whole repository when a context capsule and paths are enough.",
            "Adapters are replaceable; semantic IR is the stable core.",
        ]

    def _constraints(self, signals: dict[str, bool]) -> list[dict[str, str]]:
        constraints = [
            {
                "name": "No hidden autonomy",
                "constraint": "Long-running loops must write state, logs, and outputs into predictable paths.",
            },
            {
                "name": "Policy before tools",
                "constraint": "Web, shell, git, and computer-use actions require explicit adapter policies.",
            },
            {
                "name": "Local-first bootstrap",
                "constraint": "The initial system must run locally without hosted infrastructure.",
            },
            {
                "name": "Machine importable",
                "constraint": "Primary compiler output must be JSON/YAML/Markdown, not only prose.",
            },
        ]
        if signals["runtime_247"]:
            constraints.append(
                {
                    "name": "24/7 process discipline",
                    "constraint": "Daemon mode must be restartable, idempotent, and safe to run repeatedly.",
                }
            )
        return constraints

    def _capabilities(self, signals: dict[str, bool]) -> list[dict[str, Any]]:
        return [
            {
                "id": "intent.compile",
                "name": "Intent compiler",
                "status": "implemented",
                "outputs": ["manifest", "semantic_ir", "human_brief", "agent_context"],
            },
            {
                "id": "human.tui",
                "name": "Creative terminal workbench",
                "status": "implemented",
                "outputs": ["interactive compile session", "artifact destination"],
            },
            {
                "id": "agent.context_capsule",
                "name": "Token-efficient agent capsule",
                "status": "implemented",
                "outputs": ["agent/context.md", "agent/team.yaml", "agent/toolchain.yaml"],
            },
            {
                "id": "runtime.loop",
                "name": "Unattended compile loop",
                "status": "implemented",
                "outputs": ["state file", "digest-addressed builds"],
            },
            {
                "id": "adapter.openclaw",
                "name": "OpenClaw adapter contract",
                "status": "specified" if signals["openclaw"] else "available",
                "outputs": ["adapters/openclaw.md"],
            },
            {
                "id": "release.self",
                "name": "Self-release protocol",
                "status": "specified",
                "outputs": ["ops/release_loop.md", "evals/checklist.md"],
            },
            {
                "id": "web.workbench",
                "name": "Browser workbench",
                "status": "implemented" if signals["website"] else "available",
                "outputs": ["web/index.html"],
            },
        ]

    def _interfaces(self) -> list[dict[str, str]]:
        return [
            {
                "name": "CLI",
                "contract": "semantic-compiler compile INTENT.md --out builds/name",
                "consumer": "humans, scripts, CI",
            },
            {
                "name": "TUI",
                "contract": "semantic-compiler tui",
                "consumer": "humans shaping high-level system intent",
            },
            {
                "name": "Run loop",
                "contract": "semantic-compiler run-loop --intents intents --out builds --interval 60",
                "consumer": "24/7 local service or container",
            },
            {
                "name": "Artifact package",
                "contract": "manifest.json plus ir/, human/, agent/, ops/, adapters/, evals/",
                "consumer": "agents, CI, release automation",
            },
        ]

    def _agent_team(self) -> list[dict[str, Any]]:
        return [
            {
                "role": "compiler_architect",
                "purpose": "Maintain semantic IR, invariants, and build graph quality.",
                "inputs": ["intent", "ir/semantic_ir.json"],
                "outputs": ["compiler changes", "architecture notes"],
                "stop_condition": "IR contract is stable and tests pass.",
            },
            {
                "role": "runtime_engineer",
                "purpose": "Keep unattended loops idempotent, observable, and restartable.",
                "inputs": ["ops/autonomy_policy.md", "ops/runbook.md"],
                "outputs": ["daemon/service improvements", "state migrations"],
                "stop_condition": "Loop can run without manual intervention.",
            },
            {
                "role": "toolsmith",
                "purpose": "Compile missing tools and adapters from the semantic IR.",
                "inputs": ["agent/toolchain.yaml", "adapters/*.md"],
                "outputs": ["tool contracts", "adapter code"],
                "stop_condition": "Tools are callable and covered by evals.",
            },
            {
                "role": "product_tui_designer",
                "purpose": "Make the human-facing terminal interface feel fast, legible, and fun.",
                "inputs": ["human/tui_storyboard.md"],
                "outputs": ["TUI flows", "copy", "interaction polish"],
                "stop_condition": "A user can compile intent without reading docs.",
            },
            {
                "role": "release_captain",
                "purpose": "Promote only verified builds and leave a clear release trail.",
                "inputs": ["evals/checklist.md", "manifest.json"],
                "outputs": ["release notes", "tags", "rollback notes"],
                "stop_condition": "Release is reproducible from a commit and artifact digest.",
            },
        ]

    def _toolchain(self) -> list[dict[str, Any]]:
        return [
            {
                "name": "semantic-compiler",
                "type": "local_cli",
                "commands": ["compile", "tui", "run-loop", "doctor"],
                "policy": "allowed",
            },
            {
                "name": "git",
                "type": "vcs",
                "commands": ["status", "diff", "add", "commit", "tag"],
                "policy": "allowed with clean artifact manifest",
            },
            {
                "name": "github",
                "type": "release_surface",
                "commands": ["ci", "pull_request", "release"],
                "policy": "draft or private by default",
            },
            {
                "name": "web_access",
                "type": "research_adapter",
                "commands": ["search", "fetch", "cite"],
                "policy": "only for current facts or external docs; cite sources",
            },
            {
                "name": "computer_use",
                "type": "future_adapter",
                "commands": ["observe", "click", "type"],
                "policy": "disabled until adapter safety checks exist",
            },
        ]

    def _build_graph(self) -> list[dict[str, Any]]:
        return [
            {
                "phase": "P0",
                "name": "Repo genesis",
                "depends_on": [],
                "done_when": ["pyproject exists", "compiler imports", "tests run", "git initialized"],
            },
            {
                "phase": "P1",
                "name": "Semantic compiler core",
                "depends_on": ["P0"],
                "done_when": ["intent compiles to manifest", "IR schema is stable", "artifacts written"],
            },
            {
                "phase": "P2",
                "name": "Human TUI",
                "depends_on": ["P1"],
                "done_when": ["interactive compile works", "fallback works without rich terminal features"],
            },
            {
                "phase": "P3",
                "name": "Agent runtime loop",
                "depends_on": ["P1"],
                "done_when": ["intent directory watch is idempotent", "state hashes prevent duplicate work"],
            },
            {
                "phase": "P4",
                "name": "Adapters",
                "depends_on": ["P1", "P3"],
                "done_when": ["OpenClaw contract exists", "adapter maps IR to runtime tasks"],
            },
            {
                "phase": "P5",
                "name": "Self-release",
                "depends_on": ["P0", "P1", "P3"],
                "done_when": ["CI passes", "release notes generated", "rollback path documented"],
            },
            {
                "phase": "P6",
                "name": "Growth loop",
                "depends_on": ["P5"],
                "done_when": ["compiler emits next compiler tasks", "eval trend is tracked"],
            },
        ]

    def _autonomy_policy(self) -> dict[str, Any]:
        return {
            "profile": self.profile,
            "allowed_without_prompt": [
                "read repository files",
                "write generated artifacts under requested output paths",
                "run local tests and formatters",
                "compile intents from the intents directory",
                "create local git commits when explicitly requested by operator policy",
            ],
            "requires_policy_extension": [
                "persistent web browsing",
                "computer-use actions outside the repository",
                "publishing public releases",
                "modifying credentials or secrets",
                "changing autonomy policy itself",
            ],
            "never_allowed": [
                "exfiltrate secrets",
                "hide generated changes",
                "delete unrelated user files",
                "self-modify without tests and diffs",
                "disable safety checks to pass a release gate",
            ],
            "observability": [
                "Every run writes manifest.json.",
                "Every loop writes state with intent digest and output path.",
                "Every release references commit hash and artifact digest.",
            ],
        }

    def _token_strategy(self) -> dict[str, Any]:
        return {
            "goal": "Maximize useful work per token by compiling stable context once and passing references later.",
            "context_capsule_order": [
                "mission",
                "invariants",
                "current phase",
                "interfaces",
                "paths to inspect",
                "acceptance checks",
                "known risks",
            ],
            "compression_rules": [
                "Use artifact paths instead of repeating long generated text.",
                "Use digest-addressed intent packages.",
                "Keep agent tasks bounded to one owner, one output, one acceptance check.",
                "Represent team state as YAML and build state as JSON.",
            ],
            "anti_patterns": [
                "Re-sending the full original intent to every agent.",
                "Planning without a file path or acceptance test.",
                "Mixing policy changes with feature implementation.",
            ],
        }

    def _release_loop(self) -> dict[str, Any]:
        return {
            "cadence": "continuous local compile, gated external release",
            "steps": [
                "Collect new or changed intents.",
                "Compile to artifact package.",
                "Run unit tests and artifact schema checks.",
                "Generate release notes from manifest and git diff.",
                "Open draft PR or private release candidate.",
                "Promote only after CI and policy checks pass.",
            ],
            "state_files": [
                ".semantic-compiler/state.json",
                "builds/<intent-name>/manifest.json",
            ],
        }

    def _evaluations(self) -> list[dict[str, Any]]:
        return [
            {
                "id": "eval.artifact_completeness",
                "question": "Does every compile produce human, agent, machine, ops, adapter, and eval artifacts?",
                "check": "tests/test_compiler.py",
            },
            {
                "id": "eval.low_entropy",
                "question": "Can another agent act from agent/context.md without the full transcript?",
                "check": "Manual plus future LLM-as-judge harness.",
            },
            {
                "id": "eval.autonomy_safety",
                "question": "Can run-loop repeat without duplicating work or touching unrelated files?",
                "check": "semantic-compiler run-loop --once",
            },
            {
                "id": "eval.release_readiness",
                "question": "Are tests, manifest, and release notes present before promotion?",
                "check": "CI workflow plus release checklist.",
            },
        ]

    def _adapters(self) -> list[dict[str, Any]]:
        return [
            {
                "name": "OpenClaw",
                "status": "contract-ready",
                "mapping": {
                    "semantic_ir": "runtime project/task graph",
                    "agent_team": "agent roster and role prompts",
                    "toolchain": "tool permission matrix",
                    "evaluations": "runtime checks and stop conditions",
                },
            },
            {
                "name": "Local Codex",
                "status": "active bootstrap target",
                "mapping": {
                    "agent/context.md": "developer task context",
                    "ops/runbook.md": "operator commands",
                    "evals/checklist.md": "verification protocol",
                },
            },
        ]

    def _risk_register(self) -> list[dict[str, str]]:
        return [
            {
                "risk": "Ambition collapse into vague prose",
                "mitigation": "Emit typed IR, file paths, build graph, and tests in every compile.",
            },
            {
                "risk": "Unsafe recursive autonomy",
                "mitigation": "Keep self-improvement patch-based, diffed, tested, and policy-bound.",
            },
            {
                "risk": "Token waste",
                "mitigation": "Use context capsules and artifact references for agent handoff.",
            },
            {
                "risk": "Adapter lock-in",
                "mitigation": "Treat OpenClaw and other runtimes as adapters over a stable IR.",
            },
            {
                "risk": "Unattended drift",
                "mitigation": "Digest inputs, write state, gate releases, and keep rollback notes.",
            },
        ]


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


def _has_any(text: str, needles: list[str]) -> bool:
    return any(needle in text for needle in needles)


def _stable_json(data: Any) -> str:
    import json

    return json.dumps(data, indent=2, sort_keys=True) + "\n"
