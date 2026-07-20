# openspec-workflow 技术设计

## 技术目标

`openspec-workflow` 以一个可版本化的 Claude Code 插件包，统一分发 workflow 入口、规则、模板和独立 Judge，同时保持以下边界：

- OpenSpec 是唯一权威产物层；
- Superpowers 只提供阶段内执行纪律；
- Outer Owner/Host 拥有用户决策、scope 与 acceptance，Bridge 只负责冻结、收集和路由；
- Critic 只提出冻结 revision 上的候选 finding，Judge 独占 disposition/remediation/verdict；
- Committer 只登记完整 verdict 并执行最小状态写入；
- inner workflow 通过 structured result/evidence 与 outer Gate 组合，Gate 采用 consume-not-rerun；
- verdict 绑定 canonical dependency manifest，lifecycle、task、evidence 和 runtime liveness 使用 concern-scoped authority；
- 插件定义委派协议，但不内置具体外部 worker adapter 或持久化 workflow runtime。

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
├── scripts/
│   └── validate_workflow_contracts.py
├── tests/
│   └── test_workflow_contracts.py
└── openspec/
    ├── system/
    ├── specs/
    └── changes/
```

- `.claude-plugin/plugin.json`：插件身份、版本、描述和作者元数据。
- `skills/change/SKILL.md`：唯一主要用户入口 `openspec-workflow:change`。
- `skills/change/reference/`：State Gates、artifact model、workflow composition、fix path、delegation、diagram、archive、bootstrap 等规则。
- `skills/change/templates/`：change、composition result、judge、delegation 与 system 资产的可重复模板。
- `agents/`：Apply Readiness、Review Critic、Implementation Review、Task Checkoff、Verification、Archive 的只读执行器。
- `scripts/validate_workflow_contracts.py`：机械验证角色权限、Review Transaction、manifest/state binding、composition 和 closure contract。
- `tests/test_workflow_contracts.py`：对 scope 扩张、竞态、自验收、nested workflow、state conflict 和 archive lifecycle 提供回归压力测试。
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
    Judges --> Verdict[PASS / FAIL / BLOCKED / STALE]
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

- `state-gates.md`：角色 authority、frozen Review Transaction、finding disposition、九个通用 gate 与 recovery；
- `artifact-model.md`：system/spec/change/evidence 的权威落点、structured result、canonical manifest、`workflow-record` 与 lifecycle schema；
- `workflow-composition.md`：OpenSpec outer authority、Superpowers/domain inner execution、consume-not-rerun 与 failed-result routing；
- `bootstrap.md`：系统基线和依赖准备；
- `delegation.md`：Outer Owner/Bridge/Worker 受控委派与完整 result envelope；
- `diagram-rules.md`：Diagram Decision 与 Mermaid 权威图源；
- `fix-path.md`：独立修复的隔离、调试、验证和元信息；
- `archive-consolidation.md`：归档前的权威结论吸收、机械 closure 与语义升级边界。

### `templates/*`

模板只定义可重复的 artifact 形态，不是具体仓库实例：

- `change/`：`design.md`、acceptance matrix、apply readiness；
- `composition/`：通用 Phase/Task Result envelope；
- `judge/`：Apply Readiness、Task Checkoff、Implementation Review、Verification、Archive 输入与 verdict 结构；
- `delegation/`：outcome task handoff 与完整 worker result；
- `system/`：新旧仓库接入时的目标系统 baseline，不硬编码插件治理拓扑。

### `agents/*`

只读 agents 分为候选发现和裁决两类：

- `openspec-review-critic`：对冻结 snapshot 产生候选 findings，不做 disposition/verdict；
- Apply Readiness、Task Checkoff、Implementation Review、Verification、Archive Judge：按各自 Gate contract 裁决，其中 Archive Judge 只在机械 closure PASS 后的语义歧义中调用。

所有 agent 默认只允许 `Read`、`Grep`、`Glob`；不得使用 `Edit`、`Write`、`NotebookEdit`，不得更新 `tasks.md`、`.status.json`、archive 状态或 gate verdict artifact。Gate authority 仍在 references，agent 只执行候选发现或裁决。

## OpenSpec、Superpowers 与治理角色分工

| 组件 / 角色 | 负责 | 不负责 |
|---|---|---|
| OpenSpec | system/spec/change 正式资产、稳定契约、lifecycle/scope/acceptance | 阶段内具体工作方法 |
| Superpowers / inner workflow | brainstorming、planning、TDD、debugging、review、verification、domain loop | outer task/Gate/state 或并行正式 artifact authority |
| Outer Owner / Host | 用户决策、outcome contract、scope authority 和 workflow orchestration | 改写独立 Judge verdict |
| Producer / Worker | 实现、测试、result/evidence；Worker 只做 delegated outcome | 自验收、checkbox、outer verdict 或 scope 修改 |
| Critic | 冻结 revision 上的候选 finding 和 provenance | artifact/state 修改、scope expansion、Gate verdict |
| Bridge | canonical input、snapshot/round freeze、terminal collection、exact duplicate marking、routing | semantic merge、acceptance 定义或 blocker 判断 |
| Judge / Adjudicator | semantic merge、finding disposition、remediation set、一个 Gate verdict | 阶段执行、修复或状态写入 |
| Committer | 原样登记 verdict，最小更新 checkbox/lifecycle/reference | 重新解释 verdict、扩大 scope 或补做 Producer 工作 |

## Review Transaction 与 manifest binding

```mermaid
sequenceDiagram
    participant O as Outer Owner
    participant P as Producer
    participant B as Bridge
    participant C as Critics
    participant J as Judge
    participant M as Committer

    O->>P: authorized scope + acceptance
    P->>B: artifacts/result/evidence
    B->>B: canonical manifest + frozen revision R
    B->>C: same snapshot R
    C-->>B: terminal findings + provenance
    B->>J: complete round + current acceptance
    J-->>B: disposition + remediation + verdict
    B->>B: freshness recheck
    B->>M: unchanged payload + revision R
    M->>M: workflow-record + minimal state write
```

- Critic terminal status统一为 `completed | failed | timed_out | excluded | blocked_input`。
- Finding disposition统一为 `CONTRACT_VIOLATION | INTERNAL_INCONSISTENCY | NON_BLOCKING_IMPROVEMENT | SCOPE_CHANGE | INVALID_DUPLICATE_STALE`。
- Gate output 不依赖自身；需要共享 human evidence/verdict 时，Bridge 先写 immutable machine input bundle。
- manifest 以 repository-relative dependency、kind 和 content SHA-256 计算 canonical digest；path/symlink escape 被拒绝。
- status reference 必须匹配 change-local manifest 和 artifact 内唯一同名 `workflow-record`。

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
    ApplyReadiness --> ApplyReadiness: STALE / refresh manifest

    Apply --> TaskCheckoff
    TaskCheckoff --> Apply: FAIL / BLOCKED
    TaskCheckoff --> TaskCheckoff: STALE / refresh result
    TaskCheckoff --> ImplementationReview: PASS
    ImplementationReview --> Apply: FAIL / BLOCKED
    ImplementationReview --> ImplementationReview: STALE / focused refresh
    ImplementationReview --> VerificationGate: PASS
    VerificationGate --> Apply: implementation FAIL
    VerificationGate --> SystemContext: contract/design FAIL
    VerificationGate --> VerificationGate: STALE / refresh evidence
    VerificationGate --> SyncGate: PASS
    SyncGate --> ArchiveGate: PASS
    SyncGate --> SyncGate: FAIL / BLOCKED / STALE
    ArchiveGate --> Done: PASS
    ArchiveGate --> ArchiveGate: FAIL / BLOCKED / STALE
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
    Judge-->>Host: PASS / FAIL / BLOCKED / STALE
    alt Direct Apply Mode
        Host->>Host: 按 plan/tasks 实施并收集证据
    else Delegated Apply Mode
        Host->>Worker: bounded handoff + 文件白名单 + 验证要求
        Worker-->>Host: diff/result/evidence
        Host->>Host: 复核范围与证据
        Host->>Judge: high-risk / delegated Task Checkoff
        Judge-->>Host: PASS / FAIL / BLOCKED / STALE
    end
    Host->>OS: PASS 后最小状态写入
    Host->>Judge: Review / Verification / Archive 裁决
    Judge-->>Host: PASS / FAIL / BLOCKED / STALE
    Host->>OS: SYNC 稳定结论并归档
```

**这张图回答：** 用户、Host、OpenSpec、Superpowers、Judge 与可选 Worker 在一次完整 change 中如何协作。

**这张图不展开：** 具体 provider 调用方式和 artifact 内容细节。

## 核心技术约束

- normal / large tracked change 必须建立 system context 并包含 `design.md`。
- Apply Readiness 未对当前 canonical manifest PASS，不得进入 APPLY。
- 多 Critic review 必须冻结 revision、acceptance 和 Critic set；完整 terminal round 到齐前禁止边审边改。
- Critic 不决定 scope 或 verdict；Judge 独占 semantic merge/disposition/remediation，Committer 只原样登记并做最小状态写入。
- Reviewer 提出的新能力或新风险模型必须 disposition 为 non-blocking 或 `SCOPE_CHANGE`，未经 scope authority 不得进入当前 contract。
- Producer/Worker 不得给自己的 task 打勾；worker result 必须经过独立或机械 outcome acceptance。
- inner workflow 不拥有 outer task/Gate/state；current result/evidence 由 Gate consume-not-rerun。
- Gate verdict `PASS / FAIL / BLOCKED / STALE` 与 lifecycle `active / blocked / paused / failed / completed` 分离。
- normal / large 的 Apply Readiness、Verification 默认使用独立 Judge；Archive 先执行机械 closure，只在真实语义歧义时升级 Archive Judge。
- 正式图默认使用 Mermaid；复杂 normal / large design 至少包含结构图和流程/状态/时序图，或记录充分的简化理由。
- Sync、artifact consolidation、archive structure 和 stable-reference 检查优先机械验证。
- 依赖、全局目录或外部副作用变更必须先说明并获得授权。
- hooks、MCP、外部 bug 系统、具体 worker adapter 和持久化 workflow runtime 当前不属于实现边界。

## 发布与维护边界

- 插件实现、稳定 spec 与 system 文档必须在本仓库内同步维护。
- `.claude-plugin/plugin.json` 的版本用于标识插件发布版本。
- `liyongning/claude-plugins` 只维护分发目录和远程 source，不替代本仓库的源码、版本或行为权威。
- 任何改变稳定行为、架构或协作边界的发布都应先通过 `/openspec-workflow:change` 完成 tracked change、验证和 SYNC。

## 变更触发规则

当 change 改变包结构、Marketplace 关系、skill 路由、reference law、template 契约、Judge 工具边界、gate 状态流、OpenSpec/Superpowers 分工、delegation 协议或发布模型时，SYNC 必须评估并更新本文档。
