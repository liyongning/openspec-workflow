# Bootstrap and Dependency Readiness

Use this reference only when a repository needs OpenSpec setup, system baseline repair, plugin installation guidance, or dependency readiness handling.

## Minimum OpenSpec structure

```text
openspec/
├── specs/
├── changes/
│   └── archive/
├── system/
└── schemas/
```

## Minimum system layer

```text
openspec/system/
├── README.md
├── business-design.md
├── technical-design.md
├── evolution.md
└── team-conventions.md
```

Templates live in `templates/system/*`.

## Template vs instance

### Template

Distributed with plugin:

- directory skeleton guidance
- system file templates
- diagram expectations
- workflow onboarding rules

### Instance

Stored in a concrete repository:

- `openspec/system/*`: system-level current facts
- `openspec/specs/*`: module/domain current specs
- `openspec/changes/*`: tracked change workspaces

Do not treat repository instance files as new plugin templates.

## New repository onboarding

1. Create `openspec/system/`, `openspec/specs/`, `openspec/changes/`, `openspec/schemas/`.
2. Instantiate system files from `templates/system/*`.
3. Add minimum diagrams required by `reference/diagram-rules.md`.
4. Complete the system baseline before the first normal or large tracked change; trivial fast path may proceed with its minimal shell when system context is not required.

## Existing repository onboarding

1. Create or repair `openspec/system/README.md` and minimum system map.
2. Add summary versions of `business-design.md` and `technical-design.md`.
3. Add `evolution.md` and `team-conventions.md` if collaboration/history matters.
4. From that point, route new work through `openspec-workflow:change`.
5. Sync stable conclusions back to specs/system at change completion.

## Normal / large change bootstrap artifact

For normal and large tracked changes, create `openspec/changes/<change>/design.md` from `templates/change/design-template.md` before Apply Readiness can pass.

`design.md` must record technical approach, boundary/impact, diagram decision, acceptance strategy, and system/spec sync impact.

Trivial fast path and pure debug path are exempt unless the work grows into a normal tracked change.

## Dependency readiness

When dependency or plugin asset is missing, do not silently install or modify global paths.

Report first:

```text
Missing: <dependency or asset>
Why needed: <reason>
Preparation: <commands / paths>
Impact: <what changes>
Authorization needed: yes
```

Wait for user authorization before:

- installing tools
- modifying global directories
- changing plugin assets outside current change target
- running commands with external side effects

## Skill activation receipt

When handling tracked workflow action, emit concise receipt:

```text
Current gate: <gate>
Verdict: PASS | FAIL | BLOCKED | IN_PROGRESS
Why: <one-line reason>
Next: <next action>
Artifacts: <paths>
```

This receipt is communication only; it does not replace OpenSpec artifacts or judge verdicts.

## Plugin install/use guidance

Standalone plugin source package shape. The repository root is the plugin root; marketplace distribution may be maintained by a separate catalog repository:

```text
openspec-workflow/
  .claude-plugin/plugin.json
  README.md
  skills/change/SKILL.md
  skills/change/reference/*
  skills/change/templates/*
  agents/*
```

Invocation name:

```text
openspec-workflow:change
```

## Baseline repair rule

If normal/large work begins but system baseline is missing/stale, bootstrap/repair system baseline first. Do not proceed into APPLY with missing system context.
