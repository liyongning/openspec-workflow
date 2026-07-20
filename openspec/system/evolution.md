# openspec-workflow 演进

## 当前阶段摘要

`openspec-workflow` 已从源项目内的 bridge skill 演进为独立维护和发布的 Claude Code 插件产品。当前稳定阶段具备插件化分发、OpenSpec 单一权威、九类 State Gates、change-time `design.md`、多角色只读审查、冻结 Review Transaction、finding disposition、workflow composition、manifest-bound verdict、Direct / Delegated Apply、通用 fix path、bootstrap 与状态回执。

当前重点不是继续扩大自动化边界，而是保持规范、实现和发布一致，用 scope closure、focused recheck 和机械优先的 closure 约束真实使用中的 Review 扩张与状态漂移。

## 演进路径

```mermaid
flowchart LR
    Early[早期阶段\n源项目内 bridge skill\nOpenSpec + Superpowers 分工]
    V2[2026-07-09\nv2 state-gates 升级归档\nplugin + gates + judges + design]
    Split[2026-07-11\n拆分为独立仓库]
    Control[2026-07-20\n冻结 Review / Scope closure / Composition]
    Current[当前阶段\n独立仓库为规范维护与发布权威源]
    Future[后续候选\n按独立 change 评估 enforcement / adapters]

    Early --> V2 --> Split --> Control --> Current --> Future
```

**这张图回答：** 产品如何从源项目内的早期 bridge 形态演进到当前独立、可维护、可发布的插件仓库。

**这张图不展开：** 每个历史 change 的任务、评审和验证明细。

## 早期：源项目内 bridge workflow

在 2026-07-09 之前，`openspec-workflow` 主要作为源项目内的 bridge skill 演进。该阶段确立了长期保留的核心模型：

- OpenSpec 是唯一权威产物层；
- Superpowers 提供阶段内执行纪律；
- bridge skill 负责低摩擦入口、分类和流程编排；
- references 与 system templates 承载低频规则和仓库接入结构。

这一阶段验证了模型可用，但也暴露了结构性缺口：关键状态跃迁依赖提醒，Producer / Judge / Committer 分离不稳定，normal / large change 缺少统一 `design.md`，skill、templates 与 Judge 执行器无法作为一个版本化产品共同维护。

## 2026-07-09：v2 state-gates 升级归档

归档 change：

`openspec/changes/archive/2026-07-09-upgrade-openspec-workflow-state-gates/`

该 change 完成了 v2 的核心升级：

- 将 workflow 打包为 `openspec-workflow` plugin，主入口命名为 `change`；
- 建立九个通用 State Gates 与风险分级 Judge 模型；
- 引入 normal / large change 的 OpenSpec-native `design.md`；
- 增加 Apply Readiness、Task Checkoff、Implementation Review、Verification、Sync 与 Archive 的明确推进条件；
- 增加四个 plugin-local、只读 Judge agents；
- 泛化 Direct / Delegated Apply，保持 provider-agnostic；
- 补齐 bootstrap、dependency readiness、Diagram Decision 和用户状态回执；
- 保持 hooks、MCP、外部 bug 系统和具体 worker adapter 在本次范围之外。

该归档记录是 v2 决策和验证的历史证据；当前稳定行为已规范化到 `openspec/specs/openspec-workflow-governance/spec.md`，不再把归档 delta header 或迁移期一次性动作当作当前契约。

## 2026-07-11：拆分为独立仓库

2026-07-11，`openspec-workflow` 从源项目中的插件副本拆分为当前独立仓库。

从此：

- 当前独立仓库是 `openspec-workflow` 的规范维护、实现维护、版本和发布权威源；
- 插件根目录采用独立产品仓库结构，不延续源项目中的旧嵌套包路径作为稳定契约；
- v2 归档 change 被复制到当前仓库，作为产品演进的历史证据；
- 源仓库 `ai-develop-process` 中的原副本保持未改动的历史拷贝，本次拆分和基线建设不向该源仓库写入，也不暗示其仍承担当前维护或发布职责。

## 2026-07-20：稳定工作流控制与组合边界

