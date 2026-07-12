# Fix Path

Fix path keeps bug repair fast while preserving isolation, verification, and later review data.

## Two fix contexts

### In-APPLY correction

Use when issue belongs to current tracked implementation context.

Rules:

- Keep correction inside current change.
- Update current tasks/evidence.
- Do not start standalone fix solely because current change is unarchived.
- If correction reveals independent behavior contract change, create or split tracked change.

### Standalone fix

Use when bug is independent and does not change spec/system behavior.

Path:

```text
Fix Isolation Gate
→ systematic-debugging
→ fix
→ verification-before-completion
→ Fix Completion Metadata Gate
```

No OpenSpec change required unless behavior contract changes.

## Fix Isolation Gate

Input:

- current git status
- bug/fix intent
- active OpenSpec change state if any

Checks:

- Can current workspace isolate fix changes?
- Are unrelated dirty files present?
- Would fix touch spec/system behavior?
- Is this really standalone, not current APPLY work?

Allowed outcomes:

- proceed with isolated fix
- commit/stash/move unrelated work first
- route to current change
- upgrade to tracked change

Hard rule: no mixed fix with unrelated feature/workflow edits.

## systematic-debugging expectations

Before patching, identify:

- symptom
- reproduction or observation
- suspected component
- root cause evidence
- minimal fix strategy

Do not jump to implementation without root-cause evidence unless emergency constraint is explicit.

## Fix Completion Metadata Gate

Input:

- fix diff
- verification evidence
- project commit convention
- external reference if present

Checks:

- fix is isolated
- root cause or fix summary exists
- verification evidence exists
- external reference is preserved if user provided one
- problem category recorded according to project convention
- no hard-coded bug system workflow added by this plugin

Default problem categories:

1. 需求问题
2. 技术方案问题
3. 编码实现问题
4. 接口契约问题
5. 配置问题
6. 环境问题
7. 性能问题
8. 安全/权限问题
9. UI 问题

## What this plugin does not define

This plugin MUST NOT hard-code:

- bug system RPC
- issue data fetch/writeback
- required bug ID format
- commit footer field names
- result submission API
- project-specific storage

Projects may define those conventions separately. This workflow only requires generic metadata and evidence.

## When fix upgrades to tracked change

Upgrade to tracked change if fix:

- changes public API
- changes data model
- changes behavior contract
- changes user-visible workflow semantics
- requires spec/system sync
- reveals design ambiguity needing proposal/design/acceptance work

## Completion receipt

Standalone fix completion should report:

```text
Fix category: <taxonomy item>
Root cause: <one-line cause>
Fix summary: <one-line fix>
Verification: <command/evidence>
External reference: <id/url or none>
```
