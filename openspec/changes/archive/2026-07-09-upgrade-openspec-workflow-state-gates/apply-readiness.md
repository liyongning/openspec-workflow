# Apply Readiness: upgrade openspec workflow state gates

## Current Verdict

Verdict: PASS

Reason: PROPOSE assets include plugin packaging, judge agents, optional Delegated Apply Mode, plugin README diagrams, bootstrap observability, and Implementation Review Gate. Latest multi-agent review gaps have been incorporated into artifacts, OpenSpec CLI validation passes, user approved the OpenSpec design/plan, and Apply Readiness can advance to APPLY.

This file records the Apply Readiness Gate for this change. It is now `PASS`; `.status.json` may move to APPLY after this verdict.

## Authority

Workflow authority for this change:

```text
/Users/liyongning/.claude/skills/openspec-workflow
```

Modification target:

```text
/Users/liyongning/Projects/studyspace/ai-develop-process/.claude/plugins/openspec-workflow
```

Legacy project skill:

```text
/Users/liyongning/Projects/studyspace/ai-develop-process/.claude/skills/openspec-workflow
```

Project-local target plugin must not govern this change. Legacy project skill must be migrated then removed during APPLY. User handles global legacy skill outside this change.

## Review Round 1

### Context-aware Claude Code subagent

Verdict: BLOCKED

Findings:

- Current change is large but had no `design.md`; self-bootstrap quality gap.
- Skill vs plugin decision was implicit, not explicit.
- Acceptance criteria were too qualitative.
- Scope needed clearer MVP boundary.

### Zero-context Claude Code subagent

Verdict: FAIL

Findings:

- `tasks.md` still had unchecked user review.
- Needed `design.md` or explicit self-exemption.
- Apply Readiness verdict artifact was missing.
- Acceptance criteria were not quantifiable.
- Critical delta spec `SHOULD` language weakened hard gates.

### Codex xhigh review

Verdict: FAIL

Findings:

- Direction was valid, but artifacts were not enough to judge execution quality.
- Earlier recommendation favored skill-first, before user clarified need to package skill + agents together.
- Need acceptance matrix, pressure tests, explicit sync decision, judge output format, and stricter gate language.

## Review Round 2

### Independent low-context Apply Readiness Judge

Verdict: BLOCKED

Findings:

- Artifact corrections were materially closed under the previous skill-first direction.
- No higher-priority FAIL item found beyond user approval at that time.
- `tasks.md` still left “用户 review OpenSpec 设计和计划” pending.

## Direction Adjustment

User clarified concern: skill references alone may not reliably trigger stable independent Judge behavior for complex gates, and skill + agents should not be independently maintained/distributed.

Updated direction:

```text
plugin: openspec-workflow
primary skill: change
qualified skill: openspec-workflow:change
```

Decision:

- Use plugin as package/distribution unit.
- Put workflow entry in `skills/change`.
- Put stable L2/L3 judge execution in plugin-local `agents/*`.
- Do not add hooks/runtime enforcement in this change.
- Do not keep project-local `.claude/skills/openspec-workflow`.
- Do not modify global `~/.claude/skills/openspec-workflow`.

## Review Round 3

### Session mining subagents

Verdict: ACTIONABLE

Findings:

- Current change already covers structural governance, but real usage showed missing low-friction affordances.
- Add skill activation visibility, current gate/status receipts, next-step contract, and dependency readiness handling.
- Add explicit Implementation Review Gate / Checkpoint after APPLY and before VERIFY.

### Codex apply mode review

Verdict: ACTIONABLE

Findings:

- `openspec-codex-apply-mode` is valuable as a controlled worker delegation pattern, not as Codex-specific product coupling.
- Reusable pieces: task handoff, worker result, file whitelist, host review, TDD/test instructions, and no direct task checkoff by worker.
- Add generic Delegated Apply Mode as optional execution strategy; Codex is only one provider example.

### Plugin README / diagrams review

Verdict: ACTIONABLE

Findings:

- Plugin can and should include README.
- README should be overview and navigation, not rule source.
- Required diagrams: plugin panorama, lifecycle/state gates, OpenSpec + Superpowers integration.

## Review Round 4

### Context-aware Claude Code reviewer

Verdict: BLOCKED

Findings:

- Plugin direction and gate model are coherent.
- Apply Readiness still cannot pass while user review, final judge, and status transition remain pending.

