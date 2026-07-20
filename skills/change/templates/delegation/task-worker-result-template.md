# Outcome Task Worker Result

## Context metadata

- Change: `<change-name>`
- Task key / text: `<task>`
- Worker / provider: `<worker>`
- Originating handoff revision: `sha256:<digest>`

## Canonical result payload

- `status`: completed | partial | blocked | failed
- `input_revision`: `sha256:<digest>`
- `result_revision`: `sha256:<digest>`
- `files_changed` (exhaustive):
  - `<repo-relative exact path>` — `<summary>`
  - or `[]` when no file changed
- `outputs`:
  - `<path or result summary>`
- `evidence_refs`:
  - command: `<command>`
  - result: `<result summary>`
- `handoff_deviations`:
  - none, or `<deviation and reason>`
- `findings_or_blockers`:
  - none, or `<finding/blocker>`
- `remaining_unknowns`:
  - none, or `<unknown>`
- `scope_change_request`:
  - none, or `<request>`
- `safe_resume_point`:
  - `<last durable point and exact next safe action>`

`files_changed` is the exhaustive changed-file list and is checked against the handoff's exact allowed and forbidden paths. `result_revision` is the SHA-256 hash of the canonical payload above excluding `result_revision`, serialized as sorted-key compact UTF-8 JSON.

Human-readable compatibility labels map without changing the canonical keys: Input revision → `input_revision`; Outputs → `outputs`; Evidence references → `evidence_refs`; Findings / blockers → `findings_or_blockers`; Remaining unknowns → `remaining_unknowns`; Scope-change request → `scope_change_request`.

## Outer acceptance required

This result is not task PASS. Host routes it; Checker/Judge or Mechanical Judge consumes the originating handoff revision, `result_revision`, exhaustive `files_changed` and evidence against the original task contract. A non-implementer Committer/deterministic mechanism writes checkbox only after PASS.
