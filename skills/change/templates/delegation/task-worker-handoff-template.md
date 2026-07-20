# Outcome Task Worker Handoff

## Task contract

- Change: `<change-name>`
- Task key / text: `<stable reference>`
- Outcome: `<independently acceptable result>`
- Input revision: `sha256:<digest>`
- Originating handoff revision: `sha256:<digest>`
- Outer acceptance references: `<delta scenarios / task acceptance>`
- Provider: Claude Code subagent | Codex | CLI agent | CI worker | MCP worker | local script | manual

The originating handoff revision binds this exact task input, scope and evidence contract. Do not silently replace it with a later handoff.

## Context

Read only what is needed:

- `<repo-relative exact path>`

## Allowed paths — exact and exhaustive

- `<repo-relative exact path>`

Do not use directory shorthand or globs as implicit permission. Any path not listed exactly is forbidden.

## Forbidden paths — exact

- `openspec/changes/<change>/proposal.md`
- `openspec/changes/<change>/design.md`
- `openspec/changes/<change>/plan.md`
- `openspec/changes/<change>/tasks.md`
- `openspec/changes/<change>/.status.json`
- `<each exact path under openspec/changes/<change>/specs/ that is forbidden>`
- `<each exact path under openspec/system/ that is forbidden>`
- any path not listed in Allowed paths

## Constraints and permissions

- Keep one owner for outer outcome.
- Internal plan/generate/review/repair/verify stays inside worker workflow.
- Do not write task status or Gate verdict.
- Do not accept scope/non-goal/normative acceptance changes.
- External effects allowed: `<none or explicit>`
- Stop and return blocked if a forbidden path or scope change is required.

## Verification / evidence

```bash
<command>
```

Required evidence:

- `<evidence>`

## Budget / stop conditions

- Timeout/budget: `<value or session policy>`
- Stop when: `<condition>`
- Do not repeat an action without new revision/evidence/hypothesis/method.

## Output contract

Return the originating handoff revision plus every canonical field from `templates/composition/phase-task-result-template.md`:

- `status`
- `input_revision`
- `result_revision`
- exhaustive `files_changed`
- `outputs`
- `evidence_refs`
- `handoff_deviations`
- `findings_or_blockers`
- `remaining_unknowns`
- `scope_change_request`
- `safe_resume_point`

`result_revision` hashes the canonical payload excluding `result_revision`, serialized as sorted-key compact UTF-8 JSON. `files_changed` must be exhaustive, including `[]` when no file changed.