### Zero-context Claude Code reviewer

Verdict: FAIL

Findings:

- Plugin manifest path must be `.claude-plugin/plugin.json`, not root `plugin.json`.
- Judge agents must enforce no-edit behavior through read-only tool allowlists, not only prompt wording.
- Proposal State Gate list must include Implementation Review Gate.
- Apply Readiness remains blocked until final PASS conditions are complete.

### Claude Code plugin / skill / agent design scout

Verdict: ACTIONABLE

Findings:

- Plugin should package skill, agents, templates, and README together.
- README is appropriate for overview and diagrams, but rule authority belongs in skill references and agents.
- External worker support is not automatic plugin capability; it needs explicit adapter/protocol/authorization.

### Codex xhigh reviewer

Verdict: FAIL

Findings:

- OpenSpec CLI rejected current change because formal delta path/header format was nonstandard.
- `proposal.md` needed OpenSpec CLI-compatible `## Why`, `## What Changes`, and `## Impact` sections.
- Legacy `templates/system/*` capability from old skill must be migrated or explicitly deprecated.
- Critical `SHOULD` language weakened judge-agent and status-receipt requirements.
- Verification must include both OpenSpec validation and plugin validation.

## Review Round 5

### Independent Apply Readiness Judge after corrections

Verdict: BLOCKED

Findings:

- No fixable PROPOSE artifact gap found after corrections.
- A01-A27 and P01-P12 are present and measurable.
- Proposal uses required OpenSpec sections.
- Delta spec uses `specs/openspec-workflow-governance/spec.md`, `## ADDED Requirements`, and `#### Scenario` structure.
- OpenSpec CLI validation passes.
- Only blocking item is user review / final approval.

Required fixes before PASS:

- User must review and approve the OpenSpec design and plan.
- After approval, update `tasks.md`, `apply-readiness.md`, and `.status.json` according to final PASS conditions.

## Review Round 6

### Post-approval independent Apply Readiness Judge

Verdict: FAIL

Findings:

- User review is now checked in `tasks.md`.
- No substantive PROPOSE artifact blocker found.
- `apply-readiness.md` still showed `BLOCKED` at judge time.
- `.status.json` still showed `phase=propose` at judge time.

Required fixes before PASS:

- Committer must perform minimal state write: update current Apply Readiness verdict to `PASS`, then update `.status.json` to enter APPLY.

## Required Corrections Before PASS

