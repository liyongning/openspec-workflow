# Implementation: 稳定工作流控制与组合边界

## Result

- Phase: APPLY
- Status: completed
- Scope revision: `sha256:5951c3c2a63dc260cb77b489c5ae615d81858ce231ddb51b42d2a72ed1a2da8d`
- Task Checkoff input manifest: `sha256:9421d5c1604ffb67c601a925c16acfec1514e1aa71b606d099798ded22fabb19`
- Scope-change request: none
- Remaining phase work: Task 6 的 stable spec/system 同步按已接受计划留到 SYNC；REVIEW 尚未开始。

## Implemented outputs

### 治理与 Review Transaction

- 重写 `skills/change/SKILL.md` 和 `skills/change/reference/state-gates.md`，落实 Producer、Worker、Critic、Bridge、Judge、Committer 的权限边界；
- 多 Critic Review 现在要求冻结 revision、完整 terminal round、provenance、精确重复标记、单一 Judge disposition/remediation/verdict；
- finding 使用 `CONTRACT_VIOLATION`、`INTERNAL_INCONSISTENCY`、`NON_BLOCKING_IMPROVEMENT`、`SCOPE_CHANGE`、`INVALID_DUPLICATE_STALE` 分类；
- 新增只读 `openspec-review-critic` 和 `openspec-implementation-review-judge`，并重写 Apply Readiness、Task Checkoff、Verification、Archive Judge prompts。

### Task Checkoff 与 Delegated Apply

- Direct/Delegated Apply 都要求独立 acceptance；Producer/Worker 不能写自己的 checkbox；
- `task_contract_revision` 与 `task_status_revision` 分离；
- delegated handoff 以可独立验收 outcome 为单位；Worker result 不表达 outer PASS；
- handoff/result/Judge templates 已同步 revision、evidence、blocker、scope-change request 和 writer identity。

### Workflow Composition

- 新增 `skills/change/reference/workflow-composition.md` 和通用 Phase/Task Result template；
- OpenSpec 保留 lifecycle、scope、acceptance、正式 artifact、outer task/Gate authority；
- Superpowers/Worker/domain loop 保留阶段内方法、内部步骤和局部循环；
- Gate 使用 consume-not-rerun，优先消费当前 structured result/evidence；
- Production UI Loop 的 plan/generate/render/review/repair/verify 保持 inner steps，只返回一个 outer result，并执行一次 outer Task Checkoff。

### State authority、closure 与文档

- `artifact-model.md` 定义 concern 级 canonical authority、unique writer、Phase/Task Result、verdict record、Gate manifest 和 `.status.json` 最小 schema；
- Gate verdict `PASS/FAIL/BLOCKED/STALE` 与 lifecycle `active/blocked/paused/failed/completed` 分离；
- Diagram Decision、Sync completeness、artifact consolidation、archive structure 优先 Mechanical/closure；
- README 已更新角色、状态、Review Transaction、Workflow Composition、Direct/Delegated Apply 和恢复语义；
- team/technical system templates 已更新，但 stable `openspec/specs/*` 与 `openspec/system/*` 按计划保持不变，等待 SYNC；
- 插件名、主技能、调用名、版本与兼容边界未修改；用户已有 `.claude/CLAUDE.md` 修改未被本次实现覆盖。

### Mechanical enforcement

- 新增 `scripts/validate_workflow_contracts.py`；
- 新增 `tests/test_workflow_contracts.py`；
- CI 运行 unit tests 和 workflow contract validator；
- validator 检查只读 Agent tools、Apply Readiness 自引用、角色越权、Review Transaction 竞态、finding disposition、self-checkoff、task revisions、result envelope、consume-not-rerun、nested workflow boundary、state schema、README Mermaid 和 Sync/Archive closure。

## TDD evidence

### Initial RED

Validator 测试在实现前因模块不存在而失败：

```text
ImportError: cannot import name 'validate_workflow_contracts' from 'scripts'
Ran 1 test
FAILED (errors=1)
```

### Focused pressure-test RED

独立 Task Checkoff 发现并发 Review 与 nested workflow 只有文本约定、缺少有效回归检查。新增四个 negative tests 后，旧 validator 按预期失败：

```text
test_requires_frozen_review_transaction_race_markers ... FAIL
test_requires_complete_critic_round_before_judge ... FAIL
test_requires_finding_disposition_scope_boundary ... FAIL
test_requires_nested_workflow_single_outer_boundary ... FAIL
Ran 4 tests
FAILED (failures=4)
```

加入最小 validator checks 后，四项 focused tests 和完整 suite 均转为 PASS。

## Validation evidence

```text
python3 -m unittest discover -s tests -v
Ran 25 tests in 0.119s
OK

python3 scripts/validate_workflow_contracts.py
workflow contract validation passed

claude plugin validate --strict .claude-plugin/plugin.json
Validation passed

openspec validate stabilize-workflow-control-and-composition --strict
Change 'stabilize-workflow-control-and-composition' is valid

openspec validate --all --strict
2 passed, 0 failed

git diff --check
PASS (no output)
```

## Independent Task Checkoff

