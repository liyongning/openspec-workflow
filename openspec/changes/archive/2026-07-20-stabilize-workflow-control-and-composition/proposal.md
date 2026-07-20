# Proposal: 稳定工作流控制与组合边界

## Why

`openspec-workflow` 的上一轮升级解决了几类真实问题：

- APPLY 前由多个 Agent 审查 proposal、design、plan 和验收标准，降低单一 Agent 的方案盲区；
- APPLY 可委托给 subagent 或其他 Agent，隔离主 Agent 上下文并减少思维惯性；
- Task 完成不再由同一个 Agent 同时担任实施者和裁判，关键状态跃迁采用多角色职责分离；
- `design.md` 集中技术方案、图、边界和 Sync Impact，使 proposal、plan 等产物恢复单一职责；
- Diagram Decision 和 System/Spec Sync Impact 由结构化设计约束显式保留。

这些方向应继续保留。但三个真实 change 暴露出新的系统性问题：

1. 多视角 Reviewer 的候选建议可以直接演化成当前 change 的阻塞要求，导致每轮 review 都扩大 scope，change 无法收敛；
2. 并发 Reviewer 没有绑定同一冻结 revision，也没有等待整轮结果后统一归并，早返回的 finding 会触发 artifact 修改，使仍在运行的 review 和既有 verdict 失效；
3. Delegated Apply 和 Production UI Loop 等内层 workflow 被外层 OpenSpec 逐步骤包装成 task、handoff 和 gate，产生重复治理；
4. OpenSpec 与 Superpowers 缺少明确的阶段结果交接协议，Superpowers 已执行阶段方法后，OpenSpec 环节可能再次运行相同分析、review 或 verification；
5. workflow phase、task、gate verdict、artifact revision、运行活性分散在多处表达，缺少每类状态的唯一 authority；
6. 多角色职责分离存在，但 Critic、Judge、Committer 的权限和结果归并语义不完整，导致职责数量增加而决策仍不一致。

本 change 将完成上一轮升级缺失的第二半：保留质量控制能力，同时增加 scope closure、review transaction、workflow composition 和 state authority，使流程能够稳定收敛。

## What Changes

- 明确 Producer、Worker、Critic、Judge/Adjudicator、Committer 的职责和权限边界；
- 将多 Agent Review 改为基于冻结 snapshot 的完整 review round：并发 Critic 只产生候选 finding，统一归并后由单一 Judge 给出 verdict；
- 引入 finding disposition，区分契约违反、内部不一致、非阻塞改进、scope change、重复或陈旧 finding；
- 保持 `tasks.md` 简洁，但要求 task 在 APPLY 中语义稳定，实施者不能给自己打勾，完成必须由独立检查或机械证据确认；
- 将 Delegated Apply 的委托边界定义为可独立验收的 outcome task，不再把内层执行步骤提升为外层 task/gate；
- 定义通用 Workflow Composition Contract，同时覆盖 OpenSpec ↔ Superpowers 和 OpenSpec task ↔ domain subworkflow；
- 建立 consume-not-rerun 规则：Superpowers 负责阶段内执行，OpenSpec Gate 消费结构化结果并判断状态跃迁，不默认重做同类方法；
- 为 verdict 绑定 scope/artifact revision 和 evidence，artifact 变化时旧 verdict 自动失效；
- 为 workflow phase、task state、review verdict、verification evidence、runtime liveness 指定唯一 authority；
- 保留 Diagram Decision、Sync Impact、职责分离和独立验收，但机械检查不再默认升级成多 Agent 语义 review；
- 增加可配置预算和停止语义作为熔断保护，不写死通用 Agent 数、review 轮次或工具调用数。

## Capabilities

### New Capabilities

- `review-transaction`: 冻结 revision、多 Critic 并发、统一 finding 归并和单一 verdict 的 review 事务。
- `workflow-composition`: 外层 OpenSpec 生命周期与内层 Superpowers/domain workflow 的所有权和结果交接协议。
- `state-authority`: 每类 workflow 状态的唯一 authority、writer 和 revision freshness 规则。

### Modified Capabilities

- `openspec-workflow-governance`: 调整多角色职责、Apply Readiness、Task Checkoff、Delegated Apply、Review、Verification、Sync 和 Archive 的控制语义。

## Impact

预计影响：

- `skills/change/SKILL.md` 及相关 references；
- Delegated Apply、Judge 输入/输出、task handoff/result 等 templates；
- plugin-local Agent 职责描述；
- `README.md` 的生命周期、角色和 OpenSpec/Superpowers 分工说明；
- `openspec/specs/openspec-workflow-governance/spec.md`；
- `openspec/system/business-design.md`、`technical-design.md`、`evolution.md`，必要时更新 `team-conventions.md`；
- 校验脚本或轻量 schema，用于 snapshot、revision、verdict freshness 和状态一致性检查。

不改变：

- 插件名 `openspec-workflow`；
- 主 skill 名和公开调用名；
- OpenSpec 作为唯一正式产物层；
- Superpowers 负责阶段内方法的总体定位；
- 不要求实现完整通用 workflow engine；
- 不引入固定、全局统一的 Agent 数或 review 次数限制。
