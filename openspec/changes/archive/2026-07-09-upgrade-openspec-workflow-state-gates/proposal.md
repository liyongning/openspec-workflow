# Proposal: upgrade openspec workflow state gates

## Why

`openspec-workflow` 已经证明 OpenSpec + Superpowers 的 bridge 模型有效，但当前项目内 skill 仍缺少稳定的状态门禁、独立 Judge 执行器、change-time design artifact、plugin 化分发结构、delegated apply 协议和用户可观察性。继续以单独 skill 维护会让 skill、reference、templates、judge agents 分散漂移，也会让复杂 gate 只依赖临时 prompt。

## What Changes

- Package workflow as Claude Code plugin `openspec-workflow` with primary skill `change`.
- Add plugin README, references, templates, delegation handoff/result templates, and plugin-local judge agents.
- Add State Gates, Apply Readiness hard gate, Implementation Review Gate, and Task Checkoff Gate.
- Add OpenSpec-native `design.md` for normal / large tracked changes.
- Add optional Delegated Apply Mode without binding to Codex or any external provider.
- Keep fix path generic with isolation and completion metadata gates.

## Impact

- Affected specs: `openspec-workflow-governance`
- Affected code/assets: `.claude/plugins/openspec-workflow/**`, `.claude/skills/openspec-workflow/**`
- Legacy project skill will be migrated then removed during APPLY; no compatibility wrapper.
- No runtime hooks, MCP integration, external bug system integration, global skill edits, or provider adapter in this change.

## 本次 change 执行约束

本次 change 修改的是项目内 bridge workflow 资产本身，因此必须避免用正在修改的 workflow 反过来约束本次流程。

- **workflow authority**：`/Users/liyongning/.claude/skills/openspec-workflow`
- **modification target**：`/Users/liyongning/Projects/studyspace/ai-develop-process/.claude/plugins/openspec-workflow`
- **legacy project skill**：`/Users/liyongning/Projects/studyspace/ai-develop-process/.claude/skills/openspec-workflow`
- **target plugin name**：`openspec-workflow`
- **primary skill name**：`change`
- 本次 change 中，全局 `~/.claude/skills/openspec-workflow` 仍是流程依据。
- 项目内 `.claude/skills/openspec-workflow` 不保留兼容层；APPLY 时迁移到 plugin 结构后删除。
- 用户自行处理全局旧 skill，本 change 不修改用户全局目录。
- 如果全局 skill 与项目内待迁移资产发生冲突，以全局 skill 为准。
- 这个 authority 约束只服务本次自举升级，不进入升级后通用 gate 模型。

## 背景

当前 `openspec-workflow` 第一阶段已经证明有效：

- OpenSpec 作为唯一权威产物层。
- Superpowers 负责阶段内执行纪律。
- Bridge skill 负责入口分类和流程编排。
- 用户不需要理解 Superpowers 内部细节，也能以低摩擦方式走完整 workflow。

实践中也暴露出新的结构性风险：

1. **状态跃迁裁决权过度集中**  
   当前 workflow 结构上没有强制区分 Producer / Judge / Committer。主 agent 常同时产出方案、判断方案是否足够、更新状态或打勾。

2. **进入 APPLY 前的设计和验收门槛不够显式**  
   AI 实现通常能高速推进，但如果方案或验收模糊，后续实现会在错误上下文中快速迭代。需要在进入 APPLY 前强制确认 design、acceptance、plan 都足够清晰。

3. **change-time technical design 缺少独立承载位**  
   传统技术方案中的“本次怎么设计、为什么这样设计、边界是什么、图示是什么、怎么验收设计成立”等内容，当前分散在 `proposal.md`、`plan.md`、`specs/*/spec.md`、`openspec/system/*` 中。分散本身符合 OpenSpec 分层思想，但 normal / large change 需要一个 OpenSpec-native 的 change-time design artifact 作为人和 AI 的共同设计合同。

4. **diagram 和 sync 决策容易漂浮在对话中**  
   当前已有 `reference/diagram-rules.md`，但是否配图、sync 阶段是否更新 system 文字或图，仍容易依赖 agent 自觉。复杂 change 中这些判断应进入正式 design artifact 和 Apply Readiness Gate。

