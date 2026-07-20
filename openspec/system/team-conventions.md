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

## Outer Owner、Producer、Critic、Bridge、Judge 与 Committer 约定

- 用户是 scope、non-goals 和 normative acceptance 变化的默认 authority；Outer Owner/Host 负责取得并保存用户决定。
- Producer 负责 proposal、design、plan、实现、测试和证据，但不得作为自己关键结果的唯一 Acceptance Authority。
- Worker 只完成有边界的 delegated outcome 并返回 structured result/evidence，不写 outer checkbox、Gate verdict 或 lifecycle state。
- Critic 只针对冻结 revision 提出候选 finding，不修改 artifact、scope 或状态，也不单独决定 verdict。
- Bridge 只序列化授权输入、冻结 snapshot、收集完整 terminal round、保留 provenance、标记精确重复并路由结果。
- Judge 独占 findings 的语义归并、disposition、remediation set 和 `PASS / FAIL / BLOCKED / STALE` verdict。
- Committer 只原样登记完整 verdict 并做最小 task/lifecycle/reference 写入，不重新解释裁决。
- L2/L3 critical gate 优先使用 plugin-local Judge agent；机械 closure 可使用确定性 Mechanical Judge。

## Judge 只读约定

- Judge agent 默认只允许 `Read`、`Grep`、`Glob`。
- Judge 不得使用 `Edit`、`Write`、`NotebookEdit`。
- Judge 不得修改 `tasks.md`、`.status.json`、spec/system/change artifact、archive 状态或 gate verdict 文件。
- 如未来某 Judge 获准使用 `Bash`，prompt 必须明确限定只读命令并禁止任何 mutating command。
- Judge 的职责是裁决证据，不是补写缺失 artifact 或替 Producer 修复问题。

## Review Transaction 与 finding 约定

- 多 Critic round 启动前冻结受审 artifact、scope/acceptance、Critic set、round ID 和 canonical manifest digest。
- 所有 Critic 必须声明同一 revision；完整 terminal set 到齐前不得因早到 finding 修改受审 artifact。
- Bridge 保留 provenance，只标记内容完全相同的重复项；语义归并和 blocker 判断属于 Judge。
- Finding disposition 使用 `CONTRACT_VIOLATION`、`INTERNAL_INCONSISTENCY`、`NON_BLOCKING_IMPROVEMENT`、`SCOPE_CHANGE`、`INVALID_DUPLICATE_STALE`。
- 新能力、新风险模型或 normative acceptance 变化属于 `SCOPE_CHANGE`，未获用户或显式 scope authority 决定时返回 `BLOCKED`，不得静默吸收。
- 修复后默认 focused recheck；只有 scope、normative acceptance、主架构或高风险边界变化才允许新 broad review。

## 仓库权威约定

- 2026-07-11 独立仓库拆分后，本仓库是 `openspec-workflow` 当前规范维护和发布权威源。
- 其他仓库中的历史插件副本只作为历史上下文，不承担当前维护或发布职责。
- 不对历史副本做反向同步，也不把历史包路径写成当前稳定包路径。
- 复制进本仓库的 archived change 保持历史证据属性；当前行为以 stable spec/system 为准。

## Artifact、任务与组合约定

- normal / large tracked change 必须包含 `design.md`。
- `design.md` 必须记录 Diagram Decision、Acceptance Strategy 和 System/Spec Sync Impact，但不得充当开放式 finding 工作区。
- delta spec requirements/scenarios 是 normative acceptance authority；Reviewer 建议必须先 disposition，不能自动修改 proposal/design/spec/tasks。
- `tasks.md` 保持 outcome-oriented checklist；task contract 与 checkbox/evidence 状态分 revision。
- Producer/Worker 不得给自己的 task 打勾；不同 Committer 或确定性机制只能在独立 acceptance PASS 后写 task status。
- Delegated Apply 的 worker result 不是完成证明；Host 必须复核范围、完整 changed-file list、偏差和验证结果。
- Superpowers、Production UI Loop 或其他 inner workflow 的内部步骤不升级为 outer task/Gate；只返回一个 structured result/evidence package。
- OpenSpec Gate 优先 consume-not-rerun；result 当前且充分时，不重复同类 brainstorming、planning、broad review 或完整 verification。
- archive 前必须完成 verification、SYNC 决策、artifact consolidation 和 archive-structure evidence。
- 不把迁移期一次性要求、旧包路径或某个源项目的产品事实写入稳定通用 spec。

## State、manifest 与恢复约定

- Gate verdict 只使用 `PASS / FAIL / BLOCKED / STALE`；lifecycle 只使用 `active / blocked / paused / failed / completed`，两类词汇不得混用。
- 每个 Gate 声明自己的 dependency manifest；只有 manifest 中依赖变化才使该 verdict stale。
- manifest 使用 repository-relative path、依赖 kind、内容 SHA-256、排序后的 compact JSON 和 canonical digest；path/symlink 不得逃逸仓库。
- artifact 中 machine-readable `workflow-record` 必须与 `.status.json` value/revision/manifest reference 一致。
- `BLOCKED` 只用于用户决定、权限或外部事实；当前契约/证据缺口使用 `FAIL`；revision 变化使用 `STALE`；进程中断按 safe resume point 映射 `paused` 或 `failed`。
- 无新 revision、evidence、hypothesis 或 method 时不得重复同一动作；预算是可配置熔断，不替代语义收敛。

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
