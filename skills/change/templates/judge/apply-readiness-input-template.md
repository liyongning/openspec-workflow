# Apply Readiness Judge Input

## Change

- Name: `<change-name>`
- Path: `openspec/changes/<change-name>`
- Scale: trivial | normal | large
- Requested transition: PROPOSE → APPLY

## Artifacts to review

- `proposal.md`
- `design.md`
- `plan.md`
- `tasks.md`
- `acceptance-matrix.md`
- `apply-readiness.md`
- `specs/*/spec.md`
- relevant `openspec/system/*`

## Checks

- goal clear
- scope/non-goals clear
- design clear
- acceptance measurable
- plan executable
- tasks verifiable
- diagram decision recorded
- sync impact judged
- blocking unknowns resolved
- validation evidence present

## Output required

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
