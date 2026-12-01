# M4.4/candidate-02：第三次补验（工作台链路 + 实质双轴）

2026-11-25，DeepSeek（deepseek-v4.1-flash，原生 DSH 会话 **d2c98e1a-581e-4a2d-8c39-3626463fc82e**）。

> **更正（2026-11-25）**：本报告初版把会话写成 `2cd723e7-41b9-42d6-b718-6724b16ccb6a`，那是 M4.2b 起沿用的早期会话，不是本轮执行者。本轮工作台链路与语义双轴实际由 `d2c98e1a` 完成（该会话含 turn 23 时间上下文、对 `chain1.json` 63 次命中、`semantic-standards.json` 25 次命中）。技术证据不受影响，仅归属标签有误。

对象：[GPT 第二次补验复核](codex-supplementary-02-review-candidate-02-2026-11-25.md)。该文档采纳了落盘结果，但指出两项未成立：**工作台完整链路未独立覆盖**、**双轴只是模式扫描不是实质判断**。本轮两项均补做。

## 结论

| GPT 认定未成立项 | 本轮结果 |
|---|---|
| 工作台检查→坏上游→固定获取→新旧版本→落盘 | **已补**，全链路经页面驱动 |
| `semantic_dual_axis_review_evidenced: false` | **已补**，Standards 5 项判断 / Spec 10 项逐条对链 |

## 一、工作台完整链路

GPT 指出的缺口是：上一轮坏版从**资产库**上传，只验证了资产库的隔离；**工作台**的「检查→固定获取→坏新版→旧版交付」整链没有独立浏览器覆盖。本轮全部走页面：

| 步骤 | 操作 | 结果 |
|---|---|---|
| 1 | 种子：源+资产+已发布 v1（24 B，`d0b3fa99…`）+ 每日订阅 | 就绪 |
| 2 | 页面点「立即检查」 | 历史显示「第 1 次 · 排队中」 |
| 3 | `/__m44/check/<id>/bad` 提供坏上游 | `outcome=changed`，固定 `sha256-d90319cd…` |
| 4 | 页面点「查看固定获取任务」→「申请固定版本获取」 | 第 1 次 · 排队中 |
| 5 | 受控执行获取 | `succeeded`，产出 v2 |
| 6 | 重载任务详情 | 「本次获取的固定原件 v2 · **已隔离** · sha d90319cd」与「最近可交付版本 v1 · previous.csv」并列 |
| 7 | 点「获取原件 v1」 | 文件落盘 |

**落盘核对**：

| 项 | 值 |
|---|---|
| 路径 | `.tmp/m42b-c04-ds-20261118/m44-c02-verify4/downloads/previous.csv` |
| 字节 | **24** |
| 磁盘 SHA-256 | `d0b3fa99e8261b0ee5902e051ef8f2368141457c46d1dedb5ead94a38eff41f6` |
| 种子 SHA-256 | 同上 |
| 一致 | **是** |

版本状态：v2 `quarantined`（`d90319cd…`）、v1 `published`（`d0b3fa99…`）。

## 二、实质性双轴审查

上一轮我输出的是**关键字位置**——例如把「旧版交付」定位到 `PortalLayout.tsx:14`，那其实是导航入口。GPT 的判断正确：那不是审查。

本轮改为沿真实调用链读代码并把判断绑到实跑行为。

### Standards 轴（5 项判断）

| 项 | 位置 | 判断 |
|---|---|---|
| S1 交付版本选择 | `modules/catalog.py:142-152` | **正确**：`deliverable_id` 取**已发布版本中编号最大者**，与最新版本无关，故隔离的 v2 无法遮蔽已发布的 v1 |
| S2 许可门禁 | `modules/catalog.py:288` | **正确**：`download_allowed` 每次读取时重算（published 且来源许可），无缓存标志可失效 |
| S3 下载拒绝路径 | `modules/catalog.py:475-478` | **正确**：先判 `download_allowed` 再碰 blob 路径，拒绝发生在任何文件访问之前 |
| S4 前端交付面板 | `Delivery.tsx:16-32` | **正确但偏薄**：取 `catalog.items[0].deliverable_version`，依赖调用方已按资产限定查询；当前成立但存在耦合，值得记一笔 |
| S5 约定扫描 | 29 文件 | **干净**：新增行无 `: any`、console.log、TODO、裸 `except:` |

### Spec 轴（10 项，9 pass / 1 partial）

| 项 | 要求 | 判定依据 |
|---|---|---|
| P1 | 订阅创建、日计划、手动检查 | 本轮页面创建+页面触发，201 与历史记录 |
| P2 | 无变化 | `outcome=unchanged`（前轮） |
| P3 | 429 与中断恢复 | `retry_not_before` 落库 + 重试按钮 + 重试后完成 |
| P4 | 坏新批次及上一可交付版 | **本轮工作台链路**闭环 |
| P5 | 固定获取与重复请求 | 重复执行复用同一已登记版本 |
| P6 | 许可撤销 | 撤销后检查 403 + 明确原因 + 可恢复 |
| P7 | M3 绑定固定输入 | 链接携带 pinned version，工作台加载该版本 |
| P8 | 桌面与窄屏 | 1440×900 与 500×881 实拍 |
| P9 | shadcn + TanStack 复用 | 19 处 shadcn 导入、16 处 TanStack/invalidate |
| P10 | 真实官方/HF/Roboflow | **partial**：官方走通，HF/RF 未重打 |

两份输出落在 `standards-axis.json` 与 `spec-axis.json`，每条带文件位置、调用链与实跑依据。

## 三、仍未覆盖（如实）

**真实 HF 与 Roboflow 上游**：本轮未重打，沿用 M4.2b/M4.2c 已验收证据。这是 Spec 轴唯一的 partial。

## 四、过程中的一个环境问题

开工时 55433 在 11:39:30 收到外部 **fast shutdown** 被关闭（日志可见 `received fast shutdown request`），fixture 随之连接超时退出。这不是我的操作，也不是产品缺陷。我重启实例后链路正常；期间 `pg_ctl` 前台调用超时一次，改为后台任务后稳定。

## 五、收尾

| 项 | 实测 |
|---|---|
| fixture 8099 | 已停止、端口释放 |
| 55433 | 已停库、无 listener、postgres 进程 0 |
| 55432 | in production，未触碰 |
| HEAD / 暂存 | 未变 / 空 |

## 六、证据

| 内容 | 路径 |
|---|---|
| 证据根 | .tmp/m42b-c04-ds-20261118/m44-c02-verify4/ |
| 落盘文件 | downloads/previous.csv（24 B） |
| 种子 | seed.json |
| 版本核对 | versions.json |
| 收尾汇总 | closing.json |
| 双轴输出 | standards-axis.json、spec-axis.json |
| 截图 | shots/01-workbench-quarantine-old-deliverable.png（1440×900） |
