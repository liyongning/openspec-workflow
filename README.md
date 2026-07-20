# openspec-workflow

一个让用户不必学习 OpenSpec 和 Superpowers 内部技巧，也能使用 Spec Coding 的 bridge plugin。

入口保持唯一：

```text
/openspec-workflow:change <你要完成的工作>
```

## 最省事的用法

安装后，在项目 `CLAUDE.md` 或 `.claude/CLAUDE.md` 加入：

```markdown
## Spec 工具

当你欲使用 superpowers 或者 openspec 时，统一走 `/openspec-workflow:change`
```

之后直接描述需求。Plugin 负责路径分类、OpenSpec artifacts、阶段方法、Gate 和状态回执。

## 安装

### GitHub Marketplace

```bash
claude plugin marketplace add liyongning/claude-plugins --scope user
claude plugin install openspec-workflow@liyongning --scope user
```

### 直接加载源码

```bash
claude --plugin-dir /absolute/path/to/openspec-workflow
```

`--plugin-dir` 仅对当前会话生效，本地源码优先于同名已安装插件。

### 校验插件

```bash
claude plugin validate --strict .claude-plugin/plugin.json
```

公开 Marketplace catalog 由 `liyongning/claude-plugins` 仓库维护。

## 依赖

Workflow 在需要 OpenSpec CLI、Superpowers 或 system baseline 时说明缺失项、准备动作和影响；涉及全局安装或配置，先征求授权。

### OpenSpec CLI

```bash
node --version
npm install -g @fission-ai/openspec@latest
openspec --version
```

### Superpowers

```text
/plugin install superpowers@claude-plugins-official
```

## OpenSpec、Superpowers 和角色各管什么

| 组件/角色 | 负责 | 不负责 |
|---|---|---|
| OpenSpec / Outer Owner | 从用户取得 goal/scope/acceptance 决策；lifecycle、正式 artifacts、outer task/Gate authority | 阶段内具体方法、Critic/Judge verdict |
| Superpowers / inner workflow | brainstorming、planning、TDD、debug、review、verification 等方法和 result/evidence | outer Gate verdict、task/status writes、并行正式文档 |
| Bridge | 序列化已授权输入、result 路由、snapshot/manifest freeze、Critic 编排、provenance 收集、Gate 调度 | contract/acceptance 定义、finding 语义归并、scope 扩展、verdict/state writes |
| Critic | 对同一 frozen revision 产生候选 finding | disposition、Gate verdict、artifact/state writes |
| Judge / Adjudicator | finding disposition、remediation set、一个 Gate verdict | 生产、修复、状态写入 |
| Committer | 原样登记 Judge verdict 和最小 task/lifecycle 状态 | 改写 verdict、扩大 scope、补做实现 |
| Plugin | 打包 skill、references、templates、Critic/Judge agents | 正式项目资产 authority |

一句话：OpenSpec 管身体和状态，Superpowers 管阶段内方法；Bridge 负责交接，Critic 提供视角，Judge 裁决，Committer 写状态。

## 请求路径

- Q&A/临时操作：不创建 change；
- trivial：最小 change 外壳和证据；
- normal：system context + proposal/design/plan/tasks/delta；
- large：更强 evidence、Multi-Critic + single Judge、可选 delegation；
- discovery/spike：先消除阻断未知；
- pure debug：隔离、调试、修复、验证；行为契约不变时不建完整 change。

Tracked lifecycle：

```text
EXPLORE → PROPOSE → APPLY → REVIEW → VERIFY → SYNC → ARCHIVE
```

关键 Gate：Path Classification、System Context、Discovery、Apply Readiness、Task Checkoff、Implementation Review、Verification、Sync、Archive。

## Gate verdict 与 lifecycle

Gate verdict：

- `PASS`：当前 dependency manifest 满足 Gate；
- `FAIL`：当前契约内有可修复 blocker；
- `BLOCKED`：缺用户决定、权限或外部事实；
- `STALE`：输入 revision 已变化。

Lifecycle state：

- `active`、`blocked`、`paused`、`failed`、`completed`。

状态回执：

```text
Current gate: <gate>
Gate invoked: yes | no
Gate verdict: PASS | FAIL | BLOCKED | STALE
Lifecycle state: active | blocked | paused | failed | completed
Why: <reason>
Next: <action>
Artifacts: <paths>
```

`IN_PROGRESS` 不再作为 Gate verdict。Runtime liveness 以 harness/process 为准；聊天只展示，不创造状态。

