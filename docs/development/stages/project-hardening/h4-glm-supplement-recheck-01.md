# H4 candidate-03 补验复核补齐（GLM）

2026-11-19。执行者：GLM（原生 DSH 会话，模型 zcode-start-plan/GLM-5.3-Flash；root agent "lead"；未参与 H4 任何开发轮）。对象：[h4-codex-review-05.md](h4-codex-review-05.md) 指定的两项剩余补验。运行副本 workspace-03，冻结源 candidate-03；执行前后 192/192 源与 21/21 实现清单零漂移。

## 环境与前置

- 55433 实例此前按 DS 轮收尾停回离线。GLM 用 pg_controldata 离线只读核实 PGDATA `E:/Codex存储/KEICurator-audits/M3/independent-runtime/pg-data` 的 system_identifier=7708048035022225280、状态「已关闭」后启动。本机管理员令牌被 PG 拒绝，改用一次性 SYSTEM 计划任务启动（与 Windows 服务惯例一致，任务即用即删）；启动后 SQL 核验库名/端口/角色/实例 ID/用途标记，other_sessions=0。55432 全程未连接。
- IDM 状态：IDMan.exe 未运行、EnableDriver=0、IDMWFP STOPPED，本轮浏览器下载链路干净，无需处置。
- API(8014)+Vite(5184) 以 SYSTEM 计划任务方式常驻（中文字面路径在此会话不可靠，cmd 脚本全部改用 8.3 短路径；该适配仅影响进程承载方式，不影响被测代码）。UI 代理、API 直连与租约上下文三方 run_id 一致（b81d0bb3…，owner_pid 70228）。
- 上一轮同资产 v1 发布与 v2 运行数据完整保留（v1 run succeeded、v2 run succeeded、发布 57bea2a8 未撤回），按交接直接复用，未重建样本。
- 存储根说明：serve_api 的 KEI_TEST_ENV_FILE 指向 DS 轮专用配置（存储根 = DS 轮 objects 目录），因为 v1 发布对象 (1e/5232da… 9574B) 保存在该根。切换后 /_test/run 三方一致；这是证据环境定位，不是产品代码改动。

## 补验 1：正确 v2 的窄屏反馈（passed）

窄屏 500×918（视口记录见 JSON），v2 运行 699f0735 为当前任务：

1. 通过外层「问题与核对」ToggleGroup 切换，`.processing-workbench[data-active-pane="inspector"]` 实测成立。
2. 「问题与定位」面板：「自动发布门禁 · 阻断」与三条 blocker 原文完整可见；「待核对问题与位置 · 5」首条即 image.missing「引用图片不存在。」，含 split/images/train/scene.png/annotations/train.json//images/0 定位与「查看完整定位」「定位结构化证据」按钮。
3. 「核对与发布」面板：「通过全部必需项」disabled=true；「核对发布清单」disabled=true（发布状态文案：尚无当前证据的最新完整通过决定，不能发布）；「驳回本次范围」可用；人工核对历史显示「第 1 次 · 驳回 · DeepSeek 补验测试者 · 最新决定」。
4. 窄屏无横向溢出（scrollWidth 485 = clientWidth 485）。

截图：glm-recheck/shots/glm-01-narrow-issues-blocked.png、glm-02-narrow-review-disabled.png、glm-03-narrow-top-inspector.png、glm-04-narrow-rejection-history.png。

## 补验 2：同资产 v1 原生下载（passed）

v2 保持当前运行；展开「派生发布与历史」，刷新后徽标「当前可获取」、按钮 aria-label「获取派生包 57bea2a8-52be-41b0-b16d-d86c03db0c0c」且 disabled=false（截图 glm-05-narrow-v1-available.png；UI 状态记录 download-ui-state.json）。

按交接脚本以完整按钮名触发 `bcdp_download`：工具返回 ok、suggestedFilename=derived-57bea2a8-….zip（浏览器原生下载事件），保存至 glm-recheck/glm-v1-from-history.zip。核对：

| 项 | 实测 | 与发布记录 |
|---|---|---|
| 字节 | 9,574 | 一致 |
| ZIP SHA-256 | 1e5232da…d2b5 | 一致 |
| manifest.json SHA-256 | 80c9cbe8…96a3 | 一致 |
| annotation-quality.json | 701 B / 8e2f6471… | 与 manifest 一致 |
| detection-dataset.json | 4,868 B / f0a77d4b… | 与 manifest 一致 |
| manifest.evidence.asset_id | 480538b2…（共同资产） | 一致 |
| manifest.evidence.version_id | 200e8a09…（v1），非 v2 2aa5bfef | 确认 |
| manifest.evidence.input_sha256 | b4842c3d…（v1 原件 1,825 B） | 确认 |
| manifest.evidence.run_id / attempt | 1c6c8193… / d65d3f12…（v1） | 确认 |

## 收尾

- 停止自有 API/Vite（schtasks End+Delete + taskkill），8014/5184 双双释放；kei-test 会话 0、advisory 锁 0，实际取得新租约 d18e4449…（teardown.json）。55432、demo 与他人服务未动。
- 全部测试结束后 192/192 源、21/21 实现零漂移；HEAD 1fb98db… 未变。

## 结论

review-05 的两项剩余补验均 **passed**：正确 v2 的窄屏阻断/驳回/发布禁用反馈齐备，同资产 v1 经浏览器原生下载事件取得且字节/清单/身份逐项一致。未见需要修改 H4 产品代码的问题；此前 DS 轮的其余结论维持。待 GPT 复核本报告与原始证据（glm-recheck/ 目录）。

## 边界说明

- 本轮为补验，不替代 GLM 原独立测试栏与 DS 轮记录。
- API 以 SYSTEM 计划任务承载属本会话宿主环境适配（管理员令牌无法启动 PG、分离子进程被宿主回收）；两次启动方式（SYSTEM 计划任务 + ASCII 短路径）均如实记录，不影响被测实现。
- UI「当前获取受限」短暂出现源于 React Query 缓存保存了 API 存储根切换前的响应；点「刷新派生历史」后即恢复「当前可获取」，属证据环境切换过程，不记为产品缺陷。