| ID | Required correction | Status | Evidence |
|---|---|---|---|
| R01 | Add explicit `design.md` for current large workflow change | Done | `design.md` |
| R02 | Record plugin-packaged workflow decision | Done | `design.md`; `proposal.md`; `plan.md` |
| R03 | Add quantifiable acceptance matrix | Done | `acceptance-matrix.md` |
| R04 | Add pressure test table with inputs and expected paths | Done | `acceptance-matrix.md` |
| R05 | Add Apply Readiness verdict artifact | Done | `apply-readiness.md` |
| R06 | Clarify sync decision to avoid proto-gen spec pollution | Done | `design.md`; `proposal.md`; `plan.md`; `tasks.md` |
| R07 | Add judge output format | Done | `acceptance-matrix.md`; to be implemented in `state-gates.md` and agents |
| R08 | Tighten critical `SHOULD` to `MUST` or exception-based rules | Done | `specs/openspec-workflow-governance/spec.md` |
| R09 | Update plan/tasks so plugin structure and judge agents are part of implementation | Done | `plan.md`; `tasks.md` |
| R10 | Record skill rename: `openspec-workflow:change` | Done | `design.md`; `proposal.md`; `plan.md`; `acceptance-matrix.md` |
| R11 | Record legacy project skill removal, no wrapper | Done | `.status.json`; `design.md`; `proposal.md`; `plan.md`; `tasks.md`; `acceptance-matrix.md` |
| R12 | Update delta spec for plugin package / agents / legacy removal | Done | `specs/openspec-workflow-governance/spec.md` |
| R13 | Incorporate generic Delegated Apply Mode without provider coupling | Done | `proposal.md`; `design.md`; `plan.md`; `tasks.md`; `acceptance-matrix.md`; `specs/openspec-workflow-governance/spec.md` |
| R14 | Add plugin README and required diagram expectations | Done | `proposal.md`; `design.md`; `plan.md`; `tasks.md`; `acceptance-matrix.md`; `specs/openspec-workflow-governance/spec.md` |
| R15 | Add bootstrap/dependency readiness and status receipt requirements | Done | `proposal.md`; `design.md`; `plan.md`; `tasks.md`; `acceptance-matrix.md`; `specs/openspec-workflow-governance/spec.md` |
| R16 | Add Implementation Review Gate / Checkpoint before Verification | Done | `proposal.md`; `design.md`; `plan.md`; `tasks.md`; `acceptance-matrix.md`; `specs/openspec-workflow-governance/spec.md` |
| R17 | User review updated OpenSpec design and plan | Done | user approved entering APPLY |
| R18 | Correct plugin manifest path to `.claude-plugin/plugin.json` | Done | `proposal.md`; `design.md`; `plan.md`; `tasks.md`; `acceptance-matrix.md` |
| R19 | Convert formal delta to OpenSpec CLI layout and headers | Done | `specs/openspec-workflow-governance/spec.md` |
| R20 | Run OpenSpec CLI validation after schema correction | Done | `openspec validate upgrade-openspec-workflow-state-gates --strict` PASS; `openspec show upgrade-openspec-workflow-state-gates --json` rendered JSON with 11 deltas |
| R21 | Preserve legacy system bootstrap templates in plugin package | Done | `design.md`; `plan.md`; `tasks.md`; `specs/openspec-workflow-governance/spec.md` |
| R22 | Require judge agent read-only frontmatter tool allowlists | Done | `proposal.md`; `design.md`; `plan.md`; `acceptance-matrix.md`; `specs/openspec-workflow-governance/spec.md` |
| R23 | Clarify Delegated Apply MVP is APPLY task-level only and does not replace judges | Done | `proposal.md`; `design.md`; `specs/openspec-workflow-governance/spec.md` |
| R24 | Add plugin validation acceptance criterion and verify task | Done | `acceptance-matrix.md`; `plan.md`; `tasks.md` |

## Apply Readiness Checklist

| Check | Required state before APPLY | Status |
|---|---|---|
| Goal clear | Proposal states workflow upgrade goal and plugin package direction | PASS |
| Scope clear | Design states plugin + skill + references + templates + agents; no hooks | PASS |
| Non-goals clear | No hooks/runtime enforcement/MCP/external bug system/global skill edits | PASS |
| Design clear | `design.md` exists and records plugin/skill/agent decisions | PASS |
| Acceptance clear | `acceptance-matrix.md` exists with measurable criteria A01-A27 and P01-P12 | PASS |
| OpenSpec schema valid | `openspec validate upgrade-openspec-workflow-state-gates --strict` PASS; `openspec show upgrade-openspec-workflow-state-gates --json` rendered 11 deltas | PASS |
| Plan executable | `plan.md` includes plugin structure, judge agents, legacy skill removal | PASS |
| Tasks verifiable | `tasks.md` includes plugin package, README, delegation, judge agents, old skill removal, verification checks | PASS |
| README / onboarding | Plugin README requirements include overview, quick start, boundaries, and three Mermaid diagrams | PASS |
| Delegated Apply Mode | Design defines optional provider-agnostic worker delegation protocol without automatic provider adapter | PASS |
| Bootstrap observability | Design requires activation/status receipts and authorized dependency readiness | PASS |
| Implementation Review | Design places Implementation Review Gate after APPLY and before VERIFY | PASS |
| Diagram decision | `design.md` records diagrams needed and authoritative source | PASS |
| Sync impact | `design.md` says no proto-gen product spec pollution | PASS |
| Blocking unknowns | No open design blockers; user review complete | PASS |
| Judge strength | Independent Apply Readiness Judge ran after user approval; only requested minimal state-write correction | PASS |

## Final PASS Conditions

Before APPLY starts, all must be true:

1. OpenSpec CLI validation passes for this change.
2. User approves updated OpenSpec assets.
3. `tasks.md` marks user review complete and PROPOSE self-review complete.
4. Independent judge reviews updated artifacts and finds no substantive PROPOSE artifact blocker.
5. `apply-readiness.md` final verdict is updated from `BLOCKED` to `PASS`.
6. `.status.json` is updated only after the PASS verdict.

## Current Decision

Enter APPLY.

Next action: create plugin package, migrate effective legacy skill content, then remove project-local legacy skill without wrapper.