## 插件结构与角色

```mermaid
flowchart TB
    User[User intent / scope authority]
    Skill[skill: change]
    Refs[references / templates]
    Inner[Superpowers / Worker\ninner execution]
    Critics[Critics\ncandidate findings]
    Judge[Single Judge\ndisposition + verdict]
    Committer[Committer\nminimal writes]
    OpenSpec[OpenSpec\nauthoritative artifacts/state]
    Code[Code / tests / docs]

    User --> Skill
    Skill --> OpenSpec
    Skill --> Refs
    Skill --> Inner
    Inner --> Code
    Inner --> Skill
    Skill --> Critics
    Critics --> Skill
    Skill --> Judge
    Judge --> Committer
    Committer --> OpenSpec
```

这张图回答 outer authority、inner execution 和状态提交边界；不展开 provider 或业务实现。

## Change 生命周期与恢复

```mermaid
stateDiagram-v2
    [*] --> Classify
    Classify --> NoChange: Q&A / temporary
    Classify --> PureDebug: behavior unchanged
    Classify --> Propose: tracked change
    Propose --> ApplyReadiness
    ApplyReadiness --> Apply: PASS
    ApplyReadiness --> Propose: FAIL
    ApplyReadiness --> Blocked: BLOCKED
    ApplyReadiness --> ApplyReadiness: STALE / new manifest
    Apply --> TaskCheckoff
    TaskCheckoff --> Apply: FAIL
    TaskCheckoff --> Blocked: BLOCKED
    TaskCheckoff --> Review: all tasks PASS
    Review --> Verify: PASS
    Review --> Apply: FAIL / focused remediation
    Review --> Blocked: BLOCKED
    Verify --> Sync: PASS
    Verify --> Apply: FAIL
    Verify --> Blocked: BLOCKED
    Sync --> Archive: closure PASS
    Archive --> Done: closure PASS
    Blocked --> Propose: scope/contract decision
    Blocked --> Apply: execution blocker resolved
    Done --> [*]
```

FAIL 默认产生一次统一 remediation set 和 focused recheck。BLOCKED 不自动回环。无 active execution 但有安全 resume point 时 lifecycle 为 paused；无 result/安全恢复点时为 failed。

## Frozen Review Transaction

```mermaid
sequenceDiagram
    participant Producer
    participant Bridge
    participant Critics
    participant Judge
    participant Committer

    Producer->>Bridge: artifacts/evidence revision
    Bridge->>Bridge: canonical manifest + frozen inputs/round
    Bridge->>Critics: same snapshot digest
    Critics-->>Bridge: canonical terminal results + provenance
    Bridge->>Bridge: wait for complete round, mark exact duplicates
    Bridge->>Bridge: recompute manifest; STALE on mismatch
    Bridge->>Judge: complete result + frozen acceptance
    Judge->>Judge: semantic merge + disposition + remediation
    Judge-->>Bridge: one PASS/FAIL/BLOCKED/STALE verdict
    Bridge->>Bridge: freshness recheck
    Bridge->>Committer: unchanged verdict payload/reference
    Committer->>Committer: minimal state write
```

Review mode 为 `independent | multi_critic`。Independent Judge 直接检查 frozen snapshot；Multi-Critic 时 inner review executors 就是冻结 Critic set，不再启动第二套 candidate review。Critic terminal status 统一为 `completed | failed | timed_out | excluded | blocked_input`。

Critic finding 分类：contract violation、internal inconsistency、non-blocking improvement、scope change、invalid/duplicate/stale。Critic 无权扩 scope。scope/non-goals/normative acceptance 变化由用户或显式委托者决定。

## OpenSpec 与 Superpowers 的组合

```mermaid
flowchart LR
    Contract[OpenSpec outer contract] --> Input[Phase/Task input + manifest]
    Input --> Inner[Superpowers / Worker / domain loop]
    Inner --> Result[Structured result + evidence]
    Result --> Bridge[Bridge routing]
    Bridge --> Gate[Outer Gate acceptance]
    Gate --> State[Committer state write]
```

Structured result 包含 input/result revision、exhaustive files changed、outputs/evidence、deviations、blockers/unknowns、scope request 和 safe resume point。Result revision 使用 sorted-key compact UTF-8 JSON 计算。

Consume-not-rerun：Gate 优先消费当前 result，检查 revision、evidence 和 acceptance，不默认重新 brainstorm、规划、broad review 或完整 verification。只有 result 缺失、stale、证据不足或影响方法的 remediation 才重跑受影响部分。

