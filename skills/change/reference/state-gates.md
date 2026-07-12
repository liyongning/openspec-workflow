# State Gates

State Gates control workflow transitions. They do not replace OpenSpec artifacts; they decide when a state may advance.

## Core roles

### Producer

Produces artifacts, code, tests, sync drafts, and evidence.

### Judge

Evaluates evidence against gate criteria and returns:

```markdown
Verdict: PASS | FAIL | BLOCKED

Scope reviewed:
- <files / artifacts / scenario>

Findings:
- <blocking or non-blocking issue>

Required fixes before PASS:
- <fix or none>

Evidence checked:
- <path or command>
```

### Committer

Writes only minimal state after a Judge verdict: task checkbox, `.status.json`, archive state, or verdict artifact. Committer MUST NOT expand scope beyond verdict.

### Hard separation rule

Producer MUST NOT be the sole judge for high-risk gates. High-risk gates require an independent Judge, and only the Committer may perform minimal state writes after `PASS`.

## Verdict semantics

- `PASS`: gate criteria met; next state allowed.
- `FAIL`: artifact/evidence violates known requirement; fix can be made locally.
- `BLOCKED`: missing user decision, external fact, permission, or unresolved unknown.

## Judge levels

| Level | Name | Use |
|---|---|---|
| L0 | Mechanical Judge | tests, validation, file scans, schema checks |
| L1 | Checklist Judge | main agent follows explicit checklist with evidence |
| L2 | Independent Judge | plugin-local low-context judge agent |
| L3 | Multi-lens Judge | multiple independent lenses or panel for large/high-risk changes |

Defaults:

- trivial: L0 + L1
- normal: Apply Readiness / Verification / Archive use L2 unless low-risk exception is recorded
- large: Apply Readiness / Verification use L3 unless scope reduction is documented
- high-risk Task Checkoff: L2
- pure debug: lightweight gates unless behavior contract changes

## Judge agent mapping

| Gate | Agent |
|---|---|
| Apply Readiness | `openspec-apply-readiness-judge` |
| Verification | `openspec-verification-judge` |
| Archive | `openspec-archive-judge` |
| High-risk Task Checkoff | `openspec-task-checkoff-judge` |

Judge agents are stable executors. They MUST use read-only tools, return verdicts, and never update workflow state.

## Gate 1: Path Classification Gate

Judge level / agent: L1 checklist by default. Escalate to L2 independent judge when classification determines whether a high-risk behavior change may skip full tracked workflow. No dedicated plugin-local agent by default.

Input:

- User intent
- Current repo status if relevant
- Active OpenSpec change state if relevant

Checks:

- Is this pure Q&A / temporary operation?
- Is this bug/fix, feature, workflow change, sync, verify, archive, or bootstrap?
- Does bug/fix change spec/system behavior?
- Is scale trivial, normal, large, discovery/spike, or pure debug?

Output:

- Selected path
- One-line reason
- Required artifacts or no-artifact decision

Failure handling:

- If classification is ambiguous and changes next steps, ask one focused question.
- If user intent has blocking unknowns, route to Discovery / Spike Gate.

## Gate 2: System Context Gate

Judge level / agent: L1 checklist by default. Escalate to L2 independent judge when system baseline is missing/stale and the repair decision affects large workflow or architecture changes. No dedicated plugin-local agent by default.

Input:

- `openspec/system/README.md`
- `openspec/system/business-design.md`
- `openspec/system/technical-design.md`
- Optional: `evolution.md`, `team-conventions.md`

Checks:

- Required system files exist for normal/large change.
- Current change understands long-term facts and boundaries.
- Missing/stale baseline is repaired before complex work.

Output:

- Context summary in proposal/design
- Missing baseline action if needed

Failure handling:

- Missing baseline blocks normal/large APPLY.
- Bootstrap path may create baseline using `templates/system/*` after user authorization.

## Gate 3: Discovery / Spike Gate

Judge level / agent: L1 checklist by default. Escalate to L2 independent judge when unresolved unknowns could change design direction, acceptance, or APPLY safety. No dedicated plugin-local agent by default.

Input:

- Blocking unknowns from proposal/design/acceptance/plan
- Existing evidence

Checks:

- Unknown affects design, scope, acceptance, or feasibility.
- Unknown can be answered in current PROPOSE or needs separate discovery/spike.

Output:

- Decision: clarify now, create discovery/spike, or continue
- Evidence/decision artifact if spike runs

Failure handling:

- APPLY MUST NOT start while blocking unknown remains.

## Gate 4: Apply Readiness Gate

