# openspec-workflow

## Spec 工具

1. 当你欲使用 superpowers 或者 openspec 时，统一走 /openspec-workflow:change
2. 在不违反 openspec 规范的前提下，spec 内容尽量用中文来编写

## 仓库维护

1. 本仓库是 `openspec-workflow` Plugin 的源码、规范和版本权威，不维护 Marketplace catalog。
2. `openspec/` 是本仓库工作流产物的权威层；插件源码以 `.claude-plugin/`、`skills/`、`agents/` 为准，不建立并行正式产物。
3. 修改插件结构、入口或元数据时，同步维护 `README.md`、`.claude-plugin/plugin.json` 及相关路径说明；公开 Marketplace 由 `liyongning/claude-plugins` 仓库维护。
4. 保持插件名 `openspec-workflow`、主技能 `change` 和调用名 `openspec-workflow:change` 稳定；除非明确要求，不修改版本与兼容边界。
