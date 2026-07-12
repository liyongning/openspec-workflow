# Tasks: upgrade openspec workflow state gates

## PROPOSE

- [x] 确认本次 change 使用全局 `/Users/liyongning/.claude/skills/openspec-workflow` 作为流程 authority
- [x] 确认项目内 `.claude/skills/openspec-workflow` 是 legacy project skill，不作为本次流程依据
- [x] 确认最终承载形态为 plugin：`openspec-workflow`
- [x] 确认 primary skill 名称为 `change`，qualified skill 为 `openspec-workflow:change`
- [x] 确认项目内旧 `.claude/skills/openspec-workflow` 不保留兼容层
- [x] 确认用户自行处理全局旧 skill，本 change 不修改用户全局目录
- [x] 完成 EXPLORE：梳理 d651 会话反馈、方案/验收清晰度、`design.md`、fix path 增强
- [x] 确认方案 B：结构化重构 bridge workflow
- [x] 确认 Core Model：OpenSpec + Superpowers + State Gates + Producer/Judge/Committer
- [x] 确认 State Gate Model：Path Classification、System Context、Discovery/Spike、Apply Readiness、Task Checkoff、Implementation Review、Verification、Sync、Archive
- [x] 确认 Judge 分级：Mechanical、Checklist、Independent、Multi-lens
- [x] 确认 L2/L3 critical gates 需要 plugin-local judge agents 稳定执行
- [x] 确认 Artifact Model：normal / large 新增 `design.md`
- [x] 确认 Fix Path Model：保留 systematic-debugging，只加 isolation / metadata gate
- [x] 创建 `.status.json`
- [x] 编写 `proposal.md`
- [x] 编写 `design.md`
- [x] 编写 `acceptance-matrix.md`
- [x] 编写 `apply-readiness.md`
- [x] 编写 `plan.md`
- [x] 编写 `specs/openspec-workflow-governance/spec.md`
- [x] 明确本次不引入 hooks / runtime enforcement / MCP / 外部 bug 系统集成
- [x] 明确 SYNC 决策：不把 workflow governance 同步成 proto-gen 产品能力 spec
- [x] 更新 `specs/openspec-workflow-governance/spec.md`：纳入 plugin package、skill rename、judge agents、legacy project skill removal
- [x] 更新 `apply-readiness.md`：记录 plugin 方向调整和剩余 gate
- [x] 使用多 subagent 分析 `~/.claude/projects/` 会话，提取未覆盖的正向能力
- [x] 审查 `~/.claude/skills/openspec-codex-apply-mode`，提取 handoff/result、文件白名单、host review 等可复用模式
- [x] 确认 Delegated Apply Mode 作为可选通用执行策略进入本 change，不写死 Codex 或 provider adapter
- [x] 确认 plugin README 进入本 change，并要求全景图、生命周期图、OpenSpec + Superpowers 集成图
- [x] 确认 bootstrap/activation 可观察性、dependency readiness、短状态回执进入本 change
- [x] 确认 APPLY 后、VERIFY 前增加 Implementation Review Gate / Checkpoint
- [x] 完成 PROPOSE 资产自审
- [x] 修正 OpenSpec CLI delta 结构：使用 `specs/openspec-workflow-governance/spec.md`、`## ADDED Requirements`、`#### Scenario`
- [x] 运行 PROPOSE schema validation：`openspec validate upgrade-openspec-workflow-state-gates --strict` 和 `openspec show upgrade-openspec-workflow-state-gates --json`
- [x] 用户 review OpenSpec 设计和计划

## APPLY

