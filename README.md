# openspec-workflow

一个让你不需要学习、理解 openspec 和 superpowers 使用技巧就能享受 spec coding 开发范式的 bridge plugin。

`openspec-workflow` 是一个 Claude Code 插件，用来把日常开发请求接入 OpenSpec 工作流。你只需要说清楚想做什么，插件会判断这是问答、小改动、完整变更还是单纯修 bug，再选择合适的处理方式。不用先学 OpenSpec，也不用记住 Superpowers 里每个技能的名字。

入口只有一个：

```text
/openspec-workflow:change <你要完成的工作>
```

## 最省事的用法

安装插件后，在项目的 `CLAUDE.md` 或 `.claude/CLAUDE.md` 中加入：

```markdown
## Spec 工具

当你欲使用 superpowers 或者 openspec 时，统一走 `/openspec-workflow:change`
```

项目已经有其中一个文件，直接追加即可。这样，Claude Code 遇到适合 Spec Coding 的任务时，会优先交给 `openspec-workflow:change`。

之后照常描述需求：

```text
新增用户导出功能
修复提交按钮偶发无响应
重构跨模块发布流程
归档当前 change
```

路径分类、OpenSpec 产物、State Gate 和内部技能选择都由插件处理。需要调试插件或明确指定入口时，也可以直接调用：

```text
/openspec-workflow:change 重构跨模块发布流程
```

## 安装

### 从统一 GitHub Marketplace 安装

```bash
claude plugin marketplace add liyongning/claude-plugins --scope user
claude plugin install openspec-workflow@liyongning --scope user
```

安装完成后，把上一节的 `Spec 工具` 配置加到项目中即可。

### 不安装，直接加载源码

开发或临时测试时，可以直接加载本地源码：

```bash
claude --plugin-dir /absolute/path/to/openspec-workflow
```

`--plugin-dir` 只对本次 Claude Code 启动生效，不会登记 Marketplace 或安装插件。如果已经安装同名插件，当前会话会优先使用本地源码。

### 校验插件包

在仓库根目录运行：

```bash
claude plugin validate --strict .claude-plugin/plugin.json
```

统一 Marketplace 的 manifest 在 `liyongning/claude-plugins` 仓库中单独维护和校验。

## 依赖不用提前折腾

安装 `openspec-workflow` 后就可以开始：

```text
/openspec-workflow:change 新增用户导出功能
```

任务需要 OpenSpec CLI、Superpowers 或 system baseline，而当前环境里没有时，Workflow 会告诉你缺什么、为什么需要，以及准备命令会改动什么。涉及全局安装或配置变更，它会先征求授权，不会背着你修改环境。

多数用户不需要再做别的。想提前准备环境或排查依赖，再展开下面的命令。

提前手动准备依赖（可选）

### OpenSpec CLI

OpenSpec CLI 负责 change/spec 的校验、查看和归档，要求 Node.js 20.19.0 或更高版本：

```bash
node --version
npm install -g @fission-ai/openspec@latest
openspec --version
```

### Superpowers

Superpowers 提供规划、调试、实现、评审和完成前验证等阶段方法。在 Claude Code 中从官方 Marketplace 安装：

```text
/plugin install superpowers@claude-plugins-official
```



## OpenSpec、Superpowers 和插件各管什么


| 组件                         | 负责的事                                                                             |
| -------------------------- | -------------------------------------------------------------------------------- |
| OpenSpec                   | 保存 proposal、design、plan、tasks、spec delta、review、verify 和 system facts，是正式产物的唯一权威 |
| Superpowers                | 提供规划、调试、实现、评审和验证等阶段方法，不另建一套正式文档                                                  |
| `openspec-workflow:change` | 识别请求类型、读取上下文、安排阶段、调用 Gate 和 Judge，并给出下一步                                         |
| Plugin                     | 把 skill、references、templates 和 Judge agents 打包成可安装产品                             |


一句话：OpenSpec 管结论，Superpowers 管每个阶段怎么做，`openspec-workflow` 把两者接起来。

## 请求会走哪条路径

插件会根据请求性质选择流程：

- 问答或临时操作：直接处理，不创建 change。
- trivial change：使用最小 OpenSpec 外壳和验证证据。
- normal change：读取 system context，准备 proposal、design、plan、tasks 和 spec delta。
- large change：在 normal 流程上增加更严格的 Judge 和多视角检查。
- discovery/spike：先解决阻断未知，再进入 APPLY。
- pure debug：隔离问题、系统化调试、修复并验证；不改变行为契约时，无需建立完整 change。

