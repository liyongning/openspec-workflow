# Apply Readiness: <change-name>

## Frozen review input

- Review mode: independent | multi_critic
- Dependency manifest digest: `sha256:<digest>`
- Scope authority: `<user or explicit delegate>`

### independent

- Round ID: `N/A`
- Expected Critic set: `N/A`
- Critic terminal results/provenance: `N/A`
- Coverage decision: `N/A`
- Frozen snapshot inspected directly: `<paths/revisions>`

### multi_critic

Canonical Critic terminal status enum: `completed | failed | timed_out | excluded | blocked_input`.

- Round ID: `<id>`
- Expected frozen Critic set: `<list>`
- Coverage decision: sufficient | insufficient — `<reason>`

## Gate dependencies

- proposal scope/non-goals
- design
- delta spec normative acceptance
- plan
- task contract revision
- validation/diagram evidence

This file is Gate output, not a PASS prerequisite input.

## Multi-Critic terminal summary

Use only when `Review mode: multi_critic`; otherwise record `N/A`.

| Expected Critic/lens | Revision | Terminal status | Provenance/result |
|---|---|---|---|
| `<critic>` | `sha256:<digest>` | completed \| failed \| timed_out \| excluded \| blocked_input | `<path/identity>` |

Every expected Critic has exactly one terminal row. `blocked_input` is terminal; the Judge decides coverage sufficiency.

## Finding dispositions

| ID | Candidate/direct evidence | Disposition | Blocking | Reason |
|---|---|---|---|---|
| `<id>` | `<path>` | contract/internal/improvement/scope/stale | yes/no | `<reason>` |

## Remediation set

- `<minimal accepted blocker or none>`

## Judge verdict

- Judge identity: `<agent/model/check identity>`
- Issued at: `<ISO-8601 timestamp>`
- Review mode: independent | multi_critic
- Input revision: `sha256:<digest>`
- Verdict: PASS | FAIL | BLOCKED | STALE
- Evidence checked: `<paths/commands>`

<!-- machine_record: {"evidence_refs":["<path-or-command>"],"input_revision":"sha256:<digest>","issued_at":"<ISO-8601>","judge_identity":"<identity>","review_mode":"independent|multi_critic","verdict":"PASS|FAIL|BLOCKED|STALE"} -->

## Committer record

- Complete Judge payload recorded unchanged: yes | no
- Verdict artifact: `apply-readiness.md`
- `.status.json` updated after PASS: yes | no

Committer must never edit the Judge identity, issued-at timestamp, evidence, disposition, remediation or verdict payload, and must never convert FAIL/BLOCKED/STALE to PASS.
