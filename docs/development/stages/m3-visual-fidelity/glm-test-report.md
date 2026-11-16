# M3视觉还原：GLM独立测试报告

2026-11-14。执行者：**GLM**（本次会话实际承担独立验收职责；宿主未提供可核对的具体模型版本，不虚构版本号）。状态：**有条件通过——几何还原通过，发现3项需处理项与1项环境阻塞**。本报告不宣布阶段accepted；最终技术复核仍由GPT执行。

## 身份与独立性

- 被测实现由GPT（Codex及同模型助手）开发并自检，见[自检](self-check.md)。本人**未参与开发**，本次为独立实测。
- 按[角色与交接](../../../collaboration/roles-and-workflow.md)，小阶段测试不替代整个M3大阶段验收与双轴审查；本报告覆盖视觉还原Spec的浏览器对照、几何测量与工程检查，**未覆盖**完整业务回归与全M3矩阵（见"未覆盖"）。
- 开发者自检数字不自动采信；本报告所有结论来自本人实际执行。

## 固定对象与一致性核对

| 项目 | 实际结果 |
|---|---|
| 工作区／分支 | `E:/Codex存储/KEICurator`，`codex/m3-processing` |
| baseSHA=headSHA | `9a3dd7f9f08a322c6bd2f081483fe492d214b70d`（`git rev-parse HEAD` 实测） |
| 暂存区 | 为空，与交接一致 |
| 候选 | `E:/Codex存储/KEICurator-audits/M3-visual-fidelity/candidate-01` |
| 文件数／字节 | **1019 文件 / 112,418,850 字节** |
| manifest SHA-256 | `5f09129790be09c8edc2d1388cd807b16eca7763ff5be2d3d5fe3b19706f80d0`，与 `metadata.json` **一致** |
| delta-from-workspace SHA-256 | `36640ab782ff592deedc994ac37478aa09e9676363412167dc0ed8d31d9f6c6d`，**一致** |
| developer-evidence manifest SHA-256 | `5caf9f4bc2c472c5cb53c0544f97e94c97cc23c6a1f83b87d110ee3c34a09c5c`，**一致** |
| 逐文件校验 | **1019 份全部通过：missing=0，mismatch=0** |
| 候选↔工作区一致性 | **gone=0，drift=0 / 1019**（候选即当前实现，无中间漂移） |
| 原型HTML SHA-256 | `d78cc483c7abe8669aad094980c750758969c447057ea68c7f32db479ed6b36d`，与交接记录一致，未修改 |
| 自检声明 delta | added 8 / modified 23 / removed 5（`metadata.json` 记录，本人未逐项复算差异语义） |

## 环境

- 浏览器：ego-browser（`dsh-browser-cdp`）实际驱动 Chrome/157.0.0.0，DPR=1，locale zh-CN。
- 参照：`http://127.0.0.1:8898/?palette=graphite#home` 与 `#portal`（原型，未改动）。
- 实测：`http://127.0.0.1:5173/` 与 `/portal`（Vite→8012 代理，测试库 `kei_curator_test`）。
- **重要方法学说明**：本工具链存在视图控制陷阱——`Emulation.setDeviceMetricsOverride` 在**跨工具调用**时会被重置，导致 `window.innerWidth` 回落到 1264×805 而截图仍是目标尺寸，进而产出互相矛盾的几何值。本报告全部采用**同一次脚本调用内"设尺寸→测量→截图"**的方式，`innerWidth` 与截图尺寸均已单独校验一致。首次跨调用测得的数据已作废，不纳入结论。
- 数据库仅 `kei_curator_test`；未清库、未迁移业务库。

## 执行记录

| 检查 | 实际执行 | 结果 | 证据 |
|---|---|---|---|
| 候选完整性与一致性 | 逐文件 SHA-256（1019）＋工作区比对 | **pass**：0 缺失、0 不符、0 漂移 | 本报告表格 |
| 首页几何对照（5视口） | 同尺寸成对测量 header/h1/docH | **pass**：全部 diff=0，无横向溢出 | `geometry-comparison.json`、`pair-ref-home-*.png`／`pair-act-home-*.png` |
| Portal 几何对照（5视口） | 同尺寸成对测量 main/header/table/docH | **4视口pass，390宽有差异**（见F-2） | 同上 |
| 前端 lint | `scripts/frontend.ps1 check`（oxlint） | **pass**：0 warnings，53+ 文件 | `frontend-check.log` |
| 前端单元 | 同上（node --test） | **pass：15/15**，fail 0 | `frontend-check.log` |
| 类型与构建 | 同上（tsc --noEmit && vite build） | **pass**：构建成功，无错误 | `frontend-check.log` |
| 浏览器回归 | `npx playwright test`（KEI_E2E_ISOLATED=1） | **19 passed / 1 failed / 1 did not run** | `browser-run.log`、`.tmp/m3-ui-browser/results/` |
| 下载端点归因 | Python 直连 vs 浏览器 | **产品侧正常，浏览器侧阻塞**（F-3） | `download-environment.json` |

