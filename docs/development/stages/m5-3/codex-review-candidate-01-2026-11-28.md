# M5.3/candidate-01 技术复核

2026-11-28。M5.3 图片与标注集的筛选、原图获取和固定交付通过独立实测与技术复核。 [DeepSeek 原始报告](deepseek-test-report-m53-candidate-01.md) · [阶段 Spec](spec.md)

## 固定范围和执行身份

请求 `78c6fd9a-43a4-5f12-8577-3b39b20dab5f`。报告 SHA-256 为 `5085c9093baacc0f1a95f768bbda0e4a824be49490eb2670b12ed543a0dc1bd7`，候选 SHA-256 为 `152f974f2e36c3794415569bea6487a880c40e491092b1923a4552dae0dfd713`。报告、候选、Spec、交接及正式回执一致。工作树和冻结副本的 12 项文件逐个复算一致，分支及 HEAD 与派发相同。 [实现清单](../../../../.tmp/m5-3-20261128/candidate-01/implementation-manifest.json) · [原生回执](../../../../.tmp/dsh-native-relay/requests/78c6fd9a-43a4-5f12-8577-3b39b20dab5f/dsh-receipt.json)

指定的 E 盘 DSH 会话 `session-2c6abcee-305e-417e-9b64-b38941064fe7` 在第 7 轮唯一收件并独立实测。实际模型为 `trae/deepseek-v4.1-flash`，推理 `xhigh`。北京时间 22:26:21 回传，22:26:32 Codex 唯一收件并消费队列，22:26:57 DSH 原生轮正常结束。回传后两步核对回执和摘要。复核在确认原生轮结束后登记。 [原始证据定位](../../../../.tmp/m5-3-20261128/candidate-01/technical-review/codex-evidence-verification.json)

## 必测结果

| 项目 | 复核结论 |
| --- | --- |
| 筛选 | 通过。实测 COCO 的 train 与 valid 允许同名类别保留各自 ID。按类别筛选后每张图片的其它标注和原矩形坐标仍保留。分别核对无标注、空结果、按源顺序分页及跨页摘要稳定。 |
| 访问 | 通过。定向用例和原生浏览器请求证实最新可交付发布的发现、固定旧版访问、许可失效及撤回。验证缺失和损坏阻断结果、清单与原图。ZIP 原件撤回使用已有撤回事件的数据库测试数据。 |
| 交付 | 通过。在两次独立运行的真实输入 ZIP 上按标注文件和 JSON pointer 复核成员和矩形。固定清单与重开文件逐字节相同，筛选清单和全量清单分别复算摘要。原图实体与包内成员摘要一致。 |
| 浏览器 | 通过。原生记录有 20 次 DSH 浏览器脚本和 5 次读图。独立 320、390 和 1440 像素截图可核实响应式效果。部分名为桌面的交互截图实际宽 500 像素，用于佐证操作；桌面布局以实际 1440 像素文件为准。 |
| 回归 | 通过。定向 3 项、全量 592 项的 JUnit 均无失败、错误或跳过。前端 lint、单测 15 项、构建通过。OpenAPI 44 个路径／80 个 schema 一致，生成的 TypeScript 契约逐字节一致。文档检索与表格入口在真实浏览器中复验。 |

[定向 JUnit](../../../../.tmp/m5-3-20261128/targeted-86205b7e3a40/pytest.xml) · [全量 JUnit](../../../../.tmp/m5-3-20261128/full-da56dfa46075/pytest.xml) · [固定清单](../../../../.tmp/m5-3-review-78c6fd9a/fixed-dataset.json) · [窄屏截图](../../../../.tmp/m5-3-review-78c6fd9a/320-datasets.png) · [实际桌面截图](../../../../.tmp/m5-3-review-78c6fd9a/desktop-1440-dataset-filtered.png)

报告将照片成员路径与照片在 COCO 标注 JSON 中的来源位置混写。以原清单为准，`path` 为原包内图片路径，`source.path` 为 `annotations/valid.json` 等原标注文件，`source.pointer` 指向图片或标注项。原报告字节保留。

## 补验和边界

DSH 的 3 张样本覆盖了 API 分页。界面按每页 12 张展示，Codex 用实际加工发布的 13 张匹配图片补测。页面由第 1 页 12 张点到第 2 页 1 张，固定并下载后共 13 张，与两页的成员和顺序一致，结果摘要一致。 [分页测量](../../../../.tmp/m5-3-pager-review-20261128/browser-9f293c11d2f2/pager-verification.json) · [分页清单](../../../../.tmp/m5-3-pager-review-20261128/browser-9f293c11d2f2/fixed-13-members.json)

四个独立运行和本次补验都只使用已校验的 55433 隔离 schema。临时 schema 已删除、public 指纹一致、正常停库，原审计集群保持关闭。Firefox、Safari、真实窄屏设备和容量边界仍未验证。M5 整阶段另需全量实测、双轴审查、技术复核和用户审核。
