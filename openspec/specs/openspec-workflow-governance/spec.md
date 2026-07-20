# openspec-workflow governance

## Purpose

定义 `openspec-workflow` 插件当前稳定的治理行为，包括 OpenSpec 单一权威、插件化分发、State Gates、多角色职责分离、冻结 Review Transaction、finding disposition、Workflow Composition、manifest/state authority、change-time design、图示与同步决策、受控委派、可观察性、通用 fix path 和归档整合。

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
- **THEN** 必须包含 Apply Readiness、Review Critic、Implementation Review、Verification、Archive 和 high-risk Task Checkoff 的只读 agents
- **AND** Critic 与 Judge 必须保持权限分离，并与 skill 在同一插件产品中维护

#### Scenario: 未实现的运行时集成保持在范围外
- **WHEN** 需要 hooks/runtime enforcement、MCP、外部 bug 系统或具体 worker provider adapter
- **THEN** 必须通过独立 tracked change 设计和实现
- **AND** 当前 workflow 不得暗示这些能力已经内置

### Requirement: 分离 Producer、Judge 与 Committer 职责

Workflow MUST 在关键状态跃迁点分离产出、裁决和状态写入职责。

#### Scenario: Producer 不能单独通过高风险 Gate
- **WHEN** Producer 为高风险 gate 产出 proposal、design、plan、code、sync draft 或 verification evidence
- **THEN** 同一 Producer 不得作为允许 workflow 推进的唯一 Judge
- **AND** 适当独立的 Judge 必须返回 `PASS`、`FAIL`、`BLOCKED` 或 `STALE`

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
- **THEN** workflow 必须记录 `PASS`、`FAIL`、`BLOCKED` 或 `STALE`，以及 Judge level、checked artifacts、findings、required fixes 和 evidence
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
- AND Judge/Adjudicator SHALL 独占 findings 的语义归并、最终 disposition、remediation set 和 PASS、FAIL、BLOCKED 或 STALE verdict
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
