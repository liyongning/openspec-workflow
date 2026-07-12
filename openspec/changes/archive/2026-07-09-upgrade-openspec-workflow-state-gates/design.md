# Design: upgrade openspec workflow state gates

## Technical Context

当前项目内 `.claude/skills/openspec-workflow` 是 bridge workflow 的第一阶段实现：

- OpenSpec 是唯一权威产物层。
- Superpowers 负责阶段内执行纪律。
- Bridge skill 负责入口分类和流程编排。
- supporting references 承载低频细节。

实践反馈表明：只靠 skill reference 定义 Judge role 和 gate model，L2/L3 critical gates 的实际裁决稳定性不足。需要固定 judge agents 提供独立上下文、固定职责和固定输出格式。

本次 change 仍使用全局 skill 作为自举流程 authority：

```text
/Users/liyongning/.claude/skills/openspec-workflow
```

本次修改目标改为项目内 plugin package：

```text
/Users/liyongning/Projects/studyspace/ai-develop-process/.claude/plugins/openspec-workflow
```

项目内旧 skill 不保留：

```text
/Users/liyongning/Projects/studyspace/ai-develop-process/.claude/skills/openspec-workflow
```

APPLY 时应迁移其有效内容到 plugin 后删除，不创建兼容 wrapper。用户自行处理全局旧 skill。

## Proposed Design

### Plugin-packaged workflow 决策

新版 workflow 使用 Claude Code plugin 作为整体分发单元：

```text
plugin: openspec-workflow
primary skill: change
qualified skill: openspec-workflow:change
```

决策原因：

- skill 适合承载入口、路由、workflow policy、reference index。
- references 适合承载 gate model、artifact model、fix path 和 archive rules。
- L2/L3 Judge 需要独立上下文、固定 system prompt、固定 verdict 格式；只靠 reference/prompt template 不够稳定。
- plugin 能把 skill、references、templates、judge agents 作为一个版本化包维护和分发，避免 skill 和 agents 分散漂移。

### Plugin package structure

目标结构：

```text
.claude/plugins/openspec-workflow/
  .claude-plugin/
    plugin.json
  README.md

  skills/
    change/
      SKILL.md
      reference/
        state-gates.md
        artifact-model.md
        fix-path.md
        delegation.md
        diagram-rules.md
        archive-consolidation.md
        bootstrap.md
      templates/
        change/
          design-template.md
          acceptance-matrix-template.md
          apply-readiness-template.md
        judge/
          apply-readiness-input-template.md
          verification-input-template.md
          archive-input-template.md
          task-checkoff-input-template.md
        delegation/
          task-worker-handoff-template.md
          task-worker-result-template.md
        system/
          README-template.md
          business-design-template.md
          technical-design-template.md
          evolution-template.md

  agents/
    openspec-apply-readiness-judge.md
    openspec-verification-judge.md
    openspec-archive-judge.md
    openspec-task-checkoff-judge.md
```

职责：

- `.claude-plugin/plugin.json`：Claude Code plugin manifest。
- `README.md`：plugin 总览、图解、入口说明和 reference/agent 导航。
- `skills/change/SKILL.md`：用户入口、分类、编排、核心原则、短状态回执规则。
- `skills/change/reference/*`：workflow law。
- `skills/change/reference/delegation.md`：通用 worker 委派协议。
- `skills/change/templates/*`：skill supporting files，包含 repeatable artifact shape、judge input、delegation handoff/result、system bootstrap templates。
- `agents/*`：stable independent judge executors。

### Skill naming

不让 plugin 和 skill 同名。

采用：

```text
openspec-workflow:change
```

原因：

- `openspec-workflow` 表达产品/分发包。
- `change` 表达用户入口：对一次意图做 OpenSpec path classification、change orchestration、gate scheduling。
- 避免 `openspec-workflow:openspec-workflow` 这种重复命名。

### State Gate 设计

新版 workflow 使用状态跃迁 gate，而不是散落提醒。

通用 gate：

```text
Path Classification
System Context
Discovery / Spike
Apply Readiness
Task Checkoff
Implementation Review
Verification
Sync
Archive
```

关键设计点：

- Apply Readiness 是进入 APPLY 前硬门。
- normal change 也有 Task Checkoff Gate。
- APPLY 后、VERIFY 前必须有 Implementation Review Gate / Checkpoint。
- large change 不改变基本 OpenSpec 产物模型，但 gate 强度更高。
- high-risk Judge 不能是 Producer 本人。
- L2/L3 critical gates 必须优先使用 plugin-local judge agents。

### Judge Agents 设计

Judge 是角色；agent 是稳定执行器。

本次最小 agents：

```text
agents/openspec-apply-readiness-judge.md
agents/openspec-verification-judge.md
agents/openspec-archive-judge.md
agents/openspec-task-checkoff-judge.md
```

