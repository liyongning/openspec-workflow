# Apply Readiness Judge Input

## Change and frozen input

- Name: `<change-name>`
- Path: `openspec/changes/<change-name>`
- Scale/risk: `<normal | large | high-risk>`
- Requested transition: PROPOSE → APPLY
- Review mode: independent | multi_critic
- Dependency manifest digest: `sha256:<digest>`

## Mode-specific review input

### independent

- Round ID: `N/A`
- Expected Critic set: `N/A`
- Critic terminal results/provenance: `N/A`
- Coverage decision: `N/A`
- Frozen snapshot for direct Judge inspection: `<paths/revisions>`

### multi_critic

Canonical Critic terminal status enum: `completed | failed | timed_out | excluded | blocked_input`.

- Round ID: `<id>`
- Expected frozen Critic set: `<critic/lens list>`
- Coverage decision: sufficient | insufficient — `<reason>`

| Expected Critic/lens | Input digest | Terminal status | Result/provenance |
|---|---|---|---|
| `<critic>` | `sha256:<digest>` | completed \| failed \| timed_out \| excluded \| blocked_input | `<path/identity/summary>` |

Every expected Critic has exactly one terminal row. `blocked_input` is terminal; Judge owns the final coverage-sufficiency decision.

## Gate dependencies

- proposal scope/non-goals
- `design.md`
- delta spec requirements/scenarios as normative acceptance
- `plan.md`
- `task_contract_revision`
- validation/diagram evidence

`apply-readiness.md` is NOT an input. Acceptance matrix, if present, is a derived coverage view.

## Checks

- all evidence matches the dependency manifest digest;
- independent mode inspects the frozen snapshot directly;
- multi-Critic mode includes round ID, expected set, every terminal result/provenance and coverage decision;
- goal/scope/non-goals clear;
- design/authority/recovery choices closed;
- normative acceptance measurable;
- plan/tasks implement same contract;
- Diagram Decision and Sync Impact exist;
- blockers/unknowns closed;
- validation current.

Mixed revisions require `STALE` and a focused input refresh.

## Output required

```markdown
Gate: Apply Readiness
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

Committer persists the complete Judge payload unchanged.
