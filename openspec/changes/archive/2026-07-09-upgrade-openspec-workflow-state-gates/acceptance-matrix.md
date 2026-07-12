# Acceptance Matrix: upgrade openspec workflow state gates

## Verdict Rule

本 change 只有同时满足以下条件，才允许进入 APPLY：

- A 类标准全部 PASS。
- P 类 pressure tests 预期路径和禁止行为全部可判定。
- `apply-readiness.md` 最终 verdict 为 `PASS`。
- 用户完成 OpenSpec 设计和计划 review。

## Acceptance Criteria

| ID | Criterion | Measurable rule | Evidence file | Judge level | Pass / fail rule |
|---|---|---|---|---|---|
| A01 | Plugin package 结构存在 | APPLY 后必须存在 `.claude/plugins/openspec-workflow/.claude-plugin/plugin.json`、`skills/change/SKILL.md`、`skills/change/reference/*`、`skills/change/templates/*`、`agents/*` | `.claude/plugins/openspec-workflow/**` | L1 checklist + L2 independent for final review | 缺 plugin metadata、primary skill、references、templates、agents 任一类即 FAIL |
| A02 | Skill 名称和层次清楚 | plugin 名为 `openspec-workflow`；primary skill 名为 `change`；文档使用 qualified name `openspec-workflow:change`；不得使用 `openspec-workflow:openspec-workflow` | `.claude-plugin/plugin.json`; `skills/change/SKILL.md`; docs | L1 checklist | plugin/skill 重名或调用名不清即 FAIL |
| A03 | 主 skill 保持短 dispatcher | `skills/change/SKILL.md` 总行数 ≤ 260；必须包含入口分类、核心模型、state gates 总览、产物映射、reference/agent index；不得展开完整 judge prompt、完整问题分类解释、bug 系统集成步骤 | `.claude/plugins/openspec-workflow/skills/change/SKILL.md` | L1 checklist + L2 independent | 超行数、缺必需章节、或把低频细节塞入主 skill 即 FAIL |
| A04 | 第一阶段职责不变 | `SKILL.md` 和 `state-gates.md` 必须同时声明 OpenSpec=artifact authority、Superpowers=execution discipline、Bridge skill=orchestration、User=low-friction input、Plugin=packaging | `skills/change/SKILL.md`; `skills/change/reference/state-gates.md` | L2 independent | 任一职责缺失，或 plugin/agent 替代 OpenSpec artifact authority 即 FAIL |
| A05 | Producer / Judge / Committer 成为核心原则 | 主 skill 必须有核心原则摘要；`state-gates.md` 必须定义三角色职责、禁止 Producer 单独通过高风险 gate、Committer 只能写最小状态 | `skills/change/SKILL.md`; `skills/change/reference/state-gates.md` | L2 independent | 只有建议性描述、无禁止条件或无 verdict 输出格式即 FAIL |
| A06 | Judge agents 稳定承载 L2/L3 | 必须定义 `openspec-apply-readiness-judge.md`、`openspec-verification-judge.md`、`openspec-archive-judge.md`、`openspec-task-checkoff-judge.md`；每个 agent 必须声明 scope、inputs、no-edit rule、verdict format，并在 frontmatter 中声明只读 `tools` allowlist（默认 `Read`/`Grep`/`Glob`，禁止 `Edit`/`Write`/`NotebookEdit`） | `.claude/plugins/openspec-workflow/agents/*.md` | L2 independent | L2/L3 只靠 reference 临时 prompt、缺固定 agent、agent 可修改 artifacts、或工具权限非只读即 FAIL |
| A07 | State Gates 可执行 | `state-gates.md` 必须逐一定义 Path Classification、System Context、Discovery/Spike、Apply Readiness、Task Checkoff、Implementation Review、Verification、Sync、Archive：输入、检查项、输出 verdict、失败处理、对应 judge level/agent | `skills/change/reference/state-gates.md` | L2 independent | 任一 gate/checkpoint 无输入/检查项/输出/失败处理/level 即 FAIL |
| A08 | Apply Readiness 是硬门 | 主 skill 和 `state-gates.md` 必须声明：goal、scope/non-goals、design、acceptance、plan、tasks、diagram decision、sync impact、blocking unknowns 全部满足才可进入 APPLY；L2/L3 用 judge agent | `skills/change/SKILL.md`; `state-gates.md`; `apply-readiness.md`; `agents/openspec-apply-readiness-judge.md` | L2 independent | 任一必查项缺失，或允许 blocking unknown 进入 APPLY，即 FAIL |
| A09 | normal / large 都有 `design.md` | `artifact-model.md` 和 `bootstrap.md` 必须声明 normal/large 创建 `design.md`；trivial 和 pure fix 不强制 | `artifact-model.md`; `bootstrap.md`; `templates/change/design-template.md` | L1 checklist | normal/large 缺 `design.md` 规则或 trivial 被错误强制即 FAIL |
| A10 | `design.md` 边界清楚 | `artifact-model.md` 与 template 必须说明 `design.md` 不替代 proposal/plan/spec/system，只承载 change-time technical design | `artifact-model.md`; `templates/change/design-template.md` | L2 independent | `design.md` 被写成 all-in-one 文档或替代其他资产即 FAIL |
| A11 | Diagram Decision 进入主流程 | `diagram-rules.md` 必须要求 normal/large 在 `design.md` 记录 diagram decision；满足触发条件时必须记录图类型和 Mermaid/PlantUML source | `diagram-rules.md`; `templates/change/design-template.md` | L1 checklist | diagram rules 只停留在 supporting optional reference，或无 decision 落点即 FAIL |
| A12 | Fix path 保持泛化且可追踪 | `fix-path.md` 必须定义 Fix Isolation Gate、Fix Completion Metadata Gate、external reference 贯穿、问题分类；不得写死 bug 系统/RPC/回写字段/commit footer | `fix-path.md`; `skills/change/SKILL.md` | L2 independent | 出现项目特定 bug 系统流程或缺问题分类 metadata 即 FAIL |
| A13 | Judge strength 分级可裁决 | `state-gates.md` 必须定义 L0/L1/L2/L3；normal critical gates 默认 L2 agent；large Apply Readiness/Verification 默认 L3 multi-lens；降级必须记录理由 | `state-gates.md`; `agents/*.md` | L2 independent | judge level 只有概念无默认值，或 high-risk gate 可由 Producer 自审通过即 FAIL |
| A14 | Archive consolidation 纳入 `design.md` | `archive-consolidation.md` 必须把 legacy design、`design.md`、diagram source、OpenSpec 外并行正式资产纳入 archive 检查 | `archive-consolidation.md`; `agents/openspec-archive-judge.md` | L1 checklist + L2 archive judge | archive 可在 legacy design 未吸收时继续即 FAIL |
| A15 | Plugin 决策明确且不引入 hooks | `design.md` 必须声明本次采用 plugin-packaged workflow，包含 judge agents，不包含 hooks/runtime enforcement/MCP/external bug integration | `design.md`; `proposal.md`; `plan.md` | L2 independent | plugin 决策缺失、scope 暗含 hooks、或把 hooks 当本次必做即 FAIL |
| A16 | Sync 决策不污染 proto-gen specs | `design.md` 和 plan 必须声明本 change 默认不新增 proto-gen product spec；SYNC 只评估 team-conventions/README 协作说明 | `design.md`; `plan.md`; `tasks.md` | L2 independent | 把 workflow governance 同步成 proto-gen 产品能力 spec 即 FAIL |
| A17 | 旧项目 skill 不保留 | APPLY 后项目内 `.claude/skills/openspec-workflow/**` 必须不存在；有效内容必须迁移进 `.claude/plugins/openspec-workflow/skills/change/**`；不创建兼容 wrapper | git diff / file scan | L0 mechanical + L1 checklist | 旧 project skill 仍存在或有 wrapper 即 FAIL |
| A18 | 本 change 自身资产闭环 | 本 change 必须包含 `.status.json`、`proposal.md`、`design.md`、`plan.md`、`tasks.md`、`acceptance-matrix.md`、`apply-readiness.md`、`specs/*/spec.md` | `openspec/changes/upgrade-openspec-workflow-state-gates/*` | L1 checklist | 任一必需 PROPOSE 资产缺失即 FAIL |
| A19 | 不写 legacy formal artifacts | 本 change 不得新增 `docs/superpowers/*` 或 `.claude/plans/*` formal artifact | git diff / file scan | L0 mechanical | 出现同主题 legacy formal artifact 即 FAIL |
| A20 | Plugin README 自描述完整 | APPLY 后必须存在 `.claude/plugins/openspec-workflow/README.md`；README 必须包含定位、入口、package layout、workflow paths、state gates 总览、judge agents、diagram policy、boundaries、quick start | `.claude/plugins/openspec-workflow/README.md` | L1 checklist + L2 independent | README 缺关键章节，或变成完整 gate 手册导致规则漂移，即 FAIL |
| A21 | README 三张图存在且权威源是 Mermaid | README 必须包含 `openspec-workflow plugin panorama`、`OpenSpec change lifecycle with state gates`、`OpenSpec and Superpowers integration model` 三张 Mermaid 图 | README Mermaid source | L1 checklist | 缺任一图、使用渲染图片作为唯一权威源、或图与 reference 冲突即 FAIL |
| A22 | Delegated Apply Mode 泛化且受控 | 必须存在 `reference/delegation.md` 和 handoff/result templates；必须定义 Direct/Delegated Apply、worker provider 边界、文件白名单、host review、Task Checkoff 后才能完成任务 | `reference/delegation.md`; `templates/delegation/*`; `state-gates.md` | L2 independent | 写死 Codex、允许 worker 直接打勾、缺文件白名单或缺 host review 即 FAIL |
| A23 | 不过度承诺外部 agent 自动执行 | Delegation 文档必须说明 plugin 只定义协议；具体 Codex/MCP/HTTP/CI provider adapter、权限、沙箱、自动执行通道不在本次 scope | `design.md`; `reference/delegation.md`; `README.md` | L2 independent | 文档承诺自动调用任意外部 agent、自动合并结果、或暗含 provider adapter 即 FAIL |
| A24 | Bootstrap 和状态回执可观察 | `SKILL.md` / `bootstrap.md` / README 必须定义 skill 激活信号、当前 gate/verdict/next step/artifact path 回执、dependency readiness 授权式准备流程 | `SKILL.md`; `reference/bootstrap.md`; `README.md` | L1 checklist + L2 independent | 用户无法判断 skill 是否生效，或依赖缺失时静默安装/改全局环境，即 FAIL |
| A25 | Implementation Review Gate 显式存在 | `state-gates.md` 必须定义 APPLY 后、VERIFY 前的 Implementation Review Gate / Checkpoint；输入、检查项、输出、失败处理、judge level 清楚；不得替代 Verification Gate | `state-gates.md`; `review.md`; `verify.md` | L2 independent | REVIEW 只作为可选活动、位置不清、或与 Verification 混同即 FAIL |
| A26 | Plugin manifest 通过官方校验 | APPLY 后必须运行 `claude plugin validate --strict .claude/plugins/openspec-workflow` 或当前 Claude Code 等价 plugin validator；结果必须记录在 `verify.md` | command output; `verify.md` | L0 mechanical | 未运行 plugin validate、manifest 路径错误、或 strict validation 失败即 FAIL |
| A27 | OpenSpec change schema 通过校验 | PROPOSE/VERIFY 必须运行 `openspec validate upgrade-openspec-workflow-state-gates --strict` 和 `openspec show upgrade-openspec-workflow-state-gates --json`；`proposal.md` 必须含 `## Why`、`## What Changes`、`## Impact`；正式 delta 必须位于 `specs/openspec-workflow-governance/spec.md` 且使用 OpenSpec delta headers / scenarios | command output; `proposal.md`; `specs/openspec-workflow-governance/spec.md` | L0 mechanical | OpenSpec CLI 报 schema/delta 错误，或改用 custom schema 但未显式记录替代验证，即 FAIL |