每个 judge agent 必须固定：

- 适用 gate。
- 输入 artifacts。
- 不得接受 Producer 叙事替代证据。
- verdict 格式：`PASS / FAIL / BLOCKED`。
- findings / required fixes / evidence checked。
- 只裁决，不修改 artifact。
- frontmatter 必须包含稳定 `name`、`description`、只读 `tools` allowlist。
- 默认工具集：`Read`、`Grep`、`Glob`。
- 禁止 `Edit`、`Write`、`NotebookEdit`。
- `Bash` 默认不授予；如某 judge 需要命令验证，必须在 agent prompt 中限定 read-only commands，禁止 mutating commands。

Gate authority 仍在 `skills/change/reference/state-gates.md`，agents 不成为 workflow authority。

### Artifact Model 设计

normal / large tracked change 新增 OpenSpec-native `design.md`。

`design.md` 用于承载 change-time technical design：

- 技术现状和关键边界
- 本次方案和取舍
- 图示决策
- acceptance strategy
- system/spec sync impact

它不替代：

- `proposal.md`
- `plan.md`
- `specs/*/spec.md`
- `openspec/system/*`

### Delegated Apply Mode 设计

`openspec-codex-apply-mode` 的可复用价值是“受控委派协议”，不是 Codex 专用实现。新版 workflow 把它泛化成 APPLY 阶段的可选 execution strategy：

```text
Direct Apply Mode
  Host agent executes task directly

Delegated Apply Mode
  Host agent writes task handoff
  Worker executes one bounded task
  Worker writes result
  Host reviews diff/evidence
  Task Checkoff Gate decides completion
```

通用 worker model：

```text
Worker {
  id
  phase: APPLY | REVIEW | VERIFY
  capability
  invocation: shell | mcp | http | ci-job | manual
  input_schema
  output_schema
  trust_level
  approval_required
}
```

边界：

- worker 不拥有 OpenSpec artifact authority。
- worker 不能修改 `proposal.md`、`design.md`、`plan.md`、`specs/*/spec.md`、`openspec/system/*`，除非 handoff 明确授权且 host 先解释原因。
- worker 默认只允许改 handoff 白名单中的实现/测试文件。
- worker result 不是完成证明；必须经 host review、必要测试、Task Checkoff Gate。
- Codex、Claude Code subagent、其他 CLI agent、CI worker 都只是 provider 示例。
- 本次 MVP 只落地 APPLY task-level delegation；REVIEW / VERIFY worker 支持只可作为未来扩展或只读辅助，不能替代 judge agents 或写 gate verdict。
- 本次只落地 `reference/delegation.md` 和 handoff/result templates，不落地 provider adapter、hook 或 MCP。

### Plugin README / bootstrap / observability 设计

plugin README 是用户理解入口，不是规则全集。

README 必须包含：

- plugin 一句话定位。
- `openspec-workflow:change` 入口和示例。
- package layout。
- workflow paths。
- State Gates 总览。
- Judge agents 总览。
- Diagram policy 摘要。
- boundaries / non-goals。
- quick start。

README 必须包含三张 Mermaid 图：

1. `openspec-workflow plugin panorama`：`flowchart TB`。
2. `OpenSpec change lifecycle with state gates`：`stateDiagram-v2`。
3. `OpenSpec and Superpowers integration model`：`sequenceDiagram`。

主 skill 和 `reference/bootstrap.md` 还需要定义可观察状态回执：

```text
Current gate: <gate>
Verdict: PASS | FAIL | BLOCKED | IN_PROGRESS
Why: <one-line reason>
Next: <next action>
Artifacts: <paths>
```

依赖缺失时，workflow 只做 dependency readiness 检查和授权式准备：先说明缺什么、为什么需要、会改哪里，再等用户授权；不静默安装、不静默改全局目录。

### Fix Path 设计

保留现有 fix 链路：

```text
systematic-debugging → fix → verification-before-completion
```

只新增两个轻量 gate：

```text
Fix Isolation Gate
Fix Completion Metadata Gate
```

Bridge 不耦合 bug 系统、RPC、回写字段或 commit footer 名称。

## Boundary / Impact

### 本次必须落地

- 创建 `.claude/plugins/openspec-workflow/` plugin package。
- 创建 `README.md`，包含总览、入口、边界、quick start 和三张 Mermaid 图。
- 创建 `skills/change/SKILL.md`，保持短 dispatcher + governance summary + 状态回执规则。
- 迁移并新增 `skills/change/reference/*`。
- 新增 `skills/change/reference/delegation.md`。
- 新增 `skills/change/templates/change/*`。
- 新增 `skills/change/templates/judge/*`。
- 新增 `skills/change/templates/delegation/*`。
- 迁移 `skills/change/templates/system/*`。
- 新增 4 个 plugin-local judge agents。
- 删除项目内旧 `.claude/skills/openspec-workflow/**`，不保留 wrapper。
- 定义可执行、可裁决的 acceptance matrix 和 pressure tests。

