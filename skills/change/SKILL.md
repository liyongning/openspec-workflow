---
name: change
description: Use when an OpenSpec repository needs to create, continue, review, verify, sync, archive, or classify a tracked change; also use when a bugfix must be routed between tracked change and pure debug path.
---

# OpenSpec Workflow Change

## 定位

`openspec-workflow:change` 是 OpenSpec 仓库的低摩擦工作流入口。

核心模型：

- **OpenSpec** 是唯一权威产物层。
- **Superpowers** 负责阶段内执行纪律。
- **Bridge skill** 负责入口分类、流程编排、gate 调度。
- **Plugin** 只负责打包 skill、references、templates、judge agents。
- 用户只要说明要做什么，不需要理解内部角色和子技能细节。

## 何时使用

当以下任一成立时使用：

- 仓库使用 `openspec/` 作为正式工作流。
- 请求需要创建、继续、review、verify、sync 或 archive tracked change。
- 请求会改代码且可能需要同步 OpenSpec 资产。
- bugfix 需要判断走 tracked change 还是 pure debug path。
- 当前任务涉及 workflow / system / spec / change artifact 治理。

## 何时不要使用

- 纯问答。
- 一次性临时脚本或不会沉淀的操作。
- 不会改代码、不会更新 OpenSpec 资产的普通讨论。
- 已在活跃 OpenSpec workflow 中且会形成嵌套流程。

## 硬规则

- 同一个 change 不允许在 OpenSpec 外保留并行正式产物。
- normal / large change 必须先建立 system context。
- normal / large change 必须有 `design.md`。
- Apply Readiness Gate 未 PASS，不得进入 APPLY。
- high-risk Producer 不能单独通过 gate。
- Judge 只裁决，不写状态，不修改 artifact。
- Committer 只能按 Judge verdict 做最小状态写入。
- archive 前必须通过 artifact consolidation。

## 入口分类

```text
User intent
  ├─ pure Q&A / temporary operation → no tracked change
  ├─ bug / defect
  │   ├─ changes spec/system behavior → tracked change
  │   └─ no behavior contract change → pure debug path
  └─ non-bug change
      ├─ trivial → fast path
      ├─ normal → full workflow
      └─ large → full workflow + stronger judges / possible subagents
```

规模规则：

| 规模 | 判断 | 路径 |
|---|---|---|
| trivial | 不改 API / 数据模型 / 行为约定；不引入依赖；局部小改 | minimal tracked shell |
| normal | 边界清晰的真实 tracked change | full workflow |
| large | 改变 system/process/architecture/collaboration 边界，或适合并行拆分 | full workflow + stronger gates |
| pure debug | 不改变 spec/system 行为的独立修复 | systematic-debugging → fix → verification |

拿不准时向上取整，但不要只因文件多就升级 large。

## State Gates

通用 gate：

1. Path Classification Gate
2. System Context Gate
3. Discovery / Spike Gate
4. Apply Readiness Gate
5. Task Checkoff Gate
6. Implementation Review Gate
7. Verification Gate
8. Sync Gate
9. Archive Gate

每个 gate 至少输出：

```text
Verdict: PASS | FAIL | BLOCKED | IN_PROGRESS
Why: <one-line reason>
Next: <next action>
Artifacts: <paths>
```

详细规则见 `reference/state-gates.md`。

## System Context

normal / large change 之前先读：

1. `openspec/system/README.md`
2. `openspec/system/business-design.md`
3. `openspec/system/technical-design.md`
4. 必要时读 `openspec/system/evolution.md` 和 `openspec/system/team-conventions.md`

system baseline 缺失或过期时，先补 baseline，再推进复杂 change。接入规则见 `reference/bootstrap.md`。

## 产物模型

