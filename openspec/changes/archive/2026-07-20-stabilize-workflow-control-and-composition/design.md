# Design: 稳定工作流控制与组合边界

## Technical Context

`openspec-workflow` 是 OpenSpec 与 Superpowers 的 bridge：

- OpenSpec 管理 change 生命周期、正式 artifact、scope、acceptance 和状态；
- Superpowers 管理阶段内的分析、计划、实施、review、debug 和 verification 方法；
- Bridge 负责组装阶段输入、调用阶段方法、接收结果和调度 gate；Judge 负责裁决，Committer 负责推进 OpenSpec 状态。

上一版已经引入多角色 Agent 和 Gate，解决单一 Agent 既实施又验收的问题。当前缺口不是角色数量不足，而是角色之间缺少 snapshot、归并、组合和状态提交协议。

## Design Goals

1. 保持关键状态跃迁的职责分离，禁止实施者作为唯一验收者；
2. 多视角 Review 必须提高信息质量，但不能隐式扩大 change scope；
3. 同一 review round 的所有结果必须对应同一 revision，并在完整归并后一次决策；
4. 内层 workflow 可以自由执行方法，但不能把内部步骤升级成外层正式状态；
5. OpenSpec Gate 验收 Superpowers 结果，不默认重复执行 Superpowers 方法；
6. 每类状态只有一个 authority 和 writer；
7. 质量控制强度按证据和风险决定，机械问题优先机械验证；
8. 运行预算只做可配置熔断，不替代语义收敛机制。

## Non-goals

- 不退回单 Agent 自评模式；
- 不取消 `design.md`、Diagram Decision 或 Sync Impact；
- 不禁止 subagent、其他 Agent 或内部并行；
- 不要求把 `tasks.md` 改造成完整任务数据库；
- 不为所有任务写死统一 Agent、重试或 review 数量；
- 不让 Critic、Judge 或 Worker直接修改 workflow 状态；
- 不实现通用 provider adapter 或完整持久化 workflow runtime。

## Proposed Design

### 1. Multi-role Responsibility Model

| Role | Owns | Must not own |
|---|---|---|
| Producer | proposal/design/plan/code/test/evidence 的生产 | 自己产出的关键结果的唯一验收权 |
| Worker | 一个 delegated outcome task 的实施和结果包 | task checkbox、gate verdict、outer workflow state |
| Critic | 对冻结 snapshot 提出候选 finding | scope 扩展、gate verdict、artifact 修改 |
| Judge / Adjudicator | 归并 findings，对照固定 acceptance 输出单一 verdict | 阶段执行、修复、状态写入 |
| Committer | 按正式 verdict 做最小状态提交 | 改写 verdict、扩大 scope、补做 Producer 工作 |

核心不变量：在关键状态跃迁中，Producer/Worker 不得成为唯一 Acceptance Authority。

角色分离是逻辑权限分离，不要求每个机械检查都启动独立 Agent。确定性测试、schema、hash 和 CI 可以作为 Mechanical Judge。

### 2. Review Transaction

```mermaid
sequenceDiagram
    participant P as Producer
    participant B as Bridge
    participant C as Critics
    participant J as Judge
    participant M as Committer

    P->>B: 提交待审 artifacts
    B->>B: 冻结 revision R、acceptance 和 Critic 集合
    B->>C: 并发审查同一 snapshot R
    C-->>B: 候选 findings + provenance
    B->>B: 等待完整 round，收集结果并标记精确重复
    B->>J: snapshot R + acceptance + collected findings
    J->>J: 语义归并、disposition、remediation set
    J-->>B: PASS / FAIL / BLOCKED
    B->>M: verdict + revision R
    M->>M: 原子更新 verdict/state
```

规则：

- review round 启动时冻结受审 artifact、acceptance、Critic 集合和 round ID；
- 所有 Critic 必须声明其审查 revision；
- 结果未全部返回前，不得因早到 finding 修改 artifact；
- Critic 失败、超时或被排除必须显式进入 round summary，并由 Judge 判断剩余覆盖是否足以裁决；
- Bridge 只负责完整收集、保留 provenance 和标记内容完全相同的重复项，不拥有语义分类或阻塞判断权；
- Judge 独占 findings 的语义归并、最终 disposition、remediation set 和 Gate verdict；
- Judge 只消费完整 round，不单独消费某个 Critic 的实时结果；
- 修改产生 revision R+1 后，R 上的 verdict 不再推进后续状态。

