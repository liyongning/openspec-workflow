# Apply Readiness: <change-name>

## Current Verdict

Verdict: BLOCKED

Reason: <why APPLY is not yet allowed, or why PASS is allowed>

## Authority

Workflow authority:

```text
<path or rule>
```

Modification target:

```text
<path>
```

## Reviewed Artifacts

- `proposal.md`
- `design.md`
- `plan.md`
- `tasks.md`
- `acceptance-matrix.md`
- `specs/*/spec.md`

## Apply Readiness Checklist

| Check | Required state before APPLY | Status |
|---|---|---|
| Goal clear | proposal states goal | PASS/FAIL/BLOCKED |
| Scope clear | scope and non-goals clear | PASS/FAIL/BLOCKED |
| Design clear | `design.md` complete | PASS/FAIL/BLOCKED |
| Acceptance clear | acceptance criteria measurable | PASS/FAIL/BLOCKED |
| Plan executable | implementation plan actionable | PASS/FAIL/BLOCKED |
| Tasks verifiable | tasks have checkable evidence | PASS/FAIL/BLOCKED |
| Diagram decision | diagram decision recorded | PASS/FAIL/BLOCKED |
| Sync impact | spec/system sync impact judged | PASS/FAIL/BLOCKED |
| Blocking unknowns | no unresolved blockers | PASS/FAIL/BLOCKED |
| Judge strength | required judge level used | PASS/FAIL/BLOCKED |

## Judge Evidence

- Judge level: `<L0 | L1 | L2 | L3>`
- Judge executor: `<checklist | agent name | multi-lens panel>`
- Judge verdict: `<PASS | FAIL | BLOCKED>`

Scope reviewed:

- `<files / artifacts / scenario>`

Findings:

- `<blocking or non-blocking issue, or none>`

Required fixes before PASS:

- `<fix or none>`

Evidence checked:

- `<path or validation command and result>`

## Required Corrections Before PASS

| ID | Required correction | Status | Evidence |
|---|---|---|---|
| R01 | <fix> | Pending | <path> |

## Final PASS Conditions

Before APPLY starts, all must be true:

1. OpenSpec validation passes when available.
2. User approval is complete when required.
3. Final judge returns `PASS` at the required judge level.
4. Any judge-level downgrade or independence exception is recorded in Judge Evidence with rationale; an evidenced checklist/L1 Judge must still return `PASS`.
5. This file records PASS.
6. `.status.json` updates only after PASS.

## Current Decision

Do not enter APPLY yet.
