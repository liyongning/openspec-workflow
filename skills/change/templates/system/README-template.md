# OpenSpec System Assets

`openspec/system/` stores long-term system assets: what the system currently is, why it is shaped this way, and how it evolves.

## Current Positioning

- What is this system?
- What shared context should humans and AI get from system assets?

## Current Boundary

system layer owns:

- system entry and navigation
- overall business design
- overall technical design
- evolution summary
- team collaboration conventions

system layer does not own:

- one change's implementation plan
- module/domain-level detailed specs
- code-level implementation notes

## System Map

```mermaid
flowchart TB
    U[Intent / Change Request]
    SYS[openspec/system]
    SPEC[openspec/specs]
    CHG[openspec/changes]
    WF[openspec-workflow:change]
    EXEC[Implementation / Tests / Deliverables]

    U --> WF
    SYS --> WF
    SPEC --> WF
    WF --> CHG
    CHG --> SPEC
    CHG --> SYS
    CHG --> EXEC
```

**This diagram answers:** how system, specs, changes, workflow, and execution relate.

**This diagram does not expand:** phase-level commands or code implementation details.

## Reading Path

1. `README.md`
2. `team-conventions.md`
3. `business-design.md`
4. `technical-design.md`
5. `evolution.md`

## Asset Index

- `team-conventions.md`
- `business-design.md`
- `technical-design.md`
- `evolution.md`
- `../specs/README.md`

## Diagram Requirements

- `README.md`: one system map
- `business-design.md`: one main business flow
- `technical-design.md`: one technical structure diagram and one technical flow diagram
- `evolution.md`: one evolution path diagram
- `team-conventions.md`: text by default; add diagram if collaboration flow is complex

All formal diagrams default to Mermaid source.

## Maintenance Rule

If a change affects module boundaries, main flows, critical sequences, collaboration conventions, or evolution stage, evaluate `openspec/system/` updates during SYNC.
