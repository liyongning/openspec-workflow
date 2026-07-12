# openspec-workflow 团队约定

## 目标

本文档定义 `openspec-workflow` 独立仓库的规范维护、实现、验证、版本与发布协作约定。

## OpenSpec 是唯一正式权威

- 稳定行为契约位于 `openspec/specs/`。
- 稳定产品与技术事实位于 `openspec/system/`。
- 单次 tracked change 位于 `openspec/changes/<change>/`。
- 不为同一 change 在 `docs/superpowers/*`、`.claude/plans/*` 或其他位置建立并行正式产物。
- Superpowers 可以提供阶段内执行方法，但不得成为第二套 artifact authority。
- 归档 change 是历史证据；完成 SYNC 后，当前行为以稳定 spec/system 为准。

## 语言约定

- 在不违反 OpenSpec 结构、关键字和工具兼容性的前提下，spec、system 与 change 内容优先使用中文。
- OpenSpec 结构关键字保持工具可识别形式，例如 `Requirement`、`Scenario`、`WHEN`、`THEN`、`AND`。
- 插件标识、路径、命令、gate 名称和既有专有名词可保留英文，避免翻译造成歧义。

## 统一工作流入口

涉及本仓库 workflow、system、spec、change artifact 或插件行为的工作，统一使用：

```text
/openspec-workflow:change <意图>
```

- 不在同一工作上另建平行 Superpowers/OpenSpec 流程。
- normal / large change 先读取 `openspec/system/README.md`、`business-design.md` 和 `technical-design.md`。
- 不改变行为契约的 pure debug 可走轻量 fix path；一旦改变 spec/system 行为，升级为 tracked change。
- 用户明确要求基线修复、SYNC 或其他非新 change 操作时，不得机械创建新的 change。

## Producer / Judge / Committer 约定

- Producer 负责 proposal、design、plan、实现、测试和证据。
- Judge 按 gate 标准返回 `PASS`、`FAIL` 或 `BLOCKED`。
- Committer / Host 只在 Judge PASS 后做最小状态写入。
- 高风险 Producer 不得作为允许自身产出推进的唯一 Judge。
- L2/L3 critical gate 优先使用 plugin-local Judge agent。

## Judge 只读约定

- Judge agent 默认只允许 `Read`、`Grep`、`Glob`。
- Judge 不得使用 `Edit`、`Write`、`NotebookEdit`。
- Judge 不得修改 `tasks.md`、`.status.json`、spec/system/change artifact、archive 状态或 gate verdict 文件。
- 如未来某 Judge 获准使用 `Bash`，prompt 必须明确限定只读命令并禁止任何 mutating command。
- Judge 的职责是裁决证据，不是补写缺失 artifact 或替 Producer 修复问题。

## 仓库权威约定

- 2026-07-11 独立仓库拆分后，本仓库是 `openspec-workflow` 当前规范维护和发布权威源。
- 其他仓库中的历史插件副本只作为历史上下文，不承担当前维护或发布职责。
- 不对历史副本做反向同步，也不把历史包路径写成当前稳定包路径。
- 复制进本仓库的 archived change 保持历史证据属性；当前行为以 stable spec/system 为准。

## Artifact 与任务约定

- normal / large tracked change 必须包含 `design.md`。
- `design.md` 必须记录 Diagram Decision、Acceptance Strategy 和 System/Spec Sync Impact。
- task 只有在范围、实现和验证证据完整后才能勾选。
- Delegated Apply 的 worker result 不是完成证明；Host 必须复核 diff、文件边界和验证结果。
- archive 前必须完成 verification、SYNC 决策和 artifact consolidation。
- 不把迁移期一次性要求、旧包路径或某个源项目的产品事实写入稳定通用 spec。

## 图示约定

- 正式图默认使用 Mermaid，Mermaid source 是权威图源。
- normal / large change 必须在 `design.md` 明确 needed / not needed、原因、图类型和权威位置。
- 复杂结构至少提供一张结构图；复杂流程、状态或时序至少提供一张流程/状态/时序图。
- 渲染图片只能作为展示副本，不能成为唯一规范源。

## 验证约定

根据改动范围执行最小充分验证，并在 change 的 `verify.md` 或发布记录中保留命令与结果：

1. **插件结构或 manifest 变更**：运行严格插件验证，例如执行 `claude plugin validate --strict .claude-plugin/plugin.json`；统一 Marketplace 条目由 `liyongning/claude-plugins` 仓库单独维护和验证。
2. **OpenSpec change 变更**：对目标 change 执行 OpenSpec strict validation；涉及稳定资产时，同时检查 requirement/scenario 结构和引用路径。
3. **Judge 变更**：检查 frontmatter、只读 tools allowlist 和禁止写状态的规则。
4. **README / system / diagram 变更**：检查链接、索引、Mermaid block、权威说明和陈旧路径。
5. **发布前**：检查 `plugin.json` 版本、统一 Marketplace 的远程 source、插件验证、OpenSpec 同步状态、未归档阻塞项和工作树范围。

验证必须记录实际结果；“已编辑”“worker 表示完成”或仅有摘要不能替代证据。若本地缺少命令或依赖，先说明缺失项、用途、准备动作和影响，并在安装或修改全局环境前取得授权。

## 版本约定

`.claude-plugin/plugin.json` 的 `version` 是插件发布版本的权威字段，采用语义化版本：

- **PATCH**：不改变稳定 workflow 行为的兼容修正、文案或内部维护；
- **MINOR**：向后兼容的新能力、可选 gate/模板/reference 扩展；
- **MAJOR**：破坏性入口、artifact contract、gate 语义、包结构或兼容边界变化。

版本调整遵循以下规则：

- 仅在准备形成新发布时修改版本，不为未发布的每次编辑反复 bump；
- 行为或架构变化必须先通过 tracked change，并在发布前同步稳定 spec/system；
- 统一 Marketplace 条目不得重复声明或覆盖 `plugin.json` 的版本权威；
- 发布记录应能追溯对应 change、验证证据和兼容性判断；
- 不在本仓库发布流程中修改源仓库历史副本的版本。

## 范围与提交约定

- 未经用户明确要求，不提交、不推送、不发布。
- 一次任务只修改授权范围内文件；用户声明只读的目录和 archived change 必须保持不变。
- 不把无关清理、测试/eval 新增、全局配置变更或外部系统集成夹带进当前任务。
- 发现超出范围的必要工作时，记录为后续 tracked change 或向用户说明，不静默扩大范围。

## 维护触发规则

当 change 改变权威层、语言策略、统一入口、Judge 权限、源仓库关系、验证命令、版本模型或发布流程时，SYNC 必须评估并更新本文档。
