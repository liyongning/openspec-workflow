# Diagram Rules

Diagrams are formal specification source when a change needs them. Mermaid source is authoritative by default.

## Diagram Decision

normal and large changes MUST record a Diagram Decision in `design.md`:

```text
Diagram Decision:
- needed: yes | no
- reason: <why>
- diagram types: <flowchart / sequenceDiagram / stateDiagram-v2 / ...>
- authoritative source: <path / section>
```

Field presence, declared source existence and Mermaid-source preservation are Mechanical checks. A semantic Judge is needed only when diagram sufficiency for a high-risk boundary is genuinely ambiguous. Diagram checks must not start a new open-ended design review.

## When diagrams are required

Diagrams are required when any condition applies:

- structure crosses modules, systems, services, or plugin components
- dependency boundaries are central to the change
- multiple roles collaborate
- operation order is important
- state transitions exist
- error, compensation, rollback, or fallback branches matter
- user understanding would materially improve with visual structure

## Minimum standard

When diagrams are required, include at least:

- one structure diagram
- one flow, state, or sequence diagram

Small changes may use a single diagram only if `design.md` records why that covers the need.

## Preferred source

- Mermaid is default authoritative source.
- PlantUML is allowed only when Mermaid is materially worse for the concept.
- Rendered images are display copies, not authority.

## Mermaid type mapping

| Type | Use |
|---|---|
| `flowchart` | structure, modules, total process, evolution path |
| `sequenceDiagram` | role / module / agent interaction over time |
| `stateDiagram-v2` | state transitions and gates |
| `journey` | user or role experience path |
| `classDiagram` | abstract object model when useful |
| `erDiagram` | data relationships when important |

## Required captions

Every formal diagram should state:

- what question it answers
- what it intentionally does not expand

## System layer minimum diagrams

- `system/README.md`: one system map (`flowchart`)
- `business-design.md`: one main business flow (`flowchart` or `sequenceDiagram`)
- `technical-design.md`: one structure diagram + one technical flow diagram
- `evolution.md`: one evolution path diagram
- `team-conventions.md`: optional unless collaboration flow is complex

## Archive rule

Before archive, ensure authoritative diagram source is preserved in OpenSpec artifacts and no same-topic legacy diagram remains as the only source.
