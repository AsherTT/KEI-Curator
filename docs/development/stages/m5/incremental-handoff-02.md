# M5 整阶段候选 02 增量交接

2026-11-28。候选 01 的正式独立报告已复核。Codex 确认在两个内容缺失场景下存在漏检，本轮在整阶段范围修复。 [候选 01 技术复核](codex-review-candidate-01-2026-11-28.md) · [整阶段 Spec](spec.md)

当前修复在既有检索排序上分批核实现时可用性，按每个资产仍可交付的最新已索引版本选择。先验明有权读取和内容完整，再计入结果上限。分页扫描期间如索引已切换，返回可重试的 409。固定引用仍以原版本及摘要核对。

## 独立增量复验

1. 用已正式派发的 E 盘原生 DSH 会话核对 `M5/candidate-02`、整阶段 Spec 和实际模型。逐项比较候选 01 和 02。33 项中只有 `backend/src/kei/modules/knowledge.py` 与 `backend/tests/test_knowledge.py` 变更。
2. 使用 `.tmp/m5-3-20261128/guarded-run.py suite tests/test_knowledge.py` 与 `full` 分开执行，环境变量 `KEI_M53_DETACHED=1`。全部产物在 E 盘，仅在经核实的 55433 隔离测试库验证，收尾确认临时 schema 删除、公共指纹一致及停库。定向用例验证至少 32 个不可用靠前命中、`limit=1` 补齐、同资产旧版回退和坏新版固定引用仍拒绝。
3. 可使用 `.tmp/m5-candidate-01-retrieval-review-20261128/guarded-run.py browser` 重新运行两个直接 API 对照场景，仍用 `KEI_M53_DETACHED=1`。核对生成的 `lookup-repro.json` 中 `limitOneAfter` 返回仍可用项，`sameAsset` 的 `searchAfter` 和 `oldOnlyTerm` 返回仍可下载的旧版。这个入口运行的是实际 FastAPI 应用和数据库。
4. 用 DSH 浏览器实际复验文档标签的关键词搜索、回到引用、跨标签重开固定清单，检查错误和恢复。真实 PDF 可用 `.tmp/m5-major-pdf-20261128/guarded-run.py browser`，文本／表格／COCO 组合可用 `.tmp/m5-3-pager-review-20261128/guarded-run.py browser`。两者另设 `KEI_M53_BROWSER_HOLD=1`，使用新运行的 `browser-endpoints.json`，关闭后才启动下一次。结合范围一致性核对候选 01 中表格、COCO 及已覆盖的视觉测试证据。
5. Standards 与 Spec 两条原生并行审查复核本轮差异。重点是版本顺序、实时访问与摘要校验、限量补齐、固定引用绑定，以及索引切换时的一致性。把原审查和新增复验分开记录。静态检查与前端契约按本轮结果核对。
6. 归档本次执行身份、原始证据和待复核项，清理服务，完成检查点后回传报告。整阶段通过技术复核后停止在用户审核。

## 冻结与开发证据

候选清单 SHA-256 `10661948b525ad8abf698c5f9246ecd8d056c77358325bda94f08d828cd595b2`，33 项中 31 项逐字节一致。定向 8 项、全量 594 项和真实 PDF／Portal 六项回归通过。全量运行的数据库停机被中断，恢复后核对临时 schema 已删除，随后正常停库。 [清单](../../../../.tmp/m5-major-20261128/candidate-02/implementation-manifest.json) · [差异](../../../../.tmp/m5-major-20261128/candidate-02/candidate-01-to-02.patch) · [开发原证据](../../../../.tmp/m5-major-20261128/candidate-02/developer-evidence.json)
