# Artifact and State Authority Model

OpenSpec is the only formal artifact layer. Superpowers, Workers, Critics and Judges must map results into these authorities rather than create parallel formal documents.

## Canonical authorities and writers

| Concern | Canonical authority | Unique writer / rule |
|---|---|---|
| change scope/non-goals | `proposal.md` | Producer drafts initial PROPOSE from user-approved intent; later semantic scope changes require user or delegated scope authority |
| technical design/boundaries | `design.md` | Producer drafts initial PROPOSE design; after readiness, only accepted blockers/current-contract remediation may change it |
| normative acceptance | delta spec requirements/scenarios | Producer drafts initial acceptance from user-approved intent; later semantic acceptance changes require user authority |
| implementation strategy | `plan.md` | Producer before Apply Readiness; dependency changes stale verdict |
| task contract | `tasks.md` contract content | Producer before readiness or explicit replan |
| task status | `tasks.md` checkbox/evidence status | non-implementer Committer or deterministic mechanism |
| implementation outputs/evidence | `implementation.md` | Producer/Worker |
| review snapshot/provenance/findings | `review.md` evidence section | Bridge |
| implementation-review verdict | `review.md` verdict section | Committer records Judge output unchanged |
| verification evidence | `verify.md` evidence section | Superpowers/verification executor |
| verification verdict | `verify.md` verdict section | Committer records Judge output unchanged |
| Apply Readiness verdict | `apply-readiness.md` | Committer records Judge output unchanged |
| lifecycle state/references | `.status.json` | Committer |
| runtime liveness | harness/process registry | harness |
| user receipt | derived view | Bridge; never authoritative |

Downstream artifacts reference upstream authority and cannot redefine it. User is default authority for scope, non-goals and normative acceptance changes.

## Core artifacts

| Artifact | Responsibility | Not responsible for |
|---|---|---|
| `proposal.md` | why, scope, non-goals, impact | detailed design or implementation order |
| `design.md` | technical design, boundaries, diagrams, tradeoffs, acceptance strategy, Sync Impact | open-ended finding storage or scope redefinition |
| `plan.md` | implementation strategy, dependencies, validation strategy | final evidence or status |
| `tasks.md` | outcome checklist, task contract and task status concerns | design narrative |
| delta `spec.md` | normative behavior change and scenarios | implementation notes |
| `implementation.md` | actual changes, deviations, implementation evidence | final review/verification verdict |
| `review.md` | frozen review snapshot, provenance, findings, disposition, remediation and verdict | uncontrolled brainstorming |
| `verify.md` | verification commands/results plus Judge verdict section | lifecycle authority |
| `apply-readiness.md` | Apply Readiness digest, Critic round summary, Judge verdict | input prerequisite requiring itself to be PASS |
| `.status.json` | minimal lifecycle and result/verdict references | narrative, findings or test logs |

## Structured Phase/Task Result

Inner workflow returns structured output:

```text
status: completed | partial | blocked | failed
input_revision: sha256:<digest>
result_revision: sha256:<digest>
files_changed: <exhaustive repository-relative paths>
outputs: <paths/summaries>
evidence_refs: <paths/commands>
handoff_deviations: <list or none>
findings_or_blockers: <list>
remaining_unknowns: <list>
scope_change_request: <none or request>
safe_resume_point: <none or verified reference>
```

`result_revision` hashes the canonical result payload excluding `result_revision` itself. Canonical payload uses sorted-key, compact UTF-8 JSON; `files_changed` is exhaustive and sorted before hashing. This is a result envelope, not a new formal artifact class.

Persistence mapping:

- APPLY output/evidence → `implementation.md` by Producer/Worker;
- REVIEW snapshot/provenance/collected findings → `review.md` by Bridge;
- VERIFY commands/evidence → `verify.md` by verification executor;
- lifecycle/result/verdict references → `.status.json` by Committer.

Full result is not copied to a second formal document.

## Task contract and status concerns

`tasks.md` may remain simple Markdown checklist.

- `task_contract_revision`: hash of expected outcome, acceptance and task semantics;
- `task_status_revision`: checkbox, evidence pointer and execution state.

Apply Readiness depends on contract revision only. Checkbox/evidence updates do not stale readiness. Changing task outcome or acceptance requires explicit replan/revision and stales affected verdicts.

Producer/Worker never writes its own checkbox, even when Mechanical Judge evidence passes.

## Gate dependency manifests

Every semantic Gate uses a machine manifest stored inside the current change, for example `records/<gate>-verdict.manifest.json`. `.status.json` references that manifest; the reference revision MUST equal its computed digest.

Manifest entry:

```json
{"path":"<repository-relative path>","kind":"file | task_contract","sha256":"sha256:<content digest>"}
```

Canonical algorithm:

