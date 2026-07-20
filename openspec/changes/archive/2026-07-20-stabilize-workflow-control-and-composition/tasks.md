# Tasks

## 1. 实现治理契约

- [x] 按当前 delta/design 实现角色职责、Review Transaction、Finding Disposition、Workflow Composition 和 State Authority。
  - 验收：运行规则能区分 Critic 与 Judge，并禁止 Reviewer 自动扩大 scope；stable spec/system 留到 SYNC。

## 2. 重构 Apply Readiness 和 Gate 事务

- [x] 让 Apply Readiness 基于冻结 revision、完整 Critic round、单一 Judge disposition 和单一 verdict 推进状态。
  - 验收：Bridge 只收集/provenance/精确重复标记；Judge 独占语义归并和 disposition；不存在边审边改、混用 revision 或 Committer 改写 verdict。

## 3. 稳定 Task Checkoff 与 Delegated Apply

- [x] 保持 `tasks.md` 简洁，同时落实实施者不能给自己打勾、task 含义不能静默变化、完成必须有 evidence。
  - 验收：Direct 和 Delegated Apply 都有独立检查路径；机械证据可完成验收，但 checkbox 必须由非实施者 Committer 或确定性机制写入；Worker result 不等于完成 verdict；contract/status 分 revision。

## 4. 建立 Workflow Composition Contract

- [x] 实现 OpenSpec ↔ Superpowers 及 OpenSpec task ↔ domain subworkflow 的统一结果交接协议。
  - 验收：Phase/Task Result 使用 structured output，跨 turn 内容映射到既有 OpenSpec artifact；Gate 消费结果而不默认重做阶段方法；Production UI Loop 内部步骤不产生 outer task/gate。

## 5. 统一 Review、Verification 和状态权威

- [x] 为 review/verification verdict 绑定 gate-declared input manifest，并为 phase、task、verdict、evidence 和 runtime liveness 实现唯一 authority。
  - 验收：`.status.json` 使用已确定最小 schema；scope authority 为用户或其显式委托；旧 dependency revision verdict 自动 stale；task status-only 变化不使 readiness stale；PASS/FAIL/BLOCKED/STALE/PAUSED/FAILED 恢复语义明确。

## 6. 同步文档和系统基线

- [x] 更新 README、plugin references/templates/agents、stable specs 和 system 文档。
  - 验收：公开名称和兼容边界保持不变；OpenSpec 仍是唯一正式产物层。

## 7. 验证真实失败模式

- [x] 为 scope 扩张、并发 review 竞态、球员兼裁判、nested workflow 重复、OpenSpec/Superpowers 重复执行和多状态冲突建立压力测试。
  - 验收：所有预期路径和 forbidden behavior 可重复验证，OpenSpec strict validation 通过。