### 3. Finding Disposition

| Type | Meaning | Effect |
|---|---|---|
| `CONTRACT_VIOLATION` | 违反当前 scope/spec/acceptance | blocking |
| `INTERNAL_INCONSISTENCY` | 不扩大目标，但既有设计内部无法闭合 | blocking |
| `NON_BLOCKING_IMPROVEMENT` | 有价值但非当前契约必要条件 | follow-up / known risk |
| `SCOPE_CHANGE` | 新能力、新风险模型或 acceptance 变化 | 等待用户或用户显式授权的 scope authority 决定 |
| `INVALID_DUPLICATE_STALE` | 错误、重复或对应旧 revision | discard |

Critic 无权把 finding 自动写入 proposal/design/spec。Judge 对当前冻结契约拥有最终 disposition 权；只有 Judge 接受的 blocker 才进入本轮修复。任何改变 scope、non-goals 或 normative acceptance 的决定只能由用户或用户显式授权的 scope authority 接受。

修复后默认只执行 focused recheck。只有 scope、normative acceptance、主架构路径或高风险边界变化时，才允许新 broad review。

### 4. Apply Readiness Transaction

Apply Readiness 的固定输入为：

- `proposal.md` 中的 change scope 和 non-goals；
- `design.md` 中的技术设计和边界；
- delta spec requirements/scenarios，作为 normative acceptance 的唯一 authority；
- `plan.md` 的实施策略；
- `tasks.md` 的 task contract revision，不包含 checkbox、evidence 和状态写入。

Bridge 为这些 gate-declared inputs 生成 SHA-256 manifest digest，作为本轮 Apply Readiness revision。所有 Critic 和 Judge 必须引用同一个 digest。

`apply-readiness.md` 是 Apply Readiness verdict 的唯一记录位置。Judge 返回 verdict，Committer 将 verdict、manifest digest、evidence reference 和时间写入该文件，并在 PASS 后更新 `.status.json`。`apply-readiness.md` 不是 Judge 要求预先为 PASS 的输入。Committer 只能登记 Judge verdict，不能把 FAIL/BLOCKED 改写为 PASS。

### 5. Minimal Task Contract and Checkoff

`tasks.md` 保持 Markdown checklist。每个 task 只需表达：

- 可独立验收的 expected outcome；
- 必要 acceptance/evidence；
- checkbox 状态。

不强制所有 task 增加完整 ID、risk、owner、allowed files 等元数据。需要 delegated handoff 或机器引用时，可使用章节序号、稳定 task key 或文本 hash。

APPLY 开始后：

- 实施者不能修改 task 含义以适配结果；
- 实施者不能给自己打勾；即使机械证据充分，也必须由不同 Agent 的 Committer 或确定性状态机制写入 checkbox；
- Worker 返回 completed/partial/blocked/failed 和证据；
- Checker/Judge 或 Mechanical Judge 对照原 task 验收；
- Committer 只在 PASS 后更新 checkbox；
- 如必须修改 task 目标或 acceptance，必须显式触发 task/scope revision，并使相关 readiness/checkoff 失效。

`tasks.md` 的 revision 分为两个 concern：

- `task_contract_revision`：expected outcome、acceptance 和 task 语义的 digest；Apply Readiness 依赖此 revision；
- `task_status_revision`：checkbox、evidence reference 和执行状态；合法 checkoff 只更新此 revision，不使 Apply Readiness PASS stale。

如果 task outcome 或 acceptance 变化，`task_contract_revision` 必须变化并使相关 readiness/checkoff verdict stale。

### 6. Workflow Composition Contract

通用组合模型：

```mermaid
flowchart TD
    O[Outer OpenSpec Workflow] --> I[Phase or Task Input]
    I --> W[Inner Workflow / Superpowers / Domain Loop]
    W --> R[Structured Result + Evidence]
    R --> G[Outer Gate]
    G -->|PASS| N[Advance State]
    G -->|FAIL| F[Return focused fixes]
    G -->|BLOCKED| B[Wait for scope/permission/fact]
```

Outer workflow 拥有：

- goal、scope、acceptance；
- phase 和 task 状态；
- 正式 artifacts；
- 最终 gate verdict。

Inner workflow 拥有：

- 阶段内执行方法；
- 内部步骤和局部循环；
- 工具和内部 Agent 使用；
- result/evidence 的生产。

Inner workflow 只向外返回结构化 Phase/Task Result：

