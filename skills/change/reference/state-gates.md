# State Gates

State Gates control OpenSpec lifecycle transitions. Phase methods produce work; Gates consume frozen inputs and evidence to decide whether state may advance.

## Roles and authority

| Role | Owns | Must not own |
|---|---|---|
| Outer Owner / Host | obtains user intent/decisions, selects outcome contract and acceptance, authorizes handoff | Critic/Judge verdict, Worker result, silent scope change |
| Producer | initial PROPOSE drafts plus accepted code/test/evidence/remediation production | sole acceptance of its critical output or later unapproved scope/acceptance change |
| Worker | delegated outcome implementation and result package | task checkbox, outer verdict/state, scope change acceptance |
| Critic | candidate findings on one frozen revision | disposition, scope expansion, verdict, writes |
| Bridge | serializes already-authorized inputs, snapshot freeze, Critic orchestration, provenance collection, exact-duplicate marking, result routing | contract/acceptance definition, semantic merge, blocker classification, verdict, lifecycle writes |
| Judge / Adjudicator | semantic merge, finding disposition, remediation set, Gate verdict | production, repair, artifact/state writes |
| Committer | exact minimal write of Judge verdict, task status or lifecycle | verdict reinterpretation, scope expansion, production |

### Critic authority boundary

Critic MUST NOT expand scope, modify artifacts, write state, or decide a Gate verdict.

### Judge / Adjudicator authority boundary

Judge MUST NOT execute phase work, perform fixes, write state, or change scope.

Critical invariant: Producer/Worker cannot be sole Acceptance Authority. A Producer or Worker MUST NOT check its own task checkbox.

## Verdict and lifecycle semantics

Gate verdicts:

- `PASS`: dependency manifest satisfies Gate;
- `FAIL`: current contract contains locally repairable blockers;
- `BLOCKED`: user decision, permission or external fact is missing; stop automatic work;
- `STALE`: reviewed dependencies changed; create a new manifest and re-adjudicate.

Lifecycle states:

Gate verdict vocabulary and lifecycle state vocabulary are separate concerns and MUST NOT be mixed.

- `active`: harness reports active execution;
- `blocked`: waiting for a declared blocker;
- `paused`: inactive with a safe resume point;
- `failed`: inactive without a valid result or safe resume point;
- `completed`: current phase completed.

`IN_PROGRESS` is not a Gate verdict. Chat summaries are derived views.

## Judge levels

| Level | Use |
|---|---|
| Mechanical | tests, schemas, hashes, file scans, diagram/sync/archive completeness |
| Checklist | low-risk explicit checklist with evidence |
| Independent | one read-only Judge for critical semantic transitions |
| Multi-Critic | multiple read-only Critics on one snapshot, followed by one Judge |

Defaults:

- trivial: Mechanical + Checklist;
- normal critical gates: Independent Judge unless evidence is fully mechanical;
- large/high-risk critical review: Multi-Critic + single Judge;
- delegated/high-risk Task Checkoff: independent acceptance;
- pure debug: lightweight evidence unless behavior contract changes.

A downgrade must preserve role separation and be recorded. “Multiple Judges” must not produce competing authoritative verdicts.

## Review Transaction

Review mode is explicit: `independent | multi_critic`.

- `independent`: one read-only Judge inspects the frozen snapshot directly; round ID/Critic set/results are `N/A`.
- `multi_critic`: inner review executors are the frozen Critic set. Their collected terminal outputs are the structured review result; no second equivalent candidate-generation pass runs.

All Multi-Critic critical reviews use one transaction:

1. Outer Owner authorizes scope/acceptance; Bridge serializes Gate inputs, round ID and frozen Critic set.
2. Bridge creates the canonical machine manifest described in `artifact-model.md` and computes its SHA-256 digest.
3. Every Critic reviews the same digest and returns provenance plus candidate findings.
4. Canonical terminal status is `completed | failed | timed_out | excluded | blocked_input`; `blocked_input` is terminal and Judge decides whether coverage remains sufficient.
5. Bridge records every terminal state and only marks content-exact duplicates.
6. Judge consumes the complete frozen Critic round and decides coverage sufficiency.
7. Judge exclusively performs semantic merge and finding disposition.
8. Immediately before adjudication and again before recording, deterministic freshness check recomputes the manifest. Any mismatch returns `STALE` and starts a new snapshot; no old/new results are merged.
9. Judge emits one remediation set and one `PASS / FAIL / BLOCKED / STALE` verdict bound to the full round/evidence manifest.
10. Committer records the complete Judge payload unchanged and writes lifecycle references.

