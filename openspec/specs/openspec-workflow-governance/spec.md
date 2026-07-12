# openspec-workflow governance

## Purpose

定义 `openspec-workflow` 插件当前稳定的治理行为，包括 OpenSpec 单一权威、插件化分发、State Gates、Producer/Judge/Committer 分离、change-time design、图示与同步决策、受控委派、可观察性、通用 fix path 和归档整合。

## Requirements

### Requirement: 保持 Bridge Workflow 的核心职责分工

`openspec-workflow` MUST 在治理状态跃迁的同时，保持 OpenSpec、Superpowers、Bridge skill 与 Plugin 的职责边界。

#### Scenario: OpenSpec 保持唯一权威产物层
- **WHEN** tracked change 产生 proposal、design、plan、task、implementation、review、verification、sync 或 archive 产物
- **THEN** 正式产物必须写入 `openspec/`
- **AND** workflow 不得在 `docs/superpowers/*`、`.claude/plans/*` 或等价位置创建并行正式产物

#### Scenario: Superpowers 保持阶段内执行纪律
- **WHEN** workflow 进入需要特定执行方法的阶段
- **THEN** Superpowers skill 可以提供阶段内部的方法和质量纪律
- **AND** Superpowers 不得成为第二套 artifact authority

#### Scenario: Bridge 保持低摩擦编排入口
- **WHEN** 用户提供工作意图
- **THEN** `openspec-workflow:change` 必须分类并路由该工作
- **AND** 除非用户询问，否则不应要求用户理解 Producer、Judge、Committer 等内部机制

#### Scenario: Plugin 只负责打包能力
- **WHEN** workflow 以插件形式分发
- **THEN** Plugin 必须打包 skill、references、templates 与 judge agents
- **AND** Plugin 不得替代 OpenSpec 的权威产物层

### Requirement: 以 openspec-workflow Plugin 统一分发

Workflow MUST 作为名为 `openspec-workflow` 的插件维护和分发，使入口 skill、规则、模板与 Judge 能够共同版本化。

#### Scenario: Plugin 与主 Skill 使用稳定命名
- **WHEN** 插件被安装或调用
- **THEN** 插件名称必须为 `openspec-workflow`
- **AND** 主 skill 名称必须为 `change`
- **AND** 完整调用名称必须记录为 `openspec-workflow:change`

#### Scenario: Plugin 根目录包含元数据
- **WHEN** 插件包被验证或发布
- **THEN** 插件根目录必须包含 `.claude-plugin/plugin.json`
- **AND** manifest 必须声明 `openspec-workflow` 的插件元数据和发布版本

#### Scenario: Plugin 包含低摩擦入口
- **WHEN** 插件包被验证或发布
- **THEN** 插件根目录必须包含 `skills/change/SKILL.md`
- **AND** 该 skill 必须承担 workflow 入口、路径路由和流程编排职责

#### Scenario: Plugin 包含用户总览
- **WHEN** 插件包被验证或发布
- **THEN** 插件根目录必须包含 `README.md`
- **AND** README 必须说明产品目的、入口、包结构、workflow 路径、State Gates、Judge、图示策略、边界与快速使用方式
- **AND** README 必须包含插件全景、生命周期和 OpenSpec/Superpowers 集成的 Mermaid 图源

#### Scenario: Plugin 包含规则与模板
- **WHEN** 插件包被验证或发布
- **THEN** `skills/change/reference/*` 必须承载 workflow 规则
- **AND** `skills/change/reference/delegation.md` 必须定义可选 worker 委派协议
- **AND** `skills/change/templates/change/*` 必须提供 change artifact 模板
- **AND** `skills/change/templates/judge/*` 必须提供 Judge 输入与 verdict 形态
- **AND** `skills/change/templates/delegation/*` 必须提供 worker handoff/result 形态
- **AND** `skills/change/templates/system/*` 必须提供 system baseline 模板

#### Scenario: Plugin 包含关键 Gate 的 Judge Agents
- **WHEN** 插件包被验证或发布
- **THEN** 必须包含 Apply Readiness、Verification、Archive 和 high-risk Task Checkoff 的 judge agents
- **AND** 这些 agents 必须与 skill 在同一插件产品中维护

#### Scenario: 未实现的运行时集成保持在范围外
- **WHEN** 需要 hooks/runtime enforcement、MCP、外部 bug 系统或具体 worker provider adapter
- **THEN** 必须通过独立 tracked change 设计和实现
- **AND** 当前 workflow 不得暗示这些能力已经内置

### Requirement: 分离 Producer、Judge 与 Committer 职责

Workflow MUST 在关键状态跃迁点分离产出、裁决和状态写入职责。