计数单位：几何对照为 5 视口 × 2 页面；lint/单元/构建为独立门类；浏览器为 Playwright 用例。**互不相加**。

**本次执行合计：几何 10 组（5视口×2页）；前端门类 3 项全过；浏览器 21 用例中 19 pass／1 fail／1 did not run。**

## 关键实测数据

### 首页：5 视口全部零差异

| 视口 | header(dx,dy,dw,dh) | h1(dx,dy,dw,dh) | 字号／字体 | docH |
|---|---|---|---|---|
| 1440×1000 | 0,0,0,0 | 0,0,0,0 | 60px／一致 | 6798=6798 |
| 1280×900 | 0,0,0,0 | 0,0,0,0 | 56.32px／一致 | 6493=6493 |
| 1024×900 | 0,0,0,0 | 0,0,0,0 | 45.056px／一致 | 6371=6371 |
| 390×844 | 0,0,0,0 | 0,0,0,0 | 31.98px／一致 | 7457=7457 |
| 1920×1080 | 0,0,0,0 | 0,0,0,0 | 60px／一致 | 7002=7002 |

全部视口两侧均无横向溢出。

### Portal：4 视口几何一致，390 宽存在布局差异

| 视口 | main(dx,dw) | header(dx,dy,dw,dh) | table(dx,dy,dw) | docH差 |
|---|---|---|---|---|
| 1440×1000 | 0,0 | 0,0,0,0 | 0,**0.05**,0 | 0 |
| 1280×900 | 0,0 | 0,0,0,0 | 0,**0.05**,0 | 0 |
| 1024×900 | 0,0 | 0,0,0,0 | 0,**0.05**,0 | **-10** |
| **390×844** | 0,0 | 0,0,0,0 | 0,**54.08**,0 | **-64** |
| 1920×1080 | 0,0 | 0,0,0,0 | 0,**0.05**,0 | 0 |

表格 dy=0.05px 属浮点尾数，不构成视觉差异。

## 发现

### F-1（低，产品判断项）正式首页仍显示「设计原型 · 示例数据」

- 位置：`frontend/src/features/home/HomePage.tsx:105`，`<span className="proto-label">设计原型 · 示例数据</span>`
- 实测：`exists=true`、`visible=true`，rect `x=254.9 y=40.4 w=122.2 h=19.2`（1440×1000）。
- 对照：原型同样有该标签，故**不构成视觉偏差**；但这是生产首页。是否保留"设计原型"字样属产品决策，非技术缺陷。
- 同类：首页正文另有"设计原型 · 固定合成示例 · 不执行真实发布、撤回或下载"等示例声明（自查见 `HomeMarkup.tsx`），与Spec「首页固定演示明确为示例」一致。

### F-2（中，真实布局差异）390 宽 Portal 趋势区偏高 70.4px

同尺寸实测：

| 项目 | 原型 | 实际 | 差 |
|---|---|---|---|
| 趋势内容区高度 | 200 | **270.4** | **+70.4** |
| 活动区总高 | 331.6 | **385.6** | **+54.0** |
| 资产目录 tableY | 729.5 | **783.6** | **+54.08** |
| 页签自身高度 | 42 | 42 | 0 |

页签高度一致，差异在页签**下方内容区**。实际页资产目录因此整体下移 54.08px。文档总高实际比原型少 64px（原型 7457 的反向），说明后续区块高度有补偿，但**首屏可见位置已经偏移**。此项与开发者自检"手机两处额外间距、侧栏高度…均逐项修复"的表述不完全吻合，需开发者确认是否为遗漏场景。

### F-3（环境，blocked）受控派生 ZIP 在自动化浏览器中无法下载