Reviewed artifacts remain frozen through Critic execution, adjudication and verdict recording. Early findings never trigger artifact edits. Results from different digests never form one verdict.

### Finding disposition

| Type | Gate effect |
|---|---|
| `CONTRACT_VIOLATION` | blocking FAIL |
| `INTERNAL_INCONSISTENCY` | blocking FAIL |
| `NON_BLOCKING_IMPROVEMENT` | follow-up/known risk, not current blocker |
| `SCOPE_CHANGE` | BLOCKED pending user or explicitly delegated scope authority |
| `INVALID_DUPLICATE_STALE` | discard |

Critic, Bridge, Judge, Producer and Worker cannot silently accept scope/non-goal/normative-acceptance changes. Judge may require fixes within the frozen contract.

After remediation, use focused recheck by default. Broad review requires changed scope, normative acceptance, primary architecture or high-risk boundary.

## Gate dependency manifests

Canonical algorithm and dependency sets live in `artifact-model.md`; Gate prompts/templates MUST reference that source rather than redefine a smaller list.

Each `.status.json` verdict/result reference includes a change-local manifest sidecar. The reference revision equals the recomputed manifest digest, and the target artifact's `workflow-record` value/revision must match the reference. Dependency, artifact and manifest symlinks may not escape their allowed roots.

Checkbox, evidence pointer, receipt and other status-only updates do not stale Apply Readiness because `task_contract` hashing normalizes checkbox markers. Contract text, verdict-affecting evidence, frozen-round results or prerequisite verdict changes do stale their dependent Gate.

## Gate 1: Path Classification

Judge: Checklist; Independent only when classification could let a high-risk behavior change skip tracked workflow.

Input:

- user intent;
- current repo/change state;
- behavior-contract impact.

Output:

- selected path and scale;
- reason;
- required artifacts or no-artifact decision.

Ambiguous facts that alter the path cause one focused question or Discovery/Spike.

## Gate 2: System Context

Judge: Mechanical + Checklist; Independent only for high-impact baseline repair.

Input:

- `openspec/system/README.md`;
- `business-design.md`;
- `technical-design.md`;
- optional evolution/team conventions.

normal/large design cannot proceed with missing/stale required baseline. Presence is mechanical; semantic repair may require review.

## Gate 3: Discovery / Spike

Judge: Checklist; Independent when unknowns change direction, acceptance or APPLY safety.

Output: clarify now, create spike, or continue. APPLY cannot begin while a blocking unknown remains.

## Gate 4: Apply Readiness

Judge: Independent for normal; Multi-Critic + single Judge for large/high-risk.

### Frozen inputs

- proposal scope/non-goals;
- `design.md`;
- delta spec requirements/scenarios as normative acceptance;
- `plan.md`;
- `task_contract_revision`;
- validation evidence.

`acceptance-matrix.md` may be a coverage view but cannot override delta normative acceptance. `apply-readiness.md` is verdict output and must not be a PASS prerequisite input.

### Checks

- goal/scope/non-goals are clear;
- design and boundaries are executable;
- normative acceptance is measurable;
- plan and tasks implement the same contract;
- Diagram Decision and Sync Impact exist;
- blocking unknowns are closed;
- current manifest validates;
- required Review Transaction completed.

### Output

Judge returns digest, dispositions, remediation set and verdict. Committer writes `apply-readiness.md`; only PASS updates lifecycle toward APPLY.

### Recovery

- FAIL: repair accepted blockers, create new manifest, focused recheck;
- BLOCKED: wait for decision/fact/permission;
- STALE: rebuild snapshot; do not treat as FAIL.

## Gate 5: Task Checkoff

Judge: Mechanical/Independent depending evidence and risk. Delegated task result is never completion proof.

### Task concerns

- `task_contract_revision`: outcome, acceptance and task semantics;
- `task_status_revision`: checkbox, evidence reference and execution status.

Apply Readiness depends only on contract revision. Contract changes stale relevant readiness/checkoff verdicts; status-only writes do not.

### Input

- original task contract revision;
- originating handoff revision;
- Producer/Worker identity;
- result revision and complete structured result;
- exhaustive changed files plus exact allowed and forbidden scope;
- tests/evidence manifest;
- handoff deviations;
- remaining-work assessment.

