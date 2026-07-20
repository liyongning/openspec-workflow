# Archive Escalation Judge Input

Use only after Mechanical closure is PASS, archive-structure evidence exists, and semantic ambiguity remains.

## Invocation state

- Semantic escalation: invoked
- Mechanical closure verdict: PASS
- Archive-structure evidence: `<path/result>`

If there is no semantic ambiguity, record `Semantic escalation: not_invoked` in Mechanical closure and do not create an Archive Judge verdict. `N/A` is not a verdict.

If internal mechanical evidence, Mechanical closure PASS, or archive-structure evidence is missing, do not invoke Archive Judge. Route focused mechanical execution and record FAIL, not BLOCKED.

## Change

- Name: `<change-name>`
- Requested transition: ARCHIVE → DONE
- Dependency manifest digest: `sha256:<digest>`
- Exact ambiguity: `<question>`

## Mechanical evidence

- artifact completeness result
- current Verification/Sync verdict refs
- legacy/duplicate scan
- consolidation result
- diagram source preservation
- archive structure result

## Checks

- every mechanical result matches the dependency manifest digest;
- unabsorbed authority absent;
- ownership/retention compatible with scope;
- accepted risk authorized;
- no legacy dependency remains.

Mixed revisions require `STALE` and a focused mechanical-evidence refresh. `BLOCKED` is reserved for an external authority or dependency that prevents semantic adjudication.

## Output required

```markdown
Gate: Archive escalation
Judge identity: <agent/model/check identity>
Issued at: <ISO-8601 timestamp>
Semantic escalation: invoked
Input revision: sha256:<digest>
Verdict: PASS | FAIL | BLOCKED | STALE

Ambiguity adjudicated:
- <decision>

Required closure action:
- <focused action or none>

Evidence checked:
- <paths/results, including Mechanical closure PASS and archive structure>
```

Committer persists the complete Judge payload unchanged and archives only after PASS.