归档 change：

`openspec/changes/archive/2026-07-20-stabilize-workflow-control-and-composition/`

真实会话复盘暴露出四类控制面问题：Reviewer 建议可被静默提升为 scope、异步 Review 混用 revision、OpenSpec 与 Superpowers/domain loop 重复执行，以及 task/verdict/evidence/lifecycle 多状态源冲突。本次稳定化完成：

- 保留 Producer/Worker 与独立 Acceptance Authority 的职责分离；
- 引入 Outer Owner、Critic、Bridge、Judge、Committer 的明确权限边界；
- 多 Critic Review 使用 frozen revision、完整 terminal round、单一 Judge 和 canonical finding disposition；
- scope change 必须等待用户或显式委托 authority，修复后默认 focused recheck；
- OpenSpec 保留 outer lifecycle/scope/acceptance，Superpowers 和 domain loop 只返回 structured result/evidence；
- task contract/status 分 revision，Worker result 不直接等于 checkoff PASS；
- Gate verdict 使用 canonical manifest 和 `workflow-record` 绑定，`PASS / FAIL / BLOCKED / STALE` 与 lifecycle 分离；
- Sync、artifact consolidation 和 archive structure 优先机械 closure；
- 新增 validator、52 项压力测试与 CI enforcement，并补齐零 active change 的归档后验证路径。

插件名、主 skill、调用名、版本和 provider/runtime 非目标保持不变。

## 当前稳定能力

| 能力 | 状态 |
|---|---|
| 独立 Plugin 源码根目录与外部 Marketplace 分发 | stable |
| `openspec-workflow:change` 低摩擦入口 | stable |
| OpenSpec 单一权威与 concern-scoped artifact/state model | stable |
| 九个通用 State Gates | stable |
| Outer Owner / Producer / Worker / Critic / Bridge / Judge / Committer 权限分离 | stable |
| frozen Review Transaction 与 finding disposition | stable |
| Apply Readiness、Task Checkoff、Review、Verification、Archive 的六个只读 plugin-local agents | stable |
| Workflow Composition 与 consume-not-rerun | stable |
| canonical manifest、`workflow-record` 与 verdict freshness | stable |
| normal / large `design.md` 与 Diagram Decision | stable |
| Direct / Delegated Apply outcome/result 协议 | stable |
| Mechanical-first Sync / Archive closure | stable |
| 通用 pure debug / standalone fix path | stable |
| validator、压力测试、CI、bootstrap 与状态回执 | stable |

## 当前保留的扩展位

| 扩展位 | 当前状态 | 触发条件 |
|---|---|---|
| hooks / runtime enforcement | deferred | 仅靠规则无法可靠阻止错误 phase 或 archive，且误拦截与 override 模型已设计清楚 |
| 具体 worker provider adapter | deferred | 有明确 provider、权限、沙箱、失败恢复和用户授权模型 |
| REVIEW / VERIFY worker 扩展 | deferred | 能保持 Judge authority、只读边界和证据可信度 |
| MCP / 外部 bug 系统集成 | deferred | 形成通用、可配置且不污染核心 workflow 的独立产品需求 |
| 更强发布自动化 | deferred | 版本、验证、兼容性和回滚约定稳定后单独设计 |

## 演进原则

- 稳定行为进入 `openspec/specs/`，稳定架构与团队事实进入 `openspec/system/`。
- 历史归档用于解释决策来源，不直接充当当前行为契约。
- 先把规则、证据和 gate 写清楚，再评估 hooks 或 runtime enforcement。
- 新能力通过 `/openspec-workflow:change` 建立独立 tracked change，不在维护过程中静默扩展范围。
- 保持 provider-agnostic，不因单个 worker 产品绑定核心 workflow。
- 保持 OpenSpec 单一权威，不恢复并行正式产物体系。
- 独立仓库承担当前维护与发布；源仓库历史副本保持只读，不进行反向同步写入。

## 变更触发规则

当 change 改变当前阶段判断、仓库权威关系、稳定能力边界、延期扩展位或演进原则时，SYNC 必须评估并更新本文档。
