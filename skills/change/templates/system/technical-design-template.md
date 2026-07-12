# System Technical Design

## 技术目标

- 当前项目为什么需要 system 层技术资产？
- 它如何帮助人和 AI 建立统一的系统级上下文？
- 哪些技术结论需要长期沉淀，而不是只留在单次 change 中？

## 分层与模块

```mermaid
flowchart TB
    SYS[openspec/system\n系统级长期上下文]
    SPECS[openspec/specs\n模块 / 领域规范]
    CHANGES[openspec/changes\n单次变更工作区]
    PLUGIN[openspec-workflow plugin]
    SKILL[skill: change\n流程入口]
    GATES[State Gates\nProducer / Judge / Committer]
    EXEC[代码 / 测试 / 产物]

    SYS --> SKILL
    SPECS --> SKILL
    PLUGIN --> SKILL
    PLUGIN --> GATES
    SKILL --> CHANGES
    GATES --> CHANGES
    CHANGES --> SPECS
    CHANGES --> SYS
    CHANGES --> EXEC
```

**这张图回答什么问题：** system、spec、change、workflow plugin、gate 与实现产物之间的技术分层与依赖关系。

**这张图不展开什么：** 不展开具体业务模块或代码实现细节。

## 关键数据流 / 控制流

```mermaid
sequenceDiagram
    participant User as 用户/需求提出者
    participant Skill as openspec-workflow:change
    participant System as system 资产层
    participant Spec as 主规范层
    participant Change as changes 工作区
    participant Judge as Gate Judge
    participant Code as 代码/测试/产物

    User->>Skill: 提出变更意图
    Skill->>System: 读取系统级基线
    Skill->>Spec: 读取当前主规范
    Skill->>Change: 创建/更新 proposal/design/plan/tasks/spec delta
    Skill->>Judge: 请求关键 gate 判定
    Judge-->>Skill: PASS / FAIL / BLOCKED
    Skill->>Code: APPLY 实现
    Skill->>Judge: Review / Verify / Archive 判定
    Change->>Spec: SYNC 时更新主规范
    Change->>System: SYNC 时更新 system 资产
```

**这张图回答什么问题：** 一次 change 如何依赖 system/spec 资产，通过 gate 推进，并在完成后把稳定结论同步回长期资产。

**这张图不展开什么：** 不展开具体 agent prompt、工具调用参数或命令细节。

## 模块边界与依赖原则

至少说明：

- `openspec/system/` 负责整体认知。
- `openspec/specs/` 负责模块/领域规范。
- `openspec/changes/` 负责单次变更。
- `openspec-workflow` plugin 负责打包 skill、references、templates、judge agents。
- `openspec-workflow:change` skill 负责低摩擦入口和流程编排。
- Judge agent 只负责判定，不负责写正式产物。

## 核心技术约束

至少说明：

- normal / large change 必须有 `design.md`。
- 复杂方案必须在 `design.md` 记录 Diagram Decision。
- 正式图默认使用 Mermaid。
- 复杂方案最少 1 张结构图 + 1 张流程/时序图。
- APPLY 前必须通过 Apply Readiness Gate。
- APPLY 后 VERIFY 前必须通过 Implementation Review Gate。
- change 完成后必须评估是否更新 system 层。

## 当前实现状态

说明当前项目 system 层已经落地了哪些能力，仍保留哪些扩展位。

## 变更触发规则

当 change 影响以下任一内容时，SYNC 必须评估是否更新本文档：

- 系统级模块边界
- 技术栈或核心依赖
- 主要控制流、数据流、状态流
- 安全、权限、性能、部署、发布模型
- workflow / gate / agent 的使用规则
