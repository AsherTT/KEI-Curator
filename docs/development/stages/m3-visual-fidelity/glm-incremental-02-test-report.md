# M3视觉还原：candidate-02独立复测报告

2026-11-14。执行者：**GLM**（本次会话实际承担独立复测职责；宿主未提供可核对的具体模型版本，不虚构）。状态：**通过——本轮四项发现全部得到处置确认，未发现新缺陷**。本报告只覆盖candidate-02增量与受影响范围；整个M3大阶段门禁仍未执行。

## 身份与独立性

- candidate-01由GPT开发并自检；本人对上轮candidate-01做过独立实测，提交[原报告](glm-test-report.md)，GPT据此出具[报告复核](codex-report-audit.md)并修复为candidate-02。
- 本轮candidate-02的修复由GPT实施，本人**未参与修复**，本次为对修复增量的独立复测。
- 用户说明原独立测试由DS执行；原报告GLM署名与执行结论保持不变，本报告署名本轮实际执行者。
- 按[角色与交接](../../../collaboration/roles-and-workflow.md)，本轮不替代整个M3的全量测试与双轴审查。

## 固定对象核对

| 项目 | 实际结果 |
|---|---|
| 候选 | `E:/Codex存储/KEICurator-audits/M3-visual-fidelity/candidate-02` |
| 文件数／字节 | **1022 文件 / 112,448,178 字节** |
| manifest SHA-256 | `48f326baf6f1e7d5cef37b1c0b33dea433eea5115c4e77b7fd1997efa24324dc`，与metadata **一致** |
| delta-from-candidate-01 SHA-256 | `67258ae3dee30db3e358f09c24acf2f9af49c5fa90fbafb45f2dbad2671f6eff`，**一致** |
| developer-evidence manifest SHA-256 | `4eea0aaa1fe330261fc87612ffaedd7eb59bb28ca05a5e51446c6adb39e8f18d`，**一致** |
| inherited-evidence SHA-256 | `2a9807512cf0f6328f857507c24f018b98563c32b88c94d13207f4681b575114` |
| 逐文件校验 | **1022 份全部通过：missing=0，mismatch=0** |
| 候选↔工作区 | **gone=0，drift=0 / 1022** |
| 实现文件子集 | 163 个（frontend/backend/scripts），**测试前后均 drift=0** |
| Git | HEAD `9a3dd7f9f08a322c6bd2f081483fe492d214b70d`，分支 `codex/m3-processing`，暂存为空 |
| 原型SHA | `d78cc483c7abe8669aad094980c750758969c447057ea68c7f32db479ed6b36d`，未修改 |
| delta 内容 | added 3（本轮新增文档）／modified 7（4个产品源码 + 1个测试 + 2个验收元数据）／removed 0，与交接单声明一致 |

## 环境

- 参照：`http://127.0.0.1:8898/?palette=graphite#portal` 与 `#home`（原型未改动）。
- 实测：`http://127.0.0.1:5173` 与 `/portal`。
- **服务核实**：5173 为 Vite（PID 8700）；8012 由 `frontend/tests/serve_api.py` 启动（PID 35488），脚本内部 `storage_root = project/".tmp/m3-ui-browser/objects"`，数据库强制 `kei_curator_test`。**该配置与交接要求一致**；上轮报告中"8012指向evidence/glm/objects"的说法在本轮核实为误判，特此更正：当时的服务实际就是标准测试入口。
- 浏览器：`dsh-browser-cdp` 驱动 Chrome/157.0.0.0（几何与交互对照）；**Playwright 内置 Chromium**（回归与下载验证，见F-3）。
- 未清库、未改业务库。

## 逐项处置确认

### F-1 首页"设计原型"字样 —— 已修复

| 检查 | 实测 |
|---|---|
| 全页"设计原型"出现次数 | **0** |
| "功能演示"出现次数 | **4**（顶栏标签、hero脚注、Portal预览侧栏、结尾注） |
| `.proto-label` 实际文本 | `功能演示 · 示例数据`，可见 |
| 必须保留的披露 | `示例数据` ✅、`固定合成示例` ✅、`不执行真实发布` ✅ |

GPT 采纳文案修正并保留披露，与 my 原报告建议一致；未删减示例隔离声明。

### F-2 390宽资产表下移 —— 已修复，且我原报告的归因有误

**先更正我的错误**：原报告称"图本体270.4px致偏高"，实测该值是整个页签面板高度；原型与本页的 **`.chart` 本体两侧均为 200px**。GPT 的根因修正（caption/说明参与heading分配导致页签换行、可用宽度 `clientWidth=375` 而非 `innerWidth=390`）经本轮独立复现成立。

同尺寸实测（5视口）：

| 视口 | 图表本体差 | 表格Y差 | docH差 |
|---|---|---|---|
| 1440×1000 | **0** | 0.05 | 0 |
| 1280×900 | **0** | 0.05 | 0 |
| 1024×900 | **0** | 0.05 | +10 |
| **390×844** | **0** | **0.08**（原54.08） | +10 |
| 1920×1080 | **0** | 0.05 | 0 |

390宽下推已消除。窄屏说明文字实测为 `overflow:hidden / text-overflow:ellipsis / white-space:nowrap` 且 `title` 属性保留完整原文（`hasTitle=true`），符合"允许收缩、省略，完整文字保留在DOM及title"的声明，**未删减真实统计口径**。

### F-3 ZIP下载超时 —— 隔离Chromium中完全正常

