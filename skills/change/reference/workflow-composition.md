# Workflow Composition Contract

This contract defines how OpenSpec outer lifecycle composes with Superpowers, delegated Workers and domain subworkflows without duplicating methods or authority.

## Ownership

### Outer Owner / OpenSpec workflow owns

- user-approved goal, scope and non-goals;
- normative acceptance and task outcome contract;
- formal artifact paths;
- task contract/status;
- Gate dependency selection and verdicts;
- lifecycle state.

Bridge only serializes, freezes, hashes and routes already-authorized inputs/results. It cannot define or accept scope/acceptance.

### Inner workflow owns

- phase/task execution method;
- internal steps and local repair loop;
- tool and helper usage within handoff;
- production of outputs/evidence/blockers.

Inner workflow never owns outer state or acceptance authority.

## Composition flow

```mermaid
flowchart TD
    O[Outer OpenSpec contract] --> I[Phase/Task input + manifest digest]
    I --> W[Superpowers / Worker / domain subworkflow]
    W --> R[Structured result + evidence refs]
    R --> B[Bridge routes result]
    B --> G[Gate accepts against frozen contract]
    G -->|PASS| C[Committer updates state]
    G -->|FAIL| F[Focused remediation]
    G -->|BLOCKED| X[Wait for user/fact/permission]
    G -->|STALE| S[Freeze new manifest]
```

## Phase/Task Input

```text
phase_or_task
change path
scope revision
gate/task dependency manifest digest
authoritative artifact paths
normative acceptance references
constraints and permissions
expected outputs/evidence
stop conditions and budget
```

## Phase/Task Result

```text
status: completed | partial | blocked | failed
input_revision: sha256:<digest>
result_revision: sha256:<digest>
files_changed: <exhaustive list>
outputs
evidence_refs
handoff_deviations
findings_or_blockers
remaining_unknowns
scope_change_request
safe_resume_point
```

`result_revision` hashes sorted-key compact UTF-8 JSON of every other result field. A result is not a Gate verdict.

## Persistence and writers

Bridge routes result to unique concern writers:

- Producer/Worker writes APPLY outputs/evidence to `implementation.md`;
- Bridge writes REVIEW snapshot/provenance/collected findings to `review.md`;
- verification executor writes commands/evidence to `verify.md`;
- Judge returns semantic disposition/verdict;
- Committer writes verdict sections and `.status.json` result/verdict references.

No second formal phase-result document is created.

## OpenSpec ↔ Superpowers

| Phase | Superpowers/inner executor | Bridge | Judge/Committer |
|---|---|---|---|
| EXPLORE/PROPOSE | brainstorming, comparison, planning, draft outputs | maps outputs to OpenSpec and freezes review | Judge accepts readiness; Committer records |
| APPLY | TDD/debug/executing plans/domain loop | routes task result/evidence | Checker/Judge accepts outcome; Committer writes status |
| REVIEW | independent Judge inspects snapshot, or multi-Critic executors produce one collected review result | freezes one snapshot/round and collects provenance; no second candidate pass | Judge dispositions and verdict; Committer records |
| VERIFY | runs commands and collects evidence once; optional Critics assess coverage on same manifest | assembles evidence/optional round manifest | Judge checks freshness/coverage; Committer records |
| SYNC/ARCHIVE | performs required closure work | assembles closure evidence | Mechanical/semantic Judge decides; Committer updates lifecycle |

## Consume-not-rerun

Gate first consumes a current inner result. It checks:

- input revision matches current manifest;
- required outputs/evidence exist;
- evidence covers acceptance;
- blockers/unknowns are explicit.

Gate does not default to repeat brainstorming, planning, broad review or complete verification.

Rerun is allowed only when:

- result is missing;
- result is stale;
- evidence is incomplete;
- accepted remediation requires an affected method;
- scope/acceptance/primary architecture changed.

Rerun should be focused unless a broad-review trigger exists.

## Nested domain workflow

Outer task describes one acceptable outcome. Inner workflow may include plan, generate, render, review, repair and verify, but those steps remain internal.

Example:

```text
Outer task: complete fixture A implementation and visual acceptance
  Inner Production UI Loop:
    plan → generate → render → inspect → repair → verify
  Outer result: one output/evidence package
  Outer checkoff: one acceptance decision
```

Internal helpers may exist, but one inner owner returns one outer result. Helpers do not create outer task/Gate authority.

## Scope-change path

If inner execution reveals a required scope/non-goal/normative-acceptance change:

1. return `blocked` and `scope_change_request`;
2. stop automatic outer execution;
3. user or explicitly delegated scope authority decides;
4. accepted change creates new scope revision and stales dependent verdicts;
5. rejected change becomes non-blocking/future work or is discarded.

## Runtime outcomes

- completed/partial with valid result → Gate decides acceptance;
- blocked due decision/permission/fact → Gate `BLOCKED`, lifecycle blocked;
- failed result with current-contract/evidence blocker → affected Gate decides `FAIL`;
- failed result caused by provider/process interruption + verified safe resume point → lifecycle paused;
- failed result without valid output or safe resume point → lifecycle failed and user decides retry/replan/cancel;
- changed manifest at any route → Gate `STALE`.

## Circuit breakers

Use configurable budgets. Repeating same action without new revision, evidence, hypothesis or method is forbidden. Budget exhaustion returns blocked result rather than silently continuing.
