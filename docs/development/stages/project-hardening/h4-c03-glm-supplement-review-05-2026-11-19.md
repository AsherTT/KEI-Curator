# H4 candidate-03：GLM 指定补验复核执行（第 05 轮指定项）

2026-11-19，GLM（`zcode-start-plan/GLM-5.3-Flash`，本 DSH 原生会话）。按 [h4-codex-review-05.md](h4-codex-review-05.md)「剩余补验」执行两项，沿用 [固定交接](h4-incremental-handoff-03.md#独立复验)。本会话未参与 H4 开发。

## 结论

**两项补验均通过。**

| 项目 | 结果 |
|---|---|
| 1. 正确 v2 的窄屏「问题与核对」反馈 | **passed** |
| 2. v2 当前时从同资产历史 `bcdp_download` 原生下载 v1 | **passed** |

## 一、环境与身份

| 项 | 值 |
|---|---|
| 运行副本 | `.tmp/project-hardening-h4/workspace-03`（实现 21/21、源 192/192 前后匹配） |
| 测试实例 | `127.0.0.1:55433/kei_curator_test`；磁盘 `pg-data` 先经 `pg_controldata` 核实 system identifier `7708048035022225280` 再启动；连入后只读核对库名/端口/角色/实例 ID/用途标记，其它会话 0、guard 锁 0 |
| 对象目录 | `KEI_TEST_STORAGE_ROOT` 指向 DeepSeek 轮 `ds-20261118/h4-c03-independent/objects`（首次启动未设该变量时 v1 显示「固定交付ZIP缺失」，重启指向同一对象目录后恢复，留证 `storage-root-fix.json`） |
| 租约 | 本轮 API/worker 上下文 run `fd9b11df…`；收尾实际取得新租约 `9c5f3851…` |
| IDM | 开始前核查：`IDMan` 未运行、`IDMWFP` STOPPED、`EnableDriver=0`，全程未复现 204 |
| 收尾 | 8014/5184/55433 释放，实例停回离线，55432 未触碰 |

## 二、补验 1：正确 v2 的窄屏反馈

窄屏 `Emulation.setDeviceMetricsOverride(500×881, dsf=1)`，选中 DeepSeek 轮同资产 `DS补验-COCO-6add5dbb`、v2 运行 `699f0735…`。外层切换按快照中的 `radiogroup「工作区视图」`radio「问题与核对」真实点击，`.processing-workbench[data-active-pane="inspector"]` 确认生效（纠正上一轮按 `tab` 查找未命中的操作）。

「问题与定位」面板：heading「自动发布门禁 · 阻断」+ 三条 blocker 原文（标注硬质量失败…/不能人工覆盖/问题计数与记录不一致）+「待核对问题与位置 · 5」，首条 `引用图片不存在。— train · images/train/scene.png · annotations/train.json · 指针 /images/0`。

「核对与发布」面板：「自动检查阻断发布」+ blocker 列表 +「通过全部必需项」`disabled` +「核对发布清单」`disabled`（文案「尚无当前证据的最新完整通过决定，不能发布」）+ 人工核对历史「第 1 次 · 驳回 · DeepSeek 补验测试者 · 2026-11-19 15:04」。快照与截图均可见，无横向溢出。

截图（500×918，dsf=1）：`narrow-500-01-issues-missing-image.png`、`narrow-500-02-review-blocked-rejected.png`、`narrow-500-03-rejected-history.png`。

## 三、补验 2：v1 原生下载（v2 为当前任务）

保持 v2 为当前运行，展开 `details.processing-release-history`，目标按钮 aria-label 确认为「获取派生包 57bea2a8-52be-41b0-b16d-d86c03db0c0c」且可用。按复核给出的触发方式调用 `bcdp_download`（完整 aria-label 定位 + click + savePath）：

- **原生下载事件捕获成功**：`ok=true`，`suggestedFilename` = `derived-57bea2a8-52be-41b0-b16d-d86c03db0c0c.zip`，来源 blob URL `d9e9c3ed…`，落盘 `v1-from-history-glm-native.zip`。
- 文件 9,574 字节，ZIP SHA-256 `1e5232da…` 与发布记录一致，`PK` 头。
- manifest：`asset_id=480538b2…`（同资产）、`version_id=200e8a09…`（**v1**，区别于当前 v2 `2aa5bfef…`）、`run_id=1c6c8193…`（v1 运行）、`input_sha256=b4842c3d…`（v1 原件）；成员 `annotation-quality.json`/`detection-dataset.json` 摘要逐项匹配（`v1-native-download-verify.json`）。

## 四、证据位置

`.tmp/project-hardening-h4/glm-c03-supplement-evidence/`：`browser-supplement-record.json`、`pg-start-record.json`、`precheck-identity.json`、`round2-state.json`、`storage-root-fix.json`、`v1-native-download-verify.json`、`v1-from-history-glm-native.zip`、`narrow-500-01/02/03*.png`、`postflight-lease-final.json`、`postflight-zero-drift.json`。

## 五、门禁

两项指定补验完成，未发现需修改 H4 产品代码的缺陷；交 GPT 复核后按复核结论决定 H4 门禁与 H5 启动。未提交、未推送、未合并。
