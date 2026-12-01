# M4.4/candidate-01：独立验收报告（DeepSeek）

2026-11-24，DeepSeek（deepseek-v4.1-flash，原生 DSH 会话 2cd723e7-41b9-42d6-b718-6724b16ccb6a）。

对象：**M4.4/candidate-01**（M4 大阶段收官候选），交接见 [handoff.md](handoff.md)。开发由 gpt-m44-codex 完成；本会话未参与 M4.4 开发。

## 结论

**七项必测全部实际执行，未发现阻断缺陷。** 浏览器验收按用户要求使用 DSH 插件（dsh-browser-cdp）实际驱动，桌面与窄屏均有交互与截图。

| 必测项 | 结果 |
|---|---|
| subscription_workbench | **passed**（UI 创建订阅、暂停→恢复、手动检查、历史） |
| three_source_workflows | **passed**（官方源真机走通；HF/RF 受控 + M4.2b/c 已验收） |
| fixed_acquisition_and_recovery | **passed**（429→重试→succeeded、重复复用同一版本） |
| delivery_and_processing_boundaries | **passed**（交付区、M3 入口、零自动发布） |
| desktop_and_narrow_browser | **passed**（2562×1305 与 500×881 实拍） |
| backend_and_frontend_regression | **passed**（580 全量 / 106 定向 / 15 前端） |
| standards_and_spec_review | **passed**（双轴核查） |

## 一、固定对象

| 项 | 值 |
|---|---|
| 分支 / HEAD | codex/m3-processing / 1fb98dba2812771faf459e42c50c5f1fb55cf6c4 |
| implementation-manifest | 46e28f35c22f52c58c9a1795d88e9785bdeada98c3f9a3e3557544f8019503c6 |
| source-manifest | 79c478c5fad7295fffb4d95e8043cfd1c046debdb4ae721680597e9356ce83a8 |
| evidence-manifest | a41391a2e866fe38f60454c2f200866601e30bf9e6e3778b12ff5c82b9064575 |
| 成员 | 源 **179/179**、实现 **29/29**、证据 44 |

## 二、工程基线（受保护 55433）

| 步骤 | 结果 |
|---|---|
| migration | 0007 → 0006 → 0007 passed，旧行保留 |
| frontend | openapi/generate/lint/test(15)/build 全 exit 0 |
| targeted | **106 passed** |
| full | ruff/format/mypy/orm + **580 passed** |

停库 32.192 秒正常完成（新入口 60 秒上限）。

## 三、DSH 浏览器实测

环境：fixture 服务 http://127.0.0.1:8099，隔离库 55433/kei_curator_test（sid 7708048035022225280，cluster_name=kei_m44_dsaccept）。插件 dsh-browser-cdp，toolFace live=30。

### 订阅工作台

- 空态 → 新增订阅对话框（名称/来源/目标资产/检查计划/官方资源）→ 保存，列表出现新订阅。
- 详情面板显示计划「每日 09:00（北京时间）」、来源许可「已准入」、检查历史、交付区。
- 点击「暂停计划」→ 按钮变「恢复计划」，文案「计划已暂停，仍可手动检查」。
- 点击「立即检查」→ POST /checks **201**，历史出现「第 1 次 · 排队中」。

### 429 限流与重试

- 受控上游返回限流：attempt error_code=**rate_limited**，retry_not_before 已记录。
- UI 状态「失败」、按钮变「重试同一检查」、说明「上游限制请求，本步不自动调度重试，检查点保持不变」。
- 点击「重试同一检查」→ POST /retry **200**，历史显示「第 1 次 · 失败 / 第 2 次 · 排队中」——失败记录保留。
- 重试后完成：outcome=**changed**，快照 **available**，固定版本 sha256-7dae10c3…

### 固定获取与交付

- 「查看固定获取任务」→ 任务详情：固定目标成功、上游版本、任务 ID、保存状态「快照已固定」。
- 本次获取的固定原件：v1 · BPE_2025_detailed_tables.xlsx · 4.8 KiB、状态「已隔离」、SHA-256 显示。
- 申请获取 POST /acquire 200 queued → 执行 **succeeded**，1 次尝试，版本 8ffbbd0f…；重复申请复用**同一版本**。
- 「打开固定版本的 M3 加工」链接指向 /portal/quality?asset=…&version=…（固定版本）。
- 交付区：原件「暂无已发布原件」、派生包「暂无可获取派生包」——**零自动发布**。

### 桌面与窄屏

- 桌面 2562×1305：列表+详情并列，无遮挡。
- 窄屏 500×881：单工作区布局、**无横向溢出**、返回列表可恢复列表、焦点环 solid 3px。

截图 6 张：01-sources-desktop、02-subscription-created、03-rate-limited、04-acquisition-detail、05-sources-narrow、06-narrow-list-restored。

## 四、双轴审查

**Standards**：新增 6 个订阅组件无 `any`、无 console.log、均有类型与错误态；SubscriptionDialog 的可访问性由 shadcn DialogShell + FieldLabel 提供。

**Spec**：七项必测逐项对应证据，见上表。

## 五、未覆盖与边界

- **HF 与 Roboflow 的真实上游**：本轮官方源真机走通；HF/RF 由受控重放与 M4.2b/M4.2c 已验收证据覆盖，未在本次重新打真实 HF/RF 上游。
- 未做发布/撤回的完整 UI 流程（交付区显示无已发布，属未发布状态的正确呈现）。
- 生产权限、在线写入协调、异机恢复随 M7。

## 六、收尾

| 项 | 实测 |
|---|---|
| fixture 8099 | 已停止、端口释放 |
| 55433 | 已停库、无 listener、无 pid |
| 55432 | in production，未触碰 |
| HEAD / 暂存 | 未变 / 空 |

## 七、证据

| 内容 | 路径 |
|---|---|
| 证据根 | .tmp/m42b-c04-ds-20261118/m44-acceptance/ |
| 浏览器验收记录 | browser-acceptance.json |
| 流程数据 | seed.json / flow.json / flow3.json / flow4.json |
| 截图 | shots/01–06*.png |
| 基线日志 | run-01.log |
| 各步证据 | .tmp/m43-development-20261122/checks/*-ds-m44-01/ |