5. **fix path 的技术修复链路够用，但缺少轻量研发卫生 gate**  
   现有 `systematic-debugging → fix → verification-before-completion` 不应被重写成业务 bug 系统集成流程。但 standalone fix 仍需要避免混提交，并在完成时带齐通用统计元信息，例如 external issue reference 和问题分类。

6. **外部 worker 委派能力需要从 Codex 专用模式泛化**  
   现有 `openspec-codex-apply-mode` 证明“主 agent 生成 handoff、外部 worker 执行单个任务、主 agent review 后才打勾”的模式有价值。但新版 workflow 不能写死 Codex，也不能承诺 plugin 自动驱动任意外部 agent；应抽象成可选 Delegated Apply Mode 协议。

7. **plugin 需要更强的可理解性和可观察性**  
   真实使用中，用户会关心 skill 是否生效、当前处于哪个 gate、下一步是什么、依赖缺失时怎么办。plugin 需要 README 总览图、激活/阶段回执、bootstrap/dependency readiness 规则，继续降低 OpenSpec/Superpowers 双层心智负担。

## 分类

本次 change 是 **large tracked change**。

理由：

- 修改 bridge workflow 的核心工作模式。
- 引入状态 gate 和 Producer / Judge / Committer 分离。
- 调整 normal / large tracked change 的 artifact model。
- 增加 fix path 的通用隔离和完成元信息 gate。
- 影响后续所有 OpenSpec change 的执行方式和团队协作边界。

## 目标

### 目标一：把 Producer / Judge / Committer 分离升级为核心原则

新版 workflow 必须明确：

- Producer 负责产出 proposal / design / plan / code / evidence。
- Judge 负责按 gate 标准裁决 `PASS / FAIL / BLOCKED`。
- Committer 只按 Judge verdict 做最小状态写入。
- 高风险 Judge 不能是 Producer 本人。
- Judge 是角色，不等于 subagent；低风险可 checklist，高风险必须更独立。

### 目标二：把 workflow 关键推进点建模为 State Gates

新版 workflow 应按状态跃迁设计 gate，而不是按文档碎片到处添加提醒。

通用 gate：

1. Path Classification Gate
2. System Context Gate
3. Discovery / Spike Gate
4. Apply Readiness Gate
5. Task Checkoff Gate
6. Implementation Review Gate
7. Verification Gate
8. Sync Gate
9. Archive Gate

### 目标三：明确 Apply Readiness Gate 是进入实现前硬门

进入 APPLY 前必须同时满足：

- goal clear
- scope / non-goals clear
- design clear
- acceptance clear
- plan executable
- tasks verifiable
- diagram decision done
- system/spec sync impact judged
- blocking unknowns resolved

如果这些条件不成立，workflow 不能进入实现，只能回到 proposal / design / plan / acceptance 修正。

### 目标四：新增 OpenSpec-native `design.md`

normal / large tracked change 应新增：

```text
openspec/changes/<change>/design.md
```

定位：

- change-time technical decision artifact
- human-AI shared design contract
- 本次 change 的技术设计、边界、图示、取舍、验收策略和 sync impact 的正式承载位

### 目标五：用 plugin 统一承载 skill 和 judge agents

最终分发单元升级为 Claude Code plugin：

```text
plugin: openspec-workflow
skill: change
qualified skill: openspec-workflow:change
```

plugin 内同时承载：

- `skills/change`：workflow 入口、路由、核心原则、reference 索引。
- `agents/openspec-*-judge.md`：稳定独立 Judge 角色。
- `skills/change/reference/*`：gate / artifact / fix / diagram / archive 规则。
- `skills/change/templates/*`：change artifacts 和 judge 输入输出模板。

这样避免 skill 和 judge agents 分散维护、分散分发。

### 目标六：保留 fix path 核心链路，只加轻量 gate

现有 fix path 保持：

```text
systematic-debugging → fix → verification-before-completion
```

新增：

```text
Fix Isolation Gate
  → systematic-debugging
  → fix
  → verification-before-completion
  → Fix Completion Metadata Gate
```

Bridge 不硬编码 bug 系统、RPC、回写字段或 commit footer 名称；只要求 external reference 和问题分类等通用元信息在项目约定中可贯穿。