### 本次不落地

- hooks / runtime enforcement。
- MCP / external bug system integration。
- Codex / external worker provider adapter。
- 自动执行外部 agent 或自动合并 worker 结果。
- 修改用户全局 `~/.claude/skills/openspec-workflow`。
- 对所有历史 archive 追补 `design.md`。

## Diagram Decision

本次 change 需要图示。

原因：

- workflow 结构涉及 OpenSpec、Superpowers、Plugin、Skill、State Gates、Judge Agents、Producer/Judge/Committer 多个边界。
- 状态跃迁顺序是核心设计对象。
- 角色职责和状态推进如果只用文字描述，容易出现误解。

图示类型：

- `flowchart`：表达 plugin package、skill、references、agents、OpenSpec/Superpowers 边界。
- `stateDiagram-v2`：表达状态跃迁 gate。
- `sequenceDiagram`：表达 OpenSpec、Superpowers、Host Agent、Judge、Worker 的协作时序。

权威图源：

- `proposal.md` 中的 Mermaid 图是本次 PROPOSE 阶段权威图源。
- APPLY 后如果 skill / references 需要图，只使用 Mermaid source，不使用渲染图片作为权威源。

## Diagrams

本次已在 `proposal.md` 中提供：

1. Core Model flowchart
2. State Gate stateDiagram-v2
3. Delegated Apply Mode sequenceDiagram

APPLY 后，plugin `README.md` 必须提供面向用户的三张总览图：plugin panorama、workflow lifecycle、OpenSpec + Superpowers integration。

不在 `design.md` 重复复制，避免同一图源多处漂移。

## Tradeoffs / Rejected Alternatives

### 方案 A：继续保留 isolated skill

拒绝原因：

- skill 和 judge agents 会分散维护。
- L2/L3 Judge 稳定性不足。
- 后续跨项目分发会出现版本漂移。

### 方案 B：plugin-packaged skill + judge agents

采用原因：

- 治根但不进入 runtime enforcement。
- 保留 OpenSpec/Superpowers/Bridge 分工。
- skill 仍是入口和规则索引。
- judge agents 稳定承载独立裁决。
- plugin 统一维护和分发 skill + agents + templates。

### 方案 C：plugin + hooks 一次到位

拒绝原因：

- hooks 会引入 phase detection、override、误拦截、跨项目兼容等额外问题。
- 本次目标先解决结构和 Judge 稳定性。
- runtime enforcement 应作为后续独立 change。

### 方案 D：把 Codex Apply Mode 作为内置默认执行器

拒绝原因：

- workflow 不应绑定单一外部 agent 产品。
- plugin 不能承诺自动执行外部 agent 并保证完成。
- 外部 worker 需要 provider adapter、权限、沙箱和失败处理，这些应独立演进。
- 本次只抽象通用 delegation protocol，把 Codex 作为一个可选 provider 示例。

## Acceptance Strategy

本次验收使用 `acceptance-matrix.md`，每个标准必须包含：

- criterion ID
- measurable rule
- evidence file
- judge level
- pass/fail rule

进入 APPLY 前，`apply-readiness.md` 必须记录：

- verdict
- reviewed artifacts
- blocking gaps
- required corrections
- final pre-APPLY status

## System/Spec Sync Impact

当前 `openspec/system/*` 和 `openspec/specs/*` 的权威对象是 proto-gen 作为跨端契约平台，不是通用 Claude Code workflow 产品。

因此本次默认不新增 proto-gen 产品规范。

SYNC 阶段只评估两类轻量同步：

1. 如果团队协作约定需要沉淀新版 bridge workflow，则更新 `openspec/system/team-conventions.md`。
2. 如果 system README 的维护机制说明需要指向新版 plugin skill，则更新 `openspec/system/README.md` 的协作说明。

不应把 workflow governance delta 同步成 proto-gen 产品能力 spec。

## Open Questions

无阻断性 open questions。

本轮新增发现已经纳入设计：

- session mining 暴露的新手引导、skill 激活可观察性、dependency readiness、Review checkpoint、next-step contract。
- `openspec-codex-apply-mode` 暴露的 handoff/result、文件白名单、host review、worker 不裁决模式。
- plugin README 的三类必需图：全景图、生命周期图、OpenSpec + Superpowers 集成图。

APPLY 前仍只剩流程 gate：用户 review 当前 OpenSpec 设计和计划，并由独立 judge 给出最终 Apply Readiness `PASS`。
