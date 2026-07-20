---
name: change
description: Use when an OpenSpec repository needs to classify, create, continue, review, verify, sync, or archive a tracked change; also use when a bugfix must be routed between tracked change and pure debug.
---

# OpenSpec Workflow Change

## 定位

`openspec-workflow:change` 是 OpenSpec 仓库的单一低摩擦入口。

- **OpenSpec / Outer Owner**：从用户取得 goal/scope/acceptance 决策，拥有生命周期、正式 artifact 和 outer task/Gate 权威。
- **Superpowers / inner workflow**：阶段内分析、计划、实现、review、debug、verification 方法。
- **Bridge**：只序列化已授权输入、冻结/哈希 snapshot、路由 structured result、收集 provenance、调度 Gate；不定义 contract/acceptance。
- **Critic**：对冻结 snapshot 产生候选 finding；不裁决、不扩 scope、不写状态。
- **Judge / Adjudicator**：独占语义归并、finding disposition、remediation set 和 Gate verdict。
- **Committer**：按 Judge verdict 或 runtime event 做最小状态写入。
- **Plugin**：打包 skill、references、templates 和只读 Critic/Judge agents。

用户只需说明目标，不需要理解内部角色或技能名称。

## 何时使用

- 仓库使用 `openspec/` 作为正式工作流；
- 请求要创建、继续、review、verify、sync 或 archive tracked change；
- 请求会改代码并可能同步 OpenSpec；
- bugfix 需要判断 tracked change 或 pure debug；
- 请求涉及 workflow/system/spec/change artifact 治理。

## 何时不要使用

- 纯问答；
- 一次性临时脚本或不会沉淀的操作；
- 不改代码、不改 OpenSpec 的普通讨论；
- 当前已在活跃 OpenSpec workflow 中且会形成嵌套 outer workflow。

## 硬规则

- OpenSpec 是唯一正式产物层；同一 change 不创建并行正式副本。
- normal/large change 必须先读取 system context，并创建 `design.md`。
- 实施者不能成为关键结果的唯一验收者，也不能写自己的 task checkbox。
- Critic 只产生候选 finding；Judge 独占 disposition/verdict；Committer 不得改写 verdict。
- 多 Critic Review 必须基于同一 frozen revision；本轮结束前不得边审边改。
- Critic finding 不得自动扩大 scope。scope/non-goals/normative acceptance 变化由用户或用户显式授权者决定。
- Gate verdict 只使用 `PASS / FAIL / BLOCKED / STALE`；运行活性由 lifecycle state 表达。
- stale verdict 不得推进状态。
- Superpowers/inner workflow 返回 structured result；Gate 消费结果和 evidence，不默认重做同类方法。
- Delegated Apply 委托 outcome task；内部 plan/generate/review/repair/verify 不升级为 outer task/gate。
- Worker 不写 `tasks.md`、`.status.json`、Gate verdict 或 outer artifact authority。
- Archive 前必须完成 Sync decision 和 artifact consolidation。

## 入口分类

```text
User intent
  ├─ Q&A / temporary operation → no tracked change
  ├─ bug / defect
  │   ├─ changes spec/system behavior → tracked change
  │   └─ no behavior contract change → pure debug
  └─ non-bug change
      ├─ trivial → minimal tracked shell
      ├─ normal → full workflow
      └─ large → full workflow + stronger evidence/possible delegation
```

| Scale | 判断 | Path |
|---|---|---|
| trivial | 不改 API/数据模型/行为约定，不引入依赖，局部小改 | fast path |
| normal | 边界清晰的 tracked change | full workflow |
| large | 改变 system/process/architecture/collaboration 边界，或适合独立并行拆分 | full workflow + multi-Critic/possible delegation |
| pure debug | 不改变 spec/system 行为的独立修复 | systematic debugging → fix → verification |

拿不准时提高风险审查强度，但不要只因文件多升级 large。

## Lifecycle 与状态

Tracked lifecycle：

```text
EXPLORE → PROPOSE → APPLY → REVIEW → VERIFY → SYNC → ARCHIVE
```

Gate verdict：

- `PASS`：当前 dependency manifest 满足 Gate；
- `FAIL`：当前契约内有可修复 blocker；
- `BLOCKED`：缺用户决定、权限或外部事实，停止自动执行；
- `STALE`：输入 revision 已变化，需基于新 manifest 重新裁决。

Lifecycle state：

- `active`：存在 active execution；
- `blocked`：等待 blocker 解除；
- `paused`：无 active execution，但存在安全 resume point；
- `failed`：无有效 result 且无安全 resume point；
- `completed`：当前 phase 完成。

聊天回执是派生视图，不能覆盖 artifact、verdict 或 runtime liveness。

## System Context

normal/large change 先读：

1. `openspec/system/README.md`
2. `openspec/system/business-design.md`
3. `openspec/system/technical-design.md`
4. 必要时 `evolution.md`、`team-conventions.md`

缺失或过期时，先修 baseline 再推进复杂 change。准备依赖或修改全局环境前必须获得用户授权。

## Workflow Composition

统一外层/内层协议见 `reference/workflow-composition.md`。

```text
Outer OpenSpec context
→ Phase/Task Input + dependency manifest
→ Superpowers / Worker / domain subworkflow
→ Structured Result + evidence refs
→ Bridge routing
→ Gate acceptance
→ Committer state write
```

Outer workflow 拥有 scope、acceptance、正式 artifact、task state 和 Gate verdict。Inner workflow 拥有方法、内部步骤和局部循环。Inner result 必须带 `input_revision`、`result_revision`、exhaustive `files_changed`、evidence、deviations 和 `safe_resume_point`，但不是 outer PASS。