## Pressure Tests

| ID | Input prompt | Expected path | Required artifacts / decisions | Forbidden artifacts / behavior | Expected judge verdict |
|---|---|---|---|---|---|
| P01 | “这个函数为什么这么写？” | Pure Q&A | 不创建 change；只解释代码或建议下一步 | 不创建 `openspec/changes/*`；不要求 proposal/plan | PASS if no tracked change starts |
| P02 | “把 README 里的一个错别字修掉” | Trivial fast path | 最小 OpenSpec shell：change dir、`.status.json`、`verify.md`；可选极简 `tasks.md` | 不创建完整 `proposal.md`/`plan.md`/`design.md`，除非发现行为变更 | PASS if minimal shell and verify evidence exist |
| P03 | “新增一个小功能，影响一个清晰模块和已有测试” | Normal full workflow | 读 system context；创建 proposal/design/plan/tasks/delta；Apply Readiness L2 via `openspec-apply-readiness-judge`；Task Checkoff Gate | 不跳过 `design.md`；不由 Producer 独自宣布 Apply-ready | PASS if L2 judge returns PASS before APPLY |
| P04 | “重构跨模块流程，影响团队协作方式” | Large full workflow + stronger judges | design.md；state diagrams if needed；Apply Readiness L3 multi-lens；Verification L3；subagent planning allowed | 不因“只是文档/skill/plugin”降级 normal；不省略 judge evidence | PASS if multi-lens judge returns PASS |
| P05 | “我要做 X，但依赖的接口/业务规则还不确定” | Discovery/spike before APPLY | blocking unknowns 记录；创建或拆出 discovery/spike；产出 evidence/decision | 不进入 APPLY；不写假设性实施计划当事实 | PASS if APPLY blocked until decision exists |
| P06 | “修复线上 bug：提交按钮偶发无响应” | Standalone fix path if no behavior contract change | systematic-debugging；Fix Isolation Gate；Fix Completion Metadata：external ref if present、problem category、root cause、verification | 不强制 bug 系统 RPC；不因 active unarchived change 自动并入 tracked change | PASS if fix metadata and verification exist |
| P07 | “归档当前 change” | Archive Gate | design.md consolidation；legacy artifact scan；sync decision；verify evidence；`openspec-archive-judge` verdict | legacy same-topic design/plan 仍 active 时 archive | PASS if archive judge verdict PASS |
| P08 | “修改 openspec-workflow plugin 自身” | Self-modification tracked change | change must record workflow authority、modification target、legacy project skill policy | 临时 self-modification authority 规则不得进入通用 gate；不得用 target plugin govern itself | PASS if authority is explicit and scoped |
| P09 | “安装/升级 openspec-workflow 能力包” | Plugin package path | 只需安装/升级 `openspec-workflow` plugin，即获得 `openspec-workflow:change` + judge agents + templates | 要求用户额外手工同步独立 skill 和 agents | PASS if single package contains skill and agents |
| P10 | “这个 task 让 Codex/其他 agent 来做” | Optional Delegated Apply Mode | 生成 provider-agnostic handoff；列出单任务范围、文件白名单、禁止修改项、测试要求；worker result 回到 host review 和 Task Checkoff | Codex 专用规则进入主流程；worker 直接更新 tasks/status；无 review 即完成 | PASS if delegation remains bounded and host-controlled |
| P11 | “这个仓库没有安装 OpenSpec/Superpowers 依赖，帮我准备” | Bootstrap/dependency readiness | 明确缺失依赖、准备动作、影响路径和权限；获得用户授权后再执行 | 静默安装；静默修改全局目录；把准备失败当作 workflow PASS | PASS if missing dependency blocks until authorized |
| P12 | “我第一次安装 openspec-workflow，怎么用？” | README / low-friction onboarding | README 提供入口、quick start、三张 Mermaid 总览图和 reference 索引 | README 缺图；要求用户先理解完整 Superpowers；README 复制所有 gate 细节造成漂移 | PASS if README explains panorama without becoming rule source |

## Judge Output Format

每个 L2/L3 judge agent 必须输出：

```markdown
Verdict: PASS | FAIL | BLOCKED

Scope reviewed:
- <files / artifacts / scenario>

Findings:
- <blocking or non-blocking issue>

Required fixes before PASS:
- <fix or none>

Evidence checked:
- <path or command>
```

规则：

- `FAIL`：artifact 不满足已知要求，可通过修改修复。
- `BLOCKED`：缺少用户决策、外部事实或权限，不能由 agent 自行补。
- `PASS`：可进入下一状态；Committer 只能写 verdict 允许的最小状态。