### Checks

- original outcome and acceptance are met;
- evidence corresponds to result revision;
- changed files remain in scope;
- no hidden remaining work;
- Producer/Worker is not checkbox writer.

Mechanical evidence may decide acceptance, but a different Agent Committer or deterministic state mechanism must write the checkbox.

### Recovery

- FAIL: task stays open; return focused remediation;
- BLOCKED: task stays open and waits;
- task-contract change: explicit replan/revision; no silent rewrite.

## Gate 6: Implementation Review

Review mode: `independent | multi_critic`.

- normal independent mode: one read-only Judge inspects the frozen implementation snapshot directly; Critic fields are `N/A`;
- large/high-risk multi-Critic mode: inner code-review executors ARE the declared frozen Critic set, and their collected output IS the structured review result. Do not run another equivalent candidate-generation review.

Canonical manifest includes implementation result revision, design, normative acceptance, current Task Checkoff verdict reference, round ID/set, every terminal Critic result/provenance and collected review result. Judge exclusively dispositions findings and emits one remediation set/verdict. FAIL returns to focused APPLY remediation; STALE rebuilds the affected snapshot.

## Gate 7: Verification

Review mode: `independent | multi_critic`. Multi-Critic Verification, when risk requires it, uses the same round ID, expected set, canonical terminal statuses, provenance, coverage decision and manifest rules as Implementation Review. Independent mode marks Critic fields `N/A`.

Superpowers/verification executor runs commands once and writes evidence to `verify.md`. Verification manifest includes implementation revision, normative acceptance, actual verification evidence and current Task Checkoff/Implementation Review verdict references. Gate checks freshness, acceptance coverage, expected/forbidden behavior, command outcomes and known risks; it does not default to rerunning the suite or repeating Implementation Review.

Recovery:

- implementation/contract evidence failure → FAIL and focused APPLY remediation;
- missing verification evidence → FAIL and run only affected verification command;
- missing external fact/permission → BLOCKED;
- dependency digest changed → STALE.

## Gate 8: Sync

Gate type: Mechanical/closure check. The Mechanical Judge checks Sync completeness. Independent Judge applies only to semantic ambiguity in what stable behavior/system fact must be synced.

Checks:

- verified stable behavior is reflected in specs;
- verified long-term facts are reflected in system docs;
- no-sync reason is valid when nothing changes;
- stable assets do not contradict verified implementation.

SYNC MUST NOT start a broad or open-ended design review.

## Gate 9: Archive

Gate type: Mechanical/closure check. The Mechanical Judge checks artifact consolidation and archive structure. Independent Archive Judge applies only when unique-authority absorption, accepted risk or legacy ownership cannot be decided mechanically.

Checks:

- required change artifacts exist;
- Verification and Sync verdicts are current;
- authoritative diagrams are preserved;
- no duplicate active formal artifacts remain;
- current docs do not depend on legacy paths.

Archive Judge is invoked only after Mechanical closure PASS includes artifact consolidation and archive-structure evidence. `Semantic escalation: not_invoked | invoked` is metadata, never a fifth Gate verdict. Missing internal mechanical evidence triggers focused execution/FAIL; `BLOCKED` remains reserved for user decision, permission or external fact. When invoked, Archive Judge consumes existing evidence, may return `PASS / FAIL / BLOCKED / STALE`, and only adjudicates remaining ambiguity. ARCHIVE MUST NOT start a broad or open-ended design review.

## Runtime recovery

A valid structured result with `status: failed` is still routed and recorded. Bridge inspects declared blocker/evidence and verified `safe_resume_point` without converting it to a Gate verdict:

- current-contract/evidence defect → invoke affected Gate, normally `FAIL`;
- user decision/permission/external fact → Gate `BLOCKED`, lifecycle `blocked`;
- provider/process interruption with verified safe resume point → lifecycle `paused`;
- no valid output and no safe resume point → lifecycle `failed`, wait for user retry/replan/cancel decision;
- changed dependency digest at any transition → Gate `STALE`.

## Circuit breakers

Do not write universal fixed counts into workflow semantics. Use project/session-configurable time, provider, retry, review and fan-out budgets.

Without new revision, evidence, hypothesis or method, repeating the same action is forbidden. Budget exhaustion yields BLOCKED and user choice: expand budget, reduce scope or stop.