- 端点：`/api/v1/derived-releases/{id}/download`，release `213c6f51-…`，期望 `zip_sha256=e08f590f…`、`23081` 字节。
- **Python 直连**：status 200、23,081 字节、SHA 一致、大小一致。
- **浏览器**：Playwright `waitForEvent('download')` 15s 超时；早前同版本在 DSH 浏览器内 `fetch`/`XHR` 得 **204、transferSize=300、body 0 字节**。
- 对照：`/api/v1/health` 200/39B、404 与 409 错误响应均正常。**仅成功的 attachment+zip 响应被拦。**
- 产品侧行为正确：前端 `controlledBlob` 校验响应头与摘要，不符即报「文件响应与固定记录不一致，已停止获取」，**未静默保存空文件**。
- 判定：**blocked（环境）**。未证明具体拦截者。此项不构成产品缺陷证据，但**也不能记为产品通过**——须在能正常下载的环境（如隔离 Chromium 或用户真实浏览器）复验。

### F-4（低，待核实）1024 宽 Portal 文档高度差 -10px

实际页文档总高比原型少 10px，未逐块定位来源。不影响首屏与表格几何（table dy 仅 0.05），记录为待核实差异。

## 浏览器回归失败归因

`processing.spec.ts:177`「XLSX真实UI入队、定位核对、固定ZIP获取…」失败于：

```
TimeoutError: page.waitForEvent: Timeout 15000ms exceeded while waiting for event "download"
```

与 F-3 同一根因。该用例中前置步骤（UI入队、定位核对）已执行到"获取ZIP"按钮启用后才超时，因此**不是业务逻辑失败**。保留原始失败截图与 trace：

- `..\.tmp\m3-ui-browser\results\processing-XLSX…\test-failed-1.png`
- `..\.tmp\m3-ui-browser\results\processing-XLSX…\trace.zip`

另有 1 项 `did not run`，因前序失败未执行（Playwright 串行 workers=1）。

## 未覆盖

- 首页四个下方章节逐节滚动对照（本人只测首屏 header/h1 与文档总高）。
- Portal 详情弹窗、抽屉、键盘焦点、减少动效、透明度偏好的实际交互对照。
- 真实业务链路：来源/许可、导入、发布/撤回、加工核对、ZIP 摘要校验的端到端复验（F-3 阻塞了下载环节）。
- 整个 M3 大阶段全量测试与 Standards/Spec 双轴审查。
- 非 Chromium 浏览器、真实触摸设备、低性能机器。
- `delta-from-workspace.json` 的 added/modified/removed 语义未逐项复算。

## 结论与交接

- **几何还原：通过。** 首页 5 视口 10 组标记零误差；Portal 4 视口的应用窗口、侧栏、主区、工具栏、表头均零误差，表格仅有 0.05px 浮点尾数。开发者自检"误差 0 / 最大 0.094px"在本人实测范围内成立。
- **需处理：** F-2（390 宽趋势区 +70.4px，属真实布局差异，建议修复后复测该视口）；F-4（1024 宽 -10px，待定位）；F-1（生产首页保留"设计原型"字样，产品决策）。
- **环境阻塞：** F-3 受控派生 ZIP 在自动化浏览器不可下载，须换环境复验，**不得据此判产品失败，也不得判产品通过**。
- **门禁状态：** 本步视觉还原可视为几何层面通过，但**整个 M3 大阶段的独立全量测试与双轴审查仍未执行**。建议 GPT 复核本报告后决定：F-2 是否先修、F-3 由谁在何环境复验。

## 证据位置

`E:/Codex存储/KEICurator-audits/M3-visual-fidelity/evidence/glm/`

- `pair-ref-home-{1440,1280,1024,390,1920}.png` 与 `pair-act-home-*.png`（首页成对截图）
- `pair-ref-portal-{1440,1280,1024,390,1920}.png` 与 `pair-act-portal-*.png`（Portal成对截图）
- `geometry-comparison.json`（全部测量与差异）
- `download-environment.json`（F-3 归因）
- `frontend-check.log`（lint/单元/构建，UTF-16 编码）
- `browser-run.log`（Playwright 输出）
- `probe-proto-label.png`（F-1 截屏）

下一角色：GPT 按[复核规则](../../../collaboration/roles-and-workflow.md#gpt-独立复核)逐条核对。本人未提交、未推送、未部署，未启动M4。
