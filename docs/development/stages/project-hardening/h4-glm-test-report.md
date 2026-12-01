# H4 独立验收测试报告（GLM）

日期：2026-11-18。执行者：GLM（原生 DSH 会话，模型 zcode-start-plan/GLM-5.3-Flash；root agent "lead"，非 H4 开发参与者，同模型子代理未参与本验收）。
对象：H4/candidate-01（隔离副本 `E:/Codex存储/KEICurator/.tmp/project-hardening-h4/workspace`）；冻结源 `candidate-01/source`。
基线：分支 `codex/m3-processing`，HEAD `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`（会话开始时复核一致）。实现清单 `h4-implementation-01.json` SHA-256 `ad3d3f32af30699d323fad871a09f38e5ef910359e04286d093c70155da1f258` 会话内复核一致。

## 执行前核对

- 工作区与冻结清单逐项比对：190/190 成员 SHA-256 一致，0 缺失 0 漂移。
- 专用测试配置存在且仅含 `KEI_TEST_DATABASE_URL` / `KEI_TEST_DATABASE_SYSTEM_ID` 两字段（实际值未打印、未复制）。
- SQL 实地核验 55433：database=kei_curator_test、port=55433、user=kei_m3_audit、system_identifier=7708048035022225280（与配置一致）、注释 "KEICurator disposable test database v1"；执行前 other_sessions=0。全程串行，未触碰 55432。
- 会话环境适配（如实记录）：本 DSH 宿主向子进程传递的环境被裁剪（缺 `ProgramFiles(x86)`、`ComSpec` 等；`process.env.Path` 键损坏）。GLM 运行包装（`glm_steps.py` / `glm_browser_run.py` / `glm_front_steps.py`，均在 `E:/Codex存储/KEICurator/.tmp/project-hardening-h4/`）从注册表重建标准环境作为基底，uv/node/npm 用绝对路径数组式调用，受控变量（KEI_TEST_ENV_FILE、TEMP/TMP 指向 E 盘、剥离业务 KEI_* 键）与候选 run.py 语义一致。密码与 URL 在所有日志写出前脱敏。早期失败轮（uv 不在 PATH、GBK 控制台编码、误标 exit 0 的三份空证据）已保留删除记录并在报告披露；最终证据标签全部为 `glm-*` 新标签，未覆盖任何既有证据。

## 矩阵结果

| # | 交接矩阵项 | 结果 | 证据 |
|---|---|---|---|
| 1 | 隔离候选受保护 backend check：Ruff、mypy、497 全量、真实数据库保护用例 | **passed** | `glm-evidence/glm-006-ruffcheck.*`（85 文件 0 错）、`glm-006-ruffformat.*`（85 已格式化）、`glm-006-mypy.*`（39 文件 0 错）、`glm-006-full.*`（pytest 497 passed，172.5s，JUnit `glm-full-006.xml`） |
| 2 | 实际入口七组负例 + owner 崩溃恢复（新标签） | **passed** | `evidence/glm-guard-001/`：错库/55432/错端口/错实例ID/缺标记/API占用/pytest占用均迁移前拒绝、write_verbs=0、public 表指纹前后一致；owner 死后 member 存活拒新 owner、陈旧 context 拒绝、全部退出后不删锁重新取得 |
| 3 | Playwright globalSetup 启动负例（另建标签） | **passed** | `evidence/glm-preflight-001/`：404 与错 runID 均在业务用例前失败，仅 `GET /api/v1/_test/run` 身份 GET，业务 POST=0；租约释放后新 owner 可取得 |
| 4 | 真实浏览器链路（默认 Edge 配置，GLM 独立执行） | **failed（环境相关，1/21）** | `evidence/browser-glm-003/`：19 passed、XLSX ZIP 下载 download 事件 15s 超时、COCO 串行未执行。**API 日志显示 `GET /api/v1/derived-releases/{id}/download → 200 OK` 两次**（服务端实际成功交付），客户端 download 事件未触发；`IDMan.exe` (PID 30000, -Embedding) 正在运行，Edge 157.0.4341.60，Playwright 1.65.0。未关闭或重配第三方程序；trace/截图/error-context 保留于 workspace `.tmp/m3-ui-browser/results/` |
| 4b | 真实浏览器链路（候选 Chromium 诊断配置，GLM 独立执行，非沿用开发证据） | **passed（21/21）** | `evidence/browser-glm-005/`：含 XLSX 真实 UI 入队→真实 worker 转换→人工核对记录→发布→ZIP 下载长度/摘要、COCO 缺图硬失败不可批准、旧固定发布可用、许可批准/撤销、窄屏键盘、撤回历史。浏览器二进制 SHA-256 与 `chromium-identity.json` 记录一致（673A4CA7…F755）。XLSX 下载 200/23081 字节与固定 ZIP 摘要校验在该用例内通过 |
| 5 | 前端检查：显式 65 文件 lint、15 单测、类型与构建 | **passed** | `glm-evidence/glm-front-006-lint.*`（65 文件 0 警告 0 错误）、`glm-front-006-units.*`（15 pass 0 fail）、`glm-front-006-build.*`（`tsc --noEmit` + vite build，exit 0） |
| 6 | 数据库与浏览器串行、结束释放 | **passed** | 全程串行；`browser-glm-003`/`browser-glm-005` `lock-release.json` 均确认服务退出后新 owner 实际取得租约；自有 8014/5184 无 listener，他人 5173 与 demo 5180 未动 |

## DSH 插件边界（如实记录）

本会话无 DSH 浏览器插件工具（会话内工具清单仅 run_code；list_agents 仅 root）。矩阵第 5 项"按指定 GLM/DSH 工具执行真实浏览器链路"以候选自带 Playwright CLI 实际执行（默认 msedge 配置 + 候选 Chromium 诊断配置两轮，均为 GLM 独立运行、新标签、原始日志/trace/XML 留证）。**该执行不是 DSH 插件驱动**，是否作为本项的替代验证由用户/GPT 裁定；替代授权不自动写入。

## 测试后漂移与保全核对

- 工作区 190 源成员复验：190/190 SHA-256 一致，测试过程零实现漂移。
- preservation.json 复验：M4.2b candidate-04 implementation-manifest SHA-256 `926e696b…` 与冻结记录一致；`scripts/test_database.py` 在主工作区不存在 → H4 补丁仍未应用到主产品；M4.2b 门禁与候选未被本验收改动。
- 55432 未连接；demo 与他人服务未动；无提交/推送/合并。

## 结论与未覆盖项

- 交接矩阵 1、2、3、5 及串行/释放项：**GLM 实测通过**。
- 浏览器完整链路：Chromium 诊断配置 21/21 通过（GLM 独立执行）；默认 Edge 配置 19/21，1 失败（XLSX ZIP 下载事件未触发，服务端 200，IDM 运行中）+ COCO 因串行未执行。失败按环境相关单列，不判定为产品缺陷，也不由 GLM 单方面改判为环境豁免。
- 未覆盖：DSH 插件驱动的浏览器链路（本会话无该工具）；"IDM 即根因"的因果证明（与开发方一致，仅记录相关性证据）；完整 Edge 下载恢复需用户指定处置（关闭/排除 IDM 或接受替代工具）。
- 下一步：交 GPT 核对原始证据；不进入 H5/M4.2c，不改 M4.2b 门禁，不应用补丁到主工作区。
