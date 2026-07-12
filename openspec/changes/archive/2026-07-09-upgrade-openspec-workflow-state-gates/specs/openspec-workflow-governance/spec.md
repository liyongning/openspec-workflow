# openspec workflow governance

## ADDED Requirements

### Requirement: Preserve Bridge Workflow Core Responsibilities

Bridge workflow MUST preserve the first-stage responsibility split while adding governance for state transitions.

#### Scenario: OpenSpec remains the only authoritative artifact layer
- **WHEN** a tracked change produces proposal, design, plan, task, implementation, review, verification, sync, or archive artifacts
- **THEN** authoritative artifacts MUST be written under `openspec/`
- **AND** the workflow MUST NOT create parallel formal artifacts under `docs/superpowers/*`, `.claude/plans/*`, or equivalent legacy locations

#### Scenario: Superpowers remains phase execution discipline
- **WHEN** the workflow enters a phase that needs execution discipline
- **THEN** Superpowers skills MAY provide the phase-internal method
- **AND** Superpowers MUST NOT become a second artifact authority

#### Scenario: Bridge remains the low-friction orchestration entry
- **WHEN** a user provides an intent
- **THEN** the bridge skill MUST classify and route the work
- **AND** it SHOULD avoid exposing internal Producer/Judge/Committer role mechanics unless the user asks

#### Scenario: Plugin is packaging, not artifact authority
- **WHEN** workflow capabilities are packaged as a plugin
- **THEN** the plugin MUST only package skill, references, templates, and judge agents
- **AND** it MUST NOT replace OpenSpec as the authoritative artifact layer

### Requirement: Package Workflow as OpenSpec Workflow Plugin

Bridge workflow MUST be distributed as an `openspec-workflow` plugin so skill and judge agents are versioned and maintained together.

#### Scenario: Plugin and primary skill have distinct names
- **WHEN** the workflow is installed or invoked
- **THEN** the plugin name MUST be `openspec-workflow`
- **AND** the primary skill name MUST be `change`
- **AND** the qualified skill name MUST be documented as `openspec-workflow:change`

#### Scenario: Plugin package includes plugin metadata
- **WHEN** the plugin package is implemented
- **THEN** it MUST include `.claude-plugin/plugin.json`
- **AND** the manifest MUST declare plugin metadata for `openspec-workflow`

#### Scenario: Plugin package includes the workflow entry skill
- **WHEN** the plugin is implemented
- **THEN** it MUST include `skills/change/SKILL.md`
- **AND** that skill MUST act as the low-friction workflow entry, router, and orchestrator

#### Scenario: Plugin package includes README overview
- **WHEN** the plugin is implemented
- **THEN** it MUST include `README.md`
- **AND** README MUST explain plugin purpose, entry point, package layout, workflow paths, state gates overview, judge agents, diagram policy, boundaries, and quick start
- **AND** README MUST include Mermaid source for the plugin panorama, lifecycle, and OpenSpec/Superpowers integration diagrams

#### Scenario: Plugin package includes rule references and templates
- **WHEN** the plugin is implemented
- **THEN** it MUST include `skills/change/reference/*` for workflow rules
- **AND** it MUST include `skills/change/reference/delegation.md` for optional worker delegation protocol
- **AND** it MUST include `skills/change/templates/change/*` for change artifacts
- **AND** it MUST include `skills/change/templates/judge/*` for judge inputs and verdict shape
- **AND** it MUST include `skills/change/templates/delegation/*` for worker handoff and result shape
- **AND** it MUST include `skills/change/templates/system/*` for system bootstrap templates migrated from the legacy project skill

#### Scenario: Plugin package includes judge agents
- **WHEN** the plugin is implemented
- **THEN** it MUST include judge agents for Apply Readiness, Verification, Archive, and high-risk Task Checkoff
- **AND** those agents MUST be packaged with the plugin rather than maintained separately from the skill

#### Scenario: Hooks remain future enforcement scope
- **WHEN** runtime enforcement, hook-based blocking, MCP integration, or external bug system integration becomes necessary
- **THEN** that work MUST be handled as a separate tracked change
- **AND** it MUST NOT be silently added to this workflow packaging change

#### Scenario: Legacy project skill is removed
- **WHEN** the plugin package is created in this project
- **THEN** the project-local `.claude/skills/openspec-workflow` directory MUST be removed after its useful content is migrated
- **AND** the project MUST NOT retain a compatibility wrapper for the old project-local skill

