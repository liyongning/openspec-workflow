import contextlib
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from scripts import validate_workflow_contracts as validator


READ_ONLY_AGENT = """---
name: {name}
description: Contract judge
tools: ["Read", "Grep", "Glob"]
model: inherit
---

You are a read-only Judge.

## Scope

- `proposal.md`
- `design.md`

Return only a verdict and evidence. Do not edit files, update tasks, or write state.
"""

STATE_GATES = """# State Gates

## Role authority

### Critic

Critic MUST NOT expand scope, modify artifacts, write state, or decide a Gate verdict.

### Judge / Adjudicator

Judge MUST NOT execute phase work, perform fixes, write state, or change scope.

### Committer

Committer records the Judge verdict without rewriting it.

## Review Transaction

Bridge freezes one revision, acceptance contract, and Critic set before review starts.
Review mode: `independent | multi_critic`.
Independent mode reviews the snapshot directly and does not require a Critic round; multi_critic mode requires the complete frozen round.
Canonical Critic terminal status enum: `completed | failed | timed_out | excluded | blocked_input`.
Artifacts MUST remain unchanged until every frozen Critic reaches a terminal state.
Bridge preserves all provenance and marks only exact duplicates.
Judge consumes the complete frozen Critic round and exclusively performs semantic merge, finding disposition, remediation, and one Gate verdict.
Results from different revisions MUST NOT be merged into one verdict.

## Finding disposition

Findings are classified as CONTRACT_VIOLATION, INTERNAL_INCONSISTENCY, NON_BLOCKING_IMPROVEMENT, SCOPE_CHANGE, or INVALID_DUPLICATE_STALE.
SCOPE_CHANGE MUST NOT alter current scope or normative acceptance without user or explicitly delegated scope-authority acceptance.

## Vocabulary separation

Gate verdicts: `PASS | FAIL | BLOCKED | STALE`.
Lifecycle states: `active | blocked | paused | failed | completed`.
Gate verdict vocabulary and lifecycle state vocabulary are separate concerns and MUST NOT be mixed.

## Task Checkoff

A Producer or Worker MUST NOT check its own task checkbox. A different Committer or a deterministic mechanism writes task status only after acceptance.
Apply Readiness depends on `task_contract_revision`; checkbox and evidence-only updates change `task_status_revision`.

## Workflow composition

The Bridge follows consume-not-rerun: it consumes a current structured result and MUST NOT rerun equivalent brainstorming, planning, broad review, or full verification unless the result is missing, stale, or insufficient.

## Gate 8: Sync Gate

Gate type: Mechanical/closure check.
The Mechanical Judge checks Sync completeness and a recorded sync or no-sync decision.
SYNC MUST NOT start a broad or open-ended design review.

## Gate 9: Archive Gate

Gate type: Mechanical/closure check.
The Mechanical Judge checks artifact consolidation and archive structure.
ARCHIVE MUST NOT start a broad or open-ended design review.
"""

WORKFLOW_COMPOSITION = """# Workflow Composition

Production UI Loop plan, generate, review, repair, and verify steps are internal workflow steps.
They MUST NOT become outer tasks or Gates.
The inner owner returns one structured result/evidence package, followed by one outer Task Checkoff for the outcome.
"""


RESULT_TEMPLATE = """# Phase/Task Result

- Status: `completed | partial | blocked | failed`
- Input revision / manifest digest: `sha256:<digest>`
- `result_revision`: `sha256:<digest>`
- `files_changed` (exhaustive): `<repo-relative paths or []>`
- `handoff_deviations`: `<none or deviations>`
- `safe_resume_point`: `<last durable point and next safe action>`

## Outputs

- `<output>`

## Evidence references

- `<artifact or command>`

## Findings / blockers

- `<finding or blocker>`

## Remaining unknowns

- `<unknown or none>`

## Scope-change request

- `<request or none>`

`result_revision` is the SHA-256 digest of the canonical result payload excluding `result_revision`, serialized as sorted-key compact UTF-8 JSON.
"""

ARCHIVE_CONSOLIDATION = """# Archive Consolidation

Archive-structure evidence is required before semantic Archive adjudication.
`N/A` means the Archive Judge was not invoked; N/A is not a verdict.
Archive Judge verdict: PASS | FAIL | BLOCKED | STALE
"""