#### Scenario: Producer 不能单独通过高风险 Gate
- **WHEN** Producer 为高风险 gate 产出 proposal、design、plan、code、sync draft 或 verification evidence
- **THEN** 同一 Producer 不得作为允许 workflow 推进的唯一 Judge
- **AND** 适当独立的 Judge 必须返回 `PASS`、`FAIL` 或 `BLOCKED`

#### Scenario: Committer 仅在 PASS 后写最小状态
- **WHEN** Judge 返回 `PASS`
- **THEN** Committer 可以更新 task 状态、`.status.json`、archive 状态或其他最小 workflow 状态
- **AND** Committer 不得超出 Judge verdict 扩大变更范围

#### Scenario: Judge 角色按风险选择执行器
- **WHEN** gate 风险较低
- **THEN** 带证据的 checklist Judge 可以满足要求
- **AND** 高风险 gate 的 Judge 必须比 Producer 更独立
- **AND** L2/L3 critical gate 必须使用 plugin-local judge agent，除非 gate evidence 记录了可审查的例外原因

#### Scenario: Judge Agent 保持只读
- **WHEN** plugin-local Judge 评估 gate
- **THEN** 它只能返回 verdict、findings、required fixes 与 checked evidence
- **AND** 它不得编辑文件、更新 task、修改 `.status.json`、写 archive 状态或代替 Committer 写 verdict artifact

#### Scenario: Judge Agent 工具权限为只读
- **WHEN** plugin-local Judge agent 被定义
- **THEN** frontmatter 必须声明稳定的 `name`、`description` 和只读 `tools` allowlist
- **AND** 默认工具必须为 `Read`、`Grep`、`Glob`
- **AND** 不得包含 `Edit`、`Write` 或 `NotebookEdit`
- **AND** 若允许 `Bash`，agent prompt 必须将其限制为只读命令并禁止 mutating command

### Requirement: 使用 State Gates 管理 Workflow 状态跃迁

Workflow MUST 把关键推进点建模为可裁决的 State Gates，而不是仅依赖对话提醒。

#### Scenario: 工作开始前完成路径分类
- **WHEN** 用户请求 change、fix、问答或临时操作
- **THEN** workflow 必须分类为 no tracked change、trivial、normal、large、discovery/spike、tracked behavior change 或 pure debug 等适用路径
- **AND** 必须记录所选路径的理由

#### Scenario: Normal 或 Large 工作先建立 System Context
- **WHEN** change 被分类为 normal 或 large
- **THEN** workflow 必须在设计和实现前读取必要的 `openspec/system/*` 上下文
- **AND** system baseline 缺失或过期时，必须先修复基线再继续复杂 change

#### Scenario: 阻断未知进入 Discovery 或 Spike
- **WHEN** 未知项阻止形成清晰设计、验收或计划
- **THEN** workflow 不得进入 APPLY
- **AND** 必须在 PROPOSE 中澄清，或建立独立 discovery/spike change 产出证据和决策

#### Scenario: Apply Readiness 是进入 APPLY 的硬门
- **WHEN** tracked change 即将进入 APPLY
- **THEN** Apply Readiness Gate 必须检查 goal、scope、non-goals、design、acceptance、plan、tasks、Diagram Decision、sync impact 和 blocking unknowns
- **AND** 任一必要条件不清晰、失败或阻塞时，APPLY 不得开始

#### Scenario: Normal 或 Large Change 记录 Apply Readiness Verdict
- **WHEN** normal 或 large tracked change 评估 Apply Readiness
- **THEN** workflow 必须记录 `PASS`、`FAIL` 或 `BLOCKED`，以及 Judge level、checked artifacts、findings、required fixes 和 evidence
- **AND** 只有最新 verdict 为 `PASS` 时才能进入 APPLY

#### Scenario: Task 完成前经过 Checkoff
- **WHEN** tracked change 的 task 即将被标记完成
- **THEN** Task Checkoff Gate 必须检查 task 定义、实现或 artifact 证据、验证证据与剩余工作
- **AND** normal change 即使不使用 subagent，也必须执行适当强度的 Task Checkoff

#### Scenario: 最终验证前经过 Implementation Review
- **WHEN** APPLY 已完成计划任务且即将开始最终 VERIFY
- **THEN** Implementation Review Gate 必须检查变更内容、task evidence、design alignment 和已知 review findings
- **AND** `FAIL` 或 `BLOCKED` 必须把工作返回 APPLY 或更早的 artifact 修正阶段

#### Scenario: Verification、Sync 与 Archive 均由 Gate 推进
- **WHEN** change 到达 verification、sync 或 archive readiness
- **THEN** 对应 gate 必须分别检查验收证据、长期 spec/system 一致性与 artifact consolidation
- **AND** gate 未 PASS 时不得推进到下一状态