- `status: completed | partial | blocked | failed`；
- input revision/manifest digest；
- outputs；
- evidence references；
- findings/blockers；
- remaining unknowns；
- scope-change request。

Phase/Task Result 是 Agent structured output，不新增并行正式 artifact 类型。Bridge 负责路由 structured result，但由各 concern 的唯一 writer 持久化：Producer/Worker 写 APPLY outputs 和 evidence 到 `implementation.md`；Bridge 写 REVIEW snapshot、provenance 和 collected findings 到 `review.md`；Superpowers/verification executor 写 VERIFY 命令和 evidence 到 `verify.md`；Committer 写 lifecycle/result/verdict reference 到 `.status.json`。完整 result 不复制到第二套文档。

内部 Agent 或步骤不拥有 outer task/gate/state。外层不为内层每一步创建正式 task、handoff、result 和 Judge。

### 7. OpenSpec and Superpowers Bridge Contract

阶段职责：

| Phase | Superpowers / inner executor owns | Bridge owns | Judge / Committer owns |
|---|---|---|---|
| EXPLORE/PROPOSE | brainstorming、方案比较、计划方法、artifact draft | 组装输入、映射正式 artifact、冻结 review round | Judge 裁决 Apply Readiness；Committer 登记 verdict/state |
| APPLY | TDD、debug、executing plans、domain loop、result/evidence | task/result 路由和证据收集 | Checker/Judge 验收 outcome；Committer 更新 task/status |
| REVIEW | code review 方法、候选 findings | 冻结 snapshot、收集 provenance、标记精确重复 | Judge 独占语义归并、disposition、remediation set 和 verdict；Committer 登记 |
| VERIFY | 运行命令、收集环境证据 | 组装 evidence 和 dependency manifest | Judge 检查 freshness/coverage 并裁决；Committer 登记状态 |
| SYNC/ARCHIVE | 必要的收尾执行方法 | 组装 sync/consolidation evidence | Mechanical/Semantic Judge 按既定 Gate 裁决；Committer 更新 lifecycle |

Consume-not-rerun：

- Bridge 优先消费当前 revision 的 Superpowers result；
- Gate 检查 evidence 是否充分、是否覆盖 acceptance、是否对应当前 revision；
- Gate 不默认重新 brainstorm、重新规划、重新执行 broad review 或重新运行完整 verification；
- 只有 result 缺失、陈旧、证据不足或 revision 已改变时，才允许重新执行相应阶段方法；
- Superpowers 结果直接映射到 OpenSpec 权威路径，不建立 `docs/superpowers/*` 或其他正式副本。

### 8. State Authority

| Concern | Canonical authority | Unique writer / conflict rule |
|---|---|---|
| Change scope / non-goals | `proposal.md` | Producer 仅在初始 PROPOSE 或用户接受 scope change 后写入；用户拥有最终变更权 |
| Technical design / boundaries | `design.md` | Producer 只按 Judge 接受的当前契约 blocker 修改；不得覆盖 proposal 或 delta spec |
| Normative acceptance | delta spec requirements/scenarios | Producer 仅在用户接受 acceptance change 后写入；优先于 design、plan 和 task 描述 |
| Implementation strategy | `plan.md` | Producer 在 Apply Readiness 前写入；PASS 后依赖项变化会使 readiness stale |
| Implementation outputs / evidence | `implementation.md` | Producer/Worker 写实际变更、偏差和 evidence；Bridge 只路由 result reference |
| Task contract | `tasks.md` contract content | Producer 在 readiness 前或显式 replan 后写入；实施者不得为适配结果改写 |
| Task status | `tasks.md` checkbox/evidence status | 不同 Agent 的 Committer 或确定性状态机制写入；Producer/Worker 不得写自己的状态 |
| Workflow phase / active gate / blocked-paused state | `.status.json` | Committer 根据 Judge verdict 或 harness runtime event 最小写入 |
| Apply Readiness verdict | `apply-readiness.md` verdict section | Committer 原样登记 Judge 返回并让 `.status.json` 引用 |
| Review evidence / provenance | `review.md` evidence section | Bridge 写入冻结 snapshot、Critic provenance 和 collected findings；不得写 disposition |
| Implementation Review verdict | `review.md` verdict section | Committer 原样登记 Judge disposition/verdict并让 `.status.json` 引用 |
| Verification evidence | `verify.md` evidence section | Superpowers/verification executor 写入实际命令和结果；不得写 Gate verdict |
| Verification verdict | `verify.md` verdict section | Committer 原样登记 Judge verdict 并让 `.status.json` 引用 |
| Runtime liveness | harness/process registry | Harness 独占 active/inactive 事实；Committer 只把事件映射为 lifecycle state |
| User receipt | 派生视图 | Bridge 生成；永不覆盖上述 authority |

