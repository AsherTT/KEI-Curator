# M5.3 开发与验收交接

2026-11-28。M5.2 已通过独立实测和技术复核。按用户授权，在同一工作区沿用 M5 已批准原型实现 COCO 图片筛选、成员获取和固定清单。 [M5.3 Spec](spec.md) · [M5.2 收口](../m5-2/codex-review-candidate-02-2026-11-28.md)

研发与测试产物留在 E 盘。数据库测试只使用核实过的 `55433/kei_curator_test` 隔离 schema。保留 `55432`、demo 工作树及既有未提交改动。依照项目规则，开发自检后冻结候选，再交指定的原生 DSH DeepSeek 独立实测。

## 冻结与开发自检

`M5.3/candidate-01` 固定 12 个实现和测试文件，分支 `codex/m3-processing`，HEAD `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`。清单 SHA-256 `152f974f2e36c3794415569bea6487a880c40e491092b1923a4552dae0dfd713`。 [实现清单](../../../../.tmp/m5-3-20261128/candidate-01/implementation-manifest.json) · [开发证据](../../../../.tmp/m5-3-20261128/candidate-01/developer-evidence.json)

- 隔离后端定向 3 项、全量 592 项通过，前端 lint、15 项单测、构建、Ruff 格式与 lint、mypy 通过。OpenAPI 为 44 路径和 80 个 schema，原有契约没有变化。 [定向 JUnit](../../../../.tmp/m5-3-20261128/targeted-96f85d0baba0/pytest.xml) · [全量 JUnit](../../../../.tmp/m5-3-20261128/full-bdbb3a2b9825/pytest.xml) · [契约核验](../../../../.tmp/m5-3-20261128/contract-check.json)
- 真实 M3 标注处理、人工核对发布和 Portal 链路通过。窄屏 320／390 无整页横向溢出，桌面固定清单改条件后重开逐字节一致，落盘原图摘要一致，撤销许可后的清单、原图均返回 409。文档检索与 XLSX 表格回归通过。 [浏览器证据](../../../../.tmp/m5-3-20261128/browser-470a9d8bdd61/browser.json) · [真实处理运行](../../../../.tmp/m5-3-20261128/browser-470a9d8bdd61/coco-run.json) · [收尾](../../../../.tmp/m5-3-20261128/browser-470a9d8bdd61/lifecycle.json)

## 独立验收

1. 在正式派发到的原生 DeepSeek 会话核对候选、Spec、分支、HEAD 和实际测试身份。测试前后逐一复算冻结成员。在当前请求号下保存检查点，发生接棒时使用原生验证流程向 Codex 回传新会话 ID。
2. 分开运行受控入口 `.tmp/m5-3-20261128/guarded-run.py targeted` 和 `full`，启用 `KEI_M53_DETACHED=1`。入口再次核对测试数据库系统身份并清理临时 schema。待停库和监听释放后再启动下一项。保留 JUnit 和生命周期，前端运行 lint、单测与构建，并对照实际 OpenAPI 导出。
3. 浏览器用同一入口的 `browser` 模式，另设 `KEI_M53_BROWSER_HOLD=1`。该模式在真实 API 内创建授权来源、导入并加工合成 COCO、人工核对发布，另备文档、CSV 和 XLSX。新目录的 `browser-endpoints.json` 包含本机地址、样本与停止标记。用 DSH 浏览器实测：选择 `组件热斑` 和 `valid`，核对 `roof-1-valid-5.png` 及两条原标注。下载原图与清单，改变划分后重开，比较原固定成员及摘要。用 `背板裂纹` 与 `valid` 检查空结果。按 Spec 检查访问失效、文档和表格回归、桌面和 390／320 像素的实际截图。测试后写该运行的停止标记并检查生命周期。
4. 后端定向测试覆盖同一资产新旧版本、划分内原图片 ID、不同划分的同名类别、批准失效、撤回、缺失或损坏。测试中的 COCO 原图是真实 PNG／JPEG，规范化输出由固定形状的测试数据提供。浏览器运行另走真实的 M3 标注处理器，证据同时区分两者。
5. 把各项实际结果、未执行项、原生身份及原始位置写入 `deepseek-test-report-m53-candidate-01.md`，登记索引并完成清理。执行本请求的检查点完成操作，最后执行报告回传。Codex 在确认原生测试轮结束后复核，M5 整阶段还须独立全量测试、双轴审查和用户审核。