### Requirement: 按风险调整 Gate 与 Judge 强度

Workflow MUST 按变更风险选择 gate 和 Judge 强度，不得让所有请求承担相同重量。

#### Scenario: Trivial Change 使用轻量 Gate
- **WHEN** change 是不改变 API、数据模型、行为约定或依赖的局部 trivial change
- **THEN** mechanical evidence 与 checklist Judge 可以满足要求
- **AND** workflow 不得强制完整 `design.md` 或 heavyweight Judge panel

#### Scenario: Normal Change 的关键 Gate 使用独立 Judge
- **WHEN** normal change 到达 Apply Readiness、Verification 或 Archive
- **THEN** 必须使用 independent/low-context Judge，除非 gate evidence 记录了低风险例外
- **AND** high-risk normal task checkoff 也必须使用独立 Judge

#### Scenario: L2 Gate 使用对应的 Plugin-local Judge
- **WHEN** workflow 需要 L2 independent Judge
- **THEN** 必须优先使用对应的 plugin-local judge agent
- **AND** 未使用时必须记录临时 Judge 足够的原因

#### Scenario: Large Change 使用 Multi-lens Judgment
- **WHEN** large change 影响 system、process、architecture、workflow 或 collaboration boundary
- **THEN** Apply Readiness 与 Verification 必须使用 multi-lens judgment，除非有记录完整的范围缩减和重新分类决定
- **AND** 判断必须覆盖 workflow integrity、artifact boundary、execution feasibility、verification、sync 和 user friction 等适用视角

### Requirement: 为 Normal 与 Large Change 使用 Change-time Design Artifact

Workflow MUST 为 normal 和 large tracked change 使用 OpenSpec-native `design.md`。

#### Scenario: Normal 或 Large Change 包含 Design
- **WHEN** change 被分类为 normal 或 large
- **THEN** 必须创建 `openspec/changes/<change>/design.md`
- **AND** design 必须描述技术方案、边界、图示或 Diagram Decision、取舍、验收策略和 system/spec sync impact

#### Scenario: Design 不替代其他 Artifact
- **WHEN** `design.md` 被使用
- **THEN** 它不得替代 `proposal.md`、`plan.md`、`specs/*/spec.md` 或 `openspec/system/*`
- **AND** 它必须保持为 change-time technical decision artifact，而不是全能文档

#### Scenario: Trivial 与 Pure Debug 不强制 Design
- **WHEN** change 是 trivial，或 pure debug 不改变 spec/system 行为
- **THEN** 不得强制创建完整 `design.md`
- **AND** 若修复改变行为契约，则必须升级为遵循 normal/large 规则的 tracked change

### Requirement: 显式记录 Diagram 与 Sync 决策

Workflow MUST 让 normal 和 large change 的图示与 system/spec 同步影响成为正式设计决定。

#### Scenario: Design 记录 Diagram Decision
- **WHEN** normal 或 large change 被设计
- **THEN** `design.md` 必须记录是否需要图、原因、图类型和权威图源
- **AND** 正式图默认使用 Mermaid source；只有 Mermaid 明显不适合时才使用其他文本图源

#### Scenario: Design 记录 System/Spec Sync Impact
- **WHEN** normal 或 large change 被设计
- **THEN** `design.md` 必须记录是否需要更新 `openspec/specs/*`、`openspec/system/*` 或权威图源
- **AND** 必须区分稳定长期事实与临时 change rationale

#### Scenario: Workflow 规则不污染无关产品规范
- **WHEN** change 只修改仓库 workflow 规则而不修改采用方产品行为
- **THEN** SYNC 不得把 workflow governance 写入无关产品 spec
- **AND** 通用协作结论应写入适当的 system/team convention 资产

### Requirement: 支持可选 Delegated Apply Mode

Workflow MUST 支持 provider-agnostic 的任务级委派，并保持 Host 对任务完成和 workflow 状态的所有权。

#### Scenario: Host 为委派任务建立有边界的 Handoff
- **WHEN** APPLY task 被委派给 Claude Code subagent、Codex、其他 CLI agent、CI worker、MCP worker、本地脚本或人工 worker
- **THEN** Host 必须提供包含 task scope、allowed files、forbidden files、constraints、tests、result format 与 stop conditions 的 handoff
- **AND** worker result 必须返回 Host 做 diff review、verification 和 Task Checkoff 后，任务才能完成

#### Scenario: Worker 不成为 Artifact Authority 或 Committer
- **WHEN** delegated worker 产出代码、测试、说明或其他结果
- **THEN** worker 不得直接更新 `tasks.md`、`.status.json`、archive 状态或 gate verdict
- **AND** worker 不得修改 proposal、design、plan、spec 或 system 资产，除非 handoff 明确授权且 Host 随后复核

