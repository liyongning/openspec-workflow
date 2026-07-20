# Phase / Task Result

## Context metadata

- Change: `<change-name>`
- Phase or task: `<phase-or-task>`
- Owner / provider: `<owner>`
- Originating handoff revision: `sha256:<digest> | N/A`

## Canonical result payload

- `status`: completed | partial | blocked | failed
- `input_revision`: `sha256:<digest>`
- `result_revision`: `sha256:<digest>`
- `files_changed` (exhaustive):
  - `<repo-relative exact path>`
  - or `[]` when no file changed
- `outputs`:
  - `<path or result summary>`
- `evidence_refs`:
  - `<path / command / result>`
- `handoff_deviations`:
  - none, or `<deviation from input/handoff and reason>`
- `findings_or_blockers`:
  - none, or `<finding/blocker>`
- `remaining_unknowns`:
  - none, or `<unknown>`
- `scope_change_request`:
  - none, or `<requested scope/non-goal/normative acceptance change and reason>`
- `safe_resume_point`:
  - `<last durable point and exact next safe action>`

`files_changed` is the exhaustive changed-file list, not a sample or summary. `result_revision` is the SHA-256 hash of the canonical payload above excluding `result_revision`, serialized as sorted-key compact UTF-8 JSON.

This result is not a Gate verdict. Bridge routes it; Judge/Checker accepts against frozen contract; Committer writes outer state.