### Requirement: Separate Producer, Judge, and Committer Roles

Bridge workflow MUST treat production, judgment, and state writing as separate responsibilities at key transition points.

#### Scenario: Producer cannot unilaterally pass high-risk gates
- **WHEN** a producer creates proposal, design, plan, code, sync draft, or verification evidence for a high-risk gate
- **THEN** that same producer MUST NOT be the sole judge that allows the workflow to advance
- **AND** an appropriately independent judge MUST return `PASS`, `FAIL`, or `BLOCKED`

#### Scenario: Committer writes only minimal state after verdict
- **WHEN** a judge returns `PASS`
- **THEN** the committer MAY update task status, `.status.json`, archive state, or other minimal workflow state
- **AND** the committer MUST NOT expand scope beyond the judge verdict

#### Scenario: Judge is a role and agents are stable executors
- **WHEN** a gate is low risk
- **THEN** a checklist judge with evidence MAY be sufficient
- **AND** when a gate is high risk, the judge MUST be more independent than the producer
- **AND** L2/L3 critical gates MUST use plugin-local judge agents unless a documented exception explains why the agent is unavailable or the gate has been downgraded

#### Scenario: Judge agents do not modify artifacts
- **WHEN** a plugin-local judge agent evaluates a gate
- **THEN** it MUST only return a verdict and findings
- **AND** it MUST NOT edit files, update task status, change `.status.json`, or archive a change

#### Scenario: Judge agents enforce read-only tooling in frontmatter
- **WHEN** a plugin-local judge agent is implemented
- **THEN** its frontmatter MUST declare stable `name`, `description`, and a read-only `tools` allowlist
- **AND** the default tools MUST be `Read`, `Grep`, and `Glob`
- **AND** it MUST NOT include `Edit`, `Write`, or `NotebookEdit`
- **AND** if `Bash` is allowed, the agent prompt MUST restrict it to read-only commands and forbid mutating commands

### Requirement: Use State Gates for Workflow Transitions

Bridge workflow MUST model critical progress points as state gates.

#### Scenario: Classify path before starting work
- **WHEN** a user asks for a change or fix
- **THEN** the workflow MUST classify the request as trivial, normal, large, fix path, discovery/spike, or tracked behavior change
- **AND** the classification MUST record why the selected path is appropriate

#### Scenario: Establish system context before normal or large work
- **WHEN** a change is normal or large
- **THEN** the workflow MUST read required `openspec/system/*` context before designing or implementing
- **AND** if system baseline is missing or stale, the workflow MUST resolve that before continuing the complex change

#### Scenario: Route blocking unknowns to discovery or spike
- **WHEN** blocking unknowns prevent clear design, acceptance, or plan
- **THEN** the workflow MUST NOT enter APPLY
- **AND** it MUST either clarify the unknowns in PROPOSE or create a separate discovery/spike change

#### Scenario: Gate entry into APPLY
- **WHEN** a tracked change is about to enter APPLY
- **THEN** Apply Readiness Gate MUST verify goal, scope, non-goals, design, acceptance, plan, tasks, diagram decision, sync impact, and blocking unknowns
- **AND** if any required element is unclear or blocked, APPLY MUST NOT start

#### Scenario: Record Apply Readiness verdict
- **WHEN** Apply Readiness Gate is evaluated for a normal or large tracked change
- **THEN** the workflow MUST record a `PASS`, `FAIL`, or `BLOCKED` verdict with judge level, checked artifacts, findings, required fixes, and evidence
- **AND** APPLY MUST NOT start until the latest Apply Readiness verdict is `PASS`

#### Scenario: Gate task checkoff for tracked changes
- **WHEN** a task in a tracked change is about to be marked complete
- **THEN** Task Checkoff Gate MUST verify task definition, implementation or artifact evidence, verification evidence, and remaining work
- **AND** normal changes MUST have this gate even when they do not use large-change subagents

#### Scenario: Gate implementation review before verification
- **WHEN** tracked APPLY work has completed planned tasks and before final verification starts
- **THEN** Implementation Review Gate MUST inspect changed code/artifacts, task evidence, design alignment, and known review findings
- **AND** failed or blocked review MUST return work to APPLY or earlier artifact correction rather than proceeding to Verification Gate

#### Scenario: Gate verification, sync, and archive
- **WHEN** a change reaches verification, sync, or archive readiness
- **THEN** the corresponding gate MUST verify evidence, long-term spec/system correctness, and artifact consolidation before the workflow advances