1. resolve every dependency under repository root and reject path/symlink escape;
2. hash `file` dependencies as raw bytes;
3. hash `task_contract` after LF normalization and checkbox normalization (`[x]`/`[X]`/`[ ]` → `[ ]`), so status-only checkoff does not change contract revision;
4. sort entries by `(path, kind)`;
5. serialize only normalized entry objects with sorted-key compact UTF-8 JSON;
6. SHA-256 the serialized bytes.

A snapshot remains frozen through Critic execution, Judge adjudication and Committer verdict recording. A deterministic freshness checker recomputes the manifest immediately before adjudication and recording. Mismatch yields `STALE`; Bridge routes this result but does not semantically reinterpret it.

A Gate output artifact is never its own dependency. When human evidence/verdict share one file, Bridge writes an immutable machine input bundle under `records/` and includes that bundle in the manifest; Committer may then append the output payload/`workflow-record` without self-staling the Gate.

Canonical dependency sets:

- Apply Readiness: proposal scope/non-goals, design, delta normative acceptance, plan, `task_contract_revision`, and validation/Diagram evidence used by the Judge;
- Task Checkoff: task contract, originating handoff/allowed+forbidden scope, complete structured result revision, exhaustive changed-file list, task evidence, deviations and remaining-work assessment;
- Implementation Review: implementation result revision, design, normative acceptance, current Task Checkoff verdict reference, frozen round ID/Critic set, every terminal Critic result/provenance and the collected structured review result;
- Verification: implementation revision, normative acceptance, verification evidence, and current Task Checkoff/Implementation Review verdict references;
- Sync/Archive: current Verification verdict/result and closure evidence, including archive structure.

Only dependencies in a Gate manifest can stale that verdict. Status-only change, receipt update or unrelated artifact edit does not invalidate unrelated Gates.

## Verdict records

A verdict record includes:

```text
Gate
Verdict: PASS | FAIL | BLOCKED | STALE
Input revision: sha256:<digest>
Evidence refs
Finding dispositions
Remediation set
Judge identity
Timestamp
```

Judge returns the complete payload including identity and ISO-8601 issue time. Committer writes it unchanged and may only add a transport envelope identifying the Committer/recording time. Committer cannot reinterpret FAIL/BLOCKED as PASS.

Every persisted verdict/result artifact also contains exactly one machine record per referenced concern:

```html
<!-- workflow-record: {"kind":"verdict","name":"implementation-review","revision":"sha256:<digest>","value":"PASS"} -->
```

`.status.json` value/revision and the machine record MUST match. Human prose never substitutes for this record.

## `.status.json` minimum schema

All fields are required; nullable values use explicit `null`.

```json
{
  "phase": "explore | propose | apply | review | verify | sync | archive | done",
  "state": "active | blocked | paused | failed | completed",
  "active_gate": "string | null",
  "current_scope_revision": "sha256:<digest>",
  "latest_verdict_refs": {
    "<gate>": {
      "verdict": "PASS | FAIL | BLOCKED | STALE",
      "revision": "sha256:<digest>",
      "artifact": "relative/path.md",
      "manifest": "records/<name>-<kind>.manifest.json"
    }
  },
  "latest_result_refs": {
    "<phase-or-task>": {
      "status": "completed | partial | blocked | failed",
      "revision": "sha256:<digest>",
      "artifact": "relative/path.md",
      "manifest": "records/<name>-<kind>.manifest.json"
    }
  },
  "blocker": "string | null",
  "paused_reason": "string | null"
}
```

Runtime liveness comes from harness. Committer maps runtime events into lifecycle; chat does not infer active status from planned work.

## Path-specific minimums

### Q&A / temporary

No change artifacts.

### Trivial

- change directory;
- `.status.json`;
- `verify.md`;
- optional minimal `tasks.md`.

Do not force full proposal/design/plan unless scale upgrades.

### Normal / large tracked change

Required unless an approved schema explicitly defines an equivalent normative-acceptance record:

- `.status.json`;
- `proposal.md`;
- `design.md`;
- `plan.md`;
- `tasks.md`;
- delta spec requirements/scenarios, including governance/collaboration behavior changes;
- `apply-readiness.md`;
- `implementation.md`;
- `review.md`;
- `verify.md`.

large changes use stronger evidence and possible delegation, not duplicate artifact sets.

### Discovery / spike

- `research.md` or `spike.md`;
- `decision.md`;
- `verify.md`;
- `.status.json`.

### Pure debug

No OpenSpec change unless behavior contract changes. Preserve external reference, problem category, root cause/fix summary and verification evidence according to project convention.

## Diagram and Sync authority

Mermaid source in `design.md` or declared OpenSpec path is authoritative. Rendered images are display copies.

Sync happens after verified implementation. During APPLY, change-local proposal/design/delta remain frozen inputs. Stable spec/system are updated in SYNC, not as a way to rewrite readiness contract mid-implementation.

## Consolidation

Before archive:

- absorb authoritative conclusions into OpenSpec;
- remove or explicitly de-authorize same-topic formal duplicates;
- ensure current artifacts do not depend on legacy paths;
- verify diagram source, Sync decision and current verdict references.
