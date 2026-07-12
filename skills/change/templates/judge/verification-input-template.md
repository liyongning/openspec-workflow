# Verification Judge Input

## Change

- Name: `<change-name>`
- Path: `openspec/changes/<change-name>`
- Requested transition: VERIFY → SYNC

## Artifacts to review

- `proposal.md`
- `design.md`
- `plan.md`
- `tasks.md`
- `implementation.md`
- `review.md`
- `verify.md`
- `acceptance-matrix.md`
- changed code/artifacts

## Checks

- required tests/commands ran
- failures absent or explicitly accepted with reason
- acceptance criteria met
- pressure tests covered where required
- implementation aligns with design/specs
- known risks resolved, or explicitly accepted as non-blocking by an authorized decision recorded in the change artifacts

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