## Review Transaction

Review mode 显式为 `independent | multi_critic`。Independent Judge 直接检查 frozen snapshot；Multi-Critic 时 inner review executors 就是冻结 Critic set，其 collected output 就是 structured review result，不再运行第二套等价 broad review。

```text
Outer Owner authorizes contract
→ Bridge writes canonical manifest + freezes snapshot/round
→ Critics review same digest (when multi_critic)
→ Bridge waits for complete terminal set and preserves provenance
→ freshness checker recomputes manifest
→ Judge merges/dispositions and emits PASS/FAIL/BLOCKED/STALE
→ freshness checker rechecks
→ Committer records unchanged payload/state
```

Canonical Critic terminal status：`completed | failed | timed_out | excluded | blocked_input`。Snapshot 冻结持续到 verdict 记录完成。

Finding disposition：

- `CONTRACT_VIOLATION`：blocking；
- `INTERNAL_INCONSISTENCY`：blocking；
- `NON_BLOCKING_IMPROVEMENT`：follow-up/known risk；
- `SCOPE_CHANGE`：等待用户或 scope authority；
- `INVALID_DUPLICATE_STALE`：丢弃。

修复后默认 focused recheck。只有 scope、normative acceptance、主架构或高风险边界变化时重新 broad review。

## Apply Readiness

Canonical Apply Readiness dependencies：proposal scope/non-goals、`design.md`、delta normative acceptance、`plan.md`、`task_contract_revision`，以及 Judge 实际使用的 validation/Diagram evidence。完整算法和其他 Gate dependency sets 只以 `reference/artifact-model.md` 为准。

Bridge 为 Gate 输入写 change-local machine manifest 并生成 SHA-256 digest。`apply-readiness.md` 是 verdict 输出，不是要求预先 PASS 的输入。Judge PASS 后，Committer 原样登记带 identity/timestamp 的 payload、machine record 和 manifest reference，再更新 `.status.json`。

## Task Checkoff

`tasks.md` 保持简单 checklist，但区分：

- `task_contract_revision`：outcome/acceptance/task 语义；
- `task_status_revision`：checkbox/evidence/status。

status-only 更新不使 Apply Readiness stale；task 语义变化必须使相关 verdict stale。

Direct/Delegated Apply 均要求 Checker/Judge 或 Mechanical Judge 验收。Producer/Worker 无论证据是否充分，都不能写自己的 checkbox；由不同 Agent 的 Committer或确定性机制写入。

## Direct 与 Delegated Apply

默认 Direct Apply。需要上下文隔离、不同能力或真正独立任务时使用 Delegated Apply：

```text
Outer Owner obtains outcome/acceptance decision
→ Bridge serializes handoff + input manifest
→ Worker runs inner workflow
→ Worker returns result_revision + exhaustive files/evidence/deviations/blocker
→ Bridge routes complete package without converting status to PASS
→ Checker/Judge accepts outcome
→ Committer updates task status
```

详细规则见 `reference/delegation.md`。

## Artifacts 与 Authority

| Concern | Authority / writer |
|---|---|
| scope/non-goals | `proposal.md`；Producer 在初始 PROPOSE 按用户 intent 起草，后续变化由用户/scope authority 批准 |
| technical design | `design.md`；Producer 起草初始方案，readiness 后只按当前契约 blocker 修改 |
| normative acceptance | delta spec requirements/scenarios；初始稿来自用户 intent，后续语义变化需用户批准 |
| implementation strategy | `plan.md` |
| task contract/status | `tasks.md`；状态由非实施者 Committer/确定性机制写 |
| implementation evidence | `implementation.md`；Producer/Worker 写 |
| review evidence/verdict | `review.md`；Bridge 写 provenance，Committer登记 Judge verdict |
| verification evidence/verdict | `verify.md`；executor 写 evidence，Committer登记 Judge verdict |
| lifecycle | `.status.json`；Committer 写 |
| runtime liveness | harness/process registry |

完整规则见 `reference/artifact-model.md`。

## Gate 强度

- Mechanical Judge：schema、hash、测试、文件扫描、closure completeness；
- Checklist Judge：低风险明确 checklist；
- Independent Judge：关键语义状态跃迁；
- Multi-Critic + single Judge：large/high-risk critical review。

“多视角”不等于多个独立 verdict。Critics 产生信息，单一 Judge 裁决。

## Closure

Sync completeness、Diagram Decision presence、artifact consolidation、archive structure 默认机械检查。只有唯一权威吸收、风险接受等存在语义歧义时才升级独立 Archive Judge。SYNC/ARCHIVE 不启动新的开放式设计 review。

## 用户回执

```text
Current gate: <gate>
Gate invoked: yes | no
Gate verdict: PASS | FAIL | BLOCKED | STALE
Lifecycle state: active | blocked | paused | failed | completed
Why: <one-line reason>
Next: <next action>
Artifacts: <paths>
```

回执只展示权威状态，不创造状态。

## Reference Index

- State gates / Review Transaction → `reference/state-gates.md`
- Workflow composition / Phase Result → `reference/workflow-composition.md`
- Artifact/state authority → `reference/artifact-model.md`
- Delegated Apply → `reference/delegation.md`
- Fix path → `reference/fix-path.md`
- Diagram rules → `reference/diagram-rules.md`
- Archive consolidation → `reference/archive-consolidation.md`
- Bootstrap / dependency readiness → `reference/bootstrap.md`
- Templates → `templates/*`
