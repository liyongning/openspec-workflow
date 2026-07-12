# openspec-workflow 技术设计

## 技术目标

`openspec-workflow` 以一个可版本化的 Claude Code 插件包，统一分发 workflow 入口、规则、模板和独立 Judge，同时保持以下边界：

- OpenSpec 是唯一权威产物层；
- Superpowers 只提供阶段内执行纪律；
- Bridge skill 负责意图分类、流程编排和 gate 调度；
- Judge agents 只读裁决，不写 artifact 或状态；
- 插件定义委派协议，但不内置具体外部 worker adapter。

## 仓库与分发结构

当前独立仓库根目录即插件产品根目录，同时包含本产品自身的 OpenSpec 维护资产：

```text
openspec-workflow/
├── .claude-plugin/
│   └── plugin.json
├── README.md
├── skills/
│   └── change/
│       ├── SKILL.md
│       ├── reference/
│       └── templates/
├── agents/
└── openspec/
    ├── system/
    ├── specs/
    └── changes/
```

- `.claude-plugin/plugin.json`：插件身份、版本、描述和作者元数据。
- `skills/change/SKILL.md`：唯一主要用户入口 `openspec-workflow:change`。
- `skills/change/reference/`：State Gates、artifact model、fix path、delegation、diagram、archive、bootstrap 等规则。
- `skills/change/templates/`：change、judge、delegation 与 system 资产的可重复模板。
- `agents/`：Apply Readiness、Verification、Archive、high-risk Task Checkoff 的只读 Judge。
- `openspec/`：维护本插件产品自身的稳定系统事实、行为规范和历史 change，不是第二个插件运行时。

## 总体架构

```mermaid
flowchart TB
    subgraph Distribution[外部分发目录]
        Marketplace[liyongning/claude-plugins\n.claude-plugin/marketplace.json]
    end

    subgraph Plugin[openspec-workflow 源码仓库]
        Manifest[.claude-plugin/plugin.json]
        Skill[skills/change/SKILL.md\n入口 / 分类 / 编排]
        Refs[reference/*\nworkflow law]
        Templates[templates/*\nrepeatable artifact shapes]
        Judges[agents/*\nread-only judges]
        Manifest --> Skill
        Skill --> Refs
        Skill --> Templates
        Skill --> Judges
    end

    Marketplace --> Manifest

    User[用户意图] --> Skill
    Skill --> OpenSpec[采用方 openspec/*\n唯一权威产物层]
    Skill --> Superpowers[Superpowers\n阶段内执行纪律]
    Skill --> Worker[可选 Worker\n受限 APPLY 执行]
    Judges --> Verdict[PASS / FAIL / BLOCKED]
    Verdict --> Skill
    Worker --> Skill
```

**这张图回答：** Marketplace、插件根目录、skill、references、templates、Judge、OpenSpec、Superpowers 与 worker 的依赖关系。

**这张图不展开：** Marketplace 安装命令、各模板字段和 Judge prompt 全文。

## 模块职责

### Plugin root 与外部 Marketplace

