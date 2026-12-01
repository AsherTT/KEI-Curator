# M5/candidate-02 技术复核

2026-11-29。候选 02 的独立增量复验及 Standards、Spec 双轴复核通过。候选 01 的两种检索漏检已修复。候选 02 具备提交 M5 人审的条件。 [独立测试原文](deepseek-incremental-test-report-m5-candidate-02.md) · [独立双轴审查](deepseek-incremental-code-review-m5-candidate-02.md)

## 候选与执行身份

请求 `63267ae1-218c-5eac-8fdf-787d9d715b25`。分支 `codex/m3-processing`，HEAD `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`。候选 SHA-256 `10661948b525ad8abf698c5f9246ecd8d056c77358325bda94f08d828cd595b2`，测试报告 SHA-256 `1ca39d3ff25bf6eda9636c947fbf9aa379061cc12629cac477ebd04ad726ac85`，双轴报告 SHA-256 `666facca0d87521d246c348047c79b42d6e7ecbd27dcb42fcdb687f519a87012`。工作树、冻结副本、Spec、交接及回执均已复算。33 项中 31 项逐字节相同。产品差异仅在 `Knowledge.search`，模块其余语法树一致。 [候选清单](../../../../.tmp/m5-major-20261128/candidate-02/implementation-manifest.json) · [原证据索引](../../../../.tmp/m5-major-20261128/candidate-02/technical-review/codex-evidence-verification.json)

E 盘指定 DSH 会话 `session-2c6abcee-305e-417e-9b64-b38941064fe7` 唯一接收增量请求。原生第 9 轮实际使用 `trae/deepseek-v4.1-flash`，分配推理 `xhigh`。两轴在该会话派出的独立子会话执行，原生时间区间重叠，均正常结束。北京时间 00:02:21 回传、00:02:27 进当前 Codex 会话唯一消息、00:02:40 原生轮正常结束。主报告回执和 DSH 原生哈希输出与现存两份报告相同。 [原生回执](../../../../.tmp/dsh-native-relay/requests/63267ae1-218c-5eac-8fdf-787d9d715b25/dsh-receipt.json)

## 独立测试证据

- 定向 8 项、全量 594 项的 JUnit 均无失败、错误或跳过。排在前面的内容缺失后，`limit=1` 返回后续可用项。新版内容缺失后，搜索共同词和旧版专用词均返回可用旧版，固定在新版的引用仍按原版本校验。 [定向 JUnit](../../../../.tmp/m5-3-20261128/suite-44f5d7172bac/pytest.xml) · [全量 JUnit](../../../../.tmp/m5-3-20261128/full-f3d5ea1518d2/pytest.xml) · [独立复现](../../../../.tmp/m5-candidate-01-retrieval-review-20261128/browser-448be8b7e14e/lookup-repro.json)
- DSH 实际调用浏览器完成文本和 PDF 检索、越过页面标签重开固定引用、落盘清单、许可失效与 503 重试。320、390、1440 像素布局有对应截图。文件名标为 1440 的错误状态截图实际宽 500 像素，用于核对提示和重试。 [320 像素](../../../../.tmp/m5-c2-review-63267ae1/320-documents.png) · [1440 像素固定引用](../../../../.tmp/m5-c2-review-63267ae1/1440-citation-pinned.png) · [固定引用清单](../../../../.tmp/m5-c2-review-63267ae1/fixed-citation.json)
- 前端 15 项、静态检查和构建通过。OpenAPI 为 44 路径、80 个 schema，生成的 TypeScript 文件逐字节相同。五次 DSH 隔离运行的系统 ID、临时 schema 清理、public 指纹、停库与监听状态均已核对。表格与 COCO沿用候选 01 已核对的原始实测，版本、交付及共享授权代码保持一致。 [前一候选复核](codex-review-candidate-01-2026-11-28.md)

## 双轴疑点及补验

| 疑点 | 复核结果 |
| --- | --- |
| 未发布或未入索引的新版本可能遮蔽旧版 | 隔离 API 补验中，未发布的 v2 与已发布但尚未入索引的 v2 均不影响检索 v1。v2 入索引且可用后，搜索选择 v2，已固定的 v1 仍可下载。 |
| 多个较新的已索引版本失效时能否继续回退 | 隔离 API 补验中，v3 和 v2 的内容均缺失时，搜索仍返回有权限的 v1。 |
| 批次间索引更新的 409 | 定向用例中的 32 条不可用前置命中加第 33 段可用结果验证了跨批补齐。另用真实 PostgreSQL，在第一批核验时撤销来源并完成重建，原请求返回 409“索引已更新，请重试检索。”，重试返回 200 和新一代的可用引用。 |
| 批次与界面文案 | 各批使用各自的 REPEATABLE READ 事务，续扫要求 generation 一致。现有前端错误区域展示服务端说明并提供“重试”，DSH 已实测同一错误区域的重试流程。重复配置、字典表达及注释按现行行为记录。 |

[补验原始响应](../../../../.tmp/m5-candidate-02-final-review-20261129/browser-6c2839267a40/supplemental-review.json) · [补验生命周期](../../../../.tmp/m5-candidate-02-final-review-20261129/browser-6c2839267a40/lifecycle.json) · [检索实现](../../../../backend/src/kei/modules/knowledge.py)

补验场景与原报告区分记录，冻结实现没有因复核而变动。本轮通过范围为 M5 既定交付和报告所列环境。Firefox、Safari 与真实 320 像素设备仍未覆盖。 [M5 人审材料](m5-human-review-2026-11-29.md)
