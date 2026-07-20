# Bootstrap and Dependency Readiness

仅当仓库需要 OpenSpec 接入、system baseline 新建 / 修复、plugin 安装说明或依赖准备时使用本参考。

## Minimum OpenSpec structure

```text
openspec/
├── specs/
├── changes/
│   └── archive/
├── system/
└── schemas/
```

OpenSpec 是 system、spec、change、review 和 verification 正式结论的唯一产物层。不要在其他目录建立并行正式设计或计划体系。

## Minimum system layer

```text
openspec/system/
├── README.md
├── business-design.md
├── technical-design.md
├── evolution.md
└── team-conventions.md
```

模板位于 `templates/system/*`。

## Template vs instance

### Template

随 plugin 分发的通用材料：

- 目录骨架说明；
- system 文件结构和填写提示；
- 通用 Mermaid 占位图；
- workflow onboarding 与维护规则。

### Instance

存放在具体目标仓库中的已验证事实：

- `openspec/system/*`：目标系统当前稳定事实；
- `openspec/specs/*`：模块 / 领域当前规范；
- `openspec/changes/*`：tracked change 工作区。

不要把仓库 instance 文件反向当作新的 plugin 模板。

## Template instantiation and Baseline Gate

复制模板只是在创建待填写骨架，不等于建立 baseline。

必须用目标仓库 / 目标系统事实替换：

- 所有 `<...>` 占位符、示例名称和提示语；
- 通用 Mermaid 中的 `<目标系统>`、`<模块 A>`、`<外部系统>` 等示例节点；
- 与目标系统无关的 plugin、Bridge、Critic、Judge 或 workflow 生命周期示例；
- 无法从源码、配置、运行环境、已有规范或用户已批准意图验证的推测。

占位文本和 plugin 示例都不是权威 baseline。除非目标仓库本身就是该 plugin，并且内容已用仓库事实独立验证，否则不得把示例当作产品事实。

在上述内容被替换、主要边界可追溯、关键未知项被明确标记前，System Context / Baseline Gate 必须判定 `FAIL`；不能因为文件存在或 Mermaid 可解析就 PASS。缺少作出事实判断所需的用户输入时，先请求信息，再修复 baseline，不得进入 APPLY。

### Baseline completion checklist

- `README.md`：系统身份、目的、范围 / 边界、模块地图、权威来源、图表索引、维护规则；
- `business-design.md`：业务目标、参与者、能力、核心流程、领域不变量、外部依赖、风险 / 未知项；
- `technical-design.md`：运行 / 部署上下文、模块组件、数据 / 控制流、接口、数据存储、可靠性、安全、可观测性、约束 / 决策；
- `evolution.md`：目标系统历史决策、迁移与演进记录；
- `team-conventions.md`：工程协作规则，并明确 workflow 职责不等于目标系统架构；
- 各文档不包含未解释占位符，关键陈述可追溯到目标仓库事实或已批准决策。

## Initial PROPOSE drafting authority

在一个 normal / large tracked change 的**初始 PROPOSE** 中，Producer 被明确授权基于以下输入起草首版设计和 delta acceptance：

- 用户已批准的变更意图、目标和明确边界；
- 当前 `openspec/system/*` 与 `openspec/specs/*`；
- 已完成 discovery 中获得的证据；
- 用户在澄清过程中确认的决定。

该授权允许 Producer 生成首版 `proposal.md`、`design.md`、`plan.md`、`tasks.md` 和 delta requirements/scenarios；首版起草本身不视为对既有 scope 或 normative acceptance 的“变更”。草案仍须经过相应 Gate，不因 Producer 编写而自动获得 acceptance。

首版契约形成或 revision 冻结后，任何会改变 scope、non-goals 或 normative acceptance 语义的修改，都必须由用户或用户显式授权的 authority 决定。Producer 可以执行不改变语义的编辑、补证和格式修正，也可以提出变更请求，但不能自行接受后续 semantic scope / acceptance change。

## New repository onboarding

1. 创建 `openspec/system/`、`openspec/specs/`、`openspec/changes/`、`openspec/schemas/`。
2. 从 `templates/system/*` 实例化 system 文件。
3. 调查目标仓库的源码、配置、部署、接口和现有文档，用目标系统事实填写模板。
4. 按 `reference/diagram-rules.md` 添加所需最小图表并替换通用节点。
5. 执行 Baseline Gate；占位符、示例事实或关键边界未收敛时保持 `FAIL`。
6. 在第一个 normal / large tracked change 前完成 baseline；trivial fast path 仅在不需要 system context 时可使用最小 shell。

## Existing repository onboarding

1. 盘点当前代码、配置、部署、接口合同、运行信号和现有 OpenSpec 资产。
2. 创建或修复 `openspec/system/README.md`，写入目标系统身份、边界、模块地图与权威来源。
3. 用目标系统事实补齐 `business-design.md` 和 `technical-design.md`；不要复制 plugin 内部架构作为产品架构。
4. 用可追溯历史填充 `evolution.md`，并在 `team-conventions.md` 区分工程 workflow 与目标系统结构。
5. Baseline Gate PASS 后，从该时点起通过 `openspec-workflow:change` 路由新工作。
6. change 完成时把稳定结论同步回 specs/system。

## Normal / large change bootstrap artifact

normal 和 large tracked change 必须在 Apply Readiness PASS 前，从 `templates/change/design-template.md` 创建 `openspec/changes/<change>/design.md`。

`design.md` 必须记录技术方案、边界 / 影响、Diagram Decision、acceptance strategy 和 system/spec sync impact。

trivial fast path 与 pure debug path 默认豁免；若工作扩大为 normal tracked change，则必须补齐。

## Dependency readiness

依赖、plugin 资产或工具缺失时，不得静默安装，也不得静默修改全局路径。

先报告：

```text
Missing: <dependency or asset>
Why needed: <reason>
Preparation: <commands / paths>
Impact: <what changes>
Authorization needed: yes
```

以下动作必须等待用户授权：

- 安装工具；
- 修改全局目录；
- 修改当前 change 目标之外的 plugin 资产；
- 运行有外部副作用的命令。

准备动作还必须遵守当前 change 的 allowed / forbidden files、沙箱和权限边界。用户授权一个具体动作，不代表授权扩大 scope 或执行其他副作用。

## Skill activation receipt

处理 tracked workflow action 时，输出简洁回执：

```text
Current gate: <gate>
Gate invoked: yes | no
Gate verdict: PASS | FAIL | BLOCKED | STALE
Lifecycle state: active | blocked | paused | failed | completed
Why: <one-line reason>
Next: <next action>
Artifacts: <paths>
```

该回执只用于沟通，不替代 OpenSpec artifact、Judge verdict 或 runtime liveness authority。

## Plugin install/use guidance

以下结构仅说明 standalone plugin source package 的安装 / 分发形态，不是采用方目标系统的 baseline 或产品架构。仓库根目录是 plugin root；Marketplace catalog 可由独立仓库维护：

```text
openspec-workflow/
  .claude-plugin/plugin.json
  README.md
  skills/change/SKILL.md
  skills/change/reference/*
  skills/change/templates/*
  agents/*
```

调用名：

```text
openspec-workflow:change
```

## Baseline repair rule

normal / large 工作开始时，如果 system baseline 缺失、过期、仍含占位符，或把 plugin 示例误写成目标系统事实，先 bootstrap / repair baseline。Baseline Gate 在修复完成前保持 `FAIL`，不得进入 APPLY。