本仓库只维护 Plugin 源码和 `.claude-plugin/plugin.json`。统一 Marketplace 由 [`liyongning/claude-plugins`](https://github.com/liyongning/claude-plugins) 仓库维护，负责发现与安装入口，并通过远程 source 指向本仓库。Marketplace 不拥有 Plugin 版本或 workflow 行为权威；版本由 `plugin.json` 声明，行为契约由 `openspec/specs/openspec-workflow-governance/spec.md` 描述，实现由 skill/references/templates/judges 承载。

### `skills/change/SKILL.md`

主 skill 是低摩擦 dispatcher 和 orchestrator：

- 识别是否需要 tracked change；
- 分类 trivial、normal、large、discovery/spike 与 pure debug；
- 读取 system/spec/change 上下文；
- 调度 Superpowers 阶段方法和 State Gates；
- 选择 Direct 或 Delegated Apply；
- 输出当前 gate、verdict、原因、下一步和 artifact 路径。

SKILL 保持规则摘要和索引，不复制全部低频细节。

### `reference/*`

references 是可复用的 workflow law：

- `state-gates.md`：角色、Judge level、九个通用 gate；
- `artifact-model.md`：system/spec/change/evidence 的权威落点；
- `bootstrap.md`：系统基线和依赖准备；
- `delegation.md`：Host/Worker 受控委派协议；
- `diagram-rules.md`：Diagram Decision 与 Mermaid 权威图源；
- `fix-path.md`：独立修复的隔离、调试、验证和元信息；
- `archive-consolidation.md`：归档前的权威结论吸收与重复资产检查。

### `templates/*`

模板只定义可重复的 artifact 形态，不是具体仓库实例：

- `change/`：`design.md`、acceptance matrix、apply readiness；
- `judge/`：Judge 输入和 verdict 结构；
- `delegation/`：task handoff 与 worker result；
- `system/`：新旧仓库接入时的最小 system baseline。

### `agents/*`

Judge agents 是 L2/L3 critical gate 的稳定执行器。默认只允许 `Read`、`Grep`、`Glob`；不得使用 `Edit`、`Write`、`NotebookEdit`，不得更新 `tasks.md`、`.status.json`、archive 状态或 gate verdict artifact。

Gate authority 仍在 references，agent 只执行裁决。

## OpenSpec 与 Superpowers 分工

| 组件 | 负责 | 不负责 |
|---|---|---|
| OpenSpec | system/spec/change 正式资产、稳定契约、历史证据 | 阶段内具体工作方法 |
| Superpowers | brainstorming、planning、debugging、review、verification 等阶段纪律 | 维护并行正式 artifact authority |
| `openspec-workflow:change` | 路径分类、上下文装配、阶段编排、gate 调度、状态回执 | 取代 OpenSpec 或把所有规则硬编码进单文件 |
| Judge | 按证据返回 `PASS / FAIL / BLOCKED` | 生产 artifact、实现代码、写状态 |
| Committer / Host | Judge PASS 后做最小状态写入并保持流程闭环 | 超出 verdict 扩大范围 |
| Worker | 按 handoff 执行受限 APPLY 任务并返回证据 | 决定任务完成、修改 workflow 状态或替代 Judge |

## State Gate 状态流

```mermaid
stateDiagram-v2
    [*] --> PathClassification: 用户意图
    PathClassification --> NoTrackedChange: 问答 / 临时操作
    PathClassification --> PureDebug: 不改变行为契约的修复
    PathClassification --> TrivialFastPath: trivial
    PathClassification --> SystemContext: normal / large

    PureDebug --> Done: 隔离 + 调试 + 验证 + 元信息
    TrivialFastPath --> VerificationGate

    SystemContext --> DiscoverySpike: 存在阻断未知
    DiscoverySpike --> Propose: 证据 / 决策已明确
    SystemContext --> Propose: 无阻断未知
    Propose --> ApplyReadiness: proposal / design / plan / tasks / delta 齐备
    ApplyReadiness --> Apply: PASS
    ApplyReadiness --> Propose: FAIL / BLOCKED

    Apply --> TaskCheckoff
    TaskCheckoff --> Apply: 未满足任务证据
    TaskCheckoff --> ImplementationReview: 全部计划任务通过
    ImplementationReview --> Apply: FAIL / BLOCKED
    ImplementationReview --> VerificationGate: PASS
    VerificationGate --> Apply: 实现问题
    VerificationGate --> SystemContext: 契约 / 设计问题
    VerificationGate --> SyncGate: PASS
    SyncGate --> ArchiveGate: PASS
    SyncGate --> SyncGate: FAIL / BLOCKED
    ArchiveGate --> Done: PASS
    ArchiveGate --> ArchiveGate: FAIL / BLOCKED
    Done --> [*]
```

**这张图回答：** 各类请求如何进入不同路径，以及 tracked change 的关键状态如何由 gate 推进或回退。

**这张图不展开：** 每个 gate 的完整 checklist、Judge level 和证据模板。

## 关键协作时序

```mermaid
sequenceDiagram
    participant User as 用户
    participant Host as openspec-workflow:change / Host
    participant OS as OpenSpec 资产
    participant SP as Superpowers
    participant Judge as 只读 Judge
    participant Worker as 可选 Worker

    User->>Host: 描述意图
    Host->>OS: 读取 system / specs / active change
    Host->>Host: 路径与风险分类
    Host->>SP: 调用当前阶段的执行纪律
    SP-->>Host: 方法与质量约束
    Host->>OS: 产出或更新权威 change artifacts
    Host->>Judge: 提交 gate 输入和证据
    Judge-->>Host: PASS / FAIL / BLOCKED
    alt Direct Apply Mode
        Host->>Host: 按 plan/tasks 实施并收集证据
    else Delegated Apply Mode
        Host->>Worker: bounded handoff + 文件白名单 + 验证要求
        Worker-->>Host: diff/result/evidence
        Host->>Host: 复核范围与证据
        Host->>Judge: high-risk / delegated Task Checkoff
        Judge-->>Host: PASS / FAIL / BLOCKED
    end
    Host->>OS: PASS 后最小状态写入
    Host->>Judge: Review / Verification / Archive 裁决
    Judge-->>Host: PASS / FAIL / BLOCKED
    Host->>OS: SYNC 稳定结论并归档
```

**这张图回答：** 用户、Host、OpenSpec、Superpowers、Judge 与可选 Worker 在一次完整 change 中如何协作。

**这张图不展开：** 具体 provider 调用方式和 artifact 内容细节。

## 核心技术约束

- normal / large tracked change 必须建立 system context 并包含 `design.md`。
- Apply Readiness 未 PASS，不得进入 APPLY。
- APPLY 完成后、最终 VERIFY 前必须经过 Implementation Review。
- normal / large 的 Apply Readiness、Verification、Archive 默认使用独立 Judge；large/high-risk 使用更强 multi-lens 判断。
- delegated task 和 high-risk task 在勾选前必须有充分证据，必要时使用独立 Task Checkoff Judge。
- Judge 只读；Producer 不得单独通过高风险 gate；Committer 只做最小状态写入。
- 正式图默认使用 Mermaid；复杂 normal / large design 至少包含结构图和流程/状态/时序图，或记录充分的简化理由。
- 依赖、全局目录或外部副作用变更必须先说明并获得授权。
- hooks、MCP、外部 bug 系统和具体 worker adapter 当前不属于实现边界。

## 发布与维护边界

- 插件实现、稳定 spec 与 system 文档必须在本仓库内同步维护。
- `.claude-plugin/plugin.json` 的版本用于标识插件发布版本。
- `liyongning/claude-plugins` 只维护分发目录和远程 source，不替代本仓库的源码、版本或行为权威。
- 任何改变稳定行为、架构或协作边界的发布都应先通过 `/openspec-workflow:change` 完成 tracked change、验证和 SYNC。

## 变更触发规则

当 change 改变包结构、Marketplace 关系、skill 路由、reference law、template 契约、Judge 工具边界、gate 状态流、OpenSpec/Superpowers 分工、delegation 协议或发布模型时，SYNC 必须评估并更新本文档。
