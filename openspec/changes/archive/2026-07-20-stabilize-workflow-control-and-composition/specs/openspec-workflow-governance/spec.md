## ADDED Requirements

### Requirement: Review Round SHALL use one frozen revision

系统 SHALL 在多 Agent Review 开始前冻结受审 artifact、scope 和 acceptance revision，并要求本轮所有 Critic 声明同一 revision。

#### Scenario: Critics review one snapshot
- GIVEN proposal、design、plan、tasks 和 delta specs 已形成 revision R
- WHEN Bridge 启动一个多 Critic review round
- THEN 所有 Critic SHALL 审查 revision R
- AND 在本轮完成前受审 artifact SHALL NOT 因早到 finding 被修改

#### Scenario: Artifact changes during review
- GIVEN review round 正在审查 revision R
- WHEN 受审 artifact 被修改并形成 revision R+1
- THEN revision R 的未完成结果和 verdict SHALL 被标记为 stale
- AND 系统 SHALL NOT 将 R 与 R+1 的 finding 合并成一个有效 verdict

### Requirement: Multi-agent review SHALL separate criticism from adjudication

系统 SHALL 将候选问题发现与 Gate 裁决分离。Critic MAY 提出 finding，但 SHALL NOT 扩大 scope、修改 artifact、写入状态或单独决定 Gate verdict。

#### Scenario: Complete round is adjudicated once
- GIVEN 多个 Critic 已对同一 revision 返回结果
- WHEN 本轮冻结的 Critic 集合已全部完成、失败、超时或被显式排除
- THEN Bridge SHALL 收集全部结果、保留 provenance，并且只标记内容完全相同的重复项
- AND Judge/Adjudicator SHALL 独占 findings 的语义归并、最终 disposition、remediation set 和 PASS、FAIL 或 BLOCKED verdict
- AND Committer SHALL 只根据该 verdict 更新状态

#### Scenario: Early finding arrives
- GIVEN Critic A 先于 Critic B 返回 finding
- WHEN Critic B 仍在审查同一 snapshot
- THEN Bridge SHALL NOT 因 Critic A 的结果修改受审 artifact
- AND SHALL 等待本轮归并点后再决定修复

### Requirement: Findings SHALL be dispositioned against current scope

每条 finding SHALL 被分类为契约违反、内部不一致、非阻塞改进、scope change，或无效/重复/陈旧 finding。Critic 建议 SHALL NOT 自动成为当前 change 的 blocking requirement。

#### Scenario: Finding violates current acceptance
- GIVEN finding 证明当前设计违反已冻结 acceptance
- WHEN Judge 执行 finding disposition
- THEN finding SHALL 标记为 blocking contract violation
- AND 当前 Gate SHALL NOT PASS，直到 finding 被修复并重新核验

#### Scenario: Finding proposes a new capability
- GIVEN finding 提议当前 scope 和 acceptance 未要求的新能力
- WHEN Judge 执行 finding disposition
- THEN finding SHALL 标记为 non-blocking improvement 或 scope change
- AND SHALL NOT 静默写入当前 proposal、design、spec 或 tasks

#### Scenario: Scope change is accepted
- GIVEN 用户或用户显式授权的 scope authority 接受一个 scope-change finding
- WHEN proposal scope、non-goals 或 normative acceptance 被更新
- THEN 系统 SHALL 创建新的 scope revision
- AND 依赖旧 scope revision 的 readiness verdict SHALL 失效

#### Scenario: Judge receives a scope-change finding
- GIVEN Judge 将 finding 分类为 scope change
- WHEN 用户尚未接受或拒绝该变化
- THEN 当前 Gate SHALL 返回 BLOCKED
- AND Judge、Critic、Bridge、Producer 或 Worker SHALL NOT 自动修改 scope 或 normative acceptance

### Requirement: Task Checkoff SHALL preserve role separation

关键 task 的实施者 SHALL NOT 成为其唯一完成裁判。`tasks.md` MAY 保持简单 checklist，但 task 含义在 APPLY 中 SHALL NOT 为适配实施结果而静默改变。

