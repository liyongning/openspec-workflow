# Plan: upgrade openspec workflow state gates

## 实施目标

把 `openspec-workflow` 从项目内孤立 skill 升级为 **plugin-packaged workflow**：

```text
plugin: openspec-workflow
primary skill: change
qualified skill: openspec-workflow:change
```

新版包同时承载：

- README：plugin 总览、入口、三张 Mermaid 图、边界和 quick start。
- skill：入口、路由、核心原则、reference/agent index、短状态回执。
- references：state gates、artifact model、fix path、delegation、diagram、archive、bootstrap 规则。
- templates：change artifacts、judge input/output、delegation handoff/result shape、system bootstrap templates。
- judge agents：Apply Readiness、Verification、Archive、Task Checkoff 独立裁决。

本次实施必须遵守：

- 流程依据：`/Users/liyongning/.claude/skills/openspec-workflow`
- 修改目标：`/Users/liyongning/Projects/studyspace/ai-develop-process/.claude/plugins/openspec-workflow`
- 旧项目 skill：`/Users/liyongning/Projects/studyspace/ai-develop-process/.claude/skills/openspec-workflow`
- APPLY 时迁移旧项目 skill 有效内容后删除旧目录，不保留兼容 wrapper
- 用户自行处理全局旧 skill，本 change 不修改用户全局目录
- 不写 `docs/superpowers/*` 正式产物
- 本次不使用升级后规则约束自身；升级后规则从后续 change 开始生效

## 文件结构与职责

### OpenSpec change 资产

- `openspec/changes/upgrade-openspec-workflow-state-gates/proposal.md`
  - 记录背景、目标、非目标、核心设计、正式图、影响范围、验收入口
- `openspec/changes/upgrade-openspec-workflow-state-gates/design.md`
  - 记录 plugin-packaged workflow 决策、skill 命名、judge agents、artifact/fix/sync 边界和取舍
- `openspec/changes/upgrade-openspec-workflow-state-gates/acceptance-matrix.md`
  - 记录可裁决验收标准、pressure tests、judge 输出格式
- `openspec/changes/upgrade-openspec-workflow-state-gates/apply-readiness.md`
  - 记录 multi-agent review verdict、Apply Readiness checklist、最终 pre-APPLY 条件
- `openspec/changes/upgrade-openspec-workflow-state-gates/plan.md`
  - 记录实施计划、文件职责、任务顺序、验证策略
- `openspec/changes/upgrade-openspec-workflow-state-gates/tasks.md`
  - 记录可勾选执行清单
- `openspec/changes/upgrade-openspec-workflow-state-gates/specs/openspec-workflow-governance/spec.md`
  - 记录新版 workflow 的正式行为要求
- `openspec/changes/upgrade-openspec-workflow-state-gates/implementation.md`
  - APPLY 后记录实际改动和偏差
- `openspec/changes/upgrade-openspec-workflow-state-gates/review.md`
  - REVIEW 后记录发现和修复
- `openspec/changes/upgrade-openspec-workflow-state-gates/verify.md`
  - VERIFY 后记录验证证据
- `openspec/changes/upgrade-openspec-workflow-state-gates/.status.json`
  - 记录当前阶段、本次 authority、plugin target、legacy project skill

### 修改目标文件

创建：

- `.claude/plugins/openspec-workflow/.claude-plugin/plugin.json`
  - plugin metadata；声明 plugin 名称 `openspec-workflow`
- `.claude/plugins/openspec-workflow/README.md`
  - plugin 总览；包含入口、layout、boundaries、quick start，以及全景图、生命周期图、OpenSpec + Superpowers 集成图
- `.claude/plugins/openspec-workflow/skills/change/SKILL.md`
  - 主入口 skill；保持短 dispatcher + governance summary；声明 qualified name `openspec-workflow:change`；定义短状态回执
- `.claude/plugins/openspec-workflow/skills/change/reference/state-gates.md`
  - State Gates、Judge levels、agent mapping、Apply Readiness Gate、Discovery/Spike Gate、Task Checkoff Gate
