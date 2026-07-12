# Archive Consolidation

Archive only after OpenSpec contains all authoritative conclusions and no parallel formal artifact remains active.

## Goal

Ensure a tracked change can be understood from OpenSpec alone after archive.

## Search targets

Search same-topic artifacts outside current OpenSpec change:

- `docs/superpowers/specs/*`
- `docs/superpowers/plans/*`
- `.claude/plans/*`
- legacy design / plan / review / verify files outside `openspec/`
- rendered diagrams whose source is outside OpenSpec
- old project-local workflow assets when the change owns their migration

## Consolidation checklist

1. Find same-topic legacy artifacts.
2. Identify whether any legacy artifact contains unique authoritative information.
3. Move authoritative conclusions into OpenSpec:
   - `proposal.md`
   - `design.md`
   - `plan.md`
   - `tasks.md`
   - `implementation.md`
   - `review.md`
   - `verify.md`
   - `specs/*/spec.md`
   - `openspec/system/*`
4. Confirm current change no longer references legacy paths.
5. Delete or archive legacy duplicates only after absorption.
6. Run Archive Gate / Archive Judge.

## `design.md` consolidation

Before archive, confirm:

- technical decisions are preserved in `design.md`
- diagram decisions and authoritative sources are preserved
- tradeoffs/rejected alternatives needed for future maintenance are preserved
- sync impact/no-sync reason is recorded

## Plugin/workflow consolidation

For changes that migrate workflow assets:

- new plugin package must contain README, skill, references, templates, and judge agents
- legacy project-local skill or wrapper must be removed when approved scope/design requires removal
- any intentionally retained wrapper must be explicitly non-authoritative, documented, and verified not to create parallel workflow authority
- global user-managed skills are not modified unless explicitly authorized

## Hard rules

- Active duplicate is workflow bug, not compatibility.
- Archive is blocked if legacy artifact contains the only copy of an authoritative conclusion.
- Archive is blocked if `verify.md` or sync evidence is incomplete.
- Archive is blocked if current docs still depend on legacy paths.

## Output

Archive readiness evidence should state:

```text
Legacy artifacts checked: <paths/patterns>
Absorbed into OpenSpec: <yes/no + paths>
Deleted or retained: <paths + reason>
Remaining blockers: <none or list>
Archive Judge verdict: PASS | FAIL | BLOCKED
```
