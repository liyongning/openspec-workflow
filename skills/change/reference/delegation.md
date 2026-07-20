# Delegated Apply and Outcome Ownership

Delegated Apply is an optional execution strategy. It delegates one independently acceptable outcome while Host retains outer workflow authority.

## Modes

### Direct Apply

Host/Producer executes outcome. Independent Checker/Judge or Mechanical Judge accepts it. Producer cannot write its own checkbox.

### Delegated Apply

```text
Host defines outcome contract + input revision
→ Worker owns inner execution method
→ Worker returns structured result/evidence
→ Host routes and reviews scope/evidence
→ Checker/Judge accepts outer outcome
→ non-implementer Committer updates task status
```

Worker result is not outer PASS.

## Delegation unit

A delegated task must describe an independently acceptable outcome, not one internal method step.

Good:

```text
Complete fixture A production implementation and visual acceptance evidence.
```

Bad outer tasks:

```text
plan fixture A
write source
review source
repair selector
run visual review
```

Those steps belong to one inner workflow. Internal plan/generate/review/repair/verify does not create outer task, handoff, result or Gate.

## Providers

Worker may be Claude Code subagent, Codex, CLI agent, CI worker, MCP worker, local script or human. Provider examples are not built-in adapters.

## Outer Owner / Host responsibilities

Outer Owner/Host MUST:

- obtain user-approved outcome/scope/acceptance decisions;
- choose an outcome suitable for delegation;
- define exact allowed/forbidden files and external-effect permissions;
- define required evidence, stop conditions and configurable budget;
- invoke independent/Mechanical acceptance;
- ensure non-implementer Committer writes task status.

Host review is not a substitute for independent acceptance when Host produced the task contract and also implemented material parts.

## Bridge responsibilities

Bridge MUST only serialize and freeze the already-authorized task contract, handoff revision and input manifest; route the Worker result; verify package completeness; preserve provenance; and invoke the selected Gate. Bridge MUST NOT choose scope, invent acceptance, accept deviations or convert Worker status into PASS.

## Worker responsibilities

Worker MAY:

- modify allowed implementation/test files;
- run permitted inner workflows and tools;
- use internal helpers when handoff allows;
- return outputs/evidence/blockers.

Worker MUST NOT:

- update `tasks.md` or `.status.json`;
- write Gate verdicts or archive state;
- become outer artifact authority;
- accept scope/non-goal/normative-acceptance changes;
- modify proposal/design/plan/delta specs/system unless a separate explicit outer workflow revision authorizes Producer work;
- create outer tasks/Gates for internal steps;
- hide remaining work or rewrite the task to fit result.

If implementation requires scope or acceptance change, Worker returns `blocked` plus `scope_change_request`.

## Handoff contract

Use `templates/delegation/task-worker-handoff-template.md`.

Required:

- change and task key/text;
- independently acceptable outcome;
- input revision/manifest digest;
- current outer acceptance;
- context paths;
- allowed/forbidden files;
- implementation constraints;
- permitted external effects;
- verification/evidence requirements;
- result contract;
- timeout/budget/stop conditions;
- provider invocation notes when needed.

## Structured result

Use `templates/composition/phase-task-result-template.md` or task specialization.

Required:

```text
status: completed | partial | blocked | failed
input_revision
result_revision
files_changed (exhaustive)
outputs
evidence_refs
handoff_deviations
findings_or_blockers
remaining_unknowns
scope_change_request
safe_resume_point
```

`result_revision` hashes sorted-key compact UTF-8 JSON of all other result fields. The result does not contain outer `PASS / FAIL / BLOCKED / STALE` verdict.

## Task Checkoff

Inputs:

- original `task_contract_revision` and originating handoff revision;
- Worker identity and result revision;
- exhaustive changed files plus exact allowed and forbidden scope;
- tests and evidence references;
- deviations and remaining-work assessment.

Checks:

- outcome and acceptance met;
- evidence corresponds to input/result revision;
- forbidden files untouched;
- deviations declared;
- no hidden remaining work;
- Worker/Producer is not checkbox writer.

Mechanical evidence may establish PASS, but a different Committer or deterministic state mechanism writes checkbox/status.

## Nested workflow boundary

Inner workflow owns its method and local loop. Outer OpenSpec workflow sees only:

- started;
- completed + evidence;
- partial;
- blocked + blocker/scope request;
- failed.

This applies to Production UI Loop, TDD, systematic debugging, review-remediation, migrations, release steps and other domain workflows.

## Superpowers boundary

Superpowers is also an inner workflow:

- it executes phase method;
- returns structured result/evidence;
- does not write outer lifecycle/verdict;
- does not create parallel formal plans/reviews/verification;
- OpenSpec Gate consumes current result and does not default to rerun equivalent method.

## REVIEW / VERIFY executors

In multi-Critic REVIEW, inner code-review executors are the frozen Critic set; their terminal outputs form one structured review result consumed by the single outer Judge. A second equivalent broad candidate-generation pass is forbidden. In independent mode, one read-only Judge inspects the frozen snapshot and Critic fields are `N/A`.

Verification executor runs commands and returns evidence once. Optional Multi-Critic Verification uses the same frozen-round schema and still produces one Judge verdict. Executors never write outer verdict/state. This is a composition protocol, not an automatic provider adapter.

## Circuit breakers

No universal fixed Agent or retry count. Handoff carries task/session budget. Same action cannot repeat without new revision, evidence, hypothesis or method. Budget exhaustion yields blocked result and user choice.