### Requirement: Scale Gate and Judge Strength by Risk

Bridge workflow MUST scale gate execution strength by risk rather than forcing all changes through the same heavy process.

#### Scenario: Use lightweight gates for trivial changes
- **WHEN** a change is trivial
- **THEN** checklist and mechanical evidence MAY be sufficient
- **AND** the workflow MUST NOT require full `design.md` or heavyweight judge panels

#### Scenario: Use independent judges for normal critical gates
- **WHEN** a normal change reaches Apply Readiness, Verification, or Archive
- **THEN** the workflow MUST use an independent or low-context judge unless a documented low-risk exception is recorded in the gate evidence
- **AND** high-risk normal task checkoff MUST also use an independent judge

#### Scenario: Use plugin-local judge agents for L2 gates
- **WHEN** the workflow needs an L2 independent judge
- **THEN** it MUST use the corresponding plugin-local judge agent if available
- **AND** if it does not, it MUST record why a temporary judge was sufficient

#### Scenario: Use multi-lens judgment for large changes
- **WHEN** a large change affects system, process, architecture, workflow, or collaboration boundaries
- **THEN** Apply Readiness and Verification MUST use multi-lens judgment unless a documented scope-reduction decision reclassifies the change
- **AND** the workflow MUST consider lenses such as workflow integrity, artifact boundaries, execution feasibility, verification, sync, and user friction

### Requirement: Introduce Change-Time Technical Design Artifact

Bridge workflow MUST introduce an OpenSpec-native `design.md` artifact for normal and large tracked changes.

#### Scenario: Normal or large tracked change includes design artifact
- **WHEN** a change is classified as normal or large
- **THEN** `openspec/changes/<change>/design.md` MUST be created
- **AND** it MUST describe the change-time technical design, boundaries, diagrams or diagram decision, tradeoffs, acceptance strategy, and system/spec sync impact

#### Scenario: Design artifact does not replace other artifacts
- **WHEN** `design.md` is used
- **THEN** it MUST NOT replace `proposal.md`, `plan.md`, `specs/*/spec.md`, or `openspec/system/*`
- **AND** it MUST remain a change-time technical decision artifact, not a traditional all-in-one technical document

#### Scenario: Trivial and fix paths do not require design artifact
- **WHEN** a change is trivial or a pure fix path that does not change spec/system behavior
- **THEN** `design.md` MUST NOT be required
- **AND** if the fix changes behavior contracts, it MUST be upgraded to a tracked change that follows normal or large rules

### Requirement: Make Diagram and Sync Decisions Explicit

Bridge workflow MUST make diagram and system/spec sync decisions explicit for normal and large changes.

#### Scenario: Record diagram decision in design artifact
- **WHEN** a normal or large change is designed
- **THEN** `design.md` MUST record whether diagrams are needed
- **AND** if diagrams are needed, it MUST record diagram types and authoritative Mermaid or PlantUML source

#### Scenario: Record system/spec sync impact in design artifact
- **WHEN** a normal or large change is designed
- **THEN** `design.md` MUST record whether `openspec/specs/*` or `openspec/system/*` should be updated during SYNC
- **AND** it MUST distinguish stable long-term facts from temporary design rationale

#### Scenario: Avoid syncing workflow governance into unrelated product specs
- **WHEN** a change modifies workflow rules rather than product behavior
- **THEN** SYNC MUST NOT create or update product specs unless the repository explicitly treats that workflow as a product capability
- **AND** team collaboration guidance SHOULD be synced to `openspec/system/team-conventions.md` or equivalent system convention files instead

### Requirement: Support Optional Delegated Apply Mode

Bridge workflow MUST support task-level delegation as an optional APPLY execution strategy without binding to a specific external agent provider.

#### Scenario: Host remains owner of delegated task completion
- **WHEN** a task is delegated to Codex, a Claude Code subagent, another CLI agent, CI worker, MCP worker, local script, or any external worker
- **THEN** the host agent MUST create a bounded handoff that identifies task scope, allowed files, forbidden files, expected tests, and result format
- **AND** the worker result MUST return to the host for diff review, verification, and Task Checkoff Gate before the task is marked complete

#### Scenario: Worker cannot become artifact authority or committer
- **WHEN** delegated execution produces code, tests, notes, or artifacts
- **THEN** the worker MUST NOT directly update `tasks.md`, `.status.json`, archive state, or gate verdicts
- **AND** the worker MUST NOT modify `proposal.md`, `design.md`, `plan.md`, `specs/*/spec.md`, or `openspec/system/*` unless the handoff explicitly authorizes that artifact change and the host later reviews it