Judge level / agent: L2 independent judge for normal changes; L3 multi-lens judge for large/high-risk changes unless documented exception exists. Default plugin-local agent: `openspec-apply-readiness-judge`.

Input:

- `proposal.md`
- `design.md`
- `plan.md`
- `tasks.md`
- `acceptance-matrix.md` or equivalent acceptance criteria
- `specs/*/spec.md`
- `apply-readiness.md`

Checks:

- goal clear
- scope and non-goals clear
- design clear
- acceptance clear
- plan executable
- tasks verifiable
- diagram decision done
- sync impact judged
- blocking unknowns resolved
- OpenSpec validation passes when CLI is available
- normal/large has L2/L3 independent Judge verdict

Output:

- `PASS / FAIL / BLOCKED`
- checked artifacts
- required fixes
- evidence

Failure handling:

- `FAIL`: correct proposal/design/plan/tasks/specs.
- `BLOCKED`: obtain decision/fact/permission or create discovery/spike.
- APPLY cannot start until latest verdict is `PASS`.

## Gate 5: Task Checkoff Gate

Judge level / agent: L1 checklist for low-risk direct tasks; L2 independent judge for high-risk tasks or any delegated task. Default plugin-local agent for L2: `openspec-task-checkoff-judge`.

Input:

- Task item from `tasks.md`
- Changed files/artifacts
- Tests or verification evidence
- Remaining-work assessment
- Worker result if delegated

Checks:

- Task definition satisfied.
- Changed files match task scope.
- Required tests/evidence exist.
- No hidden remaining work.
- Delegated task has host review before checkoff.

Output:

- Task may be checked or must remain open.
- For high-risk tasks: L2 judge verdict.

Failure handling:

- Do not check task if evidence is partial.
- Return to APPLY and fix.

## Gate 6: Implementation Review Gate

Judge level / agent: L1 checklist for ordinary implementation review; escalate to L2 independent judge for large changes, high-risk diffs, or unresolved review findings. This gate can use a general code-review agent, but it does not replace `openspec-verification-judge`.

Position: after planned APPLY tasks complete, before final Verification.

Input:

- Diff / changed artifacts
- `implementation.md`
- task evidence
- design/spec alignment
- known findings

Checks:

- Implementation matches design and specs.
- No unreviewed high-risk change.
- No stale task checkoff.
- No hidden artifact drift.

Output:

- `review.md`
- `PASS / FAIL / BLOCKED`

Failure handling:

- `FAIL/BLOCKED` returns to APPLY or artifact correction.
- This gate does not replace Verification Gate.

## Gate 7: Verification Gate

Judge level / agent: L2 independent judge for normal changes; L3 multi-lens judge for large/high-risk changes unless documented exception exists. Default plugin-local agent: `openspec-verification-judge`.

Input:

- tests/lint/build/validation output
- pressure tests if workflow/product behavior change
- `verify.md`
- verification judge input

Checks:

- Required commands pass or failures documented.
- Acceptance criteria met.
- Pressure tests cover expected paths and forbidden behaviors.
- Known risks resolved.

Output:

- `verify.md`
- L2/L3 Verification Judge verdict for normal/large critical changes

Failure handling:

- Return to APPLY for implementation issues.
- Return to design/spec if acceptance mismatch appears.

## Gate 8: Sync Gate

Judge level / agent: L1 checklist by default. Escalate to L2 independent judge when sync/no-sync decision affects system-level facts, public specs, or archive readiness. No dedicated plugin-local agent by default.

Input:

- `design.md` System/Spec Sync Impact
- implementation/review/verify evidence
- current `openspec/specs/*`
- current `openspec/system/*`

Checks:

- Stable behavior changes synced into specs.
- Stable system/team facts synced into system docs.
- No product spec pollution for workflow-only changes unless repo treats workflow as product capability.
- No-sync reason recorded when nothing is synced.

Output:

- updated `openspec/specs/*` / `openspec/system/*`, or no-sync reason

Failure handling:

- Archive cannot proceed until sync decision is complete.

## Gate 9: Archive Gate

Judge level / agent: L2 independent judge for normal changes; L3 multi-lens judge for large/high-risk changes unless documented exception exists. Default plugin-local agent: `openspec-archive-judge`.

Input:

- all change artifacts
- sync evidence
- legacy artifact scan
- archive judge input

Checks:

- OpenSpec artifacts complete.
- `design.md` conclusions preserved.
- diagram source preserved where authoritative.
- OpenSpec outside duplicate formal artifacts absent or absorbed.
- legacy project/workflow artifacts cleaned where this change owns them.

Output:

- Archive Judge verdict
- archived change

Failure handling:

- Do not archive while duplicate formal artifacts or unabsorbed facts remain.
