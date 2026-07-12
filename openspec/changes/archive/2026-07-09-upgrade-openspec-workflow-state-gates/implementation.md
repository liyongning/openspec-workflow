# Implementation: upgrade openspec workflow state gates

## Summary

APPLY created the new project-local Claude Code plugin package:

```text
.claude/plugins/openspec-workflow/
  .claude-plugin/plugin.json
  README.md
  skills/change/SKILL.md
  skills/change/reference/*
  skills/change/templates/*
  agents/*
```

The old project-local skill at `.claude/skills/openspec-workflow/**` was removed after migration. No compatibility wrapper was kept.

The global user-managed skill at `/Users/liyongning/.claude/skills/openspec-workflow` was not modified.

## Implemented assets

### Plugin manifest

- `.claude/plugins/openspec-workflow/.claude-plugin/plugin.json`

Defines plugin name `openspec-workflow`, version, description, and author metadata.

### README

- `.claude/plugins/openspec-workflow/README.md`

Contains plugin usage, non-goals, artifact authority rule, and three Mermaid overview diagrams:

1. plugin panorama
2. full workflow / state gate lifecycle
3. OpenSpec + Superpowers integration model

### Primary skill

- `.claude/plugins/openspec-workflow/skills/change/SKILL.md`

Defines the low-friction workflow entrypoint `openspec-workflow:change` and routes requests across:

- path classification
- state gates
- system context
- artifact model
- Apply Readiness Gate
- Delegated Apply Mode
- fix path
- diagram and sync rules
- archive consolidation
- status receipts

### References

Created or migrated:

- `.claude/plugins/openspec-workflow/skills/change/reference/state-gates.md`
- `.claude/plugins/openspec-workflow/skills/change/reference/artifact-model.md`
- `.claude/plugins/openspec-workflow/skills/change/reference/fix-path.md`
- `.claude/plugins/openspec-workflow/skills/change/reference/delegation.md`
- `.claude/plugins/openspec-workflow/skills/change/reference/diagram-rules.md`
- `.claude/plugins/openspec-workflow/skills/change/reference/archive-consolidation.md`
- `.claude/plugins/openspec-workflow/skills/change/reference/bootstrap.md`

These references keep detailed rules out of the top-level skill while preserving stable behavior.

### Templates

Created change templates:

- `.claude/plugins/openspec-workflow/skills/change/templates/change/design-template.md`
- `.claude/plugins/openspec-workflow/skills/change/templates/change/acceptance-matrix-template.md`
- `.claude/plugins/openspec-workflow/skills/change/templates/change/apply-readiness-template.md`

Created judge input templates:

- `.claude/plugins/openspec-workflow/skills/change/templates/judge/apply-readiness-input-template.md`
- `.claude/plugins/openspec-workflow/skills/change/templates/judge/verification-input-template.md`
- `.claude/plugins/openspec-workflow/skills/change/templates/judge/archive-input-template.md`
- `.claude/plugins/openspec-workflow/skills/change/templates/judge/task-checkoff-input-template.md`

Created delegation templates:

- `.claude/plugins/openspec-workflow/skills/change/templates/delegation/task-worker-handoff-template.md`
- `.claude/plugins/openspec-workflow/skills/change/templates/delegation/task-worker-result-template.md`

Migrated system templates:

- `.claude/plugins/openspec-workflow/skills/change/templates/system/README-template.md`
- `.claude/plugins/openspec-workflow/skills/change/templates/system/business-design-template.md`
- `.claude/plugins/openspec-workflow/skills/change/templates/system/technical-design-template.md`
- `.claude/plugins/openspec-workflow/skills/change/templates/system/evolution-template.md`
- `.claude/plugins/openspec-workflow/skills/change/templates/system/team-conventions-template.md`

`team-conventions-template.md` was migrated in addition to the original four planned templates because the legacy skill had it and the new system README template references `team-conventions.md` as part of the minimum system asset set.

### Judge agents

Created plugin-local read-only judge agents:

- `.claude/plugins/openspec-workflow/agents/openspec-apply-readiness-judge.md`
- `.claude/plugins/openspec-workflow/agents/openspec-verification-judge.md`
- `.claude/plugins/openspec-workflow/agents/openspec-archive-judge.md`
- `.claude/plugins/openspec-workflow/agents/openspec-task-checkoff-judge.md`

Each agent has stable frontmatter with:

- `name`
- `description`
- `tools: ["Read", "Grep", "Glob"]`
- `model: inherit`

Each agent is explicitly read-only and forbidden to edit files, update tasks, or write gate verdicts.

## Legacy project skill removal

Removed:

- `.claude/skills/openspec-workflow/SKILL.md`
- `.claude/skills/openspec-workflow/reference/*`
- `.claude/skills/openspec-workflow/templates/system/*`

Verification command run during APPLY:

```bash
test ! -e /Users/liyongning/Projects/studyspace/ai-develop-process/.claude/skills/openspec-workflow && printf 'removed\n'
```

Result:

```text
removed
```

## Delegated Apply Mode implementation

The plugin now documents Direct Apply Mode and optional Delegated Apply Mode.

Delegation remains provider-agnostic and task-level only:

```text
Host writes task handoff
→ Worker executes bounded task
→ Worker returns result
→ Host reviews diff/evidence
→ Task Checkoff Gate decides completion
```

Worker output is not completion proof. Host review and Task Checkoff Gate remain required.

## Scope boundaries preserved

This implementation did not add:

- hooks or runtime enforcement
- MCP integration
- external bug system integration
- concrete provider adapter for Codex or other workers
- automatic external agent execution
- global skill modification
- project-local compatibility wrapper

No formal artifacts were written under `docs/superpowers/*` or `.claude/plans/*`.

## Next phase

Proceed to REVIEW.

Required review focus:

- plugin package structure
- README diagrams
- `openspec-workflow:change` entry behavior
- judge agent frontmatter and read-only constraints
- Delegated Apply Mode boundaries
- legacy project skill removal
- consistency with acceptance matrix
