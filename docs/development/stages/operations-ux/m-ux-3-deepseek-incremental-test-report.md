# M-UX.3 DeepSeek 独立补测增量报告

## 身份、授权与对象

- **实际执行模型：`trae/deepseek-v4.1-flash`**；源会话 `session-ccab1c7a-7601-4da7-bbf3-20680d660dfb`；请求 `9ce70b1e-fcd1-50d1-802a-d6cea56154bc`
- 替代授权：用户原生答复「授权 DeepSeek 独立补测 M-UX.3」（`.tmp/ops-ux-03/supplement-deepseek/user-authorization-native.json`），GLM 第 14/15 轮记录为 blocked，原报告与回执保留原字节
- 候选：`M-UX.3/candidate-01`，manifest SHA `0efa45b195354fec9981893d0cfc8ed8634369e133e7beb55b7a87a994aa4839` **MATCH**，183 成员；**零漂移 183/183（补测前后）**
- 协作检查：`./scripts/collaboration.ps1 check` exit 0（`passed revision=164`）
- 构建：复用等字节 `.tmp/ops-ux-03/web-d`（`KEI_MUX3_WEB`）
- 依据：原 Spec、`m-ux-3-handoff-01.md`、`supplement-deepseek/scope.md`（SHA `e7c68454…b474e`）、`m-ux-3-codex-review-01.md`

## 五项结果

### 1. layout — **passed（含一项已复现的可达性缺陷）**

| 视口 | 起始页高 | 右栏可视/内容 | 「填写核对记录」首屏 | 滚动后 |
| --- | --- | --- | --- | --- |
| 2560×1304 | 1590 | 872 / 2093 | 不可见（bottom 1297+35 > 1304） | 可见 |
| 1600×900 | 1186 | 468 / 2151 | **被裁 29 px** | 滚 286 px 后完全可见 |
| 1440×900 | 1153 | 468 / 2151 | **被裁 12 px** | 滚 253 px 后完全可见 |

- **独立复现了 GPT 复核所述 1600×900 首屏按钮仅露上缘（裁切 29 px）**，并补充 1440×900 同样裁切 12 px；滚入后两尺寸按钮均完全可见（`ds3-fillbtn-1600.png`、`ds3-fillbtn-1440.png`）。
- 三视口均无整页横向溢出；左右并排、右栏独立滚动（`ds3-layout-{2560,1600,1440}-start/last.png`）。
- 弹窗入口三视口：对话框高 805/805/1174，右栏 468/468/872，无横向溢出，**弹窗内「填写核对记录」按钮均可见**（`ds3-modal-{2560,1600,1440}.png`）。
- 展开 6 组 details（共 25 组）后页高 1153→1391、右栏 2151→2589，两栏同步增长（`ds3-longrange-history.png`）。

### 2. responsive — **passed**

| 视口 | 整页横向溢出 | 表格容器自身横滚 |
| --- | --- | --- |
| 375×812 | 无（375=375） | 有：870 vs 311（`overflow-x:auto`） |
| 720×450（200% 等效） | 无（705=705） | 有：870 vs 605 |
| 1440×470（低高度） | 无 | 该态无横滚容器 |

- 375/720 自动切「证据 / 核对项」单列切换；键盘可聚焦 17 个「定位结构化证据」按钮（`document.activeElement` 为 BUTTON）。截图 `ds3-resp-375x812.png`、`ds3-resp-720x450.png`、`ds3-resp-1440x470.png`。

### 3. draft — **passed（同页真实交互）**

按纠正要求，**单次打开页面**后完成真实交互，未用 goto 重载：

1. 打开「填写核对记录」→ 填核对人「DS 同页真实交互」、核对位置与范围「Semantics!A13:A17 同页草稿范围」、核对说明「同页真实交互说明，用于验证续填」
2. 点「返回对照」→ 切「问题与定位」→ 回「核对与发布」→ **重开编辑器：三项值完整保留**
3. 打开外层「在弹窗中核对」→ 点「关闭」（aria-label=关闭）→ 重开：页面入口草稿仍在

弹窗内编辑器同样验证：填写 → 返回对照 → 切页签 → 重开编辑器，值完整保留。截图 `ds3b-draft-samepage.png`、`ds3b-draft-modal.png`、`ds3-draft-close-reopen.png`。

