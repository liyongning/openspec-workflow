# openspec-workflow 业务设计

## 产品定位

`openspec-workflow` 是面向采用 OpenSpec 的研发仓库的 Claude Code 插件。它提供一个低摩擦入口，把自然语言意图路由到合适的 OpenSpec 路径，并用 State Gates、只读 Judge 和明确的产物边界约束变更推进。

插件不替代 OpenSpec，也不把 Superpowers 变成第二套文档系统：OpenSpec 保存权威结论，Superpowers 提供阶段内执行纪律，插件负责分类、编排与 gate 调度。

## 用户问题

采用 OpenSpec 的团队通常会遇到以下问题：

- 使用者需要理解过多内部流程、角色和技能名称，才能启动一次变更；
- proposal、design、plan、实现、验证和长期规范之间容易职责混淆；
- 产出者可能同时负责自我裁决和状态写入，高风险状态跃迁缺少独立证据审查；
- 多 Reviewer 可能针对不同 revision 工作，早到 finding 触发边审边改，后到结果失去 freshness；
- Reviewer 提出的技术增强可能被直接提升为当前 blocker，造成 change scope 和 review surface 持续扩张；
- normal / large change 可能在目标、设计、验收或同步影响尚不清晰时过早进入 APPLY；
- 委派给外部 worker 后，任务结果可能被误当作完成证明；
- OpenSpec 外层 Gate 与 Superpowers/domain loop 内层步骤可能重复规划、Review、Verification 或产生多套状态；
- fix path 容易被过度流程化，或与未归档 change、无关脏改动混在一起；
- OpenSpec 之外可能出现并行正式文档，造成长期权威漂移。

## 产品价值

`openspec-workflow` 提供以下长期价值：

1. **低摩擦入口**：用户只需描述意图，由 `/openspec-workflow:change` 完成路径分类和下一步编排。
2. **单一权威**：正式结论统一落入 OpenSpec，减少多套文档和状态源漂移。
3. **可裁决推进**：关键状态跃迁有明确输入、检查项、判定与失败回退路径。
4. **冻结审查**：同一 Review round 的 Critics 使用同一 revision，完整收集后由单一 Judge 裁决。
5. **Scope closure**：技术建议按当前 acceptance disposition；新能力和新风险模型不能静默成为当前 blocker。
6. **组合复用**：OpenSpec Gate 消费 Superpowers/domain loop 的 structured result/evidence，不默认重复规划、Review 或 Verification。
7. **状态可信**：verdict、task、evidence、lifecycle 和 runtime liveness 各有唯一 authority，引用绑定 canonical manifest。
8. **风险匹配**：trivial、normal、large、discovery/spike 与 pure debug 使用不同强度的产物和 Judge。
9. **可控委派**：worker 只执行有边界的 outcome，外层保留验收和状态所有权。
10. **可维护分发**：skill、references、templates、validator 与 judge agents 在同一插件产品中版本化和验证。

## 关键用户与角色

| 用户 / 角色 | 主要诉求 | 产品提供的支持 |
|---|---|---|
| 需求提出者 / 仓库使用者 | 用自然语言启动工作，知道当前状态和下一步 | 单一入口、路径分类、短状态回执 |
| 仓库维护者 | 保持规范、实现、验证与发布一致 | OpenSpec 产物模型、SYNC、Archive consolidation |
| Outer Owner / Host | 保存用户决策，维护 outcome contract 和 scope authority | scope-change escalation、Gate orchestration、短状态回执 |
| Producer | 产出 proposal/design/plan/code/test/evidence | 模板、references、Apply Readiness 与独立 acceptance |
| Critic | 对同一冻结 snapshot 提供多视角候选 finding | 只读 Critic agent、revision/provenance contract、禁止 scope/state 写入 |
| Bridge | 序列化授权输入、冻结 snapshot、收集完整 round 并路由结果 | canonical manifest、terminal coverage、精确重复标记 |
| Judge / Adjudicator | 对照当前 acceptance 做 disposition 和单一 verdict | 固定 gate 规则、只读 judge agents、focused remediation |
| Committer | 按完整 verdict 写最小 task/lifecycle/reference 状态 | `workflow-record`、`.status.json` 与 checkbox 写入约束 |
| 可选 Worker | 在受限范围内完成一个 outcome task | handoff/result 协议、文件白名单、停止条件 |
| 插件发布者 | 维护 Plugin 源码，并通过统一目录分发 workflow 能力 | 插件根目录、外部 Marketplace 条目、版本与验证约定 |

这些是内部治理职责。默认不要求普通用户理解或手动操纵角色拓扑。

## 核心能力

### 1. 意图分类与路径路由

插件区分 pure Q&A / temporary operation、trivial、normal、large、discovery/spike、tracked behavior change 与 pure debug，避免所有请求都走同一重量的流程。

### 2. OpenSpec 产物治理

