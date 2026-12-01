# M5.1/candidate-02 增量独立复验报告（DeepSeek / DSH，正式受理轮）

2026-11-27。执行者：DSH 原生会话 `session-ed136458-9b4d-4a91-81ea-e5540306a8ea`，模型 `trae/deepseek-v4.1-flash`，推理强度 `xhigh`，权限 `danger-full-access`，审批策略 `never`，工作区 `E:\Codex存储\KEICurator`。
请求 `c855d452-bfd9-51eb-8a74-35bcd3158baf`，基线候选 `M5.1/candidate-01`。受理回执 `dsh-admitted.json`：`accepted: true`，target 为本会话，selection `trae/deepseek-v4.1-flash/xhigh`（2026-11-27T11:59:07Z）。

本报告替代此前手动入队时写出的同一文件内容：那份记录的是"未受理时"的复验，本轮按正式请求重新完整执行并复算，原始记录全部保留在 `.tmp/m51-ds-independent-03/`。

## 结论

- **通过**。候选 02 的两处 Ruff 格式门禁已消除，19 项成员与清单一致，AST 与候选 01 完全相同。
- 后端 `ruff format --check`、`ruff check`、`mypy`、定向 6 项、全量 586 项全部通过；前端 lint/15 单测/构建、OpenAPI 契约一致。
- 浏览器在真实 Portal 上复核了构建索引、检索、引用定位、交付清单下载（1,353 B）与 390 像素单面板；无横向溢出。
- 候选 01 的 `retrieval`/`access`/`rebuild` 可沿用（AST 相同 + 本轮全量重跑覆盖）；`browser` 本轮已重新实测桌面与 390，320 沿用候选 01 记录（无样式改动）。
- 未发现需要修改的实现或文档缺陷。

## 固定对象

| 项目 | 值 |
|---|---|
| 分支 / HEAD | `codex/m3-processing` / `1fb98dba2812771faf459e42c50c5f1fb55cf6c4` |
| 未提交状态 | 138 项，复验前后一致 |
| 候选清单 | `868ac6ed0fa302c94125317ac9885687e7a89bc61aa7a3bfa7c170fa503049c1`（与请求一致） |
| Spec | `1f0d3319…0919b4`（与请求一致） |
| 增量交接 | `1f10257d…4c3b`（与请求一致） |
| 开发证据 | 8 项 SHA-256 全部匹配 |

19 项成员在工作树、`candidate-02/files/` 冻结副本、清单三方一致（19/19）。

## 1. 与候选 01 的差异

| 文件 | 差异 | AST | token |
|---|---|---|---|
| `backend/src/kei/modules/knowledge.py` | 列表推导换行 | 相同 | 相同（2232） |
| `backend/tests/test_knowledge.py` | `hit, = …` → `(hit,) = …` | 相同 | 多一对括号（2285→2287） |

其余 17 项 SHA-256 不变。`git diff --no-index` 与 `format-only.diff` 一致。

## 2. 实际执行的检查

| 检查 | 结果 |
|---|---|
| `ruff format --check .` | **exit 0**，100 files already formatted（候选 01 为 exit 1） |
| `ruff check .` | exit 0，All checks passed |
| `mypy` | exit 0，45 source files，no issues |
| `pytest tests/test_knowledge.py` | 6 passed（schema `ds51_920ea54b16ee`） |
| `pytest` 全量 | **586 passed**，187.58 s（schema `ds51_f4173861c37e`） |
| 前端 lint / 单测 / 构建 | 0 warning / 15 pass / 构建成功 |
| OpenAPI | 37 路径 / 60 Schema，与 `frontend/openapi.json` 完全一致 |

数据库只用 `127.0.0.1:55433/kei_curator_test`（system ID `7712719795111669484`）；每个 schema 结束 `DROP SCHEMA`、public 指纹不变、`shut down` 且无监听；`55432` 全程离线。

## 3. 浏览器复核（真实 Vite + uvicorn，非 mock）

| 检查 | 结果 |
|---|---|
| 1440×900 | 「更新索引」→「已更新 1 个可定位文档」；搜索「热成像」命中 1 条，右列显示第 2 段原文与版本/来源/许可/质量；并列布局正常 |
| 交付清单 | 对话框展示固定版本与来源；下载 1,353 B，摘要 `852377bad639…` 与响应头一致 |
| 390×844 | 单面板：结果列表 → 引用定位；「返回检索结果」把焦点还给同一结果按钮；`scrollWidth=390` 无横向溢出 |
| 320 像素 | 未重测（候选 02 无样式改动，候选 01 已实测无溢出） |

截图：`desktop-01-candidate02.png`、`desktop-02-search.png`、`desktop-03-delivery.png`、`mobile-390-results.png`、`mobile-390-detail.png`。

## 4. 候选 01 覆盖的沿用判定

| 原必测项 | 沿用依据 | 本轮 |
|---|---|---|
| `retrieval` | AST 相同；`test_knowledge.py` 6 项含中文/编号/PDF 跨页 | 定向 + 全量重跑 |
| `access` | AST 相同；许可撤销、撤回、缺件用例在 6 项内 | 定向 + 全量重跑 |
| `rebuild` | AST 相同；重建、并发、失败保留在 6 项内 | 定向 + 全量重跑 |
| `browser` | 前端与 API 未变，OpenAPI 完全一致 | 桌面 + 390 重新实测 |

## 5. 收尾

两个一次性 schema 均删除，55433 `shut down` 且无监听，55432 未触碰，候选 19/19 零漂移，工作树 138 项未提交保持原样。

## 6. 回传

按派发消息执行 `relay.mjs --store .tmp/m5-1-20261127/candidate-02/relay return c855d452… "<报告路径>"`；回执与队列证据见同目录 `dsh-receipt.json`。
