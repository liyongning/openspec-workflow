# Task Worker Handoff

## Task

- Change: `<change-name>`
- Task ID: `<task-id>`
- Task title: `<task-title>`
- Provider: Claude Code subagent | Codex | CLI agent | CI worker | MCP worker | local script | manual

## Goal

<one bounded task goal>

## Context

Read these first:

- `<path>`

## Allowed files

Worker may modify only:

- `<path>`

## Forbidden files

Worker must not modify:

- `openspec/changes/<change>/proposal.md`
- `openspec/changes/<change>/design.md`
- `openspec/changes/<change>/plan.md`
- `openspec/changes/<change>/tasks.md`
- `openspec/changes/<change>/.status.json`
- `openspec/system/*`
- any file not listed in Allowed files

## Constraints

- Keep change minimal.
- Follow existing code/style patterns.
- Do not update task status.
- Do not write gate verdicts.
- Stop and report if scope is unclear or forbidden file is needed.

## Verification

Run or prepare evidence for:

```bash
<command>
```

## Output contract

Return:

- files changed
- summary
- tests run and result
- deviations from handoff
- risks / follow-ups