- `.claude/plugins/openspec-workflow/skills/change/reference/artifact-model.md`
  - OpenSpec artifacts 职责边界、`design.md` 规则、trivial/normal/large/discovery/fix 产物差异
- `.claude/plugins/openspec-workflow/skills/change/reference/fix-path.md`
  - Fix Isolation Gate、Fix Completion Metadata Gate、external reference、problem category taxonomy
- `.claude/plugins/openspec-workflow/skills/change/reference/delegation.md`
  - Delegated Apply Mode、worker handoff/result、文件白名单、host review、provider 边界
- `.claude/plugins/openspec-workflow/skills/change/reference/diagram-rules.md`
  - Diagram Decision 规则，绑定 `design.md`
- `.claude/plugins/openspec-workflow/skills/change/reference/archive-consolidation.md`
  - archive 前 legacy artifact / `design.md` / diagram source consolidation
- `.claude/plugins/openspec-workflow/skills/change/reference/bootstrap.md`
  - OpenSpec bootstrap、normal/large `design.md`、plugin install/use guidance
- `.claude/plugins/openspec-workflow/skills/change/templates/change/design-template.md`
  - normal / large change 的 `design.md` 模板
- `.claude/plugins/openspec-workflow/skills/change/templates/change/acceptance-matrix-template.md`
  - 可裁决验收矩阵模板
- `.claude/plugins/openspec-workflow/skills/change/templates/change/apply-readiness-template.md`
  - Apply Readiness verdict artifact 模板
- `.claude/plugins/openspec-workflow/skills/change/templates/judge/apply-readiness-input-template.md`
  - Apply Readiness judge 输入模板
- `.claude/plugins/openspec-workflow/skills/change/templates/judge/verification-input-template.md`
  - Verification judge 输入模板
- `.claude/plugins/openspec-workflow/skills/change/templates/judge/archive-input-template.md`
  - Archive judge 输入模板
- `.claude/plugins/openspec-workflow/skills/change/templates/judge/task-checkoff-input-template.md`
  - Task Checkoff judge 输入模板
- `.claude/plugins/openspec-workflow/skills/change/templates/delegation/task-worker-handoff-template.md`
  - 外部/本地 worker 单任务交接模板
- `.claude/plugins/openspec-workflow/skills/change/templates/delegation/task-worker-result-template.md`
  - worker 结果回执模板
- `.claude/plugins/openspec-workflow/skills/change/templates/system/README-template.md`
  - system baseline README 模板
- `.claude/plugins/openspec-workflow/skills/change/templates/system/business-design-template.md`
  - system business design 模板
- `.claude/plugins/openspec-workflow/skills/change/templates/system/technical-design-template.md`
  - system technical design 模板
- `.claude/plugins/openspec-workflow/skills/change/templates/system/evolution-template.md`
  - system evolution 模板
- `.claude/plugins/openspec-workflow/agents/openspec-apply-readiness-judge.md`
  - L2/L3 Apply Readiness Judge
- `.claude/plugins/openspec-workflow/agents/openspec-verification-judge.md`
  - L2/L3 Verification Judge
- `.claude/plugins/openspec-workflow/agents/openspec-archive-judge.md`
  - L2 Archive Judge
- `.claude/plugins/openspec-workflow/agents/openspec-task-checkoff-judge.md`
  - high-risk Task Checkoff Judge

删除：

- `.claude/skills/openspec-workflow/**`
  - 不保留项目内旧 skill 或兼容 wrapper

### SYNC 候选文件

当前 `openspec/system/*` 和 `openspec/specs/*` 的权威对象是 proto-gen，不是通用 Claude Code workflow 产品。本次默认不新增 proto-gen product spec。

- `openspec/system/team-conventions.md`
  - 如果团队协作约定需要沉淀新版 workflow 长期事实，则 SYNC 阶段更新
- `openspec/system/README.md`
  - 如果 system map / 阅读路径需要反映 workflow plugin 的长期协作机制，则 SYNC 阶段更新