#### Scenario: Direct implementation requires independent acceptance
- GIVEN Producer 直接完成一个 task
- WHEN task 准备勾选
- THEN 独立 Checker/Judge 或充分的 Mechanical Judge 证据 SHALL 对照原 task 验收
- AND 无论采用语义或机械验收，Producer SHALL NOT 写入自己的 checkbox
- AND PASS 后 SHALL 由不同 Agent 的 Committer 或确定性状态机制更新 checkbox

#### Scenario: Delegated worker returns completed
- GIVEN Worker 返回 completed 和 evidence
- WHEN Host 接收 Worker result
- THEN Worker result SHALL NOT 自动等于 task PASS
- AND Host 或独立 Judge SHALL 核验 evidence 后由 Committer 更新 checkbox

#### Scenario: Task meaning must change
- GIVEN APPLY 中发现原 task outcome 或 acceptance 需要改变
- WHEN Agent 提议修改 task 含义
- THEN `task_contract_revision` SHALL 改变
- AND 相关 readiness 或 checkoff verdict SHALL 失效

#### Scenario: Task status changes without contract change
- GIVEN Committer 根据 PASS verdict 更新 checkbox、evidence reference 或执行状态
- WHEN task outcome 和 acceptance 未改变
- THEN 只有 `task_status_revision` SHALL 改变
- AND Apply Readiness verdict SHALL NOT 因 status-only 变化而失效

### Requirement: Delegated Apply SHALL delegate outcomes rather than internal steps

Delegated Apply 的外层 task SHALL 对应可独立验收的 outcome。内层 workflow MAY 管理自己的计划、生成、review、repair 和 verification 步骤，但这些内部步骤 SHALL NOT 自动成为外层正式 task、handoff 或 Gate。

#### Scenario: Production UI Loop runs inside one task
- GIVEN 一个 task 的 outcome 是完成某 fixture 的生产实现和视觉验收
- WHEN Worker 在内部执行 plan、generate、render、review、repair 和 verify
- THEN outer workflow SHALL 只接收一个 result/evidence package
- AND SHALL 只对最终 outcome 执行一次 outer Task Checkoff

#### Scenario: Inner workflow needs scope change
- GIVEN inner workflow 发现当前 acceptance 无法实现或需要扩大 scope
- WHEN inner workflow 返回结果
- THEN 它 SHALL 返回 blocked 或 scope-change request
- AND SHALL NOT 直接修改 outer proposal、design、spec、tasks 或状态

### Requirement: OpenSpec and Superpowers SHALL use a phase result contract

OpenSpec SHALL 拥有生命周期、正式 artifact、scope、acceptance 和状态；Superpowers SHALL 拥有阶段内执行方法。Bridge SHALL 接收 Superpowers 的结构化阶段结果，并由 OpenSpec Gate 验收，不默认重复执行同类方法。

#### Scenario: Superpowers completes planning
- GIVEN Superpowers 已完成 brainstorming 或 planning 并产出当前 revision 的 proposal/design/plan 结果
- WHEN OpenSpec Apply Readiness 开始
- THEN Gate SHALL 验收目标、scope、acceptance、证据和 open questions
- AND SHALL NOT 默认重新执行等价 brainstorming 或 planning

#### Scenario: Superpowers completes code review
- GIVEN Superpowers 已对 implementation revision I 完成 code review 并返回 findings
- WHEN OpenSpec Implementation Review Gate 运行
- THEN Gate SHALL 消费该 findings 和 evidence
- AND SHALL NOT 默认启动等价 broad code review

#### Scenario: Phase result is persisted without duplicate authority
- GIVEN inner workflow 返回 structured Phase/Task Result
- WHEN Bridge 需要跨 turn 或 resume 保存结果
- THEN APPLY outputs/evidence SHALL 写入 `implementation.md`，REVIEW 写入 `review.md`，VERIFY 写入 `verify.md`
- AND `.status.json` SHALL 只保存 lifecycle 和 result/verdict reference
- AND 系统 SHALL NOT 创建第二套并行正式 phase-result artifact

