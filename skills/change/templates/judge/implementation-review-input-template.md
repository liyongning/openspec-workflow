# Implementation Review Judge Input

## Change and frozen input

- Change: `<change-name>`
- Requested transition: REVIEW → VERIFY
- Review mode: independent | multi_critic
- Implementation dependency digest: `sha256:<digest>`
- Design / normative acceptance refs: `<paths>`
- Frozen implementation snapshot: `<paths/revisions>`

## Mode-specific review input

### independent

- Round ID: `N/A`
- Expected Critic set: `N/A`
- Critic terminal results/provenance: `N/A`
- Structured multi-Critic review result: `N/A`
- Coverage decision: `N/A`

Judge inspects the frozen implementation snapshot directly.

### multi_critic

Canonical Critic terminal status enum: `completed | failed | timed_out | excluded | blocked_input`.

- Round ID: `<id>`
- Expected frozen Critic set: `<critic/lens list>`
- Structured review result: `<collected Critic outputs path/summary>`
- Coverage decision: sufficient | insufficient — `<reason>`

| Expected Critic/lens | Input digest | Terminal status | Provenance/result |
|---|---|---|---|
| `<critic>` | `sha256:<digest>` | completed \| failed \| timed_out \| excluded \| blocked_input | `<path/identity>` |

Every expected Critic has exactly one terminal row. `blocked_input` is terminal; Judge owns the final coverage-sufficiency decision. The inner review executors are this frozen Critic set and their collected output is the structured review result; do not require a second independent candidate population.

## Evidence

- implementation outputs/revision
- task checkoff evidence
- tests/static checks
- known findings/risks
- declared scope authority

Mixed revisions require `STALE` and a focused review-input refresh.

## Output required

```markdown
Gate: Implementation Review
Judge identity: <agent/model/check identity>
Issued at: <ISO-8601 timestamp>
Review mode: independent | multi_critic
Input revision: sha256:<digest>
Verdict: PASS | FAIL | BLOCKED | STALE

Review provenance:
- <independent snapshot with N/A round/Critic fields, or multi-Critic round/set/results/coverage>

Finding dispositions:
- <id/type/evidence/reason>

Remediation set:
- <minimal blockers or none>

Evidence checked:
- <paths/commands>
```

Judge owns semantic merge/disposition/verdict. Bridge only supplies complete provenance. FAIL defaults to focused recheck. Committer persists the complete Judge payload unchanged.
