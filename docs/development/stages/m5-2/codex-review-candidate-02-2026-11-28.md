# M5.2/candidate-02 技术复核

2026-11-28。M5.2 结构化表格查询通过独立实测及技术复核。候选 01 的 320 像素页头裁切已修复，冻结候选和测试身份均已核对。 [DeepSeek 原始报告](deepseek-incremental-test-report-m52-candidate-02.md) · [候选 01 复核](codex-review-candidate-01-2026-11-28.md)

## 候选与原生执行

请求 `f86b5b21-ed1d-51fc-8839-92db491ef517`。候选清单 SHA-256 为 `8f3a839f4f080f9de5326f9fb32fe94da745dde7d0b6917d5e95ad4cc83229b0`，报告 SHA-256 为 `290cf6849513992cef23fe74d571bbe4931d56d62f808ca857853c2ba192e5e0`。派发、回执、Spec 与增量交接摘要一致。工作树和冻结副本的 15 项文件逐个复算通过。候选 01 的 14 项逐字节未变，唯一新增冻结的实现文件 `portal.css` 在窄屏规则中增加标题收缩和换行。 [实现清单](../../../../.tmp/m5-2-20261128/candidate-02/implementation-manifest.json) · [原生回执](../../../../.tmp/dsh-native-relay/requests/f86b5b21-ed1d-51fc-8839-92db491ef517/dsh-receipt.json)

独立测试由 E 盘原生会话 `session-2c6abcee-305e-417e-9b64-b38941064fe7` 执行，实际模型 `trae/deepseek-v4.1-flash`，推理 `xhigh`。第 5 轮唯一收件并开测，后因 HTTP 502 中断，同一会话第 6 轮完成。北京时间 21:11:27 回传，21:11:32 Codex 唯一收件并消费队列，21:11:42 DSH 原生轮正常结束。回传后还有两次回执和摘要核查，未继续运行用例。该请求的检查点仍记为 `working`。本次复核在确认原生轮结束后登记。Codex 使用 `gpt-6.2-sol`、`max` 复核。 [原生日志定位与证据核验](../../../../.tmp/m5-2-20261128/candidate-02/technical-review/codex-evidence-verification.json)

## 必测项

| 项目 | 复核结论 |
| --- | --- |
| 查询 | 通过。定向 3 项和全量 589 项的 JUnit 均无失败、错误或跳过。复核 CSV 重复数据行、多行文本和物理源行，XLSX 同名列键及公式缓存断言。本轮原生浏览器也实测了 CSV 多条件分页和 XLSX 工作表。 |
| 访问 | 通过。原有许可撤销、撤回、缺件、内容损坏及固定旧版保护的覆盖可沿用。相关 14 项未变，本轮定向和全量均包含固定版本访问断言。 |
| 交付 | 通过。桌面固定第 2 页的 CSV 和 JSON 均包含源行 27–31，含空单元格；改条件后重开 JSON 与原文件逐字节一致，结果摘要重新计算一致。窄屏留存的 CSV 是第 2 页 5 行，JSON 是另一次操作中的第 1 页 25 行。 |
| 浏览器 | 通过。指定 DSH 插件实际执行 10 次浏览器脚本，原生会话实际查看 7 次截图。320 像素桌面视口的内容宽 305、按钮右缘 295，点击区边缘实际命中且标题没有遮挡。表格滚动左移 200 像素，全页无横向溢出。390 像素和 1440 像素页头通过视觉复看。 |
| 回归 | 通过。DSH 前端 lint、15 项单测与构建通过，文档检索及引用交付实测。OpenAPI 40 个路径、69 个 schema 语义一致，重新生成的前端契约逐字节一致。 |

[定向 JUnit](../../../../.tmp/m5-2-20261128/targeted-01f8b783994b/pytest.xml) · [全量 JUnit](../../../../.tmp/m5-2-20261128/full-f518d469f526/pytest.xml) · [固定 CSV](../../../../.tmp/m5-2-review-c02/desktop-fixed.csv) · [重开 JSON](../../../../.tmp/m5-2-review-c02/desktop-fixed-reopened.json) · [DSH 窄屏页头](../../../../.tmp/m5-2-review-c02/320-tables-header.png) · [契约导出](../../../../.tmp/m5-2-review-c02/openapi-live.json)

原报告的 `320-import-entry.png` 实际宽 500 像素，可佐证导入入口打开弹窗。Codex 在相同 E 盘冻结候选上补验了精确 320 像素、305 像素可用宽度的情况，点击右缘内 4 像素后打开资产库导入弹窗，并确认弹窗仍在 320 像素视口。 [补验测量](../../../../.tmp/m5-2-20261128/candidate-02/technical-review/classic-320-import.json) · [320 像素导入弹窗](../../../../.tmp/m5-2-20261128/candidate-02/technical-review/classic-320-import-dialog.png)

## 隔离运行和剩余覆盖

首次定向运行在隔离入口的占用检查处停止，释放上一轮 55433 浏览器测试实例后重跑通过。全量 JUnit 通过，临时 schema 删除，public 前后检查一致。停库命令的 25 秒等待超时，生命周期即时快照仍见监听；PostgreSQL 随后完成 27.801 秒的关闭检查点，日志记录 21:09:16 正常关闭。复核再次读取两实例状态为 `shut down`，55432、55433 均无监听。独立浏览器及 Codex 补验的生命周期均干净结束。 [全量生命周期](../../../../.tmp/m5-2-20261128/full-f518d469f526/lifecycle.json) · [PostgreSQL 关闭日志](../../../../.tmp/m5-2-20261128/full-f518d469f526/postgres.log) · [补验生命周期](../../../../.tmp/m5-2-20261128/candidate-02/technical-review/classic-320-import-lifecycle.json)

这次覆盖 Chrome 的约定视口。Firefox、Safari、真实窄屏设备、系统缩放和大容量样本仍未验证。M5 整阶段的全量验收、双轴审查及用户审核仍按阶段门禁执行。