**边界说明**：草稿为会话内状态，**整页刷新会清空**（`reopenSameAttempt` 全空）——符合 Spec「草稿以尝试与证据摘要隔离」的会话内语义，非缺陷，但需在产品说明中明示。跨尝试摘要隔离由 `check-browser.cjs` 分支覆盖（见第 5 项）。

### 4. evidence — **passed**

| 样本 | 读取核对证据 | 定位节点 | 门禁 |
| --- | --- | --- | --- |
| XLSX（17 项） | OK | 工作表：Semantics · 单元格 A13/A14/A15… | 自动检查通过 |
| PDF（4 项） | OK | docling-document.json 10.9 KiB | 自动检查通过 |
| COCO（4 项） | OK | annotation-quality.json / detection-dataset.json | 自动检查通过 |
| YOLO（4 项） | OK | 同上 | 自动检查通过 |
| 缺图 COCO（5 项） | OK | **`image.missing`** JSON 节点 + 数据分组 train · `images/train/scene.png` | **自动检查阻断 / 阻断发布 / 发布已阻断** |

受控分支（实际注入方式已记录）：

- **许可撤销**：PATCH 测试来源 `approved_for_use=false`（HTTP 200）→ 页面显示「来源许可尚未确认或已撤销 / 历史仍可查看；受控内容需要当前来源许可」，门禁「自动检查阻断发布」+「来源未批准使用或许可不明确」（`ds3b-revoked.png`）
- **受控 503**：拦截 `review-content` 返回 503 → 面板显示「读取或操作未完成 / 受控读失败 / 重试读取」，可恢复（`ds3b-503.png`）
- **缺图硬失败**：无「通过/批准」按钮，仅可驳回（`ds3b-blocked-gate.png`）

### 5. regression — **passed**

| 命令 | 结果 | 退出码 |
| --- | --- | --- |
| `guarded-run.py suite tests/test_processing.py tests/test_releases.py tests/test_document_processing.py tests/test_table_processing.py tests/test_annotation_processing.py` | **101 passed**（30.48s） | 0 |
| `npm run lint`（frontend） | 0 警告 0 错误（77 文件） | 0 |
| `npm test` | **15 pass** / 0 fail | 0 |
| `npm run build -- --outDir web-glm` | built in 252ms | 0 |
| `KEI_MUX3_REGRESSION=1 guarded-run.py browser`（隔离 Chromium） | **3 passed**（16.9s）：质量页区分、XLSX 真实 UI 全链路、COCO 缺图硬失败 | 0 |

浏览器运行与生命周期（全部串行、均正常收尾）：

| 运行 | 用途 | schema 清理 | 55433 | 55432 | stop |
| --- | --- | --- | --- | --- | --- |
| `browser-95186e4cd6bd` | DSH 预览（layout/responsive/evidence） | true | shut down | shut down | 0 |
| `browser-112e436370e0` | 隔离 Chromium 三项回归 | true | shut down | shut down | — |
| `browser-06ca13dab264` | DSH 同页草稿 + 受控分支 | true | shut down | shut down | 0 |

## 未覆盖项

1. **批准 / 驳回的完整提交链路**：本轮仅验证门禁态与按钮可用性，未实际提交批准或驳回（缺图样本可驳回性已由隔离 Chromium 用例 3 覆盖）。
2. **发布冻结与撤回**：沿用开发自检与既有端到端证据，本轮未在 DSH 单独复演。
3. **跨尝试（第 1 次 vs 第 2 次）摘要隔离**：由 `check-browser.cjs` 受控分支覆盖，本轮 DSH 未单列复演。
4. **三条长范围文本**：展开 details 验证了页高增长，未逐条核对长文本换行与可读性。
5. 键盘测试仅验证焦点可达（17 个定位按钮），未用 `Input.dispatchKeyEvent` 做完整 Tab/Enter 遍历。

## 证据

- DSH 截图：`.tmp/ops-ux-03/glm-shots-ds/`（16 张）与 `.tmp/ops-ux-03/glm-shots-ds2/`（5 张）
- 后端：`.tmp/ops-ux-03/suite-9d659b26ad15/`
- 回归：`.tmp/ops-ux-03/browser-112e436370e0/`；预览：`browser-95186e4cd6bd`、`browser-06ca13dab264`
- 原报告（不改）：`m-ux-3-glm-test-report.md`