Tracked change 通常经过九个 Gate：

1. Path Classification
2. System Context
3. Discovery / Spike
4. Apply Readiness
5. Task Checkoff
6. Implementation Review
7. Verification
8. Sync
9. Archive

处理过程中会看到这样的状态回执：

```text
Current gate: <gate>
Verdict: PASS | FAIL | BLOCKED | IN_PROGRESS
Why: <one-line reason>
Next: <next action>
Artifacts: <paths>
```

完整规则见 `[skills/change/reference/state-gates.md](skills/change/reference/state-gates.md)`。

## 插件结构

```mermaid
flowchart TB
    User[User intent]
    Plugin[openspec-workflow plugin]
    Skill[skill: change]
    Refs[reference/*\nstate gates / artifacts / fix / delegation / diagrams / bootstrap]
    Templates[templates/*\nchange / judge / delegation / system]
    Agents[agents/*\nread-only judges]
    OpenSpec[openspec/*\nauthoritative artifacts]
    Superpowers[Superpowers\nphase execution discipline]
    Code[Code / tests / docs]

    User --> Skill
    Plugin --> Skill
    Plugin --> Refs
    Plugin --> Templates
    Plugin --> Agents
    Skill --> Refs
    Skill --> Templates
    Skill --> Agents
    Skill --> OpenSpec
    Skill --> Superpowers
    Superpowers --> Code
    Code --> OpenSpec
```



插件只打包工作流能力。正式结论写入 OpenSpec；代码、测试和文档由对应阶段完成。

## Change 生命周期

```mermaid
stateDiagram-v2
    [*] --> PathClassification: intent
    PathClassification --> PureDebug: pure debug
    PathClassification --> TrivialFastPath: trivial
    PathClassification --> SystemContext: normal / large

    PureDebug --> Done
    TrivialFastPath --> Verify

    SystemContext --> Explore: PASS
    Explore --> DiscoverySpike
    DiscoverySpike --> Propose: unknowns resolved
    DiscoverySpike --> Explore: FAIL / BLOCKED

    Propose --> ApplyReadiness
    ApplyReadiness --> Apply: PASS
    ApplyReadiness --> Propose: FAIL / BLOCKED

    Apply --> TaskCheckoff
    TaskCheckoff --> Apply: task FAIL / BLOCKED
    TaskCheckoff --> ImplementationReview: all tasks PASS

    ImplementationReview --> Verify: PASS
    ImplementationReview --> Apply: FAIL / BLOCKED

    Verify --> VerificationGate
    VerificationGate --> Sync: PASS
    VerificationGate --> Verify: FAIL / BLOCKED

    Sync --> SyncGate
    SyncGate --> Archive: PASS
    SyncGate --> Sync: FAIL / BLOCKED

    Archive --> ArchiveGate
    ArchiveGate --> Done: PASS
    ArchiveGate --> Archive: FAIL / BLOCKED

    Done --> [*]
```



只有 PASS 才会进入下一阶段。FAIL 或 BLOCKED 会回到对应阶段补齐问题，不会靠一句“应该没问题”强行往下走。

## OpenSpec 与 Superpowers 怎么配合

```mermaid
sequenceDiagram
    participant User as User
    participant Skill as openspec-workflow:change
    participant OpenSpec as OpenSpec artifacts
    participant Superpowers as Superpowers discipline
    participant Judge as Judge agents
    participant Worker as Optional worker

    User->>Skill: Describe intent
    Skill->>OpenSpec: Read system/spec/change context
    Skill->>Superpowers: Use phase execution discipline
    Superpowers-->>Skill: Phase-specific method and quality bar
    Skill->>OpenSpec: Write proposal/design/plan/tasks/spec delta
    Skill->>Judge: Request gate verdict when required
    Judge-->>Skill: PASS / FAIL / BLOCKED
    alt Direct Apply Mode
        Skill->>OpenSpec: Record implementation evidence
    else Delegated Apply Mode
        Skill->>Worker: Send bounded task handoff
        Worker-->>Skill: Return result and evidence
        Skill->>OpenSpec: Host-reviewed implementation evidence
    end
    Skill->>Judge: Review / verify / archive verdicts
    Judge-->>Skill: PASS / FAIL / BLOCKED
    Skill->>OpenSpec: Sync and archive authoritative artifacts
```