### 目标七：新增通用 Delegated Apply Mode 协议

新版 workflow 应支持可选的任务级委派执行策略：

```text
Host agent
  → task worker handoff
  → external or host-local worker executes one task
  → worker result
  → host review + verification
  → Task Checkoff Gate
```

原则：

- Delegated Apply Mode 是 APPLY 阶段的执行策略，不是新的 artifact authority。
- Codex 只是一个 worker provider 示例，不写进主流程假设。
- 外部 worker 只能按 handoff 中的任务、约束和文件白名单工作。
- worker result 不能直接完成任务；必须回到 host agent review、验证、judge/committer 闭环。
- 本次只定义通用协议、reference 和 templates，不实现任何具体 provider adapter。

### 目标八：补齐 plugin README、bootstrap 和状态回执

plugin 应包含 `README.md`，用“总览 + 入口 + 图解 + 索引”降低用户理解成本。

README 至少包含三类 Mermaid 图：

1. `openspec-workflow` 全景图。
2. 完整 workflow / state gate 生命周期图。
3. OpenSpec 与 Superpowers 如何组合串联的集成图。

同时，主 skill / bootstrap reference 应定义：

- skill 生效时的可见信号。
- 当前 gate / verdict / next step / artifact path 的短状态回执。
- dependency readiness：依赖缺失时先告知用户并请求授权，再执行准备动作。

## 非目标

- 不把 OpenSpec 产物权威迁回 `docs/superpowers/*`。
- 不让 Superpowers 成为第二套 artifact system。
- 不把 bridge skill 改造成业务 bug 系统集成层。
- 不强制所有 gate 都开 subagent；只为 L2/L3 critical gates 提供稳定 judge agents。
- 不让用户理解或手动操作 Producer / Judge / Committer 内部角色。
- 不为 trivial change 引入完整 `design.md` 或重 gate。
- 不在本次引入 hooks / runtime enforcement / MCP / 外部 bug 系统集成。
- 不在本次实现 Codex、MCP、HTTP、CI 等具体外部 worker provider adapter。
- 不把 Delegated Apply Mode 设为默认 APPLY 路径，也不承诺 plugin 自动完成外部 agent 执行。
- 不把 README 写成完整规则手册；README 只做总览、图解和索引。
- 不保留项目内 `.claude/skills/openspec-workflow` 兼容层。
- 不修改用户全局 `~/.claude/skills/openspec-workflow`。
- 不把本次自举 authority 约束写进升级后的通用 gate 列表。

## Plugin / Skill / Agents 决策

本次升级改为 **plugin-packaged workflow**。

命名：

```text
plugin: openspec-workflow
primary skill: change
qualified skill: openspec-workflow:change
```

决策原因：

- Gate 模型和 workflow authority 适合由 skill/reference 承载。
- L2/L3 Judge 需要独立上下文、固定职责、固定输出格式，只靠 skill reference 不够稳定。
- 如果 skill 和 judge agents 分散在不同目录独立维护，会造成版本漂移和分发负担。
- Plugin 是合适的整体分发单元：同包维护 skill、references、templates、judge agents。

本次包含：

- plugin 目录结构。
- `README.md` 作为 plugin 总览、图解和导航入口。
- `skills/change/SKILL.md` 作为低摩擦入口。
- `skills/change/reference/*` 作为 workflow 规则。
- `skills/change/reference/delegation.md` 作为通用 worker 委派协议。
- `skills/change/templates/*` 作为 OpenSpec artifacts、judge 输入输出、delegation handoff/result 模板。
- `agents/openspec-apply-readiness-judge.md`。
- `agents/openspec-verification-judge.md`。
- `agents/openspec-archive-judge.md`。
- `agents/openspec-task-checkoff-judge.md`。

本次不包含：

- hooks / runtime enforcement。
- MCP / external bug system integration。
- 具体外部 worker provider adapter 或自动化执行通道。
- 修改用户全局 skill。
- 保留项目内旧 `.claude/skills/openspec-workflow` 兼容层。

未来如果需要强制阻止错误 phase 迁移、阻止 archive、阻止 legacy artifacts，再单独提出 hooks/enforcement change。

## 核心设计

