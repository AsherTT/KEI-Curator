# M4.3 候选 01 更正复核与验收顺序

2026-11-24，GPT Codex。**DeepSeek 的更正已核验，M4.3 仍待正式独立验收。** 原生会话 `2cd723e7-41b9-42d6-b718-6724b16ccb6a` 的用户消息 6247 要求核对 GPT 复核，工具记录 6320/6321 对应更正回执，6325/6326 对应更正报告。该会话中，消息 5465 的替代授权对应 H6，5619 与 6247 分别要求测试和复核 M4.3。[DeepSeek 更正](deepseek-review-response-2026-11-23.md) · [前次技术复核](codex-review-01.md)

更正稿的四项引用均匹配。DeepSeek 在原路径写入更正稿后，前次复核引用的旧摘要需要用更正前的内容复算。本轮恢复了字节一致的旧回执，连同更正稿分开保存于 `.tmp/m43-response-review-20261124/`，前次技术证据复算 10/10。更正稿根字段仍保留早期 `accepted`，更正段已撤回该登记。正式状态以产品任务卡的 `awaiting_glm` 为准。[当前产品任务](../../../collaboration/current-state.md#当前产品任务)

| E 盘项目证据 | SHA-256 |
|---|---|
| `.tmp/m43-response-review-20261124/acceptance-before-correction.json` | `1e39e5f5e261eab9f1d72ee112b43ec555008b6de9c5cd88cbee8358dea8d97b` |
| `.tmp/m43-response-review-20261124/acceptance-after-correction.json` | `388a37232c655bc467b4eecb74e3bcd4313f4a9de6bb23765ee43c79b2593f0c` |

## 同一候选的复验顺序

固定交接和八项必测矩阵继续适用。迁移降级会删除新列，全量测试会清测试表，先完成这些检查，再运行 daemon 并写出本轮关联结果。开发期受保护脚本可以按下列顺序执行。使用新的轮次名，在北京时间 09:00 后运行，目标为已核实的 `127.0.0.1:55433/kei_curator_test`。[固定交接](handoff.md)

```powershell
& ./.tmp/m43-development-20261122/run_checks.ps1 -Round glm-c01-01 -Steps migration,frontend,targeted,full,daemon
```

在测试租约内留存检查与获取尝试的 ID、状态和各自的 `scheduler_run_id`，核对同一 Dagster 实例中两次运行的成功状态。在同轮日志保留固定快照摘要、版本和发布计数及停库证据。实际执行者按原生会话登记。真实运行使用官方公开源，Roboflow 发现及显式导出仍由受控用例覆盖。
