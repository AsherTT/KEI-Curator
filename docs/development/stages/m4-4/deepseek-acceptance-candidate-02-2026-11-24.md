# M4.4/candidate-02：焦点修复独立验收（DeepSeek）

2026-11-24，DeepSeek（deepseek-v4.1-flash，原生 DSH 会话 2cd723e7-41b9-42d6-b718-6724b16ccb6a）。

对象：**M4.4/candidate-02**，交接见 [codex-recheck-candidate-02-2026-11-24.md](codex-recheck-candidate-02-2026-11-24.md)。本会话未参与 M4.4 开发。

## 结论

**焦点修复通过；补充页面链路已覆盖。** 未发现阻断缺陷。

| 项 | 结果 |
|---|---|
| 候选身份（179 源 / 29 实现） | **passed**，相对 c01 仅 2 文件 |
| 焦点修复（三条路径） | **passed** |
| 前端工程（lint/单测/build/tsc） | **passed** |
| 后端与契约复用前提 | **成立**（逐字节相同） |
| 补充页面链路（恢复/无变化/固定输入/许可撤销） | **passed** |
| 双轴审查（本候选） | **passed** |

## 一、候选身份与增量

| 清单 | SHA-256 |
|---|---|
| implementation-manifest | 7106562f0a2158ecf53e260b9712376a08b844671e9408da2e8beae30c7e3f5c |
| source-manifest | b44ccc286eebba0dea860473dd3a06f2449b937f3a48f388f6260ff71bb9a023 |
| evidence-manifest | 5b4e4e99c18e4974e45f57ecb4cb9f431eb03ba5f6fc05148e9356d6d7ae130a |

成员：源 **179/179**、实现 **29/29** 与主工作区逐字节一致。

**相对 candidate-01 的差异（实算）**：仅两个文件——
- `frontend/src/features/subscriptions/SubscriptionWorkspace.tsx`
- `frontend/tests/browser/subscriptions.spec.ts`

与交接「仅改变工作台焦点和对应浏览器测试两个文件」一致。

## 二、复用前提核实

交接称「后端与生成契约摘要一致，沿用候选 01 的工程回归证据」。我逐文件核对，**所有后端实现与契约文件在 c01/c02 之间 SHA 相同**：

- 7 个 `backend/src/kei/**` 实现文件：SAME
- `backend/tests/test_acquisition_scheduler.py`：SAME
- `frontend/openapi.json`、`frontend/src/api/generated/schema.ts`：SAME

因此 c01 的 580 全量 / 106 定向 / 契约证据继续适用，本轮未重复跑。

## 三、焦点修复实测（DSH 插件，500×881 窄屏）

用 dsh-browser-cdp 实际驱动，覆盖交接点名的三条路径：

| 路径 | 实测结果 |
|---|---|
| 直达详情 → 返回列表 | 焦点落在**对应任务行按钮**（`isRow: true`） |
| 记录不在当前页 → 返回列表 | 焦点降级到**列表区域**（`aria-label=获取任务列表`、`tabIndex=-1`） |
| 详情 → Escape | 焦点回到**对应行按钮**，详情关闭 |

三条路径全部符合修复设计。截图 `01-focus-restored-row.png` 显示焦点环清晰落在行上。

**改动审读**：用 `data-record-id` + `previousSelection` ref 取代原 trigger-ref；关闭时按 `CSS.escape(id)` 找回行，找不到则聚焦列表 section；两个列表区都加了 `tabIndex={-1}` 使其可聚焦。`aria-pressed` 选择语义保留，无数据获取或路由行为变化。

## 四、前端工程

| 检查 | 结果 |
|---|---|
| lint | 71 文件 0 warning 0 error |
| 单测 | 15 passed |
| build | ok |
| tsc --noEmit | 无错误 |

## 五、补充页面链路（GPT 列出的未覆盖项）

| 项 | 实测 |
|---|---|
| 恢复计划 | PATCH 200，`enabled=true`；UI 按钮在「暂停计划/恢复计划」间正确切换 |
| 另建检查的无变化路径 | 新检查 201 → `outcome=unchanged` |
| 固定输入落地 | 申请 200 `queued` → 执行 `succeeded`，版本 `b00c62b1…` |
| M3 入口 | 跳转 `/portal/quality?asset=…&version=b00c62b1…`，页面显示「固定输入版本 v1 · BPE_2025_detailed_tables.xlsx · 原件已隔离 · 4.8 KiB」并可新建加工 |
| 许可撤销 | revoke 200 → 新检查 **403**「来源许可或资产归属不允许本次检查」→ restore 200 |
| 交付区 | 原件「暂无已发布」、派生包「暂无可获取」——零自动发布 |

## 六、双轴审查（对应本候选）

**Standards**：改动文件无 `any`、无 console.log、用 `CSS.escape` 防注入、关闭后清空 `previousSelection`、有降级路径、保留 aria 语义、两处列表区 `tabIndex={-1}`。

**Spec**：交接描述的缺陷是「直达获取详情时页面没有原列表按钮引用」；实现正是用记录 ID 找回行、缺失时聚焦列表区，与本候选声明一致。

## 七、未覆盖（如实）

- **坏批次与旧版真实下载**：需要先发布一个旧版本才有旧版可下载；本轮未做发布操作，故该项未覆盖。
- **HF/RF 真实上游**：沿用 M4.2b/M4.2c 已验收证据。
- **桌面 1440 截图**：本会话浏览器窗口锁定 500×881，桌面覆盖在重载后未生效，故本轮截图均为窄屏。candidate-01 的桌面 2562×1305 截图对未变化的布局仍有效。

## 八、收尾

| 项 | 实测 |
|---|---|
| fixture 8099 | 已停止、端口释放 |
| 55433 | 已停库、无 listener、postgres 进程 0 |
| 55432 | in production，未触碰 |
| HEAD / 暂存 | 未变 / 空 |

## 九、证据

| 内容 | 路径 |
|---|---|
| 证据根 | .tmp/m42b-c04-ds-20261118/m44-c02-acceptance/ |
| 焦点验证记录 | focus-verification.json |
| 补充链路记录 | extra-verification.json |
| 流程数据 | seed.json / extra.json |
| 截图 | shots/01–03*.png |