Fresh read-only Task Checkoff Judge reviewed frozen manifest `sha256:9421d5c1604ffb67c601a925c16acfec1514e1aa71b606d099798ded22fabb19`。

| Task | Verdict | Committer action |
|---|---|---|
| 1. 实现治理契约 | PASS | checked |
| 2. 重构 Apply Readiness 和 Gate 事务 | PASS | checked |
| 3. 稳定 Task Checkoff 与 Delegated Apply | PASS | checked |
| 4. 建立 Workflow Composition Contract | PASS | checked |
| 5. 统一 Review、Verification 和状态权威 | PASS | checked |
| 6. 同步文档和系统基线 | DEFERRED | 保持 unchecked；stable spec/system 属于 SYNC，不阻塞 APPLY |
| 7. 验证真实失败模式 | PASS after focused remediation | checked |

Judge final verdict: **APPLY PASS**。

Checkbox 写入只改变 `task_status_revision`，未改变 task outcome/acceptance 或 accepted scope revision，因此不使 Apply Readiness PASS stale。

## Known limits

- 当前实现是 plugin contract、prompt/template、validator 和 CI enforcement；未实现通用 provider adapter 或持久化 workflow runtime，符合 change non-goals；
- REVIEW、VERIFY、SYNC、ARCHIVE 仍需按 lifecycle 后续执行；本记录不预先声明这些 Gate PASS。

## Review remediation result

Round 1 Implementation Review returned FAIL on revision `sha256:3661ea89e81dec9ffc1873a4c3038c5f13917bdf6ffff7bcca102625f52e5d7d`。Focused remediation stayed inside the accepted contract and added:

- canonical machine manifests, dependency hashing, `workflow-record` binding, symlink containment and lifecycle/reference invariants;
- explicit Outer Owner/Host versus Bridge authority;
- executable Independent/Multi-Critic modes and one canonical terminal-status enum;
- complete result revision/files/deviations/safe-resume contract and failed-result routing;
- one REVIEW candidate-generation path;
- generic target-system bootstrap templates;
- Judge identity/timestamp and normalized Archive escalation semantics.

Remediation TDD evidence:

```text
Initial validator remediation RED: 40 tests, 27 failures
Focused follow-up RED: 6 tests, 10 expected failures
Final GREEN: 51 tests passed
claude plugin validate --strict .claude-plugin/plugin.json: PASS
git diff --check: PASS
```

Canonical structured result revision: `sha256:6cc5ffb1a403ccb0d4db394af47a2affd748763066458a637d978ad7660d1d68`。

Canonical APPLY result manifest: `sha256:c4db0dcc2858f7bdc3387b42e9954b58c9853f023ad7624d8545f1c745d50626`。

<!-- workflow-record: {"kind":"result","name":"apply","revision":"sha256:7050096ecc914c3add6191699c47f8d6382909fa920de56630ba0faef7c3b222","value":"completed"} -->

## Remediated Task Checkoff verdict

- Gate: Task Checkoff
- Judge identity: Claude Code / GPT-5.6-sol / fresh read-only Task Checkoff Judge
- Issued at: 2026-07-17T01:45:51Z
- Input revision: `sha256:6c2079add6b3beff52ee78d2c7d2d31fd6629a00b5fe06365e9aa93d45fd233a`
- Structured result revision: `sha256:6cc5ffb1a403ccb0d4db394af47a2affd748763066458a637d978ad7660d1d68`
- Verdict: **PASS**
- Disposition: Tasks 1–5 and 7 remain accepted; Task 6 remains unchecked and SYNC-owned; no remediation remains.

<!-- workflow-record: {"kind":"verdict","name":"task-checkoff","revision":"sha256:623c87c0c4db04af7b62ee634ad3b56c36b6451bd03e6789e01c2bf36565184b","value":"PASS"} -->

## Archive-closure validator remediation

- Root cause: `validate_status_files` treated a valid repository with zero active changes as a missing-status error after the final change was archived.
- RED: `test_allows_repository_with_only_archived_changes` failed with `status.missing`.
- GREEN: zero active changes now return cleanly, while `test_each_tracked_active_change_requires_its_own_status` still enforces `.status.json` for every existing active change.
- Full suite: 52 tests PASS.
- Scope change: none.

### Focused Task Checkoff

- Gate: Task Checkoff
- Judge identity: Claude Code / GPT-5.6-sol / independent read-only Task Checkoff Judge
- Issued at: `2026-07-20T03:17:49Z`
- Input revision: `sha256:623c87c0c4db04af7b62ee634ad3b56c36b6451bd03e6789e01c2bf36565184b`
- Result revision: `sha256:2865204142370511e9034c46b8ad79a1f157d2415edde39f41f45eaf15584f36`
- Apply-result manifest: `sha256:7050096ecc914c3add6191699c47f8d6382909fa920de56630ba0faef7c3b222`
- Verdict: **PASS**
- Finding dispositions: focused regression accepted; active-change status enforcement preserved; no scope or normative acceptance change.
- Required remediation: none.
- Task 6 remains unchecked and SYNC-owned.

## Next

Run focused Implementation Review recheck on the accepted remediation set.