插件明确 system、spec、change 与实现证据的落点，并禁止同一 change 在 OpenSpec 外保留并行正式产物。

### 3. State Gates

插件治理九个通用 gate：Path Classification、System Context、Discovery / Spike、Apply Readiness、Task Checkoff、Implementation Review、Verification、Sync、Archive。

### 4. 风险分级 Judge

L0 机械检查、L1 checklist、L2 独立 Judge、L3 multi-lens Judge 按风险使用；高风险 Producer 不得单独批准自己的产出。

### 5. change-time design 与图示决策

normal / large change 必须使用 `design.md` 记录技术方案、边界、取舍、Diagram Decision、验收策略和 system/spec sync impact。

### 6. Direct / Delegated Apply

默认由 Host 直接实施；需要委派时，worker 只能按 handoff 执行受限任务，结果返回 Host 审查并通过 Task Checkoff Gate。

### 7. 通用 fix path

不改变 spec/system 行为的独立修复保持轻量，使用隔离、系统化调试、验证与完成元信息；一旦改变行为契约则升级为 tracked change。

### 8. Bootstrap、可观察性与依赖准备

缺少 system baseline、插件资产或依赖时，插件先说明缺失项、原因、准备动作与影响，并在有外部副作用前取得授权。

### 9. Frozen Review Transaction

Bridge 冻结 revision 和 Critic set，等待完整 terminal round；Judge 只对一个 snapshot 执行 semantic merge、finding disposition、remediation 和 verdict，Committer 再登记状态。

### 10. Finding Disposition 与 Scope Authority

Critic finding 先按当前 scope/acceptance 分类。契约外增强保持 non-blocking 或请求 scope decision；只有当前契约 blocker 能进入自动修复集合。

### 11. Workflow Composition

OpenSpec 拥有 outer lifecycle、scope、acceptance、artifact 和 Gate；Superpowers、Worker、Production UI Loop 等 inner workflow 拥有执行方法和局部循环，只返回一个 structured result/evidence package。

### 12. Manifest-bound State Authority

Gate 使用 dependency manifest 标识受审 revision，artifact 内 `workflow-record` 与 `.status.json` reference 必须一致。Task contract/status、Gate verdict/lifecycle 与 runtime liveness 分 concern 管理。

## 核心业务流程

```mermaid
flowchart LR
    Intent[用户意图]
    Classify[Path Classification]
    QA[问答 / 临时操作]
    Fix[Pure Debug Path]
    Fast[Trivial Fast Path]
    Context[System Context]
    Propose[PROPOSE\nproposal + design + plan + tasks + delta]
    Ready[Apply Readiness]
    Apply[APPLY]
    Review[Task Checkoff + Implementation Review]
    Verify[VERIFY]
    Sync[SYNC 稳定结论]
    Archive[ARCHIVE]

    Intent --> Classify
    Classify --> QA
    Classify --> Fix
    Classify --> Fast
    Classify --> Context
    Context --> Propose
    Propose --> Ready
    Ready -->|PASS| Apply
    Ready -->|FAIL / BLOCKED| Propose
    Apply --> Review
    Review -->|需修正| Apply
    Review -->|PASS| Verify
    Verify -->|PASS| Sync
    Verify -->|FAIL / BLOCKED| Apply
    Sync --> Archive
```

**这张图回答：** 不同意图如何被分类，以及 tracked change 如何经过 gate 形成可归档的稳定结论。

**这张图不展开：** 每个 gate 的 Judge level、证据字段和具体 artifact 模板。

## 产品边界

`openspec-workflow` 负责：

- Claude Code 插件化的 workflow 入口与分发；
- OpenSpec 路径分类、产物边界和状态编排；
- references、templates 与只读 judge agents；
- Direct / Delegated Apply 的治理协议；
- 用户可见状态回执与授权优先的依赖准备。

`openspec-workflow` 不负责：

- 实现或替代 OpenSpec CLI、schema 或仓库内容模型；
- 替代 Superpowers 的阶段内方法；
- 用 hooks/runtime enforcement 强制拦截所有错误操作；
- 集成具体 bug 系统、RPC、回写字段或 commit footer；
- 提供 Codex、MCP、HTTP、CI 等具体 worker provider adapter；
- 自动执行、自动信任或自动合并外部 worker 结果；
- 把项目特定产品规范写进通用 workflow 产品。

## 非目标

- 不要求所有 gate 都启动 subagent；
- 不要求 trivial change 或不改契约的 pure debug 创建完整 `design.md`；
- 不把 README 变成全部规则的重复副本；
- 不让 Judge 修改 artifact、任务状态或 archive 状态；
- 不把迁移期的一次性源仓库清理动作固化成通用产品行为；
- 不承诺尚未实现的 hooks、MCP、外部系统或 provider 自动化。

## 变更触发规则

当 change 改变目标用户、核心问题、价值主张、能力集合、流程分支、用户可见状态或非目标时，SYNC 必须评估并更新本文档。
