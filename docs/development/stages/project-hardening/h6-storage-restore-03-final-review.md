# H6 storage-restore-03 验收复核

2026-11-22，GPT Codex。**H6/storage-restore-03 本机存储恢复演练验收通过。** GLM 独立复验覆盖八项命令行检查和一次完整恢复。[GLM 原报告](h6-storage-restore-03-glm-recheck-2026-11-22.md) · [固定交接](h6-storage-restore-handoff-03.md)

- 原生 DSH 会话 `e098668b-d633-4038-9ae5-e4088eda5ebe` 的实际模型为 GLM-5.3-Flash，未参与候选开发。序号 2374–2380 确认八项入口检查，2384–2390 确认完整演练退出 0，2395 确认清理和测试库停回离线。33 个固定成员、4 项前序引用、H4 冻结源及运行副本各 192 个成员摘要一致。
- GLM 首次把 PowerShell 启动脚本放进待检查目录，空目录守卫按预期拒绝。将启动脚本移到同级后复跑通过。无 `output` 参数退出 2；传有效空目录但缺 `KEI_TEST_ENV_FILE` 退出 1，两个用例均无异常堆栈。原始输出保留，复核时按 GBK 字节还原 UTF-8，确认路径与撤回理由匹配。
- 归档的 16 项表数据含 `alembic_version`。备份前、恢复后和再次升级均为 `0005_official_acquisition`，`public` 仍为 `0006_roboflow_export_state`。复算 dump 和 6 个 CAS 对象共 9,134 B，v1 ZIP 4,220 B 的摘要及成员一致。仅元数据、损坏副本和撤回 v2 均返回 409。确认临时 schema 和工作目录已清理，测试租约释放。

验收回执与复算记录位于 `.tmp/project-hardening-h6/acceptance-2026-11-22/`。本次以 H4 冻结源码和合成发布验证本机成对恢复。在线写入的一致性、生产权限、异机整库恢复和恢复时限由对应阶段验证。[H6 约束](spec.md#h6后续阶段的设计约束)
