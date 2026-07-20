# <目标系统名称> 团队约定

## 文档性质与边界

本文定义团队维护目标系统时使用的工程协作、OpenSpec 资产和变更治理规则。

**本文不是目标系统架构说明。** Producer、Worker、Critic、Judge、Committer、Host 或 Gate 是工程 workflow 职责；这些职责不代表目标系统架构中的服务、进程、业务角色或部署组件。目标系统架构以 `technical-design.md` 和相关 `openspec/specs/*` 中的已验证事实为准。

## OpenSpec 资产与正式权威

- `openspec/system/`：目标系统当前稳定的身份、业务、架构、演进和团队约定；
- `openspec/specs/`：模块 / 领域当前 normative requirements；
- `openspec/changes/<change>/`：单次变更的 scope、design、plan、tasks、delta、evidence 和 verdicts。

OpenSpec 是唯一正式产物层。同一 change 不得在 `docs/superpowers/*`、`.claude/plans/*` 或其他目录维护并行正式设计、计划、评审或验证副本。源码、测试、配置和运行信号是实现或验证证据，不替代 OpenSpec authority。

## 目标系统团队责任

用目标仓库实际团队和职责填写本节；不要用 workflow 角色代替产品所有权。

| 团队 / 角色 | 拥有的系统范围 | 决策权限 | 值班 / 运行责任 | 联系或升级路径 |
|---|---|---|---|---|
| `<团队或角色>` | `<模块、数据或业务能力>` | `<可决定什么>` | `<责任>` | `<路径>` |

## 用户与变更 authority

- 用户或用户显式授权者是 scope、non-goals 和 normative acceptance 的默认 authority；
- Producer 可在初始 PROPOSE 中，根据用户已批准的意图和现有 system/spec 事实起草 proposal、design、plan、tasks 与 delta acceptance；
- 初始草案完成后，任何会改变 scope、non-goals 或 normative acceptance 语义的调整，都必须由用户或显式 delegated authority 决定；
- Reviewer/Judge 可以要求在冻结契约内修复，但不能静默扩大或重写契约；
- 安装依赖、修改全局目录、触发外部副作用或接受高风险例外前，必须获得用户授权。

## 工程 workflow 职责

下列职责只用于变更生产、检查和状态写入；它们不是目标产品的模块图。

| Workflow 职责 | 可以做 | 不可以做 |
|---|---|---|
| Producer | 生产 proposal/design/plan/code/tests/evidence | 独自接受关键产出或勾选自己的任务 |
| Worker | 执行有边界的 delegated outcome 并返回证据 | 改写 scope、acceptance、task status 或 verdict |
| Critic / Reviewer | 在冻结 revision 上提出候选 finding | disposition finding、写状态或边审边改 |
| Judge / Checker | 按 acceptance 和证据裁决 | 实施修复、扩大 scope 或写入实现 |
| Committer / Host | 按已裁决结果做最小状态写入和流程闭合 | 重新解释 verdict 或加入未裁决变化 |

如果实际流程不使用某个职责，删除对应行；不要为了匹配模板而虚构 Agent 或组件。

## Task Checkoff

- task 以可独立验收的 outcome 为单位；
- task contract 与 task status 使用不同 revision；
- Producer/Worker 不能写自己的 checkbox；
- Worker 返回 `completed` 只表示执行结束，不等于 acceptance PASS；
- Checker/Judge 或 Mechanical Judge 验收后，由不同 Committer 或确定性机制写状态；
- task 语义变化必须显式 replan，并 stale 相关 verdict。

## Direct / Delegated Apply

- 默认 Direct Apply；仅在需要上下文隔离、不同能力或独立并行 outcome 时委派；
- Host handoff 必须包含 input revision、acceptance、allowed/forbidden files、required evidence 和 stop conditions；
- Worker 内部 plan/generate/review/repair/verify 不升级为 outer task 或 Gate；
- Worker 返回一个 structured result，Host 负责检查范围、证据和下一 gate；
- 遇到 scope/non-goal/normative acceptance 变化时，Worker 返回 blocked/request，等待 authority 决定。

## Review 与 Gate

- 同一 review round 使用冻结的 revision / manifest；
- round 完成前不边审边改；
- 汇总全部 reviewer terminal states 与 provenance 后再裁决；
- remediation 后默认 focused recheck；
- 只有 scope、normative acceptance、目标系统主架构或高风险边界改变时，才重新 broad review；
- workflow 的 Gate verdict 不得被描述成目标系统运行状态。

## 状态与回执

- Gate verdict：`PASS / FAIL / BLOCKED / STALE`；
- change lifecycle：`active / blocked / paused / failed / completed`；
- runtime liveness 以实际 harness / process 状态为准；聊天回执只是派生视图；
- 不得根据计划或预期声称任务、进程或部署仍处于 active。

## 图与设计约定

- normal / large change 在 `design.md` 记录 Diagram Decision；
- 跨模块、系统、角色、时序、状态或异常分支复杂时使用 Mermaid；
- 图必须说明回答什么问题、刻意不展开什么；
- workflow 协作图只能解释工程流程，不能替代 `technical-design.md` 的目标系统架构图。

## 接入与依赖安全

- 新仓库先建立由目标系统事实填充的最小 system baseline，再推进需要 system context 的 normal / large change；
- 旧仓库先盘点现有权威事实，避免把模板、插件示例或历史设计直接复制成当前 baseline；
- 缺少依赖或插件资产时，先报告缺失项、原因、准备动作和影响；
- 未经用户授权，不安装工具、不修改全局目录、不改当前 change 目标之外的插件资产，也不执行外部副作用命令。

## 维护规则

- 变更完成时，将稳定行为同步到 specs，将稳定系统 / 团队事实同步到 system；
- 目标系统的业务或架构变化不能只写在本协作文档中；
- 团队、authority、review、checkoff、delegation 或依赖安全规则变化时，SYNC 必须评估并更新本文档；
- 不用更多 Agent、Gate 或文档替代明确的责任、revision、acceptance 和停止语义。
