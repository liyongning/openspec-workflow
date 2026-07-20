# Task Checkoff Judge Input

## Task contract and handoff

- Change: `<change-name>`
- Task key / text: `<task>`
- Task contract revision: `sha256:<digest>`
- Originating handoff revision: `sha256:<digest>`
- Producer/Worker identity: `<identity>`
- Proposed checkbox writer: `<different Committer or deterministic mechanism>`

Exact allowed paths:

- `<repo-relative exact path>`

Exact forbidden paths:

- `<repo-relative exact path>`
- any path not listed as allowed

## Canonical result consumed

- `status`: completed | partial | blocked | failed
- `input_revision`: `sha256:<digest>`
- `result_revision`: `sha256:<digest>`
- exhaustive `files_changed`: `<complete path list or []>`
- `outputs`: `<result refs>`
- `evidence_refs`: `<paths/commands/results>`
- `handoff_deviations`: `<none or deviations>`
- `findings_or_blockers`: `<none or findings>`
- `remaining_unknowns`: `<none or unknowns>`
- `scope_change_request`: `<none or request>`
- `safe_resume_point`: `<durable point and next action>`

`result_revision` hashes the canonical result payload excluding `result_revision`, serialized as sorted-key compact UTF-8 JSON. `files_changed` is exhaustive.

## Checks

- original outcome/acceptance met;
- originating handoff, input, result and evidence revisions current;
- Worker completed is not automatic PASS;
- every changed file is allowed and no forbidden path changed;
- no hidden remaining work;
- implementer is not checkbox writer;
- status-only write preserves task contract revision.

Mixed revisions require `STALE` and a focused result/evidence refresh.

## Output required

```markdown
Gate: Task Checkoff
Judge identity: <agent/model/check identity>
Issued at: <ISO-8601 timestamp>
Task contract revision: sha256:<digest>
Originating handoff revision: sha256:<digest>
Result revision: sha256:<digest>
Verdict: PASS | FAIL | BLOCKED | STALE

Evidence checked:
- <exhaustive files_changed and paths/commands>

Findings:
- <issue or none>

Required remediation:
- <action or none>

Authorized state write:
- writer: <non-implementer/deterministic>
- contract revision unchanged: yes | no
```

Committer persists the complete Judge payload unchanged and writes the checkbox only after PASS.