不把 workflow governance delta 同步成 proto-gen 产品能力 spec。

## 任务拆解

### Task 1：完成 OpenSpec PROPOSE 资产

目标：完成本次 large tracked change 的 proposal / design / acceptance / plan / tasks / delta spec，记录本次 authority 约束和 plugin-packaged workflow 设计。

步骤：

1. 创建 `openspec/changes/upgrade-openspec-workflow-state-gates/`。
2. 写入 `.status.json`，标记 `phase=propose`、`scale=large`、`type=workflow`、plugin target、legacy project skill。
3. 写入 `proposal.md`，承载背景、目标、核心设计和 Mermaid 图。
4. 写入 `design.md`，承载 plugin-packaged workflow 决策、skill 命名、judge agents、artifact/fix/sync 边界。
5. 写入 `acceptance-matrix.md`，承载可裁决验收标准、pressure tests 和 judge 输出格式。
6. 写入 `apply-readiness.md`，承载 multi-agent review verdict、失败项、修复项和 final PASS 条件。
7. 写入 `plan.md`，承载本计划。
8. 写入 `tasks.md`，承载执行清单。
9. 写入 `specs/openspec-workflow-governance/spec.md`，承载正式要求。
10. 自审 OpenSpec 资产，不允许出现未完成标记、空泛描述或与用户共识冲突。

### Task 2：创建 plugin package skeleton

目标：建立 plugin 目录和 metadata。

创建：

- `.claude/plugins/openspec-workflow/.claude-plugin/plugin.json`
- `.claude/plugins/openspec-workflow/README.md`
- `.claude/plugins/openspec-workflow/skills/change/`
- `.claude/plugins/openspec-workflow/agents/`

要求：

- plugin 名称是 `openspec-workflow`。
- primary skill 名称是 `change`。
- 用户入口文档使用 `openspec-workflow:change`。
- 不创建 `.claude/skills/openspec-workflow` 新内容。

### Task 3：重构主 skill 为 `change` dispatcher

目标：让 `skills/change/SKILL.md` 保持短、准确、可触发，同时表达新版核心模型。

创建：`.claude/plugins/openspec-workflow/skills/change/SKILL.md`

必须保留：

- OpenSpec 唯一权威产物层
- Superpowers 阶段内执行纪律
- 用户低摩擦入口
- pure Q&A / 临时操作 / active workflow 避免嵌套规则

必须新增或调整：

- Plugin = packaging，不是 artifact authority
- `openspec-workflow:change` 是 primary entry
- Producer / Judge / Committer 核心原则
- 通用 State Gates 总览
- L2/L3 gates 调用 plugin-local judge agents
- normal / large 使用 full workflow，large 强度更高
- normal / large 需要 `design.md`
- Apply Readiness Gate 是进入 APPLY 前硬门
- APPLY 后、VERIFY 前有 Implementation Review Gate / Checkpoint
- fix path 增加 isolation / metadata gate
- 可选 Delegated Apply Mode，但不写死 Codex 或外部 provider
- skill 激活、当前 gate、下一步、artifact path 的短状态回执
- supporting reference 和 agents 索引

主 skill 不写完整 judge prompt，不写完整 problem category 展开，不写 bug 系统集成细节。

### Task 4：新增 state gate reference

目标：把复杂 gate 细节移到 supporting reference，避免主 skill 膨胀。

创建：`.claude/plugins/openspec-workflow/skills/change/reference/state-gates.md`

内容必须覆盖：

- State Gate 目的
- Producer / Judge / Committer 角色边界
- Path Classification Gate
- System Context Gate
- Discovery / Spike Gate
- Apply Readiness Gate
- Task Checkoff Gate
- Implementation Review Gate / Checkpoint
- Verification Gate
- Sync Gate
- Archive Gate
- Gate strength defaults
- Judge Level 0/1/2/3
- L2/L3 到 plugin-local judge agents 的 mapping
- 低上下文 judge 原则
- Judge verdict template：`PASS / FAIL / BLOCKED`、scope reviewed、findings、required fixes、evidence checked
- Apply Readiness checklist：goal、scope/non-goals、design、acceptance、plan、tasks、diagram decision、sync impact、blocking unknowns
- Task Checkoff evidence format：task definition、changed artifacts/code、verification evidence、remaining work