Superpowers 的正式落点仍是 OpenSpec：proposal/design/plan/tasks/implementation/review/verify。不得另建 `docs/superpowers/*` 或 `.claude/plans/*` 正式副本。

## Direct 与 Delegated Apply

Direct Apply：

```text
Producer implements outcome
→ Checker/Judge or Mechanical Judge accepts
→ different Committer/deterministic mechanism writes checkbox
```

Delegated Apply：

```text
Host freezes outcome contract + revision
→ Worker owns inner workflow
→ Worker returns structured result/evidence/blocker
→ Gate accepts outer outcome
→ non-implementer Committer writes status
```

委派单位是可独立验收 outcome，不是内部 plan/source/review/repair 步骤。Production UI Loop、TDD、debug、migration 等内部步骤不升级为 outer tasks/Gates。

Worker 不能修改 tasks/status/verdict/scope authority。Worker `completed` 不是 PASS。

## Task Checkoff

`tasks.md` 保持简单 checklist，同时区分：

- `task_contract_revision`：outcome/acceptance/语义；
- `task_status_revision`：checkbox/evidence/status。

status-only 更新不使 Apply Readiness stale。Task 语义改变必须显式 replan。实施者永远不能写自己的 checkbox，即使机械证据通过。

## Agents

Plugin-local read-only roles：

- `openspec-review-critic`：候选 finding；无 verdict 权；
- `openspec-apply-readiness-judge`：Apply Readiness 单一 adjudicator；
- `openspec-task-checkoff-judge`：outcome task acceptance；
- `openspec-implementation-review-judge`：完整 Critic round 的 implementation adjudicator；
- `openspec-verification-judge`：evidence freshness/coverage；
- `openspec-archive-judge`：机械 closure 后剩余语义歧义的升级 Judge。

Judge 不能编辑 artifact、实现修复或写状态。

## Artifact 与 state authority

- proposal：scope/non-goals；
- design：technical design/boundaries；
- delta spec：normative acceptance；
- tasks：task contract/status concerns；
- implementation：Producer/Worker outputs/evidence；
- review：Bridge provenance + Committer登记 Judge verdict；
- verify：executor evidence + Committer登记 Judge verdict；
- `.status.json`：Committer lifecycle/result/verdict references；
- runtime liveness：harness。

每个 result/verdict reference 还必须指向 change-local machine manifest；validator 重算 dependency hashes/digest，并核对目标 artifact 的 `workflow-record`。Gate 输出不把自身作为依赖，共享 evidence/verdict 文件时使用 `records/` immutable input bundle，避免自引用 stale。

完整规则见 `skills/change/reference/artifact-model.md`。

## Diagram、Sync 和 Archive

normal/large change 在 `design.md` 记录 Diagram Decision。字段/图源存在性优先 Mechanical check；只有高风险表达是否充分存在歧义时才升级 Judge。

Sync completeness、artifact consolidation、archive structure 默认机械检查。Archive Judge 只在 Mechanical PASS 且存在 archive-structure evidence 后裁决剩余语义歧义；`not_invoked` 是 escalation metadata，不是 `N/A` verdict。缺内部证据走 focused execution/FAIL，BLOCKED 只用于外部决定/权限/事实。

## 仓库结构

```text
openspec-workflow/
├── .claude-plugin/plugin.json
├── skills/change/
│   ├── SKILL.md
│   ├── reference/
│   └── templates/
├── agents/
├── scripts/
├── tests/
├── openspec/
└── README.md
```

常用入口：

- 主 Skill：`skills/change/SKILL.md`
- State Gates：`skills/change/reference/state-gates.md`
- Composition：`skills/change/reference/workflow-composition.md`
- Artifact model：`skills/change/reference/artifact-model.md`
- Delegation：`skills/change/reference/delegation.md`
- Archive consolidation：`skills/change/reference/archive-consolidation.md`

## 开发和验证

```bash
claude plugin validate --strict .claude-plugin/plugin.json
openspec validate --all --strict --no-interactive
python3 -m unittest discover -s tests -v
python3 scripts/validate_workflow_contracts.py
```

本地加载：

```bash
claude --plugin-dir /absolute/path/to/openspec-workflow
```

插件名保持 `openspec-workflow`，主 Skill 保持 `change`，完整调用名保持 `openspec-workflow:change`。除非明确要求，不修改版本与兼容边界。

## License

MIT License，见 `LICENSE`。
