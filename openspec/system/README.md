# openspec-workflow 系统资产

`openspec/system/` 描述 `openspec-workflow` 插件产品当前稳定的业务定位、技术结构、演进历史与协作约定。它帮助维护者、使用者和 AI 在开始 normal / large change 前建立一致的长期上下文。

## 权威性

本仓库是 `openspec-workflow` 的规范维护与发布权威源。不同资产的权威边界如下：

1. `openspec/specs/openspec-workflow-governance/spec.md`：当前稳定行为契约。
2. `openspec/system/*`：当前稳定的产品定位、架构、边界、演进与团队约定。
3. `openspec/changes/*`：单次变更的提案、设计、实施、验证与归档证据；归档记录解释历史，但不覆盖已同步的稳定 spec/system 结论。
4. 插件根目录下的 `.claude-plugin/`、`skills/`、`agents/` 与 `README.md`：可分发实现，必须与稳定 spec/system 保持一致。

当实现、历史 change 与稳定 spec/system 出现冲突时，不应静默选择其中一份；应通过 `/openspec-workflow:change` 建立或继续受跟踪变更，完成验证和 SYNC 后再更新稳定资产。

OpenSpec 是正式产物的唯一权威层。不得为同一 change 在 `docs/superpowers/*`、`.claude/plans/*` 或其他位置维护并行正式副本。

## 推荐阅读顺序

### 快速理解产品

1. `../../README.md`：产品介绍、安装、使用和仓库导航。
2. `README.md`：system 层权威边界、系统总图与索引。
3. `business-design.md`：用户问题、价值、能力与产品边界。
4. `technical-design.md`：插件包、外部 Marketplace 分发、skill、references、templates、judge agents 与 gate 流程。

### 参与维护或发布

1. `team-conventions.md`：协作、验证、版本与只读边界。
2. `openspec/specs/openspec-workflow-governance/spec.md`：稳定行为要求。
3. `evolution.md`：关键历史决策和后续扩展位。
4. 相关 `openspec/changes/`：仅在需要理解具体决策来源时阅读。

## 系统总图

```mermaid
flowchart TB
    User[使用者 / 维护者意图]
    Entry[/openspec-workflow:change]
    Plugin[openspec-workflow 插件产品]
    Assets[skill / references / templates / judges]
    Consumer[采用插件的 OpenSpec 仓库]
    Spec[稳定规范\nopenspec/specs]
    System[系统资产\nopenspec/system]
    Changes[变更记录\nopenspec/changes]
    Release[插件验证与发布]

    User --> Entry
    Entry --> Plugin
    Plugin --> Assets
    Assets --> Consumer
    System --> Entry
    Spec --> Entry
    Entry --> Changes
    Changes --> Spec
    Changes --> System
    Plugin --> Release
```

**这张图回答：** 产品意图、插件实现、采用方仓库、稳定规范、系统资产、变更记录与发布之间如何关联。

**这张图不展开：** 每个 State Gate 的详细检查项和具体命令参数。

## 当前稳定治理模型

- **职责分离**：Outer Owner/Host 拥有用户决策和 outcome contract；Producer/Worker 生产结果；Critic 只提出候选 finding；Bridge 只冻结、收集和路由；Judge 独占语义归并与 verdict；Committer 只做最小状态写入。
- **Review Transaction**：多 Critic 必须审查同一冻结 revision；完整 terminal round 到齐后才允许单一 Judge 裁决；修改后的旧 verdict 进入 `STALE`。
- **Scope closure**：finding 必须区分当前契约违反、内部不一致、非阻塞改进、scope change 与无效/重复/陈旧；Reviewer 建议不能自动进入正式 scope。
- **Workflow Composition**：OpenSpec 拥有 lifecycle、scope、acceptance、正式 artifact 和 outer Gate；Superpowers/Worker/domain loop 只拥有阶段内方法和内部步骤，并返回一个 structured result/evidence package。
- **State authority**：Gate verdict、lifecycle、task contract/status、evidence 和 runtime liveness 使用 concern-scoped authority；verdict 绑定 canonical dependency manifest 和 `workflow-record`。
- **Closure first**：Sync、artifact consolidation、diagram preservation 和 archive structure 优先机械验证；只有真实语义歧义才升级独立 Judge。

## 资产索引

| 资产 | 作用 |
|---|---|
| `business-design.md` | 用户问题、价值、角色、核心能力、范围与非目标 |
| `technical-design.md` | 当前包结构、Review Transaction、Workflow Composition、State Gates、manifest/state authority 与角色协作 |
| `evolution.md` | 早期 bridge、2026-07-09 v2、2026-07-11 独立仓库拆分、2026-07-20 控制面稳定化及未来方向 |
| `team-conventions.md` | OpenSpec 权威、中文偏好、入口、角色权限、Review/Checkoff、验证与版本约定 |
| `../specs/openspec-workflow-governance/spec.md` | 当前稳定 workflow governance 行为契约 |
| `../changes/archive/2026-07-09-upgrade-openspec-workflow-state-gates/` | v2 state-gates 升级的历史设计与验证证据 |
| `../changes/archive/2026-07-20-stabilize-workflow-control-and-composition/` | 冻结 Review、scope closure、workflow composition 与状态权威的历史设计和验证证据 |

## 维护规则

当 change 影响以下任一内容时，SYNC 必须评估并按需更新本目录：

- 产品定位、目标用户、能力或非目标；
- 插件根目录、外部 Marketplace 分发、skill、references、templates 或 judge agents 的边界；
- OpenSpec / Superpowers 的职责分工；
- State Gate、Producer / Judge / Committer 或 Delegated Apply Mode；
- 安装、验证、版本、发布或仓库权威关系；
- 已确认的长期演进方向。