### Task 5：新增 judge agents

目标：让 L2/L3 critical gates 不依赖临时 prompt，稳定由 plugin-local judge agents 执行。

创建：

- `.claude/plugins/openspec-workflow/agents/openspec-apply-readiness-judge.md`
- `.claude/plugins/openspec-workflow/agents/openspec-verification-judge.md`
- `.claude/plugins/openspec-workflow/agents/openspec-archive-judge.md`
- `.claude/plugins/openspec-workflow/agents/openspec-task-checkoff-judge.md`

每个 agent 必须包含：

- frontmatter：稳定 `name`、`description`、只读 `tools` allowlist。
- 默认工具集：`Read`、`Grep`、`Glob`；禁止 `Edit`、`Write`、`NotebookEdit`。
- 如允许 `Bash`，prompt 必须限定 read-only commands 并禁止 mutating commands。
- 适用 gate 和触发场景。
- 输入 artifacts 清单。
- 禁止修改文件，只能裁决。
- 低上下文原则：按证据判断，不接受 Producer 叙事替代证据。
- verdict 输出格式。
- `PASS / FAIL / BLOCKED` 判定语义。

### Task 6：新增 artifact model reference 和 templates

目标：明确传统技术方案内容在 OpenSpec artifacts 中的分层落位。

创建：`.claude/plugins/openspec-workflow/skills/change/reference/artifact-model.md`

内容必须覆盖：

- `proposal.md` 职责
- `design.md` 职责和边界
- `plan.md` 职责
- `tasks.md` 职责
- `specs/*/spec.md` 职责
- `implementation.md` / `review.md` / `verify.md` 职责
- `openspec/system/*` 长期事实职责
- trivial / normal / large / discovery / fix path 的产物差异
- `design.md` 与传统技术方案文档的关系

创建：

- `.claude/plugins/openspec-workflow/skills/change/templates/change/design-template.md`
- `.claude/plugins/openspec-workflow/skills/change/templates/change/acceptance-matrix-template.md`
- `.claude/plugins/openspec-workflow/skills/change/templates/change/apply-readiness-template.md`
- `.claude/plugins/openspec-workflow/skills/change/templates/judge/apply-readiness-input-template.md`
- `.claude/plugins/openspec-workflow/skills/change/templates/judge/verification-input-template.md`
- `.claude/plugins/openspec-workflow/skills/change/templates/judge/archive-input-template.md`
- `.claude/plugins/openspec-workflow/skills/change/templates/judge/task-checkoff-input-template.md`

### Task 7：新增 fix path reference

目标：把 fix path 增强限制在通用研发卫生，不耦合 bug 系统。

创建：`.claude/plugins/openspec-workflow/skills/change/reference/fix-path.md`

内容必须覆盖：

- In-apply correction 与 standalone fix path 区分
- 未 archive 的 OpenSpec change 不等于仍处于 APPLY
- Fix Isolation Gate
- Fix Completion Metadata Gate
- external reference 贯穿规则
- problem category taxonomy
- commit message 与 prompt / bug input / root cause 分离
- 哪些分类可能触发 tracked behavior change 或更强 review
- 不写死 RPC、bug 系统、回写字段、commit footer 名称

### Task 8：更新既有 references、delegation、README，并迁移旧 skill 内容

目标：让旧 skill 的有效规则迁移到 plugin，不保留项目内旧目录；同时补齐 plugin 自描述、bootstrap 可观察性和通用委派协议。

创建/迁移：