### 设计一：保留第一阶段本质，加第二阶段治理

```mermaid
flowchart TB
    User[User intent] --> Skill[openspec-workflow:change\nentry + routing + orchestration]

    subgraph Plugin[openspec-workflow plugin]
        Skill --> Refs[references\ngates / artifacts / fix / archive]
        Skill --> Templates[templates\nchange artifacts / judge inputs]
        Skill --> Agents[judge agents\napply / verify / archive / task]
    end

    Skill --> OpenSpec[OpenSpec\nlifecycle + authoritative artifacts]
    Skill --> Superpowers[Superpowers\nphase execution discipline]
    Refs --> Gates[State Gates\ntransition governance]

    subgraph Roles[Internal role separation]
        Producer[Producer\nartifacts / code / evidence]
        Judge[Judge agents or checklist\nPASS / FAIL / BLOCKED]
        Committer[Committer\nminimal state write]
    end

    Gates --> Producer
    Producer --> Judge
    Agents --> Judge
    Judge --> Committer
    Committer --> OpenSpec
```

这张图回答：升级后 workflow 如何通过 `openspec-workflow` plugin 统一承载入口 skill、rules、templates 和 judge agents，同时保留 OpenSpec / Superpowers 职责边界。

这张图不展开：具体每个 gate 的 checklist 和每个 judge agent prompt。

### 设计二：按状态跃迁设置 gate

```mermaid
stateDiagram-v2
    [*] --> Classified: Path Classification Gate
    Classified --> ContextReady: System Context Gate
    ContextReady --> Discovery: Discovery / Spike Gate\nif blocking unknowns exist
    Discovery --> ContextReady: decision made
    ContextReady --> ApplyReady: Apply Readiness Gate
    ApplyReady --> Applying: PASS
    ApplyReady --> ContextReady: FAIL/BLOCKED
    Applying --> TaskChecked: Task Checkoff Gate
    TaskChecked --> Applying: more tasks
    TaskChecked --> Reviewed: Implementation Review Gate
    Reviewed --> Applying: FAIL/BLOCKED
    Reviewed --> Verified: Verification Gate
    Verified --> Synced: Sync Gate
    Synced --> Archived: Archive Gate
    Archived --> [*]
```

这张图回答：新版 workflow 的关键状态跃迁和裁决点是什么。

这张图不展开：trivial / fix path 的轻量分支细节。

### 设计三：Judge 分级，并用 plugin-local agents 稳定执行

Judge 是角色，不等于 subagent；但 L2/L3 critical gates 需要固定 judge agents 执行，避免每次临时 prompt 漂移。

- **Level 0: Mechanical Judge**  
  tests、lint、`openspec validate`、schema check、git status、搜索验证。

- **Level 1: Checklist Judge**  
  主 agent 按明确 checklist 裁决，并记录证据。

- **Level 2: Independent Judge**  
  plugin-local judge agent 根据证据裁决 `PASS / FAIL / BLOCKED`。

- **Level 3: Multi-lens Judge**  
  一个或多个 plugin-local judge agents 按不同 lens 裁决，适合 large / 高影响 workflow / 架构变更。

默认强度：

- trivial：Mechanical + Checklist
- normal：Apply Readiness / Verification / Archive 用 plugin-local Independent Judge；Task Checkoff 默认 Checklist，高风险升 Independent
- large：critical gates 用 plugin-local Independent 或 Multi-lens；Apply Readiness / Verification 优先 Multi-lens
- fix path：轻量 Fix Isolation + Completion Metadata；影响 spec/system 时升级 tracked change

最小 judge agents：

```text
agents/openspec-apply-readiness-judge.md
agents/openspec-verification-judge.md
agents/openspec-archive-judge.md
agents/openspec-task-checkoff-judge.md
```

这些 agents 不拥有 workflow authority；它们只执行裁决。Gate authority 仍由 `skills/change/reference/state-gates.md` 定义。

每个 judge agent 必须通过 frontmatter 固定 `name`、`description` 和只读 `tools` allowlist。默认工具集为 `Read`、`Grep`、`Glob`；禁止 `Edit`、`Write`、`NotebookEdit`。如需 `Bash`，必须限定 read-only commands，禁止 mutating commands。