README = """# Fixture Plugin

## Review Transaction

```mermaid
sequenceDiagram
    participant P as Producer
    participant B as Bridge
    participant C as Critic
    participant J as Judge
    participant M as Committer
    P->>B: submit revision R
    B->>C: review frozen revision R
    C-->>B: findings with provenance
    B->>J: complete round
    J-->>M: verdict for revision R
```

## Workflow Composition

```mermaid
flowchart TD
    O[Outer OpenSpec Workflow] --> I[Inner Workflow]
    I --> R[Structured Result + Evidence]
    R --> G[Outer Gate]
```
"""


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def sha256_bytes(content: bytes) -> str:
    return "sha256:" + hashlib.sha256(content).hexdigest()


def dependency_sha256(path: Path, kind: str) -> str:
    content = path.read_bytes()
    if kind == "task_contract":
        text = content.decode("utf-8").replace("\r\n", "\n")
        text = re.sub(r"- \[(?:x|X| )\]", "- [ ]", text)
        content = text.encode("utf-8")
    return sha256_bytes(content)


def manifest_digest(entries: list[dict]) -> str:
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
    return sha256_bytes(payload)


def workflow_record(name: str, kind: str, value: str, revision: str) -> str:
    payload = json.dumps(
        {"name": name, "kind": kind, "value": value, "revision": revision},
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    return f"<!-- workflow-record: {payload} -->"


def write_manifest(
    root: Path,
    change_dir: Path,
    name: str,
    kind: str,
    dependencies: list[tuple[str, str]],
) -> tuple[str, str]:
    entries = []
    for dependency, dependency_kind in dependencies:
        entries.append(
            {
                "path": dependency,
                "kind": dependency_kind,
                "sha256": dependency_sha256(root / dependency, dependency_kind),
            }
        )
    digest = manifest_digest(entries)
    relative_path = f"records/{name}-{kind}.manifest.json"
    write(
        change_dir / relative_path,
        json.dumps(
            {
                "schema_version": 1,
                "name": name,
                "kind": kind,
                "entries": entries,
                "digest": digest,
            },
            indent=2,
        ),
    )
    return relative_path, digest


def make_status(
    verdict_manifest: str,
    verdict_revision: str,
    result_manifest: str,
    result_revision: str,
) -> dict:
    scope_revision = "sha256:" + ("a" * 64)
    return {
        "phase": "propose",
        "state": "completed",
        "active_gate": None,
        "current_scope_revision": scope_revision,
        "latest_verdict_refs": {
            "apply-readiness": {
                "verdict": "PASS",
                "revision": verdict_revision,
                "artifact": "apply-readiness.md",
                "manifest": verdict_manifest,
            }
        },
        "latest_result_refs": {
            "propose": {
                "status": "completed",
                "revision": result_revision,
                "artifact": "implementation.md",
                "manifest": result_manifest,
            }
        },
        "blocker": None,
        "paused_reason": None,
    }


def make_fixture(root: Path) -> Path:
    for name in (
        "openspec-apply-readiness-judge",
        "openspec-archive-judge",
        "openspec-implementation-review-judge",
        "openspec-review-critic",
        "openspec-task-checkoff-judge",
        "openspec-verification-judge",
    ):
        write(root / "agents" / f"{name}.md", READ_ONLY_AGENT.format(name=name))

    write(root / "skills/change/SKILL.md", "# Change\n\nUse Gate verdicts without lifecycle aliases.\n")
    write(root / "skills/change/reference/state-gates.md", STATE_GATES)
    write(
        root / "skills/change/reference/delegation.md",
        "# Delegation\n\nA Worker MUST NOT check its own task checkbox.\n",
    )
    write(root / "skills/change/reference/workflow-composition.md", WORKFLOW_COMPOSITION)
    write(root / "skills/change/reference/archive-consolidation.md", ARCHIVE_CONSOLIDATION)
    write(
        root / "skills/change/templates/judge/apply-readiness-input-template.md",
        "# Apply Readiness Judge Input\n\n## Artifacts to review\n\n- `proposal.md`\n- `design.md`\n- `plan.md`\n- `tasks.md`\n- `specs/*/spec.md`\n",
    )
    write(
        root / "skills/change/templates/delegation/task-worker-result-template.md",
        RESULT_TEMPLATE,
    )
    write(root / "README.md", README)

    change_dir = root / "openspec/changes/sample"
    write(change_dir / "proposal.md", "# Proposal\n\nStable contract.\n")
    write(change_dir / "tasks.md", "# Tasks\n\n- [ ] Implement stable contract\n")
    verdict_manifest, verdict_revision = write_manifest(
        root,
        change_dir,
        "apply-readiness",
        "verdict",
        [("openspec/changes/sample/proposal.md", "file")],
    )
    result_manifest, result_revision = write_manifest(
        root,
        change_dir,
        "propose",
        "result",
        [("openspec/changes/sample/tasks.md", "task_contract")],
    )
    write(
        change_dir / "apply-readiness.md",
        f"Verdict: PASS\n\n{workflow_record('apply-readiness', 'verdict', 'PASS', verdict_revision)}\n",
    )
    write(
        change_dir / "implementation.md",
        f"# Implementation\n\n{workflow_record('propose', 'result', 'completed', result_revision)}\n",
    )
    write(
        change_dir / ".status.json",
        json.dumps(
            make_status(
                verdict_manifest,
                verdict_revision,
                result_manifest,
                result_revision,
            ),
            indent=2,
        ),
    )
    return root


def issues_for(root: Path) -> list[validator.ValidationIssue]:
    return validator.validate_repository(root)


def issue_codes(root: Path) -> set[str]:
    return {issue.code for issue in issues_for(root)}


class WorkflowContractValidatorTests(unittest.TestCase):
    def fixture(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        make_fixture(root)
        return root

    def test_valid_fixture_passes(self):
        self.assertEqual([], validator.validate_repository(self.fixture()))

    def test_requires_review_critic_and_implementation_review_judge_agents(self):
        for filename in (
            "openspec-review-critic.md",
            "openspec-implementation-review-judge.md",
        ):
            with self.subTest(filename=filename):
                root = self.fixture()
                (root / "agents" / filename).unlink()
                self.assertTrue(
                    any(
                        issue.code == "agent.missing" and issue.path.name == filename
                        for issue in issues_for(root)
                    )
                )

    def test_rejects_mutating_agent_tools(self):
        root = self.fixture()
        agent = root / "agents/openspec-archive-judge.md"
        agent.write_text(agent.read_text().replace('"Glob"]', '"Glob", "Write"]'))
        self.assertIn("agent.read_only_tools", issue_codes(root))

    def test_rejects_mutating_tools_on_additional_plugin_agents(self):
        root = self.fixture()
        write(
            root / "agents/openspec-review-critic.md",
            READ_ONLY_AGENT.format(name="openspec-review-critic").replace('"Glob"]', '"Glob", "Edit"]'),
        )
        self.assertIn("agent.read_only_tools", issue_codes(root))

    def test_rejects_apply_readiness_self_reference_in_judge_scope(self):
        root = self.fixture()
        agent = root / "agents/openspec-apply-readiness-judge.md"
        agent.write_text(agent.read_text().replace("- `design.md`", "- `design.md`\n- `apply-readiness.md`"))
        self.assertIn("apply_readiness.self_reference", issue_codes(root))

    def test_rejects_apply_readiness_self_reference_in_input_template(self):
        root = self.fixture()
        template = root / "skills/change/templates/judge/apply-readiness-input-template.md"
        template.write_text(template.read_text().replace("- `tasks.md`", "- `tasks.md`\n- `apply-readiness.md`"))
        self.assertIn("apply_readiness.self_reference", issue_codes(root))

    def test_requires_critic_forbidden_authority_markers(self):
        root = self.fixture()
        gates = root / "skills/change/reference/state-gates.md"
        gates.write_text(gates.read_text().replace("write state, or decide a Gate verdict", "write notes"))
        self.assertIn("role.critic_authority", issue_codes(root))

    def test_requires_judge_forbidden_authority_markers(self):
        root = self.fixture()
        gates = root / "skills/change/reference/state-gates.md"
        gates.write_text(gates.read_text().replace("execute phase work, perform fixes, write state, or change scope", "review evidence"))
        self.assertIn("role.judge_authority", issue_codes(root))

    def test_requires_frozen_review_transaction_race_markers(self):
        root = self.fixture()
        gates = root / "skills/change/reference/state-gates.md"
        text = gates.read_text().replace(
            "Artifacts MUST remain unchanged until every frozen Critic reaches a terminal state.",
            "Artifacts may be updated when findings arrive.",
        ).replace(
            "Results from different revisions MUST NOT be merged into one verdict.",
            "Results are summarized together.",
        )
        gates.write_text(text)
        self.assertIn("review.transaction", issue_codes(root))

    def test_requires_complete_critic_round_before_judge(self):
        root = self.fixture()
        gates = root / "skills/change/reference/state-gates.md"
        gates.write_text(
            gates.read_text().replace(
                "Judge consumes the complete frozen Critic round",
                "Judge consumes available Critic findings",
            )
        )
        self.assertIn("review.transaction", issue_codes(root))

    def test_requires_canonical_critic_terminal_enum(self):
        for terminal_status in ("timed_out", "blocked_input"):
            with self.subTest(terminal_status=terminal_status):
                root = self.fixture()
                gates = root / "skills/change/reference/state-gates.md"
                gates.write_text(gates.read_text().replace(terminal_status, "omitted_status"))
                self.assertIn("review.critic_terminal_enum", issue_codes(root))

    def test_requires_independent_and_multi_critic_review_mode_markers(self):
        root = self.fixture()
        gates = root / "skills/change/reference/state-gates.md"
        gates.write_text(
            gates.read_text().replace(
                "Review mode: `independent | multi_critic`.",
                "Review mode is selected dynamically.",
            )
        )
        self.assertIn("review.mode_contract", issue_codes(root))

    def test_accepts_explicit_independent_na_and_multi_critic_frozen_set_contract(self):
        root = self.fixture()
        gates = root / "skills/change/reference/state-gates.md"
        gates.write_text(
            gates.read_text().replace(
                "Independent mode reviews the snapshot directly and does not require a Critic round; multi_critic mode requires the complete frozen round.",
                "`independent`: one Judge reviews directly; round ID, Critic set, and Critic results are N/A.\n"
                "`multi_critic`: inner review executors are the frozen Critic set and return terminal outputs.",
            )
        )
        self.assertNotIn("review.mode_contract", issue_codes(root))

    def test_accepts_artifacts_remain_frozen_transaction_wording(self):
        root = self.fixture()
        gates = root / "skills/change/reference/state-gates.md"
        gates.write_text(
            gates.read_text().replace(
                "Artifacts MUST remain unchanged until every frozen Critic reaches a terminal state.",
                "Reviewed artifacts remain frozen through Critic execution, adjudication, and verdict recording.",
            )
        )
        self.assertNotIn("review.transaction", issue_codes(root))

    def test_requires_finding_disposition_scope_boundary(self):
        root = self.fixture()
        gates = root / "skills/change/reference/state-gates.md"
        text = gates.read_text().replace("SCOPE_CHANGE", "SUGGESTION").replace(
            "MUST NOT alter current scope or normative acceptance without user or explicitly delegated scope-authority acceptance.",
            "may update the current design.",
        )
        gates.write_text(text)
        self.assertIn("review.finding_disposition", issue_codes(root))

    def test_requires_nested_workflow_single_outer_boundary(self):
        root = self.fixture()
        composition = root / "skills/change/reference/workflow-composition.md"
        text = composition.read_text().replace(
            "They MUST NOT become outer tasks or Gates.",
            "Each step may become an outer task and Gate.",
        ).replace(
            "one structured result/evidence package, followed by one outer Task Checkoff",
            "separate result packages and outer Task Checkoffs",
        )
        composition.write_text(text)
        self.assertIn("composition.nested_boundary", issue_codes(root))

    def test_rejects_gate_verdict_and_lifecycle_vocabulary_mixing(self):
        root = self.fixture()
        skill = root / "skills/change/SKILL.md"
        skill.write_text("Verdict: PASS | FAIL | BLOCKED | IN_PROGRESS\n")
        self.assertIn("vocabulary.separation", issue_codes(root))

    def test_requires_task_self_checkoff_prohibition(self):
        root = self.fixture()
        gates = root / "skills/change/reference/state-gates.md"
        gates.write_text(gates.read_text().replace("A Producer or Worker MUST NOT check its own task checkbox.", "A Producer records task progress."))
        delegation = root / "skills/change/reference/delegation.md"
        delegation.write_text("# Delegation\n")
        self.assertIn("task.self_checkoff", issue_codes(root))

    def test_requires_contract_and_status_task_revisions(self):
        root = self.fixture()
        gates = root / "skills/change/reference/state-gates.md"
        gates.write_text(gates.read_text().replace("task_contract_revision", "task revision").replace("task_status_revision", "status revision"))
        self.assertIn("task.revisions", issue_codes(root))

    def test_requires_complete_composition_result_envelope(self):
        root = self.fixture()
        result = root / "skills/change/templates/delegation/task-worker-result-template.md"
        result.write_text(result.read_text().replace("## Remaining unknowns", "## Notes"))
        self.assertIn("composition.result_envelope", issue_codes(root))

    def test_requires_result_revision_files_deviations_and_safe_resume_fields(self):
        for field in (
            "result_revision",
            "files_changed",
            "handoff_deviations",
            "safe_resume_point",
        ):
            with self.subTest(field=field):
                root = self.fixture()
                result = root / "skills/change/templates/delegation/task-worker-result-template.md"
                result.write_text(result.read_text().replace(field, "omitted_field"))
                self.assertIn("composition.result_envelope", issue_codes(root))

    def test_requires_canonical_result_revision_payload_digest_wording(self):
        replacements = (
            ("SHA-256 digest", "checksum"),
            ("canonical result payload", "result data"),
            ("excluding `result_revision`", "including all fields"),
            ("sorted-key compact UTF-8 JSON", "JSON"),
        )
        for old, new in replacements:
            with self.subTest(removed=old):
                root = self.fixture()
                result = root / "skills/change/templates/delegation/task-worker-result-template.md"
                result.write_text(result.read_text().replace(old, new))
                self.assertIn("composition.result_revision", issue_codes(root))

    def test_requires_consume_not_rerun_markers(self):
        root = self.fixture()
        gates = root / "skills/change/reference/state-gates.md"
        gates.write_text(gates.read_text().replace("consume-not-rerun", "result reuse").replace("MUST NOT rerun", "may inspect"))
        self.assertIn("composition.consume_not_rerun", issue_codes(root))

    def test_status_requires_minimum_schema(self):
        root = self.fixture()
        status_path = root / "openspec/changes/sample/.status.json"
        status = json.loads(status_path.read_text())
        del status["paused_reason"]
        status_path.write_text(json.dumps(status))
        self.assertIn("status.required_fields", issue_codes(root))

    def test_status_rejects_invalid_enums(self):
        root = self.fixture()
        status_path = root / "openspec/changes/sample/.status.json"
        status = json.loads(status_path.read_text())
        status["phase"] = "running"
        status["latest_verdict_refs"]["apply-readiness"]["verdict"] = "IN_PROGRESS"
        status["latest_result_refs"]["propose"]["status"] = "PASS"
        status_path.write_text(json.dumps(status))
        codes = issue_codes(root)
        self.assertIn("status.phase_enum", codes)
        self.assertIn("status.verdict_ref", codes)
        self.assertIn("status.result_ref", codes)

    def test_status_requires_explicit_null_or_string_for_nullable_fields(self):
        root = self.fixture()
        status_path = root / "openspec/changes/sample/.status.json"
        status = json.loads(status_path.read_text())
        status["active_gate"] = []
        status["blocker"] = False
        status_path.write_text(json.dumps(status))
        self.assertIn("status.nullable_fields", issue_codes(root))

    def test_status_refs_must_be_change_local_and_resolve(self):
        root = self.fixture()
        status_path = root / "openspec/changes/sample/.status.json"
        status = json.loads(status_path.read_text())
        status["latest_verdict_refs"]["apply-readiness"]["artifact"] = "../other/verdict.md"
        status["latest_result_refs"]["propose"]["artifact"] = "missing.md"
        status_path.write_text(json.dumps(status))
        codes = issue_codes(root)
        self.assertIn("status.verdict_ref", codes)
        self.assertIn("status.result_ref", codes)

    def test_status_refs_require_manifest_and_matching_revision(self):
        for mutation in ("missing-manifest", "missing-manifest-file", "revision-mismatch"):
            with self.subTest(mutation=mutation):
                root = self.fixture()
                status_path = root / "openspec/changes/sample/.status.json"
                status = json.loads(status_path.read_text())
                reference = status["latest_verdict_refs"]["apply-readiness"]
                if mutation == "missing-manifest":
                    del reference["manifest"]
                elif mutation == "missing-manifest-file":
                    reference["manifest"] = "records/missing.manifest.json"
                else:
                    reference["revision"] = "sha256:" + ("b" * 64)
                status_path.write_text(json.dumps(status))
                self.assertIn("status.verdict_ref", issue_codes(root))

    def test_manifest_rejects_name_kind_duplicate_and_digest_mismatch(self):
        for mutation in ("name", "kind", "duplicate", "digest"):
            with self.subTest(mutation=mutation):
                root = self.fixture()
                status = json.loads((root / "openspec/changes/sample/.status.json").read_text())
                manifest_path = root / "openspec/changes/sample" / status["latest_verdict_refs"]["apply-readiness"]["manifest"]
                manifest = json.loads(manifest_path.read_text())
                if mutation == "name":
                    manifest["name"] = "other-gate"
                elif mutation == "kind":
                    manifest["kind"] = "result"
                elif mutation == "duplicate":
                    manifest["entries"].append(dict(manifest["entries"][0]))
                    manifest["digest"] = manifest_digest(manifest["entries"])
                else:
                    manifest["digest"] = "sha256:" + ("c" * 64)
                manifest_path.write_text(json.dumps(manifest))
                self.assertIn("status.verdict_ref", issue_codes(root))

    def test_manifest_rejects_invalid_schema_entry_and_dependency_path(self):
        for mutation in ("schema-version", "entry-kind", "entry-hash", "escaping-path"):
            with self.subTest(mutation=mutation):
                root = self.fixture()
                status = json.loads((root / "openspec/changes/sample/.status.json").read_text())
                reference = status["latest_verdict_refs"]["apply-readiness"]
                manifest_path = root / "openspec/changes/sample" / reference["manifest"]
                manifest = json.loads(manifest_path.read_text())
                if mutation == "schema-version":
                    manifest["schema_version"] = 2
                elif mutation == "entry-kind":
                    manifest["entries"][0]["kind"] = "directory"
                elif mutation == "entry-hash":
                    manifest["entries"][0]["sha256"] = "not-a-hash"
                else:
                    manifest["entries"][0]["path"] = "../outside.md"
                manifest["digest"] = manifest_digest(manifest["entries"])
                manifest_path.write_text(json.dumps(manifest))
                self.assertIn("status.verdict_ref", issue_codes(root))

    def test_malformed_ref_and_manifest_types_report_issues_without_crashing(self):
        for mutation in ("ref-value", "entry-kind", "nul-artifact-path"):
            with self.subTest(mutation=mutation):
                root = self.fixture()
                status_path = root / "openspec/changes/sample/.status.json"
                status = json.loads(status_path.read_text())
                reference = status["latest_verdict_refs"]["apply-readiness"]
                if mutation == "ref-value":
                    reference["verdict"] = []
                elif mutation == "entry-kind":
                    manifest_path = root / "openspec/changes/sample" / reference["manifest"]
                    manifest = json.loads(manifest_path.read_text())
                    manifest["entries"][0]["kind"] = []
                    manifest_path.write_text(json.dumps(manifest))
                else:
                    reference["artifact"] = "bad\x00path.md"
                status_path.write_text(json.dumps(status))
                self.assertIn("status.verdict_ref", issue_codes(root))

    def test_manifest_rejects_missing_and_non_file_dependencies(self):
        for dependency, make_directory in (
            ("openspec/changes/sample/missing.md", False),
            ("openspec/changes/sample/dependency-dir", True),
        ):
            with self.subTest(dependency=dependency):
                root = self.fixture()
                dependency_path = root / dependency
                if make_directory:
                    dependency_path.mkdir()
                status_path = root / "openspec/changes/sample/.status.json"
                status = json.loads(status_path.read_text())
                reference = status["latest_verdict_refs"]["apply-readiness"]
                manifest_path = root / "openspec/changes/sample" / reference["manifest"]
                manifest = json.loads(manifest_path.read_text())
                manifest["entries"] = [
                    {
                        "path": dependency,
                        "kind": "file",
                        "sha256": "sha256:" + ("d" * 64),
                    }
                ]
                manifest["digest"] = manifest_digest(manifest["entries"])
                reference["revision"] = manifest["digest"]
                artifact_path = root / "openspec/changes/sample" / reference["artifact"]
                artifact_path.write_text(
                    workflow_record("apply-readiness", "verdict", "PASS", manifest["digest"]),
                    encoding="utf-8",
                )
                manifest_path.write_text(json.dumps(manifest))
                status_path.write_text(json.dumps(status))
                self.assertIn("status.verdict_ref", issue_codes(root))

    def test_file_dependency_mutation_stales_only_its_reference(self):
        root = self.fixture()
        proposal = root / "openspec/changes/sample/proposal.md"
        proposal.write_text(proposal.read_text() + "Changed dependency.\n", encoding="utf-8")
        codes = issue_codes(root)
        self.assertIn("status.verdict_ref", codes)
        self.assertNotIn("status.result_ref", codes)

    def test_task_checkbox_only_and_crlf_mutation_does_not_stale_contract_manifest(self):
        root = self.fixture()
        tasks = root / "openspec/changes/sample/tasks.md"
        changed = tasks.read_text().replace("- [ ]", "- [X]").replace("\n", "\r\n")
        tasks.write_bytes(changed.encode("utf-8"))
        self.assertEqual([], validator.validate_repository(root))

    def test_task_contract_text_mutation_stales_contract_manifest(self):
        root = self.fixture()
        tasks = root / "openspec/changes/sample/tasks.md"
        tasks.write_text(tasks.read_text().replace("stable contract", "changed contract"), encoding="utf-8")
        self.assertIn("status.result_ref", issue_codes(root))

    def test_unrelated_file_does_not_stale_manifests(self):
        root = self.fixture()
        write(root / "notes/unrelated.txt", "unrelated\n")
        self.assertEqual([], validator.validate_repository(root))

    def test_workflow_record_must_match_value_and_revision(self):
        for mismatch in ("value", "revision"):
            with self.subTest(mismatch=mismatch):
                root = self.fixture()
                status = json.loads((root / "openspec/changes/sample/.status.json").read_text())
                reference = status["latest_verdict_refs"]["apply-readiness"]
                value = "FAIL" if mismatch == "value" else "PASS"
                revision = "sha256:" + ("e" * 64) if mismatch == "revision" else reference["revision"]
                artifact = root / "openspec/changes/sample/apply-readiness.md"
                artifact.write_text(
                    workflow_record("apply-readiness", "verdict", value, revision),
                    encoding="utf-8",
                )
                self.assertIn("status.verdict_ref", issue_codes(root))

    def test_workflow_record_ignores_prose_markers_and_other_named_records(self):
        root = self.fixture()
        status = json.loads((root / "openspec/changes/sample/.status.json").read_text())
        reference = status["latest_verdict_refs"]["apply-readiness"]
        artifact = root / "openspec/changes/sample/apply-readiness.md"
        artifact.write_text(
            "The literal workflow-record: label is documented here.\n"
            + workflow_record("other-gate", "verdict", "PASS", reference["revision"])
            + "\n"
            + workflow_record("apply-readiness", "verdict", "PASS", reference["revision"])
            + "\n",
            encoding="utf-8",
        )
        self.assertEqual([], validator.validate_repository(root))

    def test_workflow_record_rejects_missing_malformed_and_duplicate_records(self):
        for record_state in ("missing", "malformed", "duplicate"):
            with self.subTest(record_state=record_state):
                root = self.fixture()
                artifact = root / "openspec/changes/sample/apply-readiness.md"
                original = artifact.read_text()
                if record_state == "missing":
                    artifact.write_text("Verdict: PASS\n", encoding="utf-8")
                elif record_state == "malformed":
                    artifact.write_text("<!-- workflow-record: {not-json} -->\n", encoding="utf-8")
                else:
                    artifact.write_text(original + original, encoding="utf-8")
                self.assertIn("status.verdict_ref", issue_codes(root))

    def test_symlink_escape_is_rejected_for_dependency_artifact_and_manifest(self):
        for target_type in ("dependency", "artifact", "manifest"):
            with self.subTest(target_type=target_type):
                root = self.fixture()
                change_dir = root / "openspec/changes/sample"
                status = json.loads((change_dir / ".status.json").read_text())
                reference = status["latest_verdict_refs"]["apply-readiness"]
                if target_type == "dependency":
                    outside = tempfile.TemporaryDirectory()
                    self.addCleanup(outside.cleanup)
                    external = Path(outside.name) / "proposal.md"
                    external.write_bytes((change_dir / "proposal.md").read_bytes())
                    (change_dir / "proposal.md").unlink()
                    (change_dir / "proposal.md").symlink_to(external)
                elif target_type == "artifact":
                    external = root / "outside-artifact.md"
                    external.write_bytes((change_dir / reference["artifact"]).read_bytes())
                    (change_dir / reference["artifact"]).unlink()
                    (change_dir / reference["artifact"]).symlink_to(external)
                else:
                    manifest_path = change_dir / reference["manifest"]
                    external = root / "outside-manifest.json"
                    external.write_bytes(manifest_path.read_bytes())
                    manifest_path.unlink()
                    manifest_path.symlink_to(external)
                self.assertIn("status.verdict_ref", issue_codes(root))

    def test_lifecycle_invariants_reject_contradictory_status(self):
        cases = (
            ("completed-active-gate", {"state": "completed", "active_gate": "apply-readiness"}),
            ("blocked-without-blocker", {"state": "blocked", "blocker": ""}),
            ("paused-without-reason", {"state": "paused", "paused_reason": " "}),
            ("paused-active-gate", {"state": "paused", "paused_reason": "waiting", "active_gate": "apply-readiness"}),
            ("active-paused-reason", {"state": "active", "paused_reason": "waiting"}),
        )
        for name, mutation in cases:
            with self.subTest(name=name):
                root = self.fixture()
                status_path = root / "openspec/changes/sample/.status.json"
                status = json.loads(status_path.read_text())
                status.update(mutation)
                status_path.write_text(json.dumps(status))
                self.assertIn("status.lifecycle", issue_codes(root))

    def test_failed_active_gate_verdict_is_not_a_completed_transition(self):
        root = self.fixture()
        status_path = root / "openspec/changes/sample/.status.json"
        status = json.loads(status_path.read_text())
        reference = status["latest_verdict_refs"]["apply-readiness"]
        reference["verdict"] = "FAIL"
        status["state"] = "completed"
        status["active_gate"] = "apply-readiness"
        artifact = root / "openspec/changes/sample/apply-readiness.md"
        artifact.write_text(
            workflow_record("apply-readiness", "verdict", "FAIL", reference["revision"]),
            encoding="utf-8",
        )
        status_path.write_text(json.dumps(status))
        self.assertIn("status.lifecycle", issue_codes(root))

    def test_active_remediation_gate_may_retain_latest_fail_verdict(self):
        root = self.fixture()
        status_path = root / "openspec/changes/sample/.status.json"
        status = json.loads(status_path.read_text())
        reference = status["latest_verdict_refs"]["apply-readiness"]
        reference["verdict"] = "FAIL"
        status.update(
            {
                "phase": "review",
                "state": "active",
                "active_gate": "apply-readiness",
                "paused_reason": None,
            }
        )
        artifact = root / "openspec/changes/sample/apply-readiness.md"
        artifact.write_text(
            workflow_record("apply-readiness", "verdict", "FAIL", reference["revision"]),
            encoding="utf-8",
        )
        status_path.write_text(json.dumps(status))
        self.assertEqual([], validator.validate_repository(root))

    def test_each_tracked_active_change_requires_its_own_status(self):
        root = self.fixture()
        write(root / "openspec/changes/second/proposal.md", "# Second proposal\n")
        missing_status = root / "openspec/changes/second/.status.json"
        self.assertTrue(
            any(
                issue.code == "status.missing" and issue.path == missing_status.resolve()
                for issue in issues_for(root)
            )
        )

    def test_active_change_status_takes_precedence_over_archived_legacy_status(self):
        root = self.fixture()
        write(root / "openspec/changes/archive/old/.status.json", "{}")
        self.assertFalse(any(code.startswith("status.") for code in issue_codes(root)))

    def test_allows_repository_with_only_archived_changes(self):
        root = self.fixture()
        active_change = root / "openspec/changes/sample"
        archived_change = root / "openspec/changes/archive/sample"
        archived_change.parent.mkdir(parents=True, exist_ok=True)
        active_change.rename(archived_change)
        self.assertNotIn("status.missing", issue_codes(root))

    def test_requires_review_transaction_mermaid_diagram(self):
        root = self.fixture()
        readme = root / "README.md"
        readme.write_text(readme.read_text().replace("participant C as Critic", "participant C as Reviewer"))
        self.assertIn("readme.review_transaction", issue_codes(root))

    def test_requires_workflow_composition_mermaid_diagram(self):
        root = self.fixture()
        readme = root / "README.md"
        readme.write_text(readme.read_text().replace("R[Structured Result + Evidence]", "R[Notes]"))
        self.assertIn("readme.workflow_composition", issue_codes(root))

    def test_requires_sync_and_archive_mechanical_closure_markers(self):
        root = self.fixture()
        gates = root / "skills/change/reference/state-gates.md"
        text = gates.read_text().replace("Sync completeness", "Sync judgment").replace("archive structure", "archive readiness")
        gates.write_text(text)
        codes = issue_codes(root)
        self.assertIn("closure.sync", codes)
        self.assertIn("closure.archive", codes)

    def test_archive_na_is_not_a_verdict(self):
        root = self.fixture()
        archive = root / "skills/change/reference/archive-consolidation.md"
        archive.write_text(
            archive.read_text().replace(
                "N/A is not a verdict.",
                "N/A is an Archive Judge verdict.",
            )
        )
        self.assertIn("archive.semantics", issue_codes(root))

    def test_archive_requires_archive_structure_evidence(self):
        root = self.fixture()
        archive = root / "skills/change/reference/archive-consolidation.md"
        archive.write_text(
            archive.read_text().replace(
                "Archive-structure evidence is required before semantic Archive adjudication.",
                "Archive readiness may be reviewed.",
            )
        )
        self.assertIn("archive.semantics", issue_codes(root))

    def test_cli_reports_actionable_path_and_nonzero_exit(self):
        root = self.fixture()
        (root / "README.md").write_text("# Missing diagrams\n")
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            exit_code = validator.main([str(root)])
        self.assertEqual(1, exit_code)
        self.assertIn("README.md", output.getvalue())
        self.assertIn("workflow contract validation failed", output.getvalue())


if __name__ == "__main__":
    unittest.main()