Superpowers 决定当前阶段采用什么方法，但不会生成另一套正式计划。可选 Worker 只执行被委派的 APPLY 任务，也无权决定 Gate 结果。

## Judge agents

插件带有四个只读 Judge：

- `openspec-apply-readiness-judge`
- `openspec-task-checkoff-judge`
- `openspec-verification-judge`
- `openspec-archive-judge`

Judge 只返回：

```markdown
Verdict: PASS | FAIL | BLOCKED
```

它们不能编辑 artifact、勾选任务、修改 `.status.json` 或执行归档。Judge 给出 PASS 后，Host/Committer 才能写入必要的最小状态。

## Direct Apply 和 Delegated Apply

默认由 Host 直接实施：

```text
Host 执行任务
→ 收集验证证据
→ Task Checkoff 决定任务是否完成
```

需要交给其他 Worker 时，改用 Delegated Apply：

```text
Host 编写有边界的 handoff
→ Worker 只修改允许的文件
→ Worker 返回结果和证据
→ Host 复核 diff
→ Task Checkoff 决定任务是否完成
```

Worker 可以是 Claude Code subagent、Codex、其他 CLI agent、CI worker、MCP worker、本地脚本或人工执行者。插件只规定委派协议，不绑定具体 provider。

Worker 不能直接修改：

- `tasks.md`
- `.status.json`
- Gate verdict
- archive state
- handoff 范围之外的文件

相关规则：

- `[skills/change/reference/delegation.md](skills/change/reference/delegation.md)`
- `[skills/change/templates/delegation/](skills/change/templates/delegation/)`

## 图示约定

normal 和 large change 需要在 `design.md` 中记录 Diagram Decision：是否需要图、原因、图类型和权威源位置。

默认使用 Mermaid。渲染图片只用于展示，不能取代 Mermaid 源码。复杂结构至少需要一张结构图；复杂流程、状态或时序至少需要一张对应图。

完整规则见 `[skills/change/reference/diagram-rules.md](skills/change/reference/diagram-rules.md)`。

## 仓库内容

```text
openspec-workflow/
├── .claude-plugin/
│   └── plugin.json
├── .claude/CLAUDE.md
├── skills/
│   └── change/
│       ├── SKILL.md
│       ├── reference/
│       └── templates/
├── agents/
├── openspec/
│   ├── system/
│   ├── specs/
│   └── changes/archive/
├── README.md
└── LICENSE
```

常用入口：

- 主 Skill：`[skills/change/SKILL.md](skills/change/SKILL.md)`
- State Gates：`[skills/change/reference/state-gates.md](skills/change/reference/state-gates.md)`
- 产物模型：`[skills/change/reference/artifact-model.md](skills/change/reference/artifact-model.md)`
- pure debug：`[skills/change/reference/fix-path.md](skills/change/reference/fix-path.md)`
- 委派协议：`[skills/change/reference/delegation.md](skills/change/reference/delegation.md)`
- Bootstrap：`[skills/change/reference/bootstrap.md](skills/change/reference/bootstrap.md)`
- Archive consolidation：`[skills/change/reference/archive-consolidation.md](skills/change/reference/archive-consolidation.md)`
- 模板：`[skills/change/templates/](skills/change/templates/)`

本仓库也维护插件自身的 OpenSpec 资产：

- System 基线：`[openspec/system/](openspec/system/)`
- 当前治理规范：`[openspec/specs/openspec-workflow-governance/spec.md](openspec/specs/openspec-workflow-governance/spec.md)`
- 历史 change：`[openspec/changes/archive/](openspec/changes/archive/)`

这些文件用于维护插件本身，安装插件时不会复制到业务项目。

## 开发和验证

修改插件后至少运行：

```bash
claude plugin validate --strict .claude-plugin/plugin.json
openspec validate --all --strict --no-interactive
```

需要加载本地源码时：

```bash
claude --plugin-dir /absolute/path/to/openspec-workflow
```

插件名保持 `openspec-workflow`，主 Skill 保持 `change`，完整调用名保持 `openspec-workflow:change`。当前版本为 `1.0.0`。

## License

MIT License，见 `[LICENSE](LICENSE)`。