### 设计四：`design.md` 承载 change-time technical design

新版 normal / large tracked change 产物：

```text
openspec/changes/<change>/
  proposal.md
  design.md
  plan.md
  tasks.md
  specs/*/spec.md
  implementation.md
  review.md
  verify.md
  .status.json
```

语义分层：

- `proposal.md`：why / what / scope / non-goals / high-level success
- `design.md`：technical approach / boundaries / diagrams / tradeoffs / acceptance strategy / sync impact
- `plan.md`：implementation sequence / task breakdown / test-first execution plan
- `tasks.md`：checkable execution state
- `specs/*/spec.md`：stable behavior contract
- `openspec/system/*`：stable long-term system facts
- `verify.md`：acceptance evidence

`design.md` 不是传统大而全文档，不替代 `plan.md`，也不是 `system/technical-design.md` 副本。

### 设计五：diagram 和 sync 决策进入 `design.md`

`design.md` 必须包含：

```text
Diagram Decision:
- needed / not needed
- reason
- diagram types
- authoritative source

System/Spec Sync Impact:
- specs to update
- system docs to update
- diagrams to add/update
- no-sync reason if none
```

这样把“是否配图”“sync 是否更新 system”“新增图还是更新图”从对话提醒变成正式设计决策。

### 设计六：Delegated Apply Mode 是可选执行策略

新版 workflow 支持可选的任务级委派执行：

```mermaid
sequenceDiagram
    participant Host as Host Agent
    participant Worker as Worker Provider
    participant Judge as Judge / Review Gate
    participant OpenSpec as OpenSpec Artifacts

    Host->>OpenSpec: read Apply-ready plan/tasks
    Host->>Worker: task worker handoff\n(files whitelist + constraints + tests)
    Worker-->>Host: worker result\n(diff summary + tests + notes)
    Host->>Judge: review evidence + changed files
    Judge-->>Host: PASS / FAIL / BLOCKED
    Host->>OpenSpec: minimal task/status update only after PASS
```

这个模式吸收 `openspec-codex-apply-mode` 的有效经验，但泛化为 `Worker Provider`：可以是 Codex、Claude Code subagent、其他 CLI agent、CI worker、MCP worker 或本地脚本。plugin 只定义协议和证据要求，不承诺自动调用或自动完成外部系统。

本次 MVP 只定义 APPLY task-level delegation。REVIEW / VERIFY worker 支持只作为未来扩展或只读辅助，不能替代 judge agents，也不能写 gate verdict。

### 设计七：plugin README 和状态回执降低使用成本

plugin README 采用“总览 + 入口 + 图解 + 索引”结构，不承载完整 gate checklist。

必须包含：

- plugin package layout。
- `openspec-workflow:change` 入口说明和示例。
- OpenSpec / Superpowers / State Gates / Judge Agents 全景图。
- 完整 workflow lifecycle 图。
- OpenSpec 与 Superpowers 集成时序图。
- boundary / non-goals。

主 skill 和 bootstrap reference 还需要定义短状态回执：当前 gate、verdict、阻塞原因、下一步、相关 artifact path。依赖缺失时必须先提示用户并请求授权，不能静默安装或修改全局环境。

### 设计八：fix path 保持通用，不耦合 bug 系统

Fix path 保留：

```text
systematic-debugging → fix → verification-before-completion
```

新增：

- **Fix Isolation Gate**：保证 standalone fix 提交点可归因、可隔离。
- **Fix Completion Metadata Gate**：保证 fix 完成时遵守项目 commit convention，并保留 external reference、问题分类、root cause、fix summary、verification evidence 的落点。

问题分类默认 taxonomy：

1. 需求问题
2. 技术方案问题
3. 编码实现问题
4. 接口契约问题
5. 配置问题
6. 环境问题
7. 性能问题
8. 安全/权限问题
9. UI 问题

Bridge 只定义语义，不规定 bug 系统字段、RPC 调用、回写动作或 commit footer 名称。

## Discovery / Spike 规则

如果 Apply Readiness Gate 发现阻断性未知，不能进入 APPLY。

处理方式：