#### Scenario: Delegation 保持 Provider-agnostic
- **WHEN** workflow 说明 Delegated Apply Mode
- **THEN** 可以列举不同 worker provider 作为示例
- **AND** 不得要求特定 provider
- **AND** 在没有明确 adapter、权限、沙箱和用户授权时，不得承诺自动执行外部 agent

#### Scenario: Delegated Apply 限于受控任务执行
- **WHEN** Delegated Apply Mode 被使用
- **THEN** 默认只委派 APPLY 阶段的单个有边界任务
- **AND** REVIEW 或 VERIFY 中的 worker 默认只能提供只读辅助
- **AND** worker 不得替代 Judge 或写 gate verdict

### Requirement: 保持使用过程可观察且低摩擦

Workflow MUST 让入口激活、当前 gate、下一步和依赖准备对用户可见，同时避免暴露不必要的内部复杂度。

#### Scenario: Tracked Workflow Action 输出状态回执
- **WHEN** `openspec-workflow:change` 处理 tracked workflow action
- **THEN** 必须输出包含 current gate、verdict/state、reason、next step 和相关 artifact path 的简短回执
- **AND** 回执不得替代 OpenSpec artifact 或 Judge verdict evidence

#### Scenario: 依赖准备先获得授权
- **WHEN** 必要依赖、system baseline 或 plugin asset 缺失
- **THEN** workflow 必须先说明缺失内容、用途、准备动作、涉及命令或路径及影响
- **AND** 在安装依赖、修改全局目录或改变当前授权范围外资产前必须获得用户授权

### Requirement: 保持 Fix Path 通用且可追溯

Workflow MUST 为不改变行为契约的修复保留轻量、通用且可验证的路径。

#### Scenario: Standalone Fix 使用 Pure Debug Path
- **WHEN** bug/defect fix 不改变 spec/system 行为
- **THEN** 必须使用 `Fix Isolation Gate → systematic-debugging → fix → verification-before-completion → Fix Completion Metadata Gate`
- **AND** 不得仅因存在未归档 OpenSpec change 就强制升级为 normal/large tracked change

#### Scenario: In-APPLY Correction 留在当前 Change
- **WHEN** 当前 APPLY 中发现的问题属于同一实现上下文
- **THEN** 修正必须留在当前 tracked change
- **AND** 只有发现独立行为契约变化时才建立或拆分新的 tracked change

#### Scenario: Fix Isolation 防止混合无关改动
- **WHEN** standalone fix 开始
- **THEN** workflow 必须检查当前 workspace 是否能隔离该修复
- **AND** 无关脏改动必须先被提交、暂存、移出、放入独立 worktree 或以其他方式隔离

#### Scenario: Fix Completion 保留通用元信息
- **WHEN** standalone fix 完成
- **THEN** workflow 必须记录项目约定要求的 external reference、problem category、root cause/fix summary 和 verification evidence
- **AND** workflow 不得硬编码 bug system RPC、结果回写、commit footer 字段或项目特定存储

#### Scenario: 默认问题分类可用于 Standalone Fix
- **WHEN** 项目没有提供更具体的 fix taxonomy 且需要记录问题分类
- **THEN** 默认分类必须包含需求问题、技术方案问题、编码实现问题、接口契约问题、配置问题、环境问题、性能问题、安全/权限问题和 UI 问题

### Requirement: Archive 前完成 Artifact Consolidation

Workflow MUST 在 archive 前确认 OpenSpec 已包含全部权威结论，并且不存在同主题的活动并行正式产物。

#### Scenario: Archive 保留 Design 与图源权威
- **WHEN** tracked change 到达 archive readiness
- **THEN** consolidation 必须确认 change-time design 结论已保存在 `design.md`、proposal、plan、stable spec 或 system 资产的适当位置
- **AND** 必需的 Mermaid 或其他权威文本图源必须保存在 OpenSpec 资产中

#### Scenario: Archive 检查重复正式产物
- **WHEN** Archive Gate 被评估
- **THEN** 必须检查 OpenSpec 外的同主题 design、plan、review、verify 或 diagram source
- **AND** 仍包含唯一权威结论的 legacy artifact 必须先被吸收到 OpenSpec
- **AND** 活动并行正式副本存在时不得 archive

#### Scenario: Archive 检查验证与同步完成度
- **WHEN** Archive Gate 被评估
- **THEN** Verification 和 SYNC 决策必须完成
- **AND** 不得通过 archive 隐藏未完成 task、未解决 review finding、验证 blocker 或未同步的稳定行为
