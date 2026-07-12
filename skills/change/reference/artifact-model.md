# Artifact Model

OpenSpec is the only authoritative artifact layer. This file defines where workflow knowledge lands.

## Core rule

Do not create parallel formal artifacts for the same change under `docs/superpowers/*`, `.claude/plans/*`, or equivalent legacy locations.

## Change artifact responsibilities

| Artifact | Responsibility | Not responsible for |
|---|---|---|
| `proposal.md` | why, what changes, impact, scope, non-goals, high-level success | detailed implementation sequence |
| `design.md` | change-time technical design, boundaries, diagrams/diagram decision, tradeoffs, acceptance strategy, sync impact | replacing proposal/plan/spec/system |
| `plan.md` | implementation strategy, files, task sequence, validation strategy | storing final evidence |
| `tasks.md` | checkable execution state | design narrative |
| `specs/*/spec.md` | behavior contract delta | implementation notes |
| `implementation.md` | actual changes, deviations, important implementation notes | final verification verdict |
| `review.md` | review findings, fixes, open risks | test log dump without analysis |
| `verify.md` | verification commands, pressure tests, evidence, final status | design decisions not verified |
| `.status.json` | minimal machine-readable workflow state | narrative or evidence |

## `design.md`

normal and large tracked changes MUST create `openspec/changes/<change>/design.md`.

`design.md` MUST cover:

- Technical Context
- Proposed Design
- Boundaries / Non-goals
- Diagram Decision
- Tradeoffs / Rejected Alternatives
- Acceptance Strategy
- System/Spec Sync Impact
- Open Questions or blocking unknowns

`design.md` MUST NOT:

- replace `proposal.md`
- replace `plan.md`
- replace `specs/*/spec.md`
- replace `openspec/system/*`
- become an all-in-one technical document

## Path-specific artifacts

### Pure Q&A

No OpenSpec change.

### Trivial fast path

Minimum:

- change dir
- `.status.json`
- `verify.md`

Optional:

- minimal `tasks.md`

Do not force full `proposal.md`, `plan.md`, or `design.md` unless classification upgrades to normal.

### Normal tracked change

Expected:

- `.status.json`
- `proposal.md`
- `design.md`
- `plan.md`
- `tasks.md`
- `specs/*/spec.md` when behavior contract changes
- `implementation.md`
- `review.md`
- `verify.md`

### Large tracked change

Same artifacts as normal, with stronger judge levels, more explicit diagrams, and possible subagent / delegated APPLY execution.

### Discovery / spike

Default artifacts:

- `research.md` or `spike.md`
- `decision.md`
- `verify.md`
- `.status.json`

Discovery/spike produces evidence and decisions, not final product implementation.

### Pure debug / standalone fix

No OpenSpec change unless behavior contract changes.

Required completion metadata should land according to project convention:

- external reference if present
- problem category
- root cause or fix summary
- verification evidence

## System artifacts

`openspec/system/*` stores stable long-term system facts:

- `README.md`: system map and reading path
- `business-design.md`: current business model and flows
- `technical-design.md`: current technical structure and flows
- `evolution.md`: system evolution and future direction
- `team-conventions.md`: collaboration conventions

Do not write temporary change rationale into system docs. Sync only stable conclusions after verification.

## Spec artifacts

`openspec/specs/*` stores current module/domain behavior. Sync only stable behavior contracts, not transient design exploration.

## Archive consolidation

Before archive, ensure:

- `design.md` conclusions are preserved.
- diagram source is preserved if authoritative.
- legacy same-topic artifacts outside OpenSpec are absorbed or removed.
- change docs no longer depend on legacy paths.
