# Acceptance Matrix: <change-name>

## Verdict Rule

This change may enter APPLY only when:

- all A criteria are PASS or explicitly out of scope with reason
- all pressure tests are decidable
- Apply Readiness verdict is PASS
- user review is complete when required

## Acceptance Criteria

| ID | Criterion | Measurable rule | Evidence file | Judge level | Pass / fail rule |
|---|---|---|---|---|---|
| A01 | <criterion> | <measurable rule> | <path> | L0/L1/L2/L3 | <pass/fail rule> |

## Pressure Tests

| ID | Input prompt / scenario | Expected path | Required artifacts / decisions | Forbidden behavior | Expected verdict |
|---|---|---|---|---|---|
| P01 | <scenario> | <path> | <required> | <forbidden> | PASS/FAIL/BLOCKED |

## Judge Output Format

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
