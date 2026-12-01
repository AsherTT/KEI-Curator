# H4 candidate-03：GPT 指定三项补验（DeepSeek）

2026-11-19，DeepSeek（`deepseek-v4.1-flash`，本 DSH 会话）。对象：**H4/candidate-03**。补验依据 [h4-codex-review-04.md](h4-codex-review-04.md) 的「GLM 指定补验」三项，交接见 [h4-incremental-handoff-03.md](h4-incremental-handoff-03.md)。

**资格说明**：candidate-03 的开发与自检由 GPT-6.2-Sol 执行；GLM 已就其完成独立测试。本会话未参与 H4 任何开发，亦未参与前述 GLM 报告。按 [角色规则](../../../collaboration/roles-and-workflow.md#glm--deepseek-的-dsh-浏览器测试)，本轮按用户指定承担补齐实测，**不替代 GLM 已提交的独立测试栏**。

## 结论

**三项补验全部通过**，未发现需修改 H4 产品代码的缺陷。

| 补验项 | 结果 |
|---|---|
| 1. 同一 COCO 资产导入并发布 v1 `coco-truth.zip` | **passed** |
| 2. 同资产 v2 `coco-missing-image.zip` 缺图 → 禁批/驳回/发布禁用（桌面+窄屏） | **passed** |
| 3. v2 为当前任务时，从同资产历史原生下载 v1 ZIP 并对照 manifest | **passed** |

## 一、固定对象与前置

| 项 | 值 |
|---|---|
| 分支 / HEAD | `codex/m3-processing` / `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`（前后未变） |
| 冻结源 | `.tmp/project-hardening-h4/candidate-03/source`，192/192 匹配，清单 `ddcca401…` |
| 实现清单 | 21 成员，`1cea4747…`；运行副本与冻结源各 21/21 匹配 |
| 开发证据 | 62 成员，`9eb7396a…` |
| 数据库 | `127.0.0.1:55433/kei_curator_test`，`kei_m3_audit`，`system_identifier=7708048035022225280`，注释 `KEICurator disposable test database v1` |

**PG 离线恢复**：实例启动前先用 `pg_controldata` 从磁盘只读核实系统标识符为 `7708048035022225280`、状态「关闭」，再以 `-h 127.0.0.1 -p 55433` 启动。启动后 psql 只读核对数据库名、端口、实例 ID 与用途标记，并确认其他会话数为 **0**。55432 全程未连接。

## 二、正式入口与增量红/绿

**正式入口** `pwsh -NoProfile -File ./scripts/backend.ps1 check` → **exit 0**：`All checks passed!` / `87 files already formatted` / `Success: no issues found in 39 source files` / **516 passed in 187.82s**，0 failed 0 error。

**红/绿换文件**（旧实现 + 新回归测试，事后换回并核验）：

| 用例 | 红相（旧实现） | 绿相（c03） |
|---|---|---|
| HF 看门狗 `watchdog_interruption[resolve/check/fetch]` | **3 failed**（`upstream_unavailable`） | **3 passed** |
| Windows CAS `resolved_blob_path`（6 参数化） | **3 failed / 3 passed** | **6 passed** |

红相失败点与交接描述一致：HF 为错误码归因错误；CAS 为 `\?\E:\…` 延长前缀被判越界（`原件路径超出存储范围`）。换回后 21/21 实现与清单逐字节一致。

## 三、补验 1：v1 固定发布

| 项 | 值 |
|---|---|
| 资产（本轮共用） | `480538b2-014b-4df0-b945-bb3802d44ff5` |
| v1 输入版本 | `200e8a09-ee79-4822-b407-c2fe29d40261` |
| v1 样本 | `coco-truth.zip`，1,825 字节，SHA `b4842c3d…`（与 m3-4 `truth.json` 一致） |
| 加工运行 | `1c6c8193-e163-4095-be77-c13e1dd974af`，`detection-package@1` |
| 自动门禁 | `passed`，4 项人工核对 |
| 人工决定 | `95331310-f2f2-4aa2-b08e-9dffdc128b32`（approved，核对人「DeepSeek 补验测试者」） |
| 发布 | `57bea2a8-52be-41b0-b16d-d86c03db0c0c`，9.3 KiB |
| ZIP SHA-256 | `1e5232daf96a97148f937ae18d4afe9da5a5edcb0c8dc9e58141abd9cc34d2b5` |
| Manifest SHA-256 | `80c9cbe88034d0c21c97988b0713147dbe6fb46464fea7162662dd57979196a3` |

全部经 UI 操作完成：选中资产 → 新建加工 → 勾选 4 项 → 填写核对人/范围/说明 → 「通过全部必需项」→ 「核对发布清单」→ 「确认发布派生结果」。

## 四、补验 2：v2 缺图禁批与驳回

| 项 | 值 |
|---|---|
| v2 输入版本 | `2aa5bfef-9798-4d04-9f19-c66bb584bb75`（同一资产） |
| v2 样本 | `coco-missing-image.zip`，1,243 字节，SHA `ab4282b1…` |
| 加工运行 | `699f0735-e4d6-4706-9b0c-533c59523aad` |
| worker | exit 0，`succeeded`（解析完成） |
| 自动门禁 | **`blocked`** |
| Blockers | ① 标注硬质量失败、评估缺失或检查记录截断。② 标注含硬错误或未知问题，不能人工覆盖。③ 标注问题计数与记录不一致。 |
| 缺图定位 | `image.missing`「引用图片不存在。」— split `train` · 图片 `images/train/scene.png` · 文件 `annotations/train.json` · 指针 `/images/0` |

**UI 实测**（`dsh-browser-cdp`，桌面 1264×805 与窄屏 500×881）：

- 「自动发布门禁 · 阻断」与三条 blocker 原文可见。
- 「通过全部必需项」**disabled**；「核对发布清单」**disabled**。
- 实际点击「驳回本次范围」→ 人工核对历史记录「第 1 次 · 驳回 · DeepSeek 补验测试者」，发布仍禁用。
- 窄屏下控件自适应、无横向溢出，驳回状态与阻断提示均可读。

截图：`shots/01-coco-v2-blocked-desktop.png`、`02-coco-v2-rejected-desktop.png`、`03-coco-v2-narrow.png`、`04-coco-v2-narrow-review.png`、`05-coco-v2-narrow-blocked.png`。

## 五、补验 3：v2 当前时下载 v1 固定包

**前置**：当前任务为 v2 的 `699f0735…`（blocked），v1 发布 `57bea2a8…` 仍显示「当前可获取」，按钮可用。

**原生下载**：点击「获取派生包」触发浏览器原生下载，文件名 `derived-57bea2a8-52be-41b0-b16d-d86c03db0c0c.zip`。

| 核对项 | 结果 |
|---|---|
| 字节 | 9,574 |
| SHA-256 | `1e5232da…`，与发布记录**一致** |
| Manifest SHA-256 | `80c9cbe8…`，与发布记录一致 |
| 成员摘要 | `annotation-quality.json` 8e2f6471…(701B)、`detection-dataset.json` f0a77d4b…(4,868B)，**均与 manifest 匹配** |
| manifest `asset_id` | `480538b2…`，与共用资产**一致** |
| manifest `version_id` | `200e8a09…`（**v1**），与当前 v2 `2aa5bfef…` **明确不同** |
| manifest `input_sha256` | `b4842c3d…`（v1 原件），非 v2 的 `ab4282b1…` |
| manifest `run_id` | `1c6c8193…`（v1 运行），与 v2 的 `699f0735…` 不同 |

即：v2 阻断不替代 v1 旧发布，且下载的确为 v1 的固定字节。

## 六、IDM 复现（环境问题，非产品缺陷）

补验 3 首次点击时报「文件响应与固定记录不一致，已停止获取。」。排查发现 **IDM 的 `EnableDriver` 已自行重置为 1，且 `IDMan.exe` 又在运行**——与 2026-11-18 已定位的 `IDMWFP` 内核驱动拦截一致。

| 状态 | 浏览器 fetch 结果 |
|---|---|
| 处理前 | **204**，空 body |
| 停止 `IDMan` + `sc stop IDMWFP` + 重启浏览器后 | **200**，`PK` 开头，9,008 字节（该次探测） |

随后原生下载即成功。**这再次证明 204/空响应来自 IDM 驱动层，而非候选代码**；也说明该开关会被 IDM 自行恢复，后续轮次需重新检查。

## 七、收尾

- 停止自有 8014/5184 服务，两端口无 listener。
- 停止后查询：`pg_stat_activity` 中 `kei-test%` 会话 **0**，advisory 锁 **0**；随后实际取得**新租约**（`0a2b26e9…`）。
- 测试实例按既有方式停回离线（`pg_ctl -m fast stop`，postgres 进程数 0），55432 未触碰。
- 全部测试结束后 21/21 实现、192/192 源零漂移；HEAD 未变、暂存为空。

## 八、未覆盖

- 未重跑 candidate-01/02 已完成且实现未变的入口守卫、崩溃恢复与前端静态检查（按交接复用依据）。
- 未复验 55432；未改动 demo 与 H3 证据。
- 本轮为**补验**，不覆盖 GLM 原报告的独立测试结论。

## 九、证据位置

| 内容 | 路径 |
|---|---|
| 证据根 | `.tmp/m42b-c04-ds-20261118/h4-c03-independent/` |
| 正式入口日志 | `check-01.log`（516 passed） |
| 红/绿 JUnit | `red-both.xml`、`green-both.xml`、`red-swap-record.json` |
| 补验 1/2/3 记录 | `supp1-setup.json`、`supp1-run.json`、`supp2-setup.json`、`supp2-run.json`、`supplement-record.json` |
| v1 ZIP 与解包 | `downloads/v1-from-history.zip`、`unzip-v1/` |
| 收尾 | `teardown.json` |
| 截图 | `shots/01–05*.png` |