- [x] 创建 `.claude/plugins/openspec-workflow/.claude-plugin/plugin.json`
- [x] 创建 `.claude/plugins/openspec-workflow/README.md`
- [x] 创建 `.claude/plugins/openspec-workflow/skills/change/SKILL.md`
- [x] 新增 `.claude/plugins/openspec-workflow/skills/change/reference/state-gates.md`
- [x] 新增 `.claude/plugins/openspec-workflow/skills/change/reference/artifact-model.md`
- [x] 新增 `.claude/plugins/openspec-workflow/skills/change/reference/fix-path.md`
- [x] 新增 `.claude/plugins/openspec-workflow/skills/change/reference/delegation.md`
- [x] 迁移并更新 `.claude/plugins/openspec-workflow/skills/change/reference/diagram-rules.md`
- [x] 迁移并更新 `.claude/plugins/openspec-workflow/skills/change/reference/archive-consolidation.md`
- [x] 迁移并更新 `.claude/plugins/openspec-workflow/skills/change/reference/bootstrap.md`
- [x] 新增 `.claude/plugins/openspec-workflow/skills/change/templates/change/design-template.md`
- [x] 新增 `.claude/plugins/openspec-workflow/skills/change/templates/change/acceptance-matrix-template.md`
- [x] 新增 `.claude/plugins/openspec-workflow/skills/change/templates/change/apply-readiness-template.md`
- [x] 新增 `.claude/plugins/openspec-workflow/skills/change/templates/judge/apply-readiness-input-template.md`
- [x] 新增 `.claude/plugins/openspec-workflow/skills/change/templates/judge/verification-input-template.md`
- [x] 新增 `.claude/plugins/openspec-workflow/skills/change/templates/judge/archive-input-template.md`
- [x] 新增 `.claude/plugins/openspec-workflow/skills/change/templates/judge/task-checkoff-input-template.md`
- [x] 新增 `.claude/plugins/openspec-workflow/skills/change/templates/delegation/task-worker-handoff-template.md`
- [x] 新增 `.claude/plugins/openspec-workflow/skills/change/templates/delegation/task-worker-result-template.md`
- [x] 迁移 `.claude/plugins/openspec-workflow/skills/change/templates/system/README-template.md`
- [x] 迁移 `.claude/plugins/openspec-workflow/skills/change/templates/system/business-design-template.md`
- [x] 迁移 `.claude/plugins/openspec-workflow/skills/change/templates/system/technical-design-template.md`
- [x] 迁移 `.claude/plugins/openspec-workflow/skills/change/templates/system/evolution-template.md`
- [x] 额外迁移 `.claude/plugins/openspec-workflow/skills/change/templates/system/team-conventions-template.md`，补齐 legacy system 最小模板集
- [x] 新增 `.claude/plugins/openspec-workflow/agents/openspec-apply-readiness-judge.md`
- [x] 新增 `.claude/plugins/openspec-workflow/agents/openspec-verification-judge.md`
- [x] 新增 `.claude/plugins/openspec-workflow/agents/openspec-archive-judge.md`
- [x] 新增 `.claude/plugins/openspec-workflow/agents/openspec-task-checkoff-judge.md`
- [x] 删除项目内旧 `.claude/skills/openspec-workflow/**`，不保留 wrapper
- [x] 产出 `implementation.md`

## REVIEW

- [x] 审查 plugin package 是否包含 README、skill、references、templates、judge agents
- [x] 审查 README 是否包含三张 Mermaid 总览图，且只做总览、入口、图解和索引
- [x] 审查 `openspec-workflow:change` 命名是否清晰且没有 plugin/skill 重名
- [x] 审查主 skill 是否保持短、触发准确、无业务系统耦合
- [x] 审查 Producer / Judge / Committer 和 gate 强度是否可操作
- [x] 审查 Implementation Review Gate / Checkpoint 是否位于 APPLY 后、VERIFY 前，且不替代 Verification Gate
- [x] 审查 L2/L3 judge agents 是否只裁决、不修改文件、不替代 workflow authority，且 frontmatter 工具 allowlist 只读
- [x] 审查 `design.md` 边界是否清楚，不替代 proposal / plan / system
- [x] 审查 fix path 是否只保留通用研发卫生，不耦合 RPC / bug 系统
- [x] 审查 Delegated Apply Mode 是否保持 provider-agnostic、任务级、白名单、host review 后打勾
- [x] 审查 bootstrap/dependency readiness 是否要求用户授权，不静默改全局环境
- [x] 审查旧 `.claude/skills/openspec-workflow` 是否已删除且无兼容 wrapper
- [x] 产出 `review.md`

## VERIFY

- [x] 验证 plugin structure：`.claude/plugins/openspec-workflow` 包含 `.claude-plugin/plugin.json`、`skills/change`、`agents`
- [x] 运行 plugin validation：`claude plugin validate --strict .claude/plugins/openspec-workflow` 或当前 Claude Code 等价 validator
- [x] 运行 OpenSpec validation：`openspec validate upgrade-openspec-workflow-state-gates --strict` 和 `openspec show upgrade-openspec-workflow-state-gates --json`
- [x] 验证 legacy removal：`.claude/skills/openspec-workflow` 不存在
- [x] 压测 Pure Q&A 场景
- [x] 压测 Trivial change 场景
- [x] 压测 Normal feature 场景
- [x] 压测 Large workflow/process change 场景
- [x] 压测 Discovery/spike 场景
- [x] 压测 Fix path 场景
- [x] 压测 Archive 场景
- [x] 压测 Self-modification authority 场景
- [x] 压测 Plugin package 场景
- [x] 压测 Delegated Apply 场景
- [x] 压测 Bootstrap/dependency readiness 场景
- [x] 压测 README diagrams 场景
- [x] 产出 `verify.md`

## SYNC / ARCHIVE

- [x] 默认不新增 `openspec/specs/*` workflow governance spec，避免污染 proto-gen 产品规范
- [x] 评估是否需要更新 `openspec/system/team-conventions.md`
- [x] 评估是否需要更新 `openspec/system/README.md`
- [x] 如果同步 system 文件，记录 sync 证据；如果不同步，记录 no-sync reason
- [x] 完成 artifact consolidation 检查
- [x] 确认旧 project skill 无残留
- [x] 确认 plugin README 与 reference 规则一致，没有重复权威规则漂移
- [x] 更新 `.status.json`
- [x] archive change
