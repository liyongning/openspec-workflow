# Sync: upgrade openspec workflow state gates

## Sync Verdict

Verdict: PASS

Reason: workflow governance changes do not belong in proto-gen product specs, but current repository collaboration assets needed a focused sync from old project-local skill references to the new plugin package and gate-governed workflow.

## Sync decisions

### Product specs

Decision: no sync.

Reason: this change upgrades repository workflow governance and Claude Code plugin packaging. It does not change proto-gen product behavior, CLI behavior, registry contracts, generated output contracts, or runtime integration contracts.

No changes made to:

- `openspec/specs/README.md`
- `openspec/specs/cross-end-contract-platform.md`

### System README

Decision: synced.

Updated:

- `openspec/system/README.md`

Change:

- Replaced old maintenance reference from `../../.claude/skills/openspec-workflow/SKILL.md` to:
  - `../../.claude/plugins/openspec-workflow/README.md`
  - `../../.claude/plugins/openspec-workflow/skills/change/SKILL.md`

Reason: project-local skill was removed and new project-local authority package is `.claude/plugins/openspec-workflow`.

### Team conventions

Decision: synced.

Updated:

- `openspec/system/team-conventions.md`

Changes:

- Changed distribution wording from `openspec-workflow` skill to `openspec-workflow` plugin.
- Added entrypoint `openspec-workflow:change`.
- Updated AI responsibilities to include normal/large `design.md`, `implementation.md`, gates, and evidence.
- Added state gate conventions:
  - Apply Readiness Gate before APPLY
  - Implementation Review Gate before VERIFY
  - Task Checkoff Gate for high-risk or delegated tasks
  - Verification / Archive independent Judge verdicts
  - Producer cannot single-handedly pass high-risk gates

Reason: this repository uses the workflow to maintain proto-gen; repository-level collaboration convention must reflect plugin packaging and gate-governed execution.

## Stale-reference scan

Command:

```bash
rg -n '\.claude/skills/openspec-workflow|openspec-workflow` skill|workflow skill' openspec/system .claude/plugins/openspec-workflow openspec/changes/upgrade-openspec-workflow-state-gates
```

Result summary:

- No stale old project-skill references remain in `openspec/system/*`.
- Remaining `.claude/skills/openspec-workflow` references are inside this change's own proposal/design/plan/review/verify evidence, where they intentionally document old workflow authority or legacy removal.

## No-sync boundaries

This SYNC intentionally did not add workflow governance to proto-gen product specs because that would mix repository process rules with proto-gen product behavior.

## Sync Judge

Independent Sync Gate judge returned:

```text
Verdict: PASS

Findings:
- None.

Required fixes before PASS:
- None.
```

Judge evidence confirmed:

- `sync.md` correctly records no product spec sync.
- `design.md` states workflow governance should not become proto-gen product capability spec.
- `openspec/system/README.md` points to plugin README and `skills/change/SKILL.md`.
- `openspec/system/team-conventions.md` contains repository collaboration/process conventions, not proto-gen product behavior.
- `openspec/specs` has no workflow governance/product pollution changes.
- `openspec/system/*` has no stale old project-local skill references.

## Decision

Sync Gate passes.

Next phase: ARCHIVE.