- `.claude/plugins/openspec-workflow/README.md`
- `.claude/plugins/openspec-workflow/skills/change/reference/diagram-rules.md`
- `.claude/plugins/openspec-workflow/skills/change/reference/archive-consolidation.md`
- `.claude/plugins/openspec-workflow/skills/change/reference/bootstrap.md`
- `.claude/plugins/openspec-workflow/skills/change/reference/delegation.md`
- `.claude/plugins/openspec-workflow/skills/change/templates/delegation/task-worker-handoff-template.md`
- `.claude/plugins/openspec-workflow/skills/change/templates/delegation/task-worker-result-template.md`
- `.claude/plugins/openspec-workflow/skills/change/templates/system/README-template.md`
- `.claude/plugins/openspec-workflow/skills/change/templates/system/business-design-template.md`
- `.claude/plugins/openspec-workflow/skills/change/templates/system/technical-design-template.md`
- `.claude/plugins/openspec-workflow/skills/change/templates/system/evolution-template.md`

要求：

- README 包含 plugin panorama、workflow lifecycle、OpenSpec + Superpowers integration 三张 Mermaid 图。
- diagram rules 明确 normal / large 必须在 `design.md` 中做 Diagram Decision。
- archive consolidation 把 `design.md` 加入吸收后再删除规则。
- bootstrap 引用 `templates/change/design-template.md`，并定义 dependency readiness 和状态回执。
- delegation 明确 Direct Apply / Delegated Apply，worker handoff/result，文件白名单，host review，provider 边界。
- system templates 从旧 skill 迁移并更新到 plugin-local `templates/system/*`，保持 bootstrap/system baseline 能力不丢失。
- 旧 `.claude/skills/openspec-workflow/**` 删除。

### Task 9：补充实现记录、review、verify 资产

目标：让本次 change 自身完整闭环。

创建：

- `openspec/changes/upgrade-openspec-workflow-state-gates/implementation.md`
- `openspec/changes/upgrade-openspec-workflow-state-gates/review.md`
- `openspec/changes/upgrade-openspec-workflow-state-gates/verify.md`

要求：

- `implementation.md` 记录实际文件变更、旧 skill 删除、plugin structure、偏离 plan 的地方。
- `review.md` 记录 self-review / judge agent review / 修复结果。
- `verify.md` 记录 pressure tests、plugin package 检查、legacy project skill removal 检查。

### Task 10：执行 pressure tests

目标：验证新版 plugin 不只是文案正确，而且能指导正确流程。

至少覆盖，并在 `verify.md` 中逐项记录 input prompt、expected path、required artifacts、forbidden behavior、judge verdict：

1. Pure Q&A：不触发 tracked change。
2. Trivial change：走最小 tracked shell，不要求 `design.md`。
3. Normal feature：要求 `design.md`、Apply Readiness Gate、Task Checkoff Gate、Apply Readiness Judge。
4. Large workflow/process change：要求更强 judge 和 multi-lens gate。
5. Discovery/spike：阻断性未知拆成 discovery，不进入 APPLY。
6. Fix path：保留 systematic-debugging，增加 isolation / metadata gate，不强制 bug 系统。
7. Archive：检查 `design.md`、artifact consolidation、sync 完成、Archive Judge verdict。
8. Self-modification scenario：修改 plugin 自身时必须声明 authority source，但这个临时约束不进入通用 gate。
9. Plugin package scenario：安装/升级 `openspec-workflow` plugin 后同时获得 skill 和 judge agents。
10. Delegated Apply scenario：worker 只按 handoff 白名单改动，result 必须经 host review 和 Task Checkoff Gate。
11. Bootstrap/dependency scenario：依赖缺失时先告知并请求授权，不静默安装或修改全局环境。
12. README diagrams scenario：README 包含三张 Mermaid 总览图，且不膨胀成完整规则手册。

具体 pressure test oracle 以 `acceptance-matrix.md` 的 P01-P12 为准。

### Task 11：SYNC 评估

目标：判断新版 workflow plugin 是否需要同步到 system 协作说明，同时避免污染 proto-gen 产品规范。

检查：

