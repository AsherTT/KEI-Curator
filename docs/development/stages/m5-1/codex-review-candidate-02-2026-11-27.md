# M5.1/candidate-02 技术复核

2026-11-27。候选 02 通过 DeepSeek 独立复验及 Codex 技术复核。DeepSeek 原生会话 `session-ed136458-9b4d-4a91-81ea-e5540306a8ea` 第 5 轮执行正式复验，实际使用 `trae/deepseek-v4.1-flash` 和 `xhigh`。 [正式报告](deepseek-incremental-test-report-m51-candidate-02.md) · [正式派发与执行身份](../../../../.tmp/m5-1-20261127/candidate-02/relay/requests/c855d452-bfd9-51eb-8a74-35bcd3158baf/codex-native-verification.json)

主工作区为 `codex/m3-processing`，HEAD `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`。Codex 复算工作树、候选副本和清单的 19 个成员。相对候选 01，只有 `backend/src/kei/modules/knowledge.py` 和 `backend/tests/test_knowledge.py` 重新排版，两份文件各自的 AST 一致。正式轮 Ruff 格式检查覆盖 100 份文件，已消除候选 01 的两处失败。 [冻结清单](../../../../.tmp/m5-1-20261127/candidate-02/implementation-manifest.json) · [候选 01 复核](codex-review-candidate-01-2026-11-27.md)

## 验收证据

| 项目 | 本轮结论 |
|---|---|
| `retrieval` | 复验覆盖文本查询和跨页 PDF，沿用候选 01 已核验的样本查询、原文定位和误命中证据。 |
| `access` | 复验覆盖许可和撤回等路径，沿用候选 01 已核验的真实许可撤销、缺件和摘要错误证据。正式浏览器抽查下载固定引用 1,353 字节，复算摘要和文件中的版本、段号及原文。 |
| `rebuild` | 复验覆盖重建、并发和失败保留。沿用候选 01 的首次构建与固定 ID 证据。本轮两个 PostgreSQL 测试和浏览器抽查使用核实的 55433 实例，分别清理隔离 schema 并正常停库。 |
| `browser` | DSH 指定插件实测桌面构建索引、搜索、引用详情和下载。390 像素只显示当前面板，返回检索恢复到原结果焦点。320 像素与许可失效的完整视觉路径沿用已核验的候选 01 证据。 |
| `regression` | 定向 6 项和后端全量 586 项的原始 JUnit 均为零失败。Ruff lint、mypy、前端 lint、15 项单测与构建通过。OpenAPI 的 37 条路径和 60 个 Schema 与已保存契约一致。 |

[正式轮原始测试核对](../../../../.tmp/m5-1-20261127/candidate-02/relay/requests/c855d452-bfd9-51eb-8a74-35bcd3158baf/codex-formal-test-verification.json) · [候选等价及沿用证据](../../../../.tmp/m5-1-20261127/candidate-02/relay/requests/c855d452-bfd9-51eb-8a74-35bcd3158baf/codex-technical-verification.json)

## 报告传送

同一请求在 DSH 原生收件记录中出现一次。第 4 轮报告经 Codex 本机队列送达，其原始字节已留档。第 5 轮由正式受理会话调用 `relay return`，报告 SHA-256 与中转回执一致，原生队列目的地为本轮 Codex 实际会话。 [第 4 轮原生收件](../../../../.tmp/m5-1-20261127/candidate-02/relay/requests/c855d452-bfd9-51eb-8a74-35bcd3158baf/codex-direct-received.json) · [第 5 轮原生回传与浏览器证据](../../../../.tmp/m5-1-20261127/candidate-02/relay/requests/c855d452-bfd9-51eb-8a74-35bcd3158baf/codex-formal-queue-verification.json)