| 路径 | 状态 | 字节 | SHA |
|---|---|---|---|
| Python 直连 | 200 | 9,543 | ✅ 匹配 |
| 隔离Chromium `fetch` | 200 | 9,543 | ✅ 匹配 |
| 隔离Chromium 真实下载事件 | **成功保存** | **9,543** | **✅ 匹配** |

同一发布对象 `5f5ce7f1-…`，期望 SHA `170b7917…`。隔离Chromium还收到正确的 `Content-Disposition: attachment`、`Content-Type: application/zip`、`X-Content-SHA256`。

**结论**：失败只在本机 `msedge` 通道复现（该环境存在 IDM Advanced Integration）。**产品下载门禁与SHA校验正确且未被削弱**。GPT 的判定采纳。

同时**接受 GPT 驳回我的"CAS错位"推测**：现有证据不支持API读生产CAS、worker写测试CAS的归因，本轮核实API入口与worker均使用项目测试CAS。

**限制**：具体哪个IDM集成机制拦截了 msedge 响应，未定位；不外推"所有attachment+ZIP必被拦"或"历史204同根因"。

### F-4 1024宽高度差 —— 修正符号，属功能性例外

- 实测实际页 docH **比原型高 +10px**（我原报告写 -10，符号错误，接受GPT修正）。
- 1024 与 390 均出现，1440/1280/1920 为 0。
- **横向可达性实测通过**：390 宽 `scrollW=740 / clientW=337 / maxScroll=403`，1024 宽 `scrollW=764 / clientW=713 / maxScroll=51`，均可滚到末列。
- 成因：原型 `overflow:hidden` 裁切列，生产 `overflow:auto` 保证末列可达，原生水平滚动条贡献 10px。**不用隐藏滚动条或裁切列强凑高度**，该取舍正确。

### 新增修复：首页章节状态 —— 独立验证通过

GPT 额外修复了桌面章节按钮"提前选中后闪回"。实测（1440×1000）：

| 滚动位置 | 选中章节 |
|---|---|
| 顶部 (scrollY=0) | 内容结构 |
| 916 | 内容结构 |
| 1800 | 内容结构 |
| 3000 | 质量定位 |
| 回到 0 | 内容结构 |

状态随真实滚动更新，**正反均可逆**，无闪回。

## 浏览器回归（隔离Chromium，独立执行）

```
Running 21 tests using 1 worker
21 passed (1.2m)
```

关键：**我上轮失败的 `processing.spec.ts:177`（XLSX固定ZIP获取）本轮通过（第17项，10.9s）**；上轮 `did not run` 的 COCO 硬失败用例（第18项）与原件撤回历史（第19项）本轮也实际执行并通过。

配置：使用内置 Chromium（`PLAYWRIGHT_BROWSERS_PATH=E:/Codex存储/KEICurator/.cache/playwright-browsers`），显式 `KEI_E2E_ISOLATED=1`，从 `frontend` 目录执行，输出至独立目录。未使用项目默认的 `channel:'msedge'`（该通道已复现IDM拦截）。临时配置文件用后删除，未污染仓库。

## 计数

| 门类 | 结果 |
|---|---|
| 候选完整性 | 1022/1022 pass |
| Portal几何（5视口×4标记） | 20 组全部 ≤0.08px |
| 首页交互（章节状态5态） | 5/5 pass |
| 浏览器回归 | **21 passed / 0 failed / 0 did not run** |
| 下载路径 | Python、Chromium fetch、Chromium 下载 三条均 pass |
| 前端工程 | 沿用开发者自检lint/15单元/tsc/构建（本轮未重跑，见未覆盖） |

各门类单位不同，不相加。

## 未覆盖

- **本轮未重跑** lint/单元/tsc/构建（依赖 candidate-02 冻结证据 `review/checks/*-final.log`；本人实测的前端门禁为上一轮 candidate-01，不能直接套用）。若需确认，须单列执行。
- 后端262项 pytest、Docling/OCR/XLSX/annotation 全部语义矩阵：**not run**（本轮未改后端，属继承范围）。
- 首页四个下方章节的逐节视觉对照（本人只验章节选中状态与几何，未做逐节成对截图比对）。
- Portal 详情弹窗、抽屉、减少动效与透明度偏好的视觉对照。
- 非Chromium浏览器、真实触摸设备。
- 整个M3的独立全量业务矩阵、指定DSH链路、Standards/Spec双轴审查：**均 not run**。

## 结论

- **本轮四项发现全部处置确认**：F-1已修复、F-2已修复（并更正我的归因错误）、F-3在隔离环境验证正常（环境问题，产品正确）、F-4确认为功能性例外且横向可达。
- **未发现新缺陷**；21项浏览器回归在隔离Chromium单次全通过。
- **建议**：candidate-02可进入GPT最终复核。整个M3大阶段门禁（全量业务矩阵、指定DSH链路、双轴审查）仍须另行执行，本轮不覆盖。

## 证据

`E:/Codex存储/KEICurator-audits/M3-visual-fidelity/evidence/glm-02/`

- `geometry-f1-f2-f4.json`（5视口几何与F-1/F-2/F-4判定）
- `f3-download-isolated.json`（三条下载路径）
- `browser-chromium.log`（21项回归原始输出）
- `probe-download.zip`（实存文件，9,543字节，SHA `170b7917…`）
- `act-portal-{1440,1024,390}.png`、`act-home-f1.png`
- `manifest.json`（本目录证据清单）

下一角色：GPT最终复核。本人未提交、未推送、未部署，未进入M4。
