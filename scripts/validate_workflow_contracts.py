#!/usr/bin/env python3
"""Mechanically validate openspec-workflow governance contracts."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
from typing import Dict, List, Optional, Sequence, Tuple


REQUIRED_AGENTS = (
    "openspec-apply-readiness-judge.md",
    "openspec-archive-judge.md",
    "openspec-implementation-review-judge.md",
    "openspec-review-critic.md",
    "openspec-task-checkoff-judge.md",
    "openspec-verification-judge.md",
)
READ_ONLY_TOOLS = {"Read", "Grep", "Glob"}
MUTATING_TOOLS = {"Edit", "Write", "NotebookEdit"}
PHASES = {"explore", "propose", "apply", "review", "verify", "sync", "archive", "done"}
LIFECYCLE_STATES = {"active", "blocked", "paused", "failed", "completed"}
GATE_VERDICTS = {"PASS", "FAIL", "BLOCKED", "STALE"}
RESULT_STATUSES = {"completed", "partial", "blocked", "failed"}
MANIFEST_ENTRY_KINDS = {"file", "task_contract"}
TRACKED_CHANGE_MARKERS = {
    ".openspec.yaml",
    "proposal.md",
    "design.md",
    "plan.md",
    "tasks.md",
    "apply-readiness.md",
    "implementation.md",
    "review.md",
    "verify.md",
}
STATUS_REQUIRED_FIELDS = {
    "phase",
    "state",
    "active_gate",
    "current_scope_revision",
    "latest_verdict_refs",
    "latest_result_refs",
    "blocker",
    "paused_reason",
}
REVISION_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
MERMAID_RE = re.compile(r"```mermaid\s*(.*?)```", re.IGNORECASE | re.DOTALL)
NEGATION_RE = re.compile(r"\b(?:must|shall)\s+not\b|不得|不能|无权|禁止", re.IGNORECASE)


@dataclass(frozen=True)
class ValidationIssue:
    code: str
    path: Path
    message: str

    def format(self, root: Path) -> str:
        try:
            display_path = self.path.relative_to(root)
        except ValueError:
            display_path = self.path
        return f"{display_path} [{self.code}]: {self.message}"


def read_required(root: Path, relative_path: str, issues: List[ValidationIssue]) -> Optional[str]:
    path = root / relative_path
    if not path.is_file():
        issues.append(
            ValidationIssue(
                "file.missing",
                path,
                "required workflow contract file is missing",
            )
        )
        return None
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError as error:
        issues.append(ValidationIssue("file.encoding", path, f"file must be UTF-8: {error}"))
        return None


def parse_frontmatter(text: str) -> Tuple[Dict[str, object], str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text
    try:
        closing = next(index for index, line in enumerate(lines[1:], start=1) if line.strip() == "---")
    except StopIteration:
        return {}, text

    data: Dict[str, object] = {}
    for line in lines[1:closing]:
        if ":" not in line:
            continue
        key, raw_value = line.split(":", 1)
        key = key.strip()
        raw_value = raw_value.strip()
        if raw_value.startswith("[") and raw_value.endswith("]"):
            try:
                data[key] = json.loads(raw_value)
            except json.JSONDecodeError:
                data[key] = [item.strip().strip("'\"") for item in raw_value[1:-1].split(",") if item.strip()]
        else:
            data[key] = raw_value.strip("'\"")
    return data, "\n".join(lines[closing + 1 :])


def markdown_sections(text: str) -> List[Tuple[int, str, str]]:
    """Return (heading level, title, body) sections."""
    lines = text.splitlines()
    headings: List[Tuple[int, str, int]] = []
    for index, line in enumerate(lines):
        match = HEADING_RE.match(line)
        if match:
            headings.append((len(match.group(1)), match.group(2).strip(), index))

    sections: List[Tuple[int, str, str]] = []
    for position, (level, title, start) in enumerate(headings):
        end = len(lines)
        for next_level, _next_title, next_start in headings[position + 1 :]:
            if next_level <= level:
                end = next_start
                break
        sections.append((level, title, "\n".join(lines[start + 1 : end])))
    return sections


def find_section(text: str, title_pattern: str) -> Optional[str]:
    pattern = re.compile(title_pattern, re.IGNORECASE)
    for _level, title, body in markdown_sections(text):
        if pattern.search(title):
            return body
    return None


def has_terms(text: str, term_groups: Sequence[Sequence[str]]) -> bool:
    lowered = text.lower()
    return all(any(term.lower() in lowered for term in group) for group in term_groups)


def validate_agent_frontmatter(root: Path, issues: List[ValidationIssue]) -> None:
    agents_dir = root / "agents"
    for filename in REQUIRED_AGENTS:
        path = agents_dir / filename
        if not path.is_file():
            issues.append(ValidationIssue("agent.missing", path, "required plugin-local Judge agent is missing"))

    for path in sorted(agents_dir.glob("*.md")) if agents_dir.is_dir() else []:
        text = path.read_text(encoding="utf-8")
        frontmatter, body = parse_frontmatter(text)
        missing = [key for key in ("name", "description", "tools") if not frontmatter.get(key)]
        if missing:
            issues.append(
                ValidationIssue(
                    "agent.frontmatter",
                    path,
                    f"frontmatter must define non-empty {', '.join(missing)}",
                )
            )
            continue

        tools = frontmatter.get("tools")
        if not isinstance(tools, list) or not all(isinstance(tool, str) for tool in tools):
            issues.append(
                ValidationIssue(
                    "agent.frontmatter",
                    path,
                    "frontmatter tools must be a YAML/JSON list of tool names",
                )
            )
            continue

        tool_set = set(tools)
        unsafe = sorted((tool_set - READ_ONLY_TOOLS - {"Bash"}) | (tool_set & MUTATING_TOOLS))
        if unsafe:
            issues.append(
                ValidationIssue(
                    "agent.read_only_tools",
                    path,
                    f"Judge tools must be read-only; remove mutating/unknown tools: {', '.join(unsafe)}",
                )
            )
        if "Bash" in tool_set:
            bash_is_restricted = (
                re.search(r"bash.{0,100}read[- ]only|read[- ]only.{0,100}bash", body, re.IGNORECASE | re.DOTALL)
                and re.search(r"(?:must|shall)\s+not.{0,100}(?:mutat|write|delete|move|install)", body, re.IGNORECASE | re.DOTALL)
            )
            if not bash_is_restricted:
                issues.append(
                    ValidationIssue(
                        "agent.read_only_tools",
                        path,
                        "Bash is allowed only when the prompt explicitly limits it to read-only commands and forbids mutating commands",
                    )
                )


def validate_apply_readiness_inputs(root: Path, issues: List[ValidationIssue]) -> None:
    targets = (
        root / "agents/openspec-apply-readiness-judge.md",
        root / "skills/change/templates/judge/apply-readiness-input-template.md",
    )
    input_heading = re.compile(r"scope|artifacts?\s+to\s+review|required\s+inputs?|review\s+inputs?|^inputs?$", re.IGNORECASE)
    for path in targets:
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        for _level, title, body in markdown_sections(text):
            if input_heading.search(title) and "apply-readiness.md" in body.lower():
                issues.append(
                    ValidationIssue(
                        "apply_readiness.self_reference",
                        path,
                        f"remove apply-readiness.md from prerequisite input section '{title}'; it records the resulting verdict",
                    )
                )
                break


def validate_role_authority(root: Path, issues: List[ValidationIssue], gates: Optional[str]) -> None:
    path = root / "skills/change/reference/state-gates.md"
    if gates is None:
        return

    critic = find_section(gates, r"\bcritic\b")
    critic_terms = (("scope", "范围"), ("artifact", "产物"), ("state", "状态"), ("verdict", "裁决"))
    if critic is None or not NEGATION_RE.search(critic) or not has_terms(critic, critic_terms):
        issues.append(
            ValidationIssue(
                "role.critic_authority",
                path,
                "Critic section must explicitly forbid scope expansion, artifact mutation, state writes, and Gate verdict authority",
            )
        )

    judge = find_section(gates, r"judge|adjudicator|裁决")
    judge_terms = (
        ("execute", "execution", "phase work", "阶段执行", "执行阶段"),
        ("fix", "repair", "remediation", "修复"),
        ("state", "状态"),
        ("scope", "范围"),
    )
    if judge is None or not NEGATION_RE.search(judge) or not has_terms(judge, judge_terms):
        issues.append(
            ValidationIssue(
                "role.judge_authority",
                path,
                "Judge/Adjudicator section must explicitly forbid phase execution, repairs, state writes, and scope changes",
            )
        )


def validate_review_transaction(root: Path, issues: List[ValidationIssue], gates: Optional[str]) -> None:
    path = root / "skills/change/reference/state-gates.md"
    if gates is None:
        return

    transaction = find_section(gates, r"review\s+transaction")
    required_terms = (
        ("freeze", "frozen", "冻结"),
        ("revision", "digest", "版本"),
        ("critic set", "critic 集合", "frozen critic"),
        ("provenance",),
        ("exact duplicate", "content-exact duplicate", "精确重复"),
        ("semantic merge", "语义归并"),
        ("disposition",),
        ("verdict",),
    )
    no_early_mutation = re.compile(
        r"artifacts?.{0,100}(?:remain unchanged|remain frozen|must\s+not.{0,40}(?:change|edit|modify))|"
        r"(?:不得|不能|禁止).{0,100}(?:修改|变更).{0,60}(?:artifact|产物)",
        re.IGNORECASE | re.DOTALL,
    )
    no_mixed_revisions = re.compile(
        r"results?.{0,100}different\s+(?:digests?|revisions?).{0,100}(?:never|must\s+not).{0,80}(?:one verdict|merge)|"
        r"不同.{0,40}(?:digest|revision|版本).{0,100}(?:不得|不能|禁止).{0,80}(?:合并|verdict)",
        re.IGNORECASE | re.DOTALL,
    )
    complete_round = re.compile(
        r"judge.{0,100}(?:consume|consumes|只消费).{0,100}(?:complete|完整).{0,60}(?:round|critic)",
        re.IGNORECASE | re.DOTALL,
    )
    if (
        transaction is None
        or not has_terms(transaction, required_terms)
        or not no_early_mutation.search(transaction)
        or not no_mixed_revisions.search(transaction)
        or not complete_round.search(transaction)
    ):
        issues.append(
            ValidationIssue(
                "review.transaction",
                path,
                "Review Transaction must freeze one revision/Critic set, prevent early mutation and mixed revisions, preserve provenance/exact duplicates, and give Judge the complete round for one disposition/verdict",
            )
        )

    canonical_terminal_enum = re.compile(
        r"completed\s*\|\s*failed\s*\|\s*timed_out\s*\|\s*excluded\s*\|\s*blocked_input",
        re.IGNORECASE,
    )
    if not canonical_terminal_enum.search(gates):
        issues.append(
            ValidationIssue(
                "review.critic_terminal_enum",
                path,
                "declare the canonical Critic terminal enum completed | failed | timed_out | excluded | blocked_input",
            )
        )

    review_mode_marker = re.compile(r"independent\s*\|\s*multi_critic", re.IGNORECASE)
    independent_conditional = re.compile(
        r"independent.{0,180}(?:(?:does\s+not|must\s+not|no).{0,80}critic\s+round|"
        r"(?:round|critic\s+set|critic\s+results?).{0,100}N/A)",
        re.IGNORECASE | re.DOTALL,
    )
    multi_critic_conditional = re.compile(
        r"multi_critic.{0,180}(?:(?:requires?|must).{0,100}(?:complete|frozen).{0,60}(?:round|critic)|"
        r"frozen\s+critic\s+set.{0,100}(?:terminal|result|output))",
        re.IGNORECASE | re.DOTALL,
    )
    if not (
        review_mode_marker.search(gates)
        and independent_conditional.search(gates)
        and multi_critic_conditional.search(gates)
    ):
        issues.append(
            ValidationIssue(
                "review.mode_contract",
                path,
                "declare Review mode independent | multi_critic and make Critic-round inputs conditional on multi_critic mode",
            )
        )


def validate_finding_disposition(root: Path, issues: List[ValidationIssue], gates: Optional[str]) -> None:
    path = root / "skills/change/reference/state-gates.md"
    if gates is None:
        return

    disposition = find_section(gates, r"finding\s+disposition")
    categories = (
        ("CONTRACT_VIOLATION", "contract violation", "契约违反"),
        ("INTERNAL_INCONSISTENCY", "internal inconsistency", "内部不一致"),
        ("NON_BLOCKING_IMPROVEMENT", "non-blocking improvement", "非阻塞改进"),
        ("SCOPE_CHANGE", "scope change"),
        ("INVALID_DUPLICATE_STALE", "invalid/duplicate/stale", "无效/重复/陈旧"),
    )
    scope_boundary = re.compile(
        r"(?:scope_change|scope change).{0,240}(?:must\s+not|cannot|不得|不能|禁止).{0,160}(?:scope|normative acceptance)|"
        r"(?:cannot|must\s+not|不得|不能|禁止).{0,200}(?:scope|normative[- ]acceptance).{0,160}(?:user|delegated|用户|委托)",
        re.IGNORECASE | re.DOTALL,
    )
    if disposition is None or not has_terms(disposition, categories) or not scope_boundary.search(disposition):
        issues.append(
            ValidationIssue(
                "review.finding_disposition",
                path,
                "Finding disposition must define all five categories and forbid SCOPE_CHANGE from altering scope/acceptance without user or delegated authority",
            )
        )


def validate_vocabulary(root: Path, issues: List[ValidationIssue], gates: Optional[str], skill: Optional[str]) -> None:
    path = root / "skills/change/reference/state-gates.md"
    combined = "\n".join(text for text in (gates, skill) if text)
    verdict_declared = bool(
        re.search(
            r"gate\s+verdicts?\s*:[^\n]*PASS[^\n]*FAIL[^\n]*BLOCKED[^\n]*STALE",
            combined,
            re.IGNORECASE,
        )
    )
    lifecycle_declared = bool(
        re.search(
            r"lifecycle\s+states?\s*:[^\n]*active[^\n]*blocked[^\n]*paused[^\n]*failed[^\n]*completed",
            combined,
            re.IGNORECASE,
        )
    )
    explicit_separation = bool(
        re.search(
            r"gate\s+verdict.{0,160}lifecycle\s+state.{0,160}(?:separate|distinct|must\s+not\s+be\s+mixed|区分|不得混)",
            combined,
            re.IGNORECASE | re.DOTALL,
        )
    )
    mixed_declaration = bool(
        re.search(
            r"(?:^|\n)[^\n]*(?:verdict|裁决)[^\n]*(?:IN_PROGRESS|PAUSED|FAILED|COMPLETED|ACTIVE)",
            combined,
            re.IGNORECASE,
        )
    )
    if not (verdict_declared and lifecycle_declared and explicit_separation) or mixed_declaration:
        issues.append(
            ValidationIssue(
                "vocabulary.separation",
                path,
                "declare Gate verdicts as PASS/FAIL/BLOCKED/STALE, lifecycle states as active/blocked/paused/failed/completed, and do not use lifecycle labels in Verdict declarations",
            )
        )


def validate_task_contracts(root: Path, issues: List[ValidationIssue], gates: Optional[str]) -> None:
    path = root / "skills/change/reference/state-gates.md"
    delegation_path = root / "skills/change/reference/delegation.md"
    delegation = delegation_path.read_text(encoding="utf-8") if delegation_path.is_file() else ""
    combined = "\n".join(text for text in (gates, delegation) if text)
    self_checkoff = bool(
        re.search(
            r"(?:producer|worker|implementer|实施者).{0,180}(?:must|shall)\s+not.{0,180}(?:own|itself|themselves|自己|自身).{0,80}(?:checkbox|check\s*off|勾选|打勾)",
            combined,
            re.IGNORECASE | re.DOTALL,
        )
        or re.search(
            r"(?:producer|worker|implementer|实施者).{0,180}(?:不得|不能|禁止).{0,180}(?:自己|自身).{0,80}(?:checkbox|勾选|打勾)",
            combined,
            re.IGNORECASE | re.DOTALL,
        )
    )
    if not self_checkoff:
        issues.append(
            ValidationIssue(
                "task.self_checkoff",
                path,
                "state an explicit Producer/Worker prohibition on checking its own task checkbox",
            )
        )

    if gates is None or "task_contract_revision" not in gates or "task_status_revision" not in gates:
        issues.append(
            ValidationIssue(
                "task.revisions",
                path,
                "document both task_contract_revision and task_status_revision so contract changes and status-only changes are distinct",
            )
        )


def validate_composition(root: Path, issues: List[ValidationIssue]) -> None:
    result_path = root / "skills/change/templates/delegation/task-worker-result-template.md"
    result = read_required(root, "skills/change/templates/delegation/task-worker-result-template.md", issues)
    if result is not None:
        envelope_terms = (
            ("completed",),
            ("partial",),
            ("blocked",),
            ("failed",),
            ("input revision", "input_revision", "manifest digest", "输入 revision", "输入版本"),
            ("result_revision",),
            ("files_changed",),
            ("exhaustive",),
            ("handoff_deviations",),
            ("safe_resume_point",),
            ("outputs", "输出"),
            ("evidence references", "evidence reference", "evidence_refs", "证据引用"),
            ("findings", "finding"),
            ("blockers", "blocker"),
            ("remaining unknowns", "remaining_unknowns", "剩余未知"),
            ("scope-change request", "scope change request", "scope_change_request", "范围变更请求"),
        )
        if not has_terms(result, envelope_terms):
            issues.append(
                ValidationIssue(
                    "composition.result_envelope",
                    result_path,
                    "Phase/Task Result envelope must include status completed/partial/blocked/failed, input_revision, result_revision, exhaustive files_changed, outputs, evidence_refs, handoff_deviations, findings_or_blockers, remaining_unknowns, scope_change_request, and safe_resume_point",
                )
            )

        canonical_revision_terms = (
            ("result_revision",),
            ("canonical result payload", "canonical payload"),
            ("excluding `result_revision`", "exclude result_revision"),
            ("sorted-key", "sort_keys", "sorted key"),
            ("compact",),
            ("utf-8", "utf8"),
            ("json",),
        )
        result_revision_digest_binding = any(
            "result_revision" in line.lower()
            and "canonical" in line.lower()
            and ("sha-256" in line.lower() or "sha256" in line.lower())
            and ("digest" in line.lower() or "hash" in line.lower())
            for line in result.splitlines()
        )
        if not has_terms(result, canonical_revision_terms) or not result_revision_digest_binding:
            issues.append(
                ValidationIssue(
                    "composition.result_revision",
                    result_path,
                    "define result_revision as the SHA-256 digest of canonical payload excluding result_revision, serialized as sorted-key compact UTF-8 JSON",
                )
            )

    skill_root = root / "skills/change"
    source_parts = []
    if skill_root.is_dir():
        for path in sorted(skill_root.rglob("*.md")):
            source_parts.append(path.read_text(encoding="utf-8"))
    combined = "\n".join(source_parts)
    has_label = "consume-not-rerun" in combined.lower()
    has_prohibition = bool(
        re.search(r"(?:must|shall)\s+not\s+rerun", combined, re.IGNORECASE)
        or re.search(r"(?:不默认|不得|不能|禁止).{0,40}(?:重做|重跑|重新执行)", combined, re.IGNORECASE)
    )
    if not (has_label and has_prohibition):
        issues.append(
            ValidationIssue(
                "composition.consume_not_rerun",
                root / "skills/change/reference/state-gates.md",
                "add an explicit consume-not-rerun rule and prohibit rerunning equivalent phase methods when a current result is sufficient",
            )
        )

    composition_path = root / "skills/change/reference/workflow-composition.md"
    composition = read_required(root, "skills/change/reference/workflow-composition.md", issues)
    if composition is not None:
        nested_terms = (
            ("production ui loop",),
            ("plan",),
            ("generate",),
            ("review",),
            ("repair",),
            ("verify",),
            ("internal",),
            ("one",),
            ("result",),
            ("evidence",),
            ("checkoff", "acceptance decision"),
            ("outer task",),
            ("gate",),
        )
        outer_prohibition = bool(
            re.search(
                r"(?:must|shall)\s+not.{0,100}(?:outer tasks?|gates?)|"
                r"(?:do not|does not|never).{0,100}(?:outer tasks?|gates?)|"
                r"(?:不得|不能|禁止).{0,100}(?:outer|外层).{0,80}(?:task|gate|任务|裁决)",
                composition,
                re.IGNORECASE | re.DOTALL,
            )
        )
        one_outer_result = bool(
            re.search(
                r"one.{0,80}(?:result|output).{0,80}(?:evidence|package).{0,160}one.{0,80}(?:checkoff|acceptance decision)",
                composition,
                re.IGNORECASE | re.DOTALL,
            )
        )
        if not has_terms(composition, nested_terms) or not outer_prohibition or not one_outer_result:
            issues.append(
                ValidationIssue(
                    "composition.nested_boundary",
                    composition_path,
                    "nested Production UI Loop steps must remain internal and produce one outer result/evidence package plus one outer Task Checkoff, never outer tasks/Gates per step",
                )
            )


def valid_revision(value: object) -> bool:
    return isinstance(value, str) and bool(REVISION_RE.fullmatch(value))


def path_is_within(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
    except ValueError:
        return False
    return True


def resolve_relative_file(base: Path, value: object, containment: Path) -> Optional[Path]:
    if not isinstance(value, str) or not value.strip():
        return None
    pure = PurePosixPath(value)
    if pure.is_absolute() or ".." in pure.parts:
        return None
    try:
        resolved_base = containment.resolve(strict=True)
        target = (base / Path(*pure.parts)).resolve(strict=True)
    except (FileNotFoundError, OSError, RuntimeError, UnicodeError, ValueError):
        return None
    if not path_is_within(target, resolved_base) or not target.is_file():
        return None
    return target


def hash_dependency(path: Path, kind: str) -> Optional[str]:
    try:
        content = path.read_bytes()
        if kind == "task_contract":
            text = content.decode("utf-8").replace("\r\n", "\n")
            text = re.sub(r"- \[(?:x|X| )\]", "- [ ]", text)
            content = text.encode("utf-8")
    except (OSError, UnicodeDecodeError):
        return None
    return "sha256:" + hashlib.sha256(content).hexdigest()


def canonical_manifest_digest(entries: Sequence[Dict[str, str]]) -> str:
    normalized = [
        {"path": entry["path"], "kind": entry["kind"], "sha256": entry["sha256"]}
        for entry in sorted(entries, key=lambda entry: (entry["path"], entry["kind"]))
    ]
    payload = json.dumps(
        normalized,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(payload).hexdigest()


def validate_manifest(
    root: Path,
    status_path: Path,
    manifest_path: Path,
    name: str,
    kind: str,
    prefix: str,
    code: str,
    issues: List[ValidationIssue],
) -> Optional[str]:
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError, OSError) as error:
        issues.append(ValidationIssue(code, status_path, f"{prefix}.manifest must be valid UTF-8 JSON: {error}"))
        return None
    if not isinstance(manifest, dict):
        issues.append(ValidationIssue(code, status_path, f"{prefix}.manifest root must be an object"))
        return None

    required = {"schema_version", "name", "kind", "entries", "digest"}
    missing = sorted(required - set(manifest))
    if missing:
        issues.append(ValidationIssue(code, status_path, f"{prefix}.manifest is missing {', '.join(missing)}"))
        return None

    if type(manifest["schema_version"]) is not int or manifest["schema_version"] != 1:
        issues.append(ValidationIssue(code, status_path, f"{prefix}.manifest.schema_version must equal 1"))
    if manifest["name"] != name:
        issues.append(ValidationIssue(code, status_path, f"{prefix}.manifest.name must equal {name!r}"))
    if manifest["kind"] != kind:
        issues.append(ValidationIssue(code, status_path, f"{prefix}.manifest.kind must equal {kind!r}"))
    if not valid_revision(manifest["digest"]):
        issues.append(ValidationIssue(code, status_path, f"{prefix}.manifest.digest must be sha256:<64 lowercase hex chars>"))

    raw_entries = manifest["entries"]
    if not isinstance(raw_entries, list):
        issues.append(ValidationIssue(code, status_path, f"{prefix}.manifest.entries must be an array"))
        return manifest["digest"] if isinstance(manifest["digest"], str) else None

    normalized_entries: List[Dict[str, str]] = []
    seen: set[Tuple[str, str]] = set()
    entries_are_normalizable = True
    for index, entry in enumerate(raw_entries):
        entry_prefix = f"{prefix}.manifest.entries[{index}]"
        if not isinstance(entry, dict):
            issues.append(ValidationIssue(code, status_path, f"{entry_prefix} must be an object"))
            entries_are_normalizable = False
            continue
        entry_missing = sorted({"path", "kind", "sha256"} - set(entry))
        if entry_missing:
            issues.append(ValidationIssue(code, status_path, f"{entry_prefix} is missing {', '.join(entry_missing)}"))
            entries_are_normalizable = False
            continue

        dependency = entry["path"]
        dependency_kind = entry["kind"]
        dependency_hash = entry["sha256"]
        if not isinstance(dependency, str) or not dependency.strip():
            issues.append(ValidationIssue(code, status_path, f"{entry_prefix}.path must be a non-empty repository-relative path"))
            entries_are_normalizable = False
            continue
        if not isinstance(dependency_kind, str) or dependency_kind not in MANIFEST_ENTRY_KINDS:
            issues.append(
                ValidationIssue(
                    code,
                    status_path,
                    f"{entry_prefix}.kind must be one of {', '.join(sorted(MANIFEST_ENTRY_KINDS))}",
                )
            )
        if not valid_revision(dependency_hash):
            issues.append(ValidationIssue(code, status_path, f"{entry_prefix}.sha256 must be sha256:<64 lowercase hex chars>"))

        key = (dependency, dependency_kind) if isinstance(dependency_kind, str) else None
        if key is not None and key in seen:
            issues.append(ValidationIssue(code, status_path, f"{entry_prefix} duplicates path/kind {key!r}"))
        elif key is not None:
            seen.add(key)

        pure = PurePosixPath(dependency)
        target = None
        if not pure.is_absolute() and ".." not in pure.parts:
            target = resolve_relative_file(root, dependency, root)
        if target is None:
            issues.append(
                ValidationIssue(
                    code,
                    status_path,
                    f"{entry_prefix}.path must resolve to a repository-local existing file",
                )
            )
        elif isinstance(dependency_kind, str) and dependency_kind in MANIFEST_ENTRY_KINDS:
            actual_hash = hash_dependency(target, dependency_kind)
            if actual_hash is None:
                issues.append(ValidationIssue(code, status_path, f"{entry_prefix} cannot be hashed as {dependency_kind}"))
            elif actual_hash != dependency_hash:
                issues.append(ValidationIssue(code, status_path, f"{entry_prefix}.sha256 does not match dependency content"))

        if isinstance(dependency_kind, str) and isinstance(dependency_hash, str):
            normalized_entries.append(
                {"path": dependency, "kind": dependency_kind, "sha256": dependency_hash}
            )
        else:
            entries_are_normalizable = False

    if entries_are_normalizable and len(normalized_entries) == len(raw_entries):
        actual_digest = canonical_manifest_digest(normalized_entries)
        if actual_digest != manifest["digest"]:
            issues.append(ValidationIssue(code, status_path, f"{prefix}.manifest.digest does not match canonical entries"))
    return manifest["digest"] if isinstance(manifest["digest"], str) else None


def parse_workflow_records(text: str) -> Tuple[List[Dict[str, str]], int]:
    records: List[Dict[str, str]] = []
    malformed = 0
    candidate_count = len(re.findall(r"<!--\s*workflow-record:", text))
    parsed_markers = 0
    for match in re.finditer(r"<!--(.*?)-->", text, re.DOTALL):
        body = match.group(1).strip()
        if not body.startswith("workflow-record:"):
            continue
        parsed_markers += 1
        payload = body[len("workflow-record:") :].strip()
        try:
            record = json.loads(payload)
        except json.JSONDecodeError:
            malformed += 1
            continue
        required = {"name", "kind", "value", "revision"}
        if (
            not isinstance(record, dict)
            or not required.issubset(record)
            or not all(isinstance(record[field], str) for field in required)
            or record["kind"] not in {"verdict", "result"}
            or not valid_revision(record["revision"])
        ):
            malformed += 1
            continue
        records.append({field: record[field] for field in required})
    malformed += max(0, candidate_count - parsed_markers)
    return records, malformed


def validate_workflow_record(
    status_path: Path,
    artifact_path: Path,
    name: str,
    kind: str,
    expected_value: object,
    expected_revision: object,
    prefix: str,
    code: str,
    issues: List[ValidationIssue],
) -> None:
    try:
        text = artifact_path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError) as error:
        issues.append(ValidationIssue(code, status_path, f"{prefix}.artifact must be UTF-8: {error}"))
        return
    records, malformed = parse_workflow_records(text)
    if malformed:
        issues.append(ValidationIssue(code, status_path, f"{prefix}.artifact contains {malformed} malformed workflow record(s)"))
    matching = [record for record in records if record["name"] == name and record["kind"] == kind]
    if len(matching) != 1:
        issues.append(
            ValidationIssue(
                code,
                status_path,
                f"{prefix}.artifact must contain exactly one workflow record for name={name!r}, kind={kind!r}",
            )
        )
        return
    record = matching[0]
    if record["value"] != expected_value:
        issues.append(ValidationIssue(code, status_path, f"{prefix}.artifact workflow record value does not match ref"))
    if record["revision"] != expected_revision:
        issues.append(ValidationIssue(code, status_path, f"{prefix}.artifact workflow record revision does not match ref"))


def validate_ref_map(
    root: Path,
    path: Path,
    change_dir: Path,
    refs: object,
    kind: str,
    issues: List[ValidationIssue],
) -> None:
    code = f"status.{kind}_ref"
    if not isinstance(refs, dict):
        issues.append(ValidationIssue(code, path, f"latest_{kind}_refs must be an object"))
        return

    value_key = "verdict" if kind == "verdict" else "status"
    allowed = GATE_VERDICTS if kind == "verdict" else RESULT_STATUSES
    required = {value_key, "revision", "artifact", "manifest"}
    for name, reference in refs.items():
        prefix = f"latest_{kind}_refs[{name!r}]"
        if not isinstance(reference, dict):
            issues.append(ValidationIssue(code, path, f"{prefix} must be an object"))
            continue
        missing = sorted(required - set(reference))
        if missing:
            issues.append(ValidationIssue(code, path, f"{prefix} is missing {', '.join(missing)}"))
            continue
        if not isinstance(name, str) or not name:
            issues.append(ValidationIssue(code, path, f"{prefix} name must be a non-empty string"))
        if not isinstance(reference[value_key], str) or reference[value_key] not in allowed:
            issues.append(
                ValidationIssue(
                    code,
                    path,
                    f"{prefix}.{value_key} must be one of {', '.join(sorted(allowed))}",
                )
            )
        if not valid_revision(reference["revision"]):
            issues.append(ValidationIssue(code, path, f"{prefix}.revision must be sha256:<64 lowercase hex chars>"))

        artifact_path = resolve_relative_file(change_dir, reference["artifact"], change_dir)
        if artifact_path is None:
            issues.append(
                ValidationIssue(
                    code,
                    path,
                    f"{prefix}.artifact must be a change-local relative path to an existing file",
                )
            )
        manifest_path = resolve_relative_file(change_dir, reference["manifest"], change_dir)
        if manifest_path is None:
            issues.append(
                ValidationIssue(
                    code,
                    path,
                    f"{prefix}.manifest must be a change-local relative path to an existing file",
                )
            )
        else:
            manifest_digest = validate_manifest(root, path, manifest_path, name, kind, prefix, code, issues)
            if manifest_digest is not None and reference["revision"] != manifest_digest:
                issues.append(ValidationIssue(code, path, f"{prefix}.revision must equal manifest digest"))

        if artifact_path is not None:
            validate_workflow_record(
                path,
                artifact_path,
                name,
                kind,
                reference[value_key],
                reference["revision"],
                prefix,
                code,
                issues,
            )


def is_tracked_change_dir(path: Path) -> bool:
    return any((path / marker).exists() for marker in TRACKED_CHANGE_MARKERS) or (path / "specs").exists() or (path / ".status.json").exists()


def find_active_change_dirs(root: Path) -> List[Path]:
    changes = root / "openspec/changes"
    if not changes.is_dir():
        return []
    return sorted(
        path
        for path in changes.iterdir()
        if path.name != "archive" and path.is_dir() and is_tracked_change_dir(path)
    )


def non_empty_string(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def validate_lifecycle(path: Path, status: Dict[str, object], issues: List[ValidationIssue]) -> None:
    state = status.get("state")
    active_gate = status.get("active_gate")
    if state == "completed" and active_gate is not None:
        issues.append(ValidationIssue("status.lifecycle", path, "completed state requires active_gate to be null"))
    if state == "blocked" and not non_empty_string(status.get("blocker")):
        issues.append(ValidationIssue("status.lifecycle", path, "blocked state requires a non-empty blocker"))
    if state == "paused":
        if not non_empty_string(status.get("paused_reason")):
            issues.append(ValidationIssue("status.lifecycle", path, "paused state requires a non-empty paused_reason"))
        if active_gate is not None:
            issues.append(ValidationIssue("status.lifecycle", path, "paused state requires active_gate to be null"))
    if state == "active" and status.get("paused_reason") is not None:
        issues.append(ValidationIssue("status.lifecycle", path, "active state requires paused_reason to be null"))

    verdict_refs = status.get("latest_verdict_refs")
    if state == "completed" and non_empty_string(active_gate) and isinstance(verdict_refs, dict):
        active_ref = verdict_refs.get(active_gate)
        active_verdict = active_ref.get("verdict") if isinstance(active_ref, dict) else None
        if isinstance(active_verdict, str) and active_verdict in {"FAIL", "BLOCKED", "STALE"}:
            issues.append(
                ValidationIssue(
                    "status.lifecycle",
                    path,
                    "a FAIL/BLOCKED/STALE active Gate verdict cannot be recorded as a completed transition",
                )
            )


def validate_status_files(root: Path, issues: List[ValidationIssue]) -> None:
    change_dirs = find_active_change_dirs(root)
    if not change_dirs:
        return

    resolved_root = root.resolve()
    for change_dir in change_dirs:
        path = change_dir / ".status.json"
        if not path.is_file():
            issues.append(ValidationIssue("status.missing", path, "tracked active change is missing .status.json"))
            continue
        try:
            resolved_change_dir = change_dir.resolve(strict=True)
            resolved_status = path.resolve(strict=True)
        except (FileNotFoundError, OSError, RuntimeError) as error:
            issues.append(ValidationIssue("status.path", path, f"change directory/status cannot be resolved: {error}"))
            continue
        if not path_is_within(resolved_change_dir, resolved_root) or not path_is_within(resolved_status, resolved_change_dir):
            issues.append(ValidationIssue("status.path", path, "change directory/status must resolve inside the repository change directory"))
            continue

        try:
            status = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as error:
            issues.append(ValidationIssue("status.json", path, f"status file must be valid UTF-8 JSON: {error}"))
            continue
        if not isinstance(status, dict):
            issues.append(ValidationIssue("status.json", path, "status file root must be an object"))
            continue

        missing = sorted(STATUS_REQUIRED_FIELDS - set(status))
        if missing:
            issues.append(
                ValidationIssue(
                    "status.required_fields",
                    path,
                    f"minimum schema is missing required fields: {', '.join(missing)}",
                )
            )

        if not isinstance(status.get("phase"), str) or status.get("phase") not in PHASES:
            issues.append(
                ValidationIssue(
                    "status.phase_enum",
                    path,
                    f"phase must be one of {', '.join(sorted(PHASES))}",
                )
            )
        if not isinstance(status.get("state"), str) or status.get("state") not in LIFECYCLE_STATES:
            issues.append(
                ValidationIssue(
                    "status.state_enum",
                    path,
                    f"state must be one of {', '.join(sorted(LIFECYCLE_STATES))}",
                )
            )
        if not valid_revision(status.get("current_scope_revision")):
            issues.append(
                ValidationIssue(
                    "status.scope_revision",
                    path,
                    "current_scope_revision must be sha256:<64 lowercase hex chars>",
                )
            )

        invalid_nullable = [
            field
            for field in ("active_gate", "blocker", "paused_reason")
            if field in status and status[field] is not None and not isinstance(status[field], str)
        ]
        if invalid_nullable:
            issues.append(
                ValidationIssue(
                    "status.nullable_fields",
                    path,
                    f"nullable fields must contain a string or explicit null: {', '.join(invalid_nullable)}",
                )
            )

        validate_lifecycle(path, status, issues)
        validate_ref_map(root, path, resolved_change_dir, status.get("latest_verdict_refs"), "verdict", issues)
        validate_ref_map(root, path, resolved_change_dir, status.get("latest_result_refs"), "result", issues)


def validate_readme_diagrams(root: Path, issues: List[ValidationIssue], readme: Optional[str]) -> None:
    path = root / "README.md"
    if readme is None:
        return
    diagrams = MERMAID_RE.findall(readme)
    review_diagram = any(
        has_terms(
            diagram,
            (
                ("sequencediagram",),
                ("bridge",),
                ("critic",),
                ("judge",),
                ("committer",),
                ("revision",),
            ),
        )
        for diagram in diagrams
    )
    if not review_diagram:
        issues.append(
            ValidationIssue(
                "readme.review_transaction",
                path,
                "README must include a Review Transaction Mermaid sequenceDiagram with Bridge, Critic, Judge, Committer, and revision markers",
            )
        )

    composition_diagram = any(
        has_terms(
            diagram,
            (
                ("flowchart",),
                ("outer",),
                ("inner",),
                ("result",),
                ("evidence",),
                ("gate",),
            ),
        )
        for diagram in diagrams
    )
    if not composition_diagram:
        issues.append(
            ValidationIssue(
                "readme.workflow_composition",
                path,
                "README must include a Workflow Composition Mermaid flowchart with outer/inner workflow, structured result/evidence, and outer Gate",
            )
        )


def validate_archive_semantics(root: Path, issues: List[ValidationIssue]) -> None:
    path = root / "skills/change/reference/archive-consolidation.md"
    archive = read_required(root, "skills/change/reference/archive-consolidation.md", issues)
    if archive is None:
        return

    na_not_verdict = re.search(
        r"N/A.{0,80}(?:is|must\s+be)\s+not\s+(?:a\s+)?(?:Gate\s+)?verdict",
        archive,
        re.IGNORECASE | re.DOTALL,
    )
    invalid_na_enum = re.search(
        r"(?:Archive\s+Judge\s+)?verdict\s*:[^\n]*N/A",
        archive,
        re.IGNORECASE,
    )
    archive_structure_evidence = re.search(
        r"archive[- ]structure.{0,80}evidence.{0,100}(?:required|must)|"
        r"(?:required|must).{0,100}archive[- ]structure.{0,80}evidence",
        archive,
        re.IGNORECASE | re.DOTALL,
    )
    if na_not_verdict is None or invalid_na_enum is not None or archive_structure_evidence is None:
        issues.append(
            ValidationIssue(
                "archive.semantics",
                path,
                "state that N/A means Archive Judge non-invocation and is not a verdict, exclude N/A from verdict enums, and require archive-structure evidence",
            )
        )


def validate_closure_markers(root: Path, issues: List[ValidationIssue], gates: Optional[str]) -> None:
    path = root / "skills/change/reference/state-gates.md"
    if gates is None:
        return
    sync = find_section(gates, r"gate\s*8|sync\s+gate")
    archive = find_section(gates, r"gate\s*9|archive\s+gate")

    sync_markers = (("mechanical", "机械"), ("closure", "收尾", "闭环"), ("sync completeness", "同步完整"))
    archive_markers = (
        ("mechanical", "机械"),
        ("closure", "收尾", "闭环"),
        ("artifact consolidation", "产物整合"),
        ("archive structure", "归档结构"),
    )
    review_prohibition = re.compile(
        r"(?:must|shall)\s+not.{0,100}(?:broad|open-ended).{0,100}(?:review|design)|(?:不得|不能|禁止|不启动).{0,100}(?:开放式|广泛|宽泛).{0,100}(?:review|评审|设计)",
        re.IGNORECASE | re.DOTALL,
    )
    if sync is None or not has_terms(sync, sync_markers) or not review_prohibition.search(sync):
        issues.append(
            ValidationIssue(
                "closure.sync",
                path,
                "Sync Gate must be marked Mechanical/closure, check Sync completeness, and forbid starting broad/open-ended design review",
            )
        )
    if archive is None or not has_terms(archive, archive_markers) or not review_prohibition.search(archive):
        issues.append(
            ValidationIssue(
                "closure.archive",
                path,
                "Archive Gate must be marked Mechanical/closure, check artifact consolidation and archive structure, and forbid starting broad/open-ended design review",
            )
        )


def validate_repository(root: Path) -> List[ValidationIssue]:
    root = Path(root).resolve()
    issues: List[ValidationIssue] = []
    gates = read_required(root, "skills/change/reference/state-gates.md", issues)
    skill = read_required(root, "skills/change/SKILL.md", issues)
    readme = read_required(root, "README.md", issues)

    validate_agent_frontmatter(root, issues)
    validate_apply_readiness_inputs(root, issues)
    validate_role_authority(root, issues, gates)
    validate_review_transaction(root, issues, gates)
    validate_finding_disposition(root, issues, gates)
    validate_vocabulary(root, issues, gates, skill)
    validate_task_contracts(root, issues, gates)
    validate_composition(root, issues)
    validate_status_files(root, issues)
    validate_readme_diagrams(root, issues, readme)
    validate_archive_semantics(root, issues)
    validate_closure_markers(root, issues, gates)
    return sorted(issues, key=lambda issue: (str(issue.path), issue.code, issue.message))


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "root",
        nargs="?",
        default=str(Path(__file__).resolve().parents[1]),
        help="repository root (defaults to the validator's repository)",
    )
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    issues = validate_repository(root)
    if issues:
        print(f"workflow contract validation failed with {len(issues)} issue(s):")
        for issue in issues:
            print(f"- {issue.format(root)}")
        return 1
    print("workflow contract validation passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
