# H4 candidate-03 最终复核

2026-11-20，GPT Codex。**H4/candidate-03 验收通过。** 本轮确认了同资产 v1 的浏览器原生下载，以及正确 v2 的窄屏阻断与驳回反馈。此前的 GLM 独立测试与 DeepSeek 补验仍按实际范围记载。[GLM 补验报告](h4-glm-supplement-recheck-01.md) · [原 GLM 测试复核](h4-codex-review-04.md) · [DeepSeek 补验复核](h4-codex-review-05.md)

- 实际执行者为 GLM‑5.3‑Flash，原生 DSH 会话 `df79ad5e-f131-4b7c-aa6d-c37a3142fb74`。冻结及运行副本各 192 个源、21 个实现成员和 62 个开发证据成员均核对一致。本轮九个原回执证据引用均匹配。正式入口 516 项、HF/CAS 红绿、XLSX 原生下载与桌面 COCO 沿用前两份复核。
- 窄屏 500×918。原生序号 1237、1284 与 1295 确认检查面板开启、批准及发布清单禁用、驳回可用，页面宽度与滚动宽度均为 485。实际查看截图确认正确缺图 v2、既有驳回决定和旧发布卡片均可读。
- 原生序号 1526/1528/1529 记录 `bcdp_download` 触发并成功保存 `derived-57bea2a8-52be-41b0-b16d-d86c03db0c0c.zip` 对应文件。复验落盘文件 9,574 字节，ZIP SHA‑256 为 `1e5232daf96a97148f937ae18d4afe9da5a5edcb0c8dc9e58141abd9cc34d2b5`。manifest、成员 CRC 和两个产物摘要吻合，绑定共同资产、v1 版本与原件摘要。当前 v2 的标识与 manifest 不同。
- 既有 55433 测试实例、对象目录切换及服务运行身份有记录。结束时 API/Vite 释放，测试会话与锁均为 0，实际取得新租约。复核期间仅查阅证据和文件。切换测试对象目录后刷新历史可获取，本轮未单独归因缓存行为。

原生记录索引、归档核验及验收记录在 `E:/Codex存储/KEICurator/.tmp/project-hardening-h4/final-review-20261120/`。H4 执行对象保存在该阶段隔离候选。H5 从固定对象先量测列表与发布开销。[H5 Spec](spec.md#h5发布列表与分页优化先度量)
