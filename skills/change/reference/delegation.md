# Delegated Apply Mode

Delegated Apply Mode is an optional APPLY execution strategy. It delegates one bounded task to a worker while the host keeps workflow authority.

## Modes

### Direct Apply Mode

Host agent performs task directly.

### Delegated Apply Mode

```text
Host writes task handoff
→ Worker executes bounded task
→ Worker returns result
→ Host reviews diff/evidence
→ Task Checkoff Gate decides completion
```

## Worker providers

Examples:

- Claude Code subagent
- Codex
- other CLI agent
- CI job
- MCP worker
- local script
- manual worker

Provider examples are not built-in adapters. This plugin defines protocol only.

## Host responsibilities

Host MUST:

- choose whether delegation is appropriate
- define one bounded task
- define allowed files
- define forbidden files
- define tests/verification requirements
- explain permissions and external effects when needed
- review worker output
- run or verify required checks
- apply Task Checkoff Gate before marking task done

## Worker responsibilities

Worker MAY:

- modify allowed implementation/test files
- run allowed verification commands
- return diff summary and evidence

Worker MUST NOT:

- update `tasks.md`
- update `.status.json`
- update archive state
- write gate verdicts
- become artifact authority
- modify `proposal.md`, `design.md`, `plan.md`, `specs/*/spec.md`, or `openspec/system/*` unless handoff explicitly authorizes it and host later reviews it

## Handoff required fields

Use `templates/delegation/task-worker-handoff-template.md`.

Required:

- task id / title
- goal
- context files
- allowed files
- forbidden files
- implementation constraints
- tests / verification commands
- output contract
- timeout / stop conditions
- provider-specific invocation notes, if any

## Result required fields

Use `templates/delegation/task-worker-result-template.md`.

Required:

- task id
- worker/provider
- files changed
- summary
- tests run
- result status
- known risks
- handoff deviations
- follow-up requested

## Task Checkoff after delegation

Worker result is not completion proof.

Task can be checked only after host confirms:

- diff matches handoff
- forbidden files untouched
- required tests pass or failure is accepted with reason
- evidence is sufficient
- remaining work absent or tracked
- high-risk task has judge verdict if needed

## REVIEW / VERIFY boundary

This version defines APPLY task-level delegation only.

REVIEW / VERIFY worker support remains future extension or read-only assistance. Workers must not replace judge agents and must not write gate verdicts.

## External provider boundary

Automatic Codex/MCP/HTTP/CI execution requires a separate provider adapter, permissions model, sandbox policy, and user authorization. This plugin does not implement those adapters.