- 轻量未知：在当前 PROPOSE 阶段澄清。
- 阻断性未知：拆成单独 discovery / spike change。
- discovery / spike 只产出证据和决策，不交付正式功能。
- discovery / spike 默认使用 `research.md`、`decision.md`、`verify.md`，不默认使用 `design.md`。

## 影响范围

### 需要修改

新增 plugin package：

- `.claude/plugins/openspec-workflow/.claude-plugin/plugin.json`
- `.claude/plugins/openspec-workflow/README.md`
- `.claude/plugins/openspec-workflow/skills/change/SKILL.md`
- `.claude/plugins/openspec-workflow/skills/change/reference/state-gates.md`
- `.claude/plugins/openspec-workflow/skills/change/reference/artifact-model.md`
- `.claude/plugins/openspec-workflow/skills/change/reference/fix-path.md`
- `.claude/plugins/openspec-workflow/skills/change/reference/delegation.md`
- `.claude/plugins/openspec-workflow/skills/change/reference/diagram-rules.md`
- `.claude/plugins/openspec-workflow/skills/change/reference/archive-consolidation.md`
- `.claude/plugins/openspec-workflow/skills/change/reference/bootstrap.md`
- `.claude/plugins/openspec-workflow/skills/change/templates/change/design-template.md`
- `.claude/plugins/openspec-workflow/skills/change/templates/change/acceptance-matrix-template.md`
- `.claude/plugins/openspec-workflow/skills/change/templates/change/apply-readiness-template.md`
- `.claude/plugins/openspec-workflow/skills/change/templates/judge/*`
- `.claude/plugins/openspec-workflow/skills/change/templates/delegation/task-worker-handoff-template.md`
- `.claude/plugins/openspec-workflow/skills/change/templates/delegation/task-worker-result-template.md`
- `.claude/plugins/openspec-workflow/skills/change/templates/system/README-template.md`
- `.claude/plugins/openspec-workflow/skills/change/templates/system/business-design-template.md`
- `.claude/plugins/openspec-workflow/skills/change/templates/system/technical-design-template.md`
- `.claude/plugins/openspec-workflow/skills/change/templates/system/evolution-template.md`
- `.claude/plugins/openspec-workflow/agents/openspec-apply-readiness-judge.md`
- `.claude/plugins/openspec-workflow/agents/openspec-verification-judge.md`
- `.claude/plugins/openspec-workflow/agents/openspec-archive-judge.md`
- `.claude/plugins/openspec-workflow/agents/openspec-task-checkoff-judge.md`

删除项目内旧 skill：

- `.claude/skills/openspec-workflow/**`

不保留项目内兼容 wrapper。

### OpenSpec change 资产补强

- 新增 `design.md`：记录 plugin-packaged workflow 决策、state gate 设计、artifact/fix/sync 边界。
- 新增 `acceptance-matrix.md`：把验收标准和 pressure tests 改成可裁决矩阵。
- 新增 `apply-readiness.md`：记录本轮多 agent review verdict、失败项、修复项和最终 pre-APPLY 条件。

### SYNC 决策

当前 `openspec/system/*` 和 `openspec/specs/*` 的权威对象是 proto-gen 作为跨端契约平台，不是通用 Claude Code workflow 产品。

因此，本次 change 默认 **不新增 proto-gen product spec**。

SYNC 阶段只评估：

- 是否需要更新 `openspec/system/team-conventions.md`，记录团队协作层面的新版 workflow 约定。
- 是否需要更新 `openspec/system/README.md`，记录 system 文档维护和 skill 使用入口。

不把 workflow governance delta 同步成 proto-gen 产品能力 spec。

## 验收标准

本次 change 使用 `acceptance-matrix.md` 作为可裁决验收标准。

进入 APPLY 前必须满足：

1. `acceptance-matrix.md` 中 A 类标准全部可判定。
2. `acceptance-matrix.md` 中 P 类 pressure tests 覆盖 Pure Q&A、trivial、normal、large、discovery/spike、fix path、archive、self-modification authority、delegated apply、bootstrap/dependency readiness、README diagrams。
3. `apply-readiness.md` 最终 verdict 为 `PASS`。
4. 用户完成 OpenSpec 设计和计划 review。
5. 本次 change 不写 `docs/superpowers/*` 或 `.claude/plans/*` 同主题正式产物。