#### Scenario: Delegation remains provider-agnostic
- **WHEN** the plugin documents Delegated Apply Mode
- **THEN** Codex MAY be listed as one possible worker provider
- **AND** the workflow MUST NOT require Codex specifically
- **AND** the workflow MUST NOT promise automatic external-agent execution without an explicit provider adapter, permissions, and user authorization

#### Scenario: Delegated Apply MVP is limited to APPLY task execution
- **WHEN** this plugin change implements delegation support
- **THEN** it MUST define delegation as optional APPLY task-level execution only
- **AND** REVIEW or VERIFY worker participation MUST remain read-only assistance unless a future change defines provider adapters and gate-specific authority
- **AND** a worker MUST NOT replace judge agents or write gate verdicts

### Requirement: Keep Plugin Usage Observable and Low-Friction

Bridge workflow MUST make plugin activation, current gate, next step, and dependency readiness visible to users without exposing unnecessary internal complexity.

#### Scenario: Skill activation and gate state are visible
- **WHEN** `openspec-workflow:change` handles a tracked workflow action
- **THEN** it MUST emit a concise status receipt containing current gate, verdict or state, reason, next step, and relevant artifact paths
- **AND** that receipt MUST NOT replace OpenSpec artifacts or judge verdict files

#### Scenario: Dependency readiness requires authorization
- **WHEN** required workflow dependencies or plugin assets are missing
- **THEN** the workflow MUST explain what is missing, why it is needed, what preparation would change, and which paths or commands are involved
- **AND** it MUST obtain user authorization before installing dependencies, modifying global directories, or changing plugin assets outside the current change target

### Requirement: Keep Fix Path Generic and Traceable

Bridge workflow MUST keep fix path generic while adding lightweight isolation and completion metadata gates.

#### Scenario: Standalone fix stays on fix path
- **WHEN** a bug or defect fix does not change spec/system behavior
- **THEN** it MUST use `systematic-debugging → fix → verification-before-completion`
- **AND** it MUST NOT be forced into normal/large tracked change solely because an OpenSpec change is still unarchived

#### Scenario: In-apply correction remains inside current change
- **WHEN** an issue is discovered during the current APPLY work and belongs to that implementation context
- **THEN** it MUST remain within the current tracked change unless it reveals an independent behavior change that needs its own tracked change
- **AND** it MUST NOT start a standalone fix path only because the current change is not archived

#### Scenario: Fix isolation prevents mixed commits
- **WHEN** a standalone fix starts
- **THEN** the workflow MUST check whether current workspace changes can be isolated to the fix
- **AND** unrelated dirty work MUST be committed, stashed, moved to a worktree, or otherwise isolated before the standalone fix proceeds

#### Scenario: Completion metadata supports later review and statistics
- **WHEN** a standalone fix completes
- **THEN** the workflow MUST check project commit convention, external reference propagation if present, problem category, root cause or fix summary, and verification evidence landing point
- **AND** the workflow MUST NOT hard-code bug system RPC, result submission, commit footer field names, or project-specific storage

#### Scenario: Problem category is recorded for standalone fixes
- **WHEN** a standalone fix completes
- **THEN** fix metadata MUST include one problem category from the project taxonomy unless the project explicitly has no fix metadata convention
- **AND** the default taxonomy MUST include 需求问题, 技术方案问题, 编码实现问题, 接口契约问题, 配置问题, 环境问题, 性能问题, 安全/权限问题, and UI 问题

### Requirement: Consolidate Design Artifacts Before Archive

Bridge workflow MUST include `design.md` in artifact consolidation before archive.

#### Scenario: Archive checks design artifact authority
- **WHEN** a tracked change reaches archive readiness
- **THEN** artifact consolidation MUST confirm that any legacy same-topic design artifact outside OpenSpec has been absorbed into OpenSpec
- **AND** the authoritative design conclusions MUST be preserved in `design.md`, `proposal.md`, `plan.md`, `specs/*/spec.md`, or `openspec/system/*` as appropriate

#### Scenario: Archive checks plugin and legacy skill state
- **WHEN** this workflow plugin change reaches archive readiness
- **THEN** archive readiness MUST confirm the plugin package contains README, the primary skill, references, templates, delegation protocol, system templates, and judge agents
- **AND** the old project-local `.claude/skills/openspec-workflow` directory MUST not remain active
