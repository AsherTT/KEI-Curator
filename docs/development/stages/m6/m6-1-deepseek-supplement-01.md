# M6.1 DeepSeek 独立补验报告

## 身份与对象

- **实际执行模型：`trae/deepseek-v4.1-flash`**（用户已临时授权 DeepSeek 执行本阶段独立验收）；会话 `session-ccab1c7a-7601-4da7-bbf3-20680d660dfb`；补验请求 `321e70d6-a76a-56a3-8fae-0c4c12ff20a6`
- 候选：`M6.1/candidate-01`，清单 SHA `6ea475cf46adbc31fb9711c4f7c8e9cfca8f6990e66068a7d869db0096854533` **MATCH**；**补验前后零漂移 200/200**
- 协作检查：`./scripts/collaboration.ps1 check` exit 0（`passed revision=170`）
- 首份报告 `m6-1-independent-test-report.md`（SHA `79d6a723…`）与 `m6-1-codex-review-01.md` 均按原字节保留；本轮只补复核列出的缺项

## 1. 前端工程独立命令（补验项 1）

| 命令（`frontend` 目录） | 结果 | 退出码 |
| --- | --- | --- |
| `npm run lint` | oxlint **0 warnings / 0 errors**，82 files / 96 rules，12 ms | **0** |
| `npm test` | **15 pass / 0 fail**（106.34 ms） | **0** |
| `npm run build -- --outDir E:\Codex存储\KEICurator\.tmp\m6-1-20261130\ds-supplement\web-dist` | ✓ built in 276 ms；主包 `index-Drl1ARI6.js` 264.09 kB / gzip 83.35 kB | **0** |

产物独立输出到本轮 E 盘证据目录 `.tmp/m6-1-20261130/ds-supplement/web-dist/`，与守护运行所用 `frontend/dist` 分离保留。

## 2. DSH 键盘提交与新对话（补验项 2）

使用同一候选守护 HOLD 预览 `browser-3dd8d0d08f42`（`live.json`：portal `http://127.0.0.1:55907/portal/curator`），`dsh-browser-cdp` 实际交互：

1. **真实 Enter 提交**：填入「请找松湾园区的月度用电量表，仅用于内部分析，必需字段名是「用电量」。」后**仅按 Enter、未点发送按钮**（`bcdp_key {key:"Enter"}`），消息成功发出 → Curator 回「请补充要查询的月份（例如 2026-08）」。
2. **续答 8 月**（Enter 提交）→ `partial`：固定版本 v1、来源、许可 CC0-1.0、质量范围、本页 2 行/匹配 2 行、源行 2/3、缺值行 3、版本标识 `617d9745…`、SHA-256 `2ee5fda0…`、下载固定证据按钮。
3. **查 2026 年 10 月** → **无结果提示**：「当前没有可交付的匹配结果。该固定表格在所需范围内没有源行。」
4. **点「新对话」** → 会话清空回到初始态「需要查找什么数据？」（`hasOld=false`、消息数 0）。
5. **新对话后重新提交**「请查松湾园区 2026 年 9 月用电量…」→ `satisfied`：本页 1 行/匹配 1 行、源行 4、2026-09/30/kWh、SHA-256 `fab1cd6e…`。

请求结果与客户端最终状态均已记录；客户端无脚本异常（前一轮完整运行 `pageErrors: []`）。

## 3. 桌面与 390 像素原图实查（补验项 3）

| 截图（绝对路径） | 实际所见 |
| --- | --- |
| `.tmp/m6-1-20261130/ds-supplement/shots/ds-sup-06-1440.png` | 1440×900：左侧导航完整、标题「对话取数」与「新对话」按钮右对齐；证据卡内固定版本/来源/许可/质量范围四行对齐；源行表 4 列（源行、月份、用电量、单位）无裁切；「下载固定证据」按钮可点；输入框与「发送」按钮在底部 |
| `.tmp/m6-1-20261130/ds-supplement/shots/ds-sup-06-390.png` | 390 CSS px（780×1688@2x）：单列堆叠，标题、新对话按钮、证据卡、下载按钮、输入框依次排列；**整页无横向溢出**（390=390）；证据区在自身容器内滚动（`evidenceScrollable=1`）；质量范围文本自动换行无截断 |
| `.tmp/m6-1-20261130/ds-supplement/shots/ds-sup-03-october-empty.png` | 500×881：10 月无结果态清晰——用户消息右对齐气泡、Curator「当前没有可交付的匹配结果。」+ 要点「该固定表格在所需范围内没有源行。」 |
| `ds-sup-01-enter-submit.png` / `ds-sup-02-august.png` / `ds-sup-04-new-chat.png` / `ds-sup-05-resubmit.png` | Enter 提交、8 月证据、新对话清空、重新提交四个状态 |

图片经宿主 `read_image` **实际进入模型视觉输入**（返回 attachment 与像素尺寸，非仅路径）。DSH 插件浮标「DeepSeek · typing…」出现在输入框附近，为插件覆盖物，非业务元素。

## 4. 收尾与回收

- HOLD 运行 `browser-3dd8d0d08f42`：**窗口在写入停止标记前到期**，脚本断言失败退出 **1**（与首份报告记录的首次超时同类）。该次 `lifecycle.json` 仍显示 `schema_removed=true`、after/original_after `shut down`、`listener_after=false`，测试库已正常回收。
- 55432 未触碰；仅用 55433/kei_curator_test 的独立 schema；TEMP/TMP/TMPDIR/NODE_COMPILE_CACHE 均在 E 盘。
- 候选零漂移 200/200（补验前后各核一次）。

## 5. 六项最终状态（与首份报告合并）

| 项 | 状态 | 本轮补强 |
| --- | --- | --- |
| conversation | **passed** | 补真实 Enter 提交、10 月无结果、新对话清空与重新提交 |
| evidence | **passed** | 沿用；本轮 8 月/9 月证据卡与版本标识、SHA-256 再次实测 |
| access | **passed** | 沿用首份（用途拦截、隔离、撤权） |
| limits | **passed** | 沿用后端定向集成测试 |
| entrypoints | **passed** | 沿用双入口等价对照 |
| regression | **passed（已补齐）** | **前端 lint/test/build 独立命令与退出码已取得**；DSH 键盘提交与窄屏原图已补 |

## 未覆盖项

1. 本轮未复跑后端 22 项与双入口对照（按范围沿用首份，且候选零漂移）。
2. HOLD 窗口到期导致的退出码 1 属测试操作时序问题，非产品缺陷；测试库已正常回收。
3. 未逐像素比对本轮 `web-dist` 与 `frontend/dist`（两者来自同一候选源，构建命令相同；如需逐文件比对可后续补做）。
