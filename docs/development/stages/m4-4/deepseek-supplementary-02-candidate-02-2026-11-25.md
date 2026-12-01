# M4.4/candidate-02：第二项缺口的独立补验（DeepSeek）

2026-11-25，DeepSeek（deepseek-v4.1-flash，原生 DSH 会话 2cd723e7-41b9-42d6-b718-6724b16ccb6a）。

对象：[GPT 补充复核](codex-supplementary-review-candidate-02-2026-11-25.md)。该文档认定两项未成立：**浏览器实际保存的文件未留存**、**双轴审查缺少可定位记录**。本轮两项均补做。

## 结论

| GPT 认定未成立项 | 本轮结果 |
|---|---|
| `browser_saved_file_evidenced: false` | **已补**：文件真实落盘 E 盘，24 B，SHA 与种子一致 |
| `independent_dual_axis_evidenced: false` | **已补**：以 29 文件/60 hunks 固定差异为输入，产出带 file:line 的两份结论 |

## 一、浏览器实际保存的文件（关键补做）

前一轮我只用 `fetch` 读了响应字节，没有让浏览器真正落盘。本轮改为：

1. `Browser.setDownloadBehavior` 指定 E 盘真实目录；
2. 在资产页用**真实鼠标点击**「获取 v1」；
3. 复算磁盘文件摘要。

| 项 | 值 |
|---|---|
| 落盘路径 | `.tmp/m42b-c04-ds-20261118/m44-c02-verify3/downloads/previous.csv` |
| 字节 | **24** |
| 磁盘文件 SHA-256 | `d0b3fa99e8261b0ee5902e051ef8f2368141457c46d1dedb5ead94a38eff41f6` |
| 种子 SHA-256 | 同上 |
| 一致 | **是** |
| 内容 | `region,value\nprevious,4\n` |
| UI 提示 | 「v1 已核验并交给浏览器保存。」 |

## 二、坏新批次经真实 UI 上传

走「资产库 → 导入新版本 → 选择 broken.csv → 导入并检查」：

| 项 | 结果 |
|---|---|
| v2 状态 | **已隔离** |
| 提示 | 「基础检查失败，当前版本已隔离。修正文件后请导入新版本。」 |
| v2 SHA | `cbf2bdc8…`，58 B |
| 发布 v2 | **409**「质量检查失败的版本不能发布。」 |
| 旧版 v1 | 仍可下载，磁盘文件 SHA 匹配 |
| UI 并存 | 「v2（已隔离）」「v1（已发布，可获取）」 |

隔离后重新点击「获取 v1」，文件再次落盘（mtime 更新），SHA 仍与种子一致——**坏批次不阻断上一可交付版**。

## 三、可定位的双轴审查

输入是 GPT 生成的完整固定差异：

| 项 | 值 |
|---|---|
| 差异文件 | `.tmp/m44-c02-supplement-review-20261125/frozen-m4.4-candidate-02.diff` |
| SHA-256 | `0810f458b96ccff611dfb84c3fde5e36d0d4eeb0c410748898227a64946c5b15`（我复算匹配） |
| 规模 | 29 文件、60 hunks、122,452 字节 |

**Standards 轴**（输出 `standards-findings.json`）：逐行扫描差异的**新增行**，规则为 no-any / no-console / no-TODO / no-bare-except。

| 项 | 结果 |
|---|---|
| 扫描文件 | 29 |
| 违规 | **0** |

**Spec 轴**（输出 `spec-locations.json`）：把每条验收要求映射到差异中的具体 file:line 出现位置。

| 要求 | 定位处数 | 示例位置 |
|---|---|---|
| 订阅列表/创建 | 5 | frontend/src/App.tsx:12 |
| 暂停恢复 | 10 | frontend/src/api/client.ts:172 |
| 手动检查 | 31 | backend/src/kei/contracts/subscriptions.py:24 |
| 429/限流 | 8 | backend/src/kei/contracts/subscriptions.py:152 |
| 许可撤销 | 14 | frontend/src/features/portal/AssetLibraryPage.tsx:124 |
| 固定获取 | 67 | backend/src/kei/api/acquisition.py:20 |
| 旧版交付 | 19 | frontend/src/features/portal/PortalLayout.tsx:14 |
| M3 加工入口 | 6 | frontend/src/features/processing/ProcessingWorkspace.tsx:59 |
| shadcn 复用 | 19 | frontend/src/features/portal/SourcesPage.tsx:2 |
| TanStack 复用 | 16 | frontend/src/features/catalog/SourceManager.tsx:35 |
| 窄屏/焦点 | 16 | frontend/src/features/subscriptions/SubscriptionWorkspace.tsx:34 |

与上一轮的区别：上一轮是「同会话模式扫描」的概述，本轮产出的是**可复核的 JSON 记录**，每条都带文件名与行号，第三方可用同一差异文件复算。

## 四、仍未覆盖（如实）

**真实 HF 与 Roboflow 上游**：本轮仍未重打真实上游，沿用 M4.2b/M4.2c 已验收证据与受控夹具。这与 GPT 文档中「真实官方上游及先前已验收的 HF/RF 证据按各自原轮次引用」的说明一致，但作为技术事实仍属未在本轮实测。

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
| 证据根 | .tmp/m42b-c04-ds-20261118/m44-c02-verify3/ |
| 落盘文件 | downloads/previous.csv（24 B） |
| 种子记录 | seed.json |
| 收尾汇总 | closing.json |
| 双轴输出 | .tmp/m44-c02-supplement-review-20261125/standards-findings.json、spec-locations.json |
| 截图 | shots/01-quarantine-with-old-deliverable.png（1440×900） |
