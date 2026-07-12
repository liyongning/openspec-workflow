# Team Conventions

## 目标

本文档定义当前项目采用 OpenSpec + system 资产层 + `openspec-workflow` plugin 的协作约定。

## 资产分层约定

### system 资产

位置：`openspec/system/`

作用：回答系统整体现在是什么、为什么这样、如何演进。

### spec 资产

位置：`openspec/specs/`

作用：回答当前模块/领域规范是什么。

### change 资产

位置：`openspec/changes/<change-name>/`

作用：回答这次变更改什么、怎么改、怎么验证。

## 人与 AI 的职责分工

### 人的职责

- 提出需求意图与业务目标。
- 决定边界、优先级和阶段范围。
- 审核 proposal / design / plan / review / verify 结果。
- 判断哪些稳定结论应同步回 spec / system 层。

### AI 的职责

- 使用 `openspec-workflow:change` 驱动完整流程。
- 在实施前读取 system / spec / change 资产。
- 产出 proposal / design / plan / tasks / implementation / review / verify 等阶段文档。
- 在关键状态变更前运行对应 gate。
- 在 change 完成后提醒并协助更新 spec / system 层。

## Producer / Judge / Committer 约定

- Producer 负责产生产物、代码、验证证据。
- Judge 负责按 gate 标准返回 `PASS` / `FAIL` / `BLOCKED`。
- Committer 负责在 Judge 通过后写最小状态变更。
- 高风险 Producer 不得自判通过关键 gate。

## 图规范执行约定

### 何时必须配图

满足以下任一条件时必须配图：

- 结构复杂：跨 2 个以上模块 / 系统 / 服务，存在明确依赖边界，存在多角色协作。
- 流程复杂：存在时序先后、状态流转、异常 / 补偿 / 回退分支。
- 设计结论依赖结构、流程、状态、依赖关系，纯文字难以验证。

### 最小配图标准

- 至少 1 张结构图。
- 至少 1 张流程图 / 时序图。
- 图源默认写入 `design.md` 或 `openspec/system/*` 的 Mermaid block。

### 正式图格式

- 正式图默认使用 Mermaid。
- 图片类图仅作为展示副本，不作为规范源。

## 委派执行约定

- 默认使用 Direct Apply Mode。
- 启用 Delegated Apply Mode 时，Host 必须写 task handoff。
- Worker 只能改 handoff 允许的文件。
- Worker 不能更新 `tasks.md`、`.status.json`、archive 状态或 gate verdict。
- Host 必须复核 diff/evidence，并通过 Task Checkoff Gate 后才能勾选任务完成。

## 新项目接入方式

1. 初始化 `openspec/system/`、`openspec/specs/`、`openspec/changes/`。
2. 补齐 system 层最小文件集。
3. 为当前系统补最小正式图。
4. 安装或启用 `openspec-workflow` plugin。
5. 使用 `openspec-workflow:change` 作为默认 AI 开发入口。
6. 从第一个真实需求开始走完整 OpenSpec 流程。

## 老项目接入方式

1. 先建立 `openspec/system/README.md` 与最小系统总图。
2. 逐步补 `business-design.md` 与 `technical-design.md` 的摘要版。
3. 从当前开始，所有新 change 按新范式推进。
4. 每次 change 完成后，把稳定结论同步回 system / spec 层。
5. archive 前清理同主题 OpenSpec 外并行正式产物。

## 持续演进约定

- system 资产优先追求“最小但权威”。
- 任何变更如果影响系统整体认知，都必须同步更新 system 层。
- 后来者不应被迫重走全部 change 历史，才能理解当前系统。
- 不把外部 bug 系统、RPC、ID 查询、写回规则硬编码进 bridge workflow。