| 阶段 / 语义 | 权威落点 |
|---|---|
| proposal / why / scope | `openspec/changes/<change>/proposal.md` |
| change-time technical design | `openspec/changes/<change>/design.md` |
| implementation plan | `openspec/changes/<change>/plan.md` |
| task state | `openspec/changes/<change>/tasks.md` |
| behavior delta | `openspec/changes/<change>/specs/*/spec.md` |
| implementation notes | `openspec/changes/<change>/implementation.md` |
| review evidence | `openspec/changes/<change>/review.md` |
| verification evidence | `openspec/changes/<change>/verify.md` |
| stable system facts | `openspec/system/*` |

不要为同一 change 写 `docs/superpowers/*`、`.claude/plans/*` 或类似正式副本。详细规则见 `reference/artifact-model.md`。

## Apply Readiness hard gate

进入 APPLY 前必须满足：

- goal clear
- scope / non-goals clear
- design clear
- acceptance clear
- plan executable
- tasks verifiable
- diagram decision done
- sync impact judged
- blocking unknowns resolved
- independent Judge verdict PASS for normal / large critical gate

任一不满足，回到 proposal / design / plan / acceptance 修正。

## Judge agents

L2/L3 critical gates 使用 plugin-local judge agents：

| Gate | Agent |
|---|---|
| Apply Readiness | `openspec-apply-readiness-judge` |
| Verification | `openspec-verification-judge` |
| Archive | `openspec-archive-judge` |
| High-risk Task Checkoff | `openspec-task-checkoff-judge` |

Judge agent 必须只读裁决，不修改 artifact，不更新 `tasks.md` / `.status.json` / archive state。

## Delegated Apply Mode

APPLY 默认 Direct Apply Mode：host agent 直接按 plan/tasks 实施。

可选 Delegated Apply Mode：

```text
Host creates task handoff
→ Worker executes bounded task
→ Worker returns result
→ Host reviews diff/evidence
→ Task Checkoff Gate decides completion
```

worker 可以是 Claude Code subagent、Codex、其他 CLI agent、CI worker、MCP worker 或本地脚本。plugin 只定义协议，不承诺自动 provider adapter。详细规则见 `reference/delegation.md`。

## Fix path

pure debug path：

```text
Fix Isolation Gate
→ systematic-debugging
→ fix
→ verification-before-completion
→ Fix Completion Metadata Gate
```

不耦合 bug 系统、RPC、回写字段或 commit footer。完成时记录 external reference（如有）、problem category、root cause / fix summary、verification evidence。详细规则见 `reference/fix-path.md`。

## Diagram / Sync

normal / large change 必须在 `design.md` 记录：

- Diagram Decision：needed / not needed、reason、diagram type、authoritative source。
- System/Spec Sync Impact：是否更新 `openspec/specs/*` / `openspec/system/*`，以及 no-sync reason。

配图规则见 `reference/diagram-rules.md`。

## Archive consolidation

archive 前检查：

- OpenSpec 外无同主题 active legacy formal artifacts。
- legacy design / plan / review / verify 结论已吸收到 OpenSpec。
- `design.md`、diagram source、sync evidence 已纳入 archive 判断。
- 当前 change 不再依赖 legacy 路径。

详细规则见 `reference/archive-consolidation.md`。

## 用户可见状态回执

处理 tracked workflow action 时，输出短回执：

```text
Current gate: <gate>
Verdict: PASS | FAIL | BLOCKED | IN_PROGRESS
Why: <one-line reason>
Next: <next action>
Artifacts: <paths>
```

依赖缺失时，先说明缺什么、为什么需要、会改哪些路径/命令、影响是什么；得到用户授权后再准备。不静默安装，不静默改全局目录。

## Reference index

- State gates / Judge levels → `reference/state-gates.md`
- Artifact model / `design.md` → `reference/artifact-model.md`
- Fix path → `reference/fix-path.md`
- Delegated Apply Mode → `reference/delegation.md`
- Diagram decision → `reference/diagram-rules.md`
- Archive consolidation → `reference/archive-consolidation.md`
- Bootstrap / dependency readiness → `reference/bootstrap.md`
- Templates → `templates/*`
