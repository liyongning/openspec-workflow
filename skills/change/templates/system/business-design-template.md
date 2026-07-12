# System Business Design

## 业务目标

- 当前系统解决什么业务问题？
- 为什么需要 system 层资产，而不只是 change / spec？
- 哪些业务结论需要长期沉淀，供人和 AI 复用？

## 关键角色

列出当前项目中的关键角色，并说明每个角色在系统中的职责与视角。

| 角色 | 关注点 | 参与阶段 |
|---|---|---|
| `<role>` | `<business concern>` | `<phase>` |

## 核心业务对象

至少说明：

- system 资产
- spec 资产
- change 资产
- 代码 / 产物
- 外部依赖或协作方（如有）

## 核心业务流程

```mermaid
flowchart LR
    Intent[需求 / 变更意图]
    Classify[路径分类]
    SystemRead[阅读 system 资产]
    SpecRead[阅读主规范]
    Explore[EXPLORE / 需求与方案探索]
    Propose[PROPOSE / proposal + design + plan + tasks + spec delta]
    Apply[APPLY / 实现]
    Review[REVIEW / 实现审查]
    Verify[VERIFY / 验证]
    Sync[SYNC / 同步主规范与 system]
    Archive[ARCHIVE / 归档]

    Intent --> Classify
    Classify --> SystemRead
    SystemRead --> SpecRead
    SpecRead --> Explore
    Explore --> Propose
    Propose --> Apply
    Apply --> Review
    Review --> Verify
    Verify --> Sync
    Sync --> Archive
```

**这张图回答什么问题：** 当前项目如何从一个需求意图出发，先读取系统认知，再推进变更，并在完成后把结果同步回长期资产层。

**这张图不展开什么：** 不展开每个 gate 的检查清单，也不展开代码级实现路径。

## 业务约束

列出当前项目长期成立的业务/协作约束，例如：

- 团队不能只沉淀 change 资产，而不沉淀 system 资产。
- 图是规格的一部分，不是附录。
- OpenSpec 是唯一权威产物层。
- 同一 change 不在 OpenSpec 外保留并行正式产物。

## 当前阶段范围

说明当前 system 层在本项目中已经覆盖到哪里，尚未覆盖到哪里。

## 变更触发规则

当 change 影响以下任一内容时，SYNC 必须评估是否更新本文档：

- 关键业务角色或职责
- 核心业务对象
- 主业务流程
- 长期协作约束
- 用户可见行为边界