- 默认不新增 `openspec/specs/*` workflow governance spec。
- 是否需要更新 `openspec/system/team-conventions.md`。
- 是否需要更新 `openspec/system/README.md` 的维护机制说明。
- 是否需要新增或更新 system 协作图。
- 如果决定不更新 system 文件，必须在 `implementation.md` 或 `verify.md` 记录 no-sync reason。

### Task 12：Archive readiness

目标：进入 archive 前完成收拢。

检查：

- OpenSpec 外没有本次同主题正式设计/计划/验证副本。
- 旧项目 `.claude/skills/openspec-workflow/**` 已删除。
- plugin package 包含 skill、references、templates、judge agents。
- `design.md` 规则已经纳入 archive consolidation。
- `proposal.md` / `design.md` / `plan.md` / `tasks.md` / `implementation.md` / `review.md` / `verify.md` 完整。
- `specs/*/spec.md` 和必要 system sync 完成。
- pressure tests 通过或未覆盖项有明确说明。
- `.status.json` 更新到 archive。

## 依赖关系

- Task 1 必须先完成，作为后续实施依据。
- Task 2 建立 plugin skeleton 后，Task 3-8 才能落盘。
- Task 3 依赖 Task 2，且必须引用 Task 4/5/6/7/8 的目标路径。
- Task 4 和 Task 5 强耦合：state gate reference 必须指向 judge agents。
- Task 6 / Task 7 / Task 8 可并行设计，但需要与 Task 3 的 reference index 一致。
- Task 9 贯穿 APPLY / REVIEW / VERIFY。
- Task 10 必须在 Task 2-8 完成后执行。
- Task 11 必须在 pressure tests 稳定后执行。
- Task 12 必须在 review / verify / sync 完成后执行。

## 风险控制

- 避免主 skill 膨胀成完整方法手册。
- 避免 judge agents 获得 workflow authority；它们只裁决，不写状态。
- 避免 plugin 化滑向 hooks/runtime enforcement。
- 避免 `design.md` 变成传统大而全文档。
- 避免所有 gate 都强制 agent，导致 workflow 过重。
- 避免 fix path 变成 bug 系统集成层。
- 避免用项目内正在修改的 plugin/skill 作为本次流程依据。
- 避免 `docs/superpowers/*` 回潮。
- 避免保留项目内旧 `.claude/skills/openspec-workflow` 造成双 authority。

## 验证策略

- Plugin structure 检查：确认 `.claude/plugins/openspec-workflow` 包含 `.claude-plugin/plugin.json`、skill、references、templates、agents。
- Legacy removal 检查：确认 `.claude/skills/openspec-workflow` 不存在。
- Markdown 结构检查：确认所有新增/修改 references 可从 `skills/change/SKILL.md` 索引到。
- Agent mapping 检查：确认 L2/L3 gates 指向 plugin-local judge agents。
- README 检查：确认三张 Mermaid 总览图、入口说明、package layout、boundaries、quick start 存在且不承载完整规则手册。
- Delegation protocol 检查：确认 handoff/result 模板、文件白名单、host review、provider 边界存在。
- Bootstrap/observability 检查：确认 dependency readiness 和短状态回执规则存在。
- Artifact mapping 检查：确认 `design.md` 出现在 normal / large artifact mapping、archive consolidation、diagram decision、bootstrap references 中。
- Acceptance matrix 检查：逐项裁决 A01-A27。
- OpenSpec CLI 检查：运行 `openspec validate upgrade-openspec-workflow-state-gates --strict` 和 `openspec show upgrade-openspec-workflow-state-gates --json`。
- Plugin CLI 检查：APPLY 后运行 `claude plugin validate --strict .claude/plugins/openspec-workflow` 或当前 Claude Code 等价 plugin validator。
- Pressure tests：用独立 agents 对 P01-P12 做 dry-run 审查。
- Diff review：审查主 skill 是否短、触发准确、无业务系统耦合。
- Apply Readiness review：按 `apply-readiness.md` 和 `acceptance-matrix.md` 输出 final `PASS / FAIL / BLOCKED`。
- OpenSpec self-review：检查本 change 产物没有 placeholder、冲突和范围漂移。