#### Scenario: Phase result is stale
- GIVEN Superpowers result 对应 revision R
- WHEN Gate dependency manifest 已变为 revision R+1
- THEN Bridge SHALL 将 result 标记为 stale
- AND MAY 重新执行受影响的方法或要求 focused update

### Requirement: Workflow composition SHALL preserve outer authority

任何 inner workflow SHALL 只拥有内部执行步骤和局部循环。Outer OpenSpec workflow SHALL 保留 goal、scope、acceptance、正式 artifact、task state 和 Gate verdict 的唯一控制权。

#### Scenario: Inner agent spawns helpers
- GIVEN Worker 或 Superpowers 内部使用其他 Agent 或工具
- WHEN helper 返回局部结果
- THEN helper SHALL NOT 获得 outer task、Gate 或 phase 状态写入权
- AND inner workflow owner SHALL 汇总成一个 outer result package

### Requirement: Verdicts SHALL be bound to gate-declared evidence and revision

每个 Gate SHALL 声明输入 dependency manifest，并以 SHA-256 digest 标识受审 revision。只有 manifest 中的依赖变化才使该 Gate verdict stale；status-only 变化 SHALL NOT 触发无关 verdict 失效。

#### Scenario: Apply Readiness PASS becomes stale
- GIVEN Apply Readiness 对 proposal scope、design、delta spec normative acceptance、plan 和 `task_contract_revision` 的 manifest R 返回 PASS
- WHEN 其中任一依赖发生语义修改并形成 manifest R+1
- THEN 旧 PASS SHALL 标记为 stale
- AND APPLY SHALL NOT 基于旧 PASS 启动或继续

#### Scenario: Checkbox update does not stale readiness
- GIVEN Apply Readiness 对 manifest R 返回 PASS
- WHEN Committer 只更新 task checkbox、evidence reference 或聊天 receipt
- THEN Apply Readiness dependency manifest SHALL 保持 R
- AND readiness PASS SHALL 保持有效

#### Scenario: Committer receives FAIL
- GIVEN Judge 对 revision R 返回 FAIL
- WHEN Committer 更新状态
- THEN Committer SHALL 保留 FAIL 并使当前 Gate 不前进
- AND SHALL NOT 将 verdict 改写为 PASS

### Requirement: Each state concern SHALL have one authority

系统 SHALL 使用以下唯一 authority 和 writer：Producer 在用户接受 scope/acceptance change 后写 `proposal.md` 和 delta spec；Producer 按已接受 blocker 写 `design.md` 和 `plan.md`；Producer/Worker 写 `implementation.md` outputs/evidence；Producer 写 task contract，但不同 Agent 的 Committer 或确定性机制写 task status；Committer 写 `.status.json` lifecycle；Bridge 写 `review.md` 的 snapshot/provenance，Committer 原样登记 Judge 的 `apply-readiness.md`、`review.md` 和 `verify.md` verdict；Superpowers/verification executor 写 `verify.md` evidence；harness/process registry 独占 runtime liveness。用户 receipt SHALL 是派生视图。

`proposal.md` 管理 scope/non-goals，`design.md` 管理技术设计，delta spec requirements/scenarios 管理 normative acceptance，`tasks.md` 管理 task contract/status，`.status.json` 管理 lifecycle。下游 artifact 与上游 authority 冲突时 SHALL 服从上游 authority。用户是 scope/non-goals/normative acceptance 变化的默认 authority，除非用户显式委托其他主体。

#### Scenario: Lifecycle state is written
- GIVEN Judge 返回绑定当前 revision 的 Gate verdict
- WHEN workflow phase 或 active gate 需要更新
- THEN Committer SHALL 在 `.status.json` 写入最小 lifecycle state 和 verdict reference
- AND SHALL NOT 将 finding、测试日志或设计叙事复制为第二份状态 authority

