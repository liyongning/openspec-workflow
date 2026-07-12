# Archive Judge Input

## Change

- Name: `<change-name>`
- Path: `openspec/changes/<change-name>`
- Requested transition: ARCHIVE

## Artifacts to review

- all current change artifacts
- `verify.md`
- sync evidence or no-sync reason
- legacy artifact scan results
- relevant `openspec/specs/*`
- relevant `openspec/system/*`

## Checks

- OpenSpec artifacts complete
- verification complete
- sync decision complete
- authoritative design conclusions preserved
- diagram source preserved when required
- no same-topic legacy formal artifacts remain active
- no old workflow wrapper remains when scope requires removal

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
