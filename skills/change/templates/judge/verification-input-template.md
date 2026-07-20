# Verification Judge Input

## Change and revision

- Name: `<change-name>`
- Requested transition: VERIFY → SYNC
- Review mode: independent | multi_critic
- Dependency manifest digest: `sha256:<digest>`
- Implementation revision: `sha256:<digest>`
- Structured verification result: `<path/summary>`

## Mode-specific review input

### independent

- Round ID: `N/A`
- Expected Critic set: `N/A`
- Critic terminal results/provenance: `N/A`
- Coverage decision: `N/A`
- Frozen verification snapshot: `<paths/revisions>`

Judge inspects the frozen verification snapshot and evidence directly.

### multi_critic

Canonical Critic terminal status enum: `completed | failed | timed_out | excluded | blocked_input`.

- Round ID: `<id>`
- Expected frozen Critic set: `<critic/lens list>`
- Coverage decision: sufficient | insufficient — `<reason>`

| Expected Critic/lens | Input digest | Terminal status | Provenance/result |
|---|---|---|---|
| `<critic>` | `sha256:<digest>` | completed \| failed \| timed_out \| excluded \| blocked_input | `<path/identity>` |

Every expected Critic has exactly one terminal row. `blocked_input` is terminal; Judge owns the final coverage-sufficiency decision. The collected outputs form the structured verification result.

## Authorities and evidence

- delta spec normative acceptance
- `implementation.md`
- current task/review verdict references
- `verify.md` evidence section
- expected paths and forbidden behaviors

## Checks

- result/evidence matches manifest;
- required commands actually ran;
- acceptance and forbidden behaviors covered;
- failures absent or explicitly authorized;
- known risks resolved;
- no stale task/review evidence;
- multi-Critic result includes every expected terminal result/provenance and sufficient coverage.

Gate consumes current verification result. Mixed revisions require `STALE`; missing/stale evidence requests affected execution only, not a default full-suite rerun or broad Implementation Review.

## Output required

```markdown
Gate: Verification
Judge identity: <agent/model/check identity>
Issued at: <ISO-8601 timestamp>
Review mode: independent | multi_critic
Input revision: sha256:<digest>
Verdict: PASS | FAIL | BLOCKED | STALE

Review provenance:
- <independent snapshot with N/A round/Critic fields, or multi-Critic round/set/results/coverage>

Coverage:
- <acceptance → evidence>

Findings:
- <issue or none>

Required evidence/remediation:
- <focused action or none>

Evidence checked:
- <paths/commands>
```

Committer persists the complete Judge payload unchanged.