#### Scenario: Lifecycle state follows the minimum schema
- GIVEN `.status.json` 被创建或更新
- WHEN 系统校验 lifecycle state
- THEN `phase`、`state`、`active_gate`、`current_scope_revision`、`latest_verdict_refs`、`latest_result_refs`、`blocker`、`paused_reason` SHALL 全部存在
- AND 可空字段 SHALL 使用显式 `null`
- AND `phase`、`state` 和 verdict SHALL 只使用 design 定义的枚举值

#### Scenario: Runtime process stops unexpectedly
- GIVEN workflow 计划仍有剩余步骤
- WHEN active Agent 或 process 因 EOF、provider error 或退出而停止
- THEN harness SHALL 报告 inactive
- AND lifecycle SHALL 按是否存在安全 resume point 确定为 PAUSED 或 FAILED
- AND 用户回执 SHALL NOT 仅根据计划声称任务仍在运行

#### Scenario: Chat summary conflicts with evidence
- GIVEN 聊天 summary 声称 finding 已解决
- WHEN 当前 revision 的 review 或 test evidence 仍为 FAIL
- THEN 正式 evidence 和 verdict SHALL 保持权威
- AND summary SHALL 被视为陈旧视图

### Requirement: Gate outcomes and lifecycle states SHALL have deterministic recovery semantics

系统 SHALL 区分 Gate verdict `PASS / FAIL / BLOCKED / STALE` 与 lifecycle state `active / blocked / paused / failed / completed`，并 SHALL NOT 将它们合并为同一种自动回环。

#### Scenario: Gate returns FAIL
- GIVEN Judge 发现当前契约内可修复 blocker
- WHEN Gate 返回 FAIL
- THEN Producer SHALL 接收统一 remediation set
- AND 新 revision SHALL 默认只做 focused recheck

#### Scenario: Gate returns BLOCKED
- GIVEN 缺少用户决定、权限或外部事实
- WHEN Gate 返回 BLOCKED
- THEN workflow SHALL 停止自动执行
- AND SHALL 等待 blocker 被显式解除

#### Scenario: Verdict is stale
- GIVEN verdict 的 dependency manifest 已变化
- WHEN Bridge 检查 verdict freshness
- THEN verdict SHALL 标记为 STALE 而不是 FAIL
- AND SHALL 基于新 manifest 重新裁决

#### Scenario: Runtime becomes inactive with a safe resume point
- GIVEN 计划仍有剩余工作、harness 报告无 active execution，且存在已验证 resume point
- WHEN 不缺用户决定、权限或外部事实
- THEN lifecycle SHALL 进入 PAUSED
- AND SHALL NOT 声称 IN_PROGRESS

#### Scenario: Runtime becomes inactive without a safe resume point
- GIVEN Agent/process 已终止、没有有效 result，且不存在安全 resume point
- WHEN harness 报告无 active execution
- THEN lifecycle SHALL 进入 FAILED
- AND workflow SHALL 等待用户决定 retry、replan 或 cancel
- AND SHALL NOT 自动映射为 Gate FAIL 或 BLOCKED

### Requirement: Circuit breakers SHALL be configurable and secondary to convergence rules

系统 SHALL 使用语义停止规则和可配置预算防止无限执行，但 SHALL NOT 将固定 Agent 数、review 次数或工具调用数写成所有任务通用的业务限制。

#### Scenario: Same action has no new information
- GIVEN 一次操作已失败或完成
- WHEN 没有新 revision、新 evidence、新 hypothesis 或新 method
- THEN 系统 SHALL NOT 重复同一操作

#### Scenario: Execution budget is exhausted
- GIVEN 当前会话或项目配置的时间、provider、retry 或 Agent budget 已耗尽
- WHEN 任务仍未满足 acceptance
- THEN workflow SHALL 进入 BLOCKED
- AND 用户 MAY 决定扩大预算、缩小 scope 或停止
