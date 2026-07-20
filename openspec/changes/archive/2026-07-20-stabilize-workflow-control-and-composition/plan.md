# Plan: 稳定工作流控制与组合边界

## Implementation Strategy

本 change 采用“Apply Readiness PASS 后，先实现 change-local 契约，再调整执行入口，最后加入机械保护”的顺序。APPLY 以当前 proposal/design/delta spec 为权威输入；plugin source 完成并验证后，SYNC 阶段再更新 stable spec/system，不在实现过程中并行维护第二套正式方法论。

## Workstreams

### 1. 实现冻结的治理契约

- 将当前已通过 Apply Readiness 的 proposal/design/delta spec 作为冻结实现输入，不在 APPLY 中修改其 scope 或 normative acceptance；
- 在 plugin source 中实现多角色职责分离、Critic/Judge 区分、Review Transaction、Finding Disposition、Workflow Composition 和 State Authority；
- 实现 task checkoff 的最小约束，不引入完整 task 数据库；
- 实现可配置熔断语义，不写死固定业务限制；
- 实现已确定的 Phase Result structured output、gate-declared SHA-256 input manifest、concern-scoped revision 和 verdict freshness 规则；
- 实现 `.status.json` 最小 lifecycle schema 和 PASS/FAIL/BLOCKED/STALE/PAUSED/FAILED 恢复语义。

### 2. 重构 Bridge 和 Gate 语义

- 调整主 change skill，使 phase execution、phase result 和 gate acceptance 分离；
- Apply Readiness 使用冻结 snapshot、多 Critic、Bridge 完整收集和 Judge 单一语义归并/verdict；
- 消除 verdict artifact 自引用和 Judge FAIL → Committer PASS 的循环；
- Gate 采用 consume-not-rerun，不重复 Superpowers 已完成的方法；
- 明确 FAIL、BLOCKED、stale 和 paused 的恢复路径。

### 3. 重构 Task Checkoff 与 Delegated Apply

- 保持 `tasks.md` 简洁；
- 固化实施者不能给自己打勾、APPLY 中 task 含义不能静默变化、完成必须有 evidence；
- delegated handoff 改为 outcome task；
- Worker result 只表达结果和证据，不表达 outer verdict；
- 定义通用 subworkflow/phase result envelope，使 Production UI Loop 和 Superpowers phase 使用同一组合语义。

### 4. 重构 Review、Verification 与 Closure

- Bridge 冻结 Critic 集合并保留 provenance；Judge 独占语义归并、disposition、remediation set 和统一 verdict；
- Review 保存 snapshot、Critic findings、disposition、统一 verdict；
- Verification Judge 只检查当前 revision 的 evidence freshness 和 coverage；
- Diagram、schema、Sync completeness、artifact consolidation 优先机械检查；
- Sync 和 Archive 不启动新的开放式设计 Review。

### 5. 建立状态一致性保护

- 定义 workflow phase、task state、verdict、evidence、runtime liveness 的唯一 authority；
- 为 verdict 绑定 revision/manifest；
- artifact 变化时检测 stale verdict；
- 状态提交采用 Judge verdict → Committer minimal write；
- 加入可配置 budget 和停止语义，但不写死通用数值。

### 6. 文档与系统同步

- 更新 README 的角色图、Review Transaction 图和 OpenSpec/Superpowers 组合图；
- 更新 plugin manifest/path 说明涉及的文档，但不修改公开名称和版本边界；
- 更新 system business/technical/evolution；
- 将稳定行为同步到 `openspec/specs/*`。

## Expected File Areas

实施阶段预计涉及：

- `skills/change/SKILL.md`
- `skills/change/reference/*`
- `skills/change/templates/*`
- `agents/*`
- `README.md`
- `.claude-plugin/plugin.json`（仅当描述或路径说明需要同步；不改版本）
- `openspec/specs/openspec-workflow-governance/spec.md`
- `openspec/system/*`
- 必要的轻量校验脚本或测试 fixture

## Validation Strategy

1. OpenSpec 单 change strict validation；
2. 全仓库 OpenSpec strict validation；
3. plugin manifest 和文件路径校验；
4. 角色权限和 forbidden behavior 静态扫描；
5. Review snapshot/revision/finding disposition 场景测试；
6. Task Checkoff 球员/裁判分离测试；
7. OpenSpec/Superpowers consume-not-rerun 场景测试；
8. Production UI Loop outcome-task 组合测试；
9. stale verdict、BLOCKED、paused 和 Committer 越权测试；
10. 三个历史场景的抽象压力测试，不重放历史会话内容本身。

## Sequencing

```text
Apply Readiness PASS
→ Governance contract implementation
→ Bridge/Gate semantics
→ Task/Delegation composition
→ Review/Verification/State protections
→ Pressure tests
→ Implementation Review
→ Verification
→ Docs/System sync
→ Archive readiness
```

## Risk Controls

- 不在同一 review round 中边审边改；
- 不让 Reviewer 自动扩大 scope；
- 不让内层 workflow 创建 outer workflow authority；
- 不将机械检查无条件升级为多 Agent review；
- 不在没有新 revision/evidence 的情况下重复完整 review 或 verification；
- 保留用户已有未提交修改，不覆盖 `.claude/CLAUDE.md`。
