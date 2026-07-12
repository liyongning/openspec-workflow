# Task Checkoff Judge Input

## Task

- Change: `<change-name>`
- Task ID / text: `<task>`
- Risk level: low | high
- Requested action: mark complete

## Evidence to review

- task definition
- changed files/artifacts
- implementation summary
- tests / verification output
- worker handoff/result if delegated
- remaining work notes

## Checks

- task scope satisfied
- changed files match allowed scope
- verification evidence sufficient
- no forbidden artifacts modified
- no untracked remaining work hidden
- delegated worker result reviewed by host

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