用户是 change scope、non-goals 和 normative acceptance 变化的默认 scope authority；只有用户显式委托时，其他主体才可接受 `SCOPE_CHANGE`。Judge 可以要求修复当前契约违反和内部不一致，但不能自行改变 scope。

同一 concern 只允许一个 authority 和 writer。冲突时按上表 authority 处理；下游 artifact 只能引用上游权威，不能重新定义它。

### 9. Revision and Verdict Dependencies

每个 Gate 定义自己的 input manifest，不使用“任意 artifact 变化使所有 verdict 失效”的全局规则：

- Apply Readiness 依赖 proposal scope、design、delta spec normative acceptance、plan 和 `task_contract_revision`；
- Task Checkoff 依赖对应 task contract、实现结果和 task evidence；
- Implementation Review 依赖 implementation revision、design 和 normative acceptance；
- Verification 依赖 implementation revision、normative acceptance 和 verification evidence；
- checkbox、evidence pointer、聊天 summary 等 status-only 变化不得使 Apply Readiness stale；
- 只有 Gate dependency manifest 中的输入变化，相关 verdict 才 stale。

### 10. Gate Outcome and Recovery Semantics

- `PASS`：当前 revision 满足 Gate，Committer 可推进状态；
- `FAIL`：当前契约存在可修复 blocker，返回 Producer 处理统一 remediation set；新 revision 默认 focused recheck；
- `BLOCKED`：缺少用户决定、权限或外部事实，停止自动执行；
- `STALE`：verdict 输入 revision 已变化，不代表 FAIL；必须基于新 manifest 重新裁决；
- `PAUSED`：harness 报告无 active execution，但存在已验证 resume point 且不缺用户决定/权限/外部事实；从最后有效 phase/verdict 继续，不得声称 active；
- `FAILED`：执行已终止、没有有效 result，且没有安全的自动 resume point；不自动映射为 Gate FAIL/BLOCKED，由用户决定 retry、replan 或 cancel；
- inner result 的契约/证据缺口由 Judge 返回 `FAIL`；缺用户决定、权限或外部事实返回 `BLOCKED`；provider/进程中断但存在安全 resume point 映射为 lifecycle `PAUSED`。

兼容默认：首个 APPLY 版本保留现有 critical semantic Gate 和职责分离。只有已在本设计中明确列为 mechanical/closure 的检查可降级；存在歧义时保持现有 Gate，不在 APPLY 中临场扩大降级范围。

### 11. Gate Types

Critical semantic gates：

- Apply Readiness；
- outcome-level Task Checkoff；
- Implementation Review；
- Verification。

Mechanical/closure checks：

- system context completeness；
- Diagram Decision presence；
- OpenSpec/schema validation；
- Sync completeness；
- artifact consolidation；
- archive structure。

机械检查存在语义歧义或高风险时才升级独立 Judge。

### 12. Circuit Breakers

不写死通用 Agent 数或 review 次数。使用语义停止规则和可配置预算：

- 无新 revision、新证据、新假设或新方法，不得重复同一动作；
- broad review 只能针对新的 scope/architecture revision；
- `BLOCKED` 不自动回环；
- stale verdict 不得推进状态；
- wall-clock、provider wait、Agent fan-out、retry、review budget 由项目或会话配置；
- 预算耗尽后进入 BLOCKED，由用户决定扩大预算、缩小范围或停止。

## Artifact Responsibilities

- `proposal.md`：why、scope、non-goals、用户价值；
- `design.md`：技术设计、边界、图、tradeoff、acceptance strategy、Sync Impact；
- `plan.md`：实施策略、依赖和验证策略；
- `tasks.md`：outcome-oriented checklist 和 task state；
- delta specs：稳定行为契约变化；
- `review.md`：snapshot、findings、disposition、verdict 和 remediation set；
- `verify.md`：实际命令和环境证据。

`design.md` 不是开放式 finding 工作区。Critic 原始建议先进入 review result，只有正式接受的结论才更新设计。

## Diagram Decision

- Decision: needed
- Reason: 本 change 改变多角色协作、Review 并发、OpenSpec/Superpowers 组合和状态提交，需要展示事务和所有权边界。
- Diagram types: sequence diagram、workflow composition flowchart。
- Authoritative source: 本文件中的 Mermaid source。

## System/Spec Sync Impact

- Spec: 更新 `openspec-workflow-governance`，新增 review transaction、workflow composition、state authority 和 task checkoff 语义；
- System: 更新 business/technical/evolution，使稳定系统模型反映新的职责、组合和状态边界；
- Plugin docs/source: 同步修改 skill、references、templates、agents 和 README；
- No-sync: 不适用。本 change 改变稳定 workflow 行为和系统边界，必须 Sync。

## Tradeoffs and Rejected Alternatives

### 删除多 Agent / 独立 Judge

拒绝。会退回球员兼裁判，重新引入关键环节放水风险。

### 为所有 task 增加完整结构化 schema

拒绝作为默认方案。会增加维护和文档负担。先使用角色分离、task 语义稳定和 evidence checkoff；只在机器引用需要时增加稳定 key。

### 为所有任务写死统一 Agent 数和 review 轮次

拒绝。任务规模、风险和 provider 条件差异过大。使用语义停止规则和可配置熔断。

### OpenSpec Gate 重新执行 Superpowers 方法以获得独立性

拒绝。独立性应来自验收者与生产者分离，不来自重复执行整套方法。Gate 验收 result/evidence，不默认重跑。

### 每个内层步骤都进入外层 Task Checkoff

拒绝。破坏 workflow composition，产生 handoff 和 Judge 乘法增长。

## Acceptance Strategy

至少覆盖以下压力场景：

1. 多 Critic 针对同一 proposal 返回不同 finding，只有完整归并后的统一 verdict 能推进状态；
2. Critic 提出契约外安全增强，必须分类为 non-blocking 或 scope change，不能自动写入当前 design；
3. Review 进行中 artifact 被修改，旧 review round 必须 stale，不能混用结果；
4. Direct Apply 的实施 Agent 不能给自己的 task 打勾；
5. Delegated Worker 只能返回 result/evidence，Host 或独立 Judge 验收；
6. Production UI Loop 的 plan/generate/review/repair/verify 只形成一个 outer outcome task；
7. Superpowers 已完成 code review 后，OpenSpec Gate 消费 findings，不再启动等价 broad review；
8. Superpowers 已运行 verification 后，OpenSpec Judge 检查 freshness/coverage，不默认重跑完整 suite；
9. Judge FAIL 后 Committer 不得写 PASS；
10. EOF 或 provider 失败后状态为 paused/failed，不得根据计划声称 active；
11. Diagram Decision 和 Sync Impact 缺失由机械检查发现；
12. OpenSpec strict validation 通过。

## Resolved Apply Readiness Decisions

- Phase/Task Result 使用 Agent structured output；跨 turn/resume 必需内容映射到现有 `implementation.md`、`review.md`、`verify.md`，`.status.json` 只保存 lifecycle 和 result/verdict reference；
- Gate revision 使用 gate-declared input manifest 的 SHA-256 digest，不依赖 commit，也不使用任意文件变化的全局 revision；
- `tasks.md` 分离 `task_contract_revision` 与 `task_status_revision`，checkbox-only 更新不使 Apply Readiness stale；
- `.status.json` 使用以下最小 schema；所有字段必填，允许为空的字段显式使用 `null`：

```json
{
  "phase": "explore | propose | apply | review | verify | sync | archive | done",
  "state": "active | blocked | paused | failed | completed",
  "active_gate": "string | null",
  "current_scope_revision": "sha256:<digest>",
  "latest_verdict_refs": {
    "<gate>": {
      "verdict": "PASS | FAIL | BLOCKED | STALE",
      "revision": "sha256:<digest>",
      "artifact": "relative/path.md"
    }
  },
  "latest_result_refs": {
    "<phase-or-task>": {
      "status": "completed | partial | blocked | failed",
      "revision": "sha256:<digest>",
      "artifact": "relative/path.md"
    }
  },
  "blocker": "string | null",
  "paused_reason": "string | null"
}
```
- 首个 APPLY 保留现有 critical semantic Gate；只有本设计明确列出的 mechanical/closure checks 可降级，其他降级留给后续 change；
- Gate 恢复语义按 PASS、FAIL、BLOCKED、STALE、PAUSED、FAILED 的定义实施，不在 APPLY 中临场决定。
