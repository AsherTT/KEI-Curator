# M5/candidate-02 增量独立验收报告（DeepSeek / DSH）

2026-11-28。执行者：DSH 原生会话 `session-2c6abcee-305e-417e-9b64-b38941064fe7`，模型 `trae/deepseek-v4.1-flash`（推理强度 `xhigh`，权限 `danger-full-access`，审批 `never`），工作区 `E:\Codex存储\KEICurator`。请求 `63267ae1-218c-5eac-8fdf-787d9d715b25`，候选 `M5/candidate-02`。

本报告由本会话实测得出；候选 01 的表格、COCO 与已覆盖视觉证据在 31/33 项逐字节一致后引用，差异部分全部重测。

## 结论

- 候选 01 被复核认定的**两处检索漏检**（`limit=1` 在首个命中不可用时返回 0 条；同一资产新版字节缺失后旧版命中消失）**均已修复并实测复现通过**。
- `retrieval`、`access`、`browser`、`regression` 本轮通过；`table`、`dataset` 依 31 项逐字节一致引用候选 01 证据。
- 增量双轴审查完成：Standards 4 项、Spec 4 项，均为判断项/低风险；**无阻断项**，但登记 3 项应关注的覆盖缺口（见“待复核项”）。
- 33/33 成员测试前后一致，清单 SHA-256 `10661948b525ad8abf698c5f9246ecd8d056c77358325bda94f08d828cd595b2` 与请求一致；HEAD 仍为 `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`。

## 固定对象与增量范围

| 项目 | 值 |
|---|---|
| 分支 / HEAD | `codex/m3-processing` / `1fb98dba2812771faf459e42c50c5f1fb55cf6c4` |
| 未提交状态 | 151 项，实现文件测试前后未变 |
| Spec | `docs/development/stages/m5/spec.md`，SHA-256 `021c90c9…de708`（与请求一致） |
| 交接 | `docs/development/stages/m5/incremental-handoff-02.md`，SHA-256 `0e21449c…d316ff`（与请求一致） |
| 实现清单 | `.tmp/m5-major-20261128/candidate-02/implementation-manifest.json`，SHA-256 `10661948b525ad8abf698c5f9246ecd8d056c77358325bda94f08d828cd595b2`（与请求一致） |
| 成员 | 33/33 匹配；31 项与候选 01 逐字节一致 |
| 变更 | `backend/src/kei/modules/knowledge.py`、`backend/tests/test_knowledge.py` |

增量差异证据：`.tmp/m5-c2-review-63267ae1/candidate-01-to-02.diff`（214 行）。

## 执行记录

| 用例／套件 | 实际命令或操作 | 结果 | 证据绝对路径 |
|---|---|---|---|
| 成员核对 | Python 逐文件 SHA-256（前后各一次） | pass（33/33，31 项未变） | 本报告表格 |
| 定向 | `KEI_M53_DETACHED=1 … guarded-run.py suite tests/test_knowledge.py` | pass（8 passed, 2.91s） | `…\.tmp\m5-3-20261128\suite-44f5d7172bac\pytest.xml` |
| 全量 | `KEI_M53_DETACHED=1 … guarded-run.py full` | pass（594 passed, 183.10s） | `…\full-f3d5ea1518d2\pytest.xml` |
| 复现对照 | `.tmp/m5-candidate-01-retrieval-review-20261128/guarded-run.py browser` | pass（lookup-repro.json） | `…\browser-448be8b7e14e\lookup-repro.json` |
| ruff / mypy | `-m ruff format --check .`、`-m ruff check .`、`-m mypy src` | pass（109 files；52 source files） | 本报告命令输出 |
| 前端 lint / 单测 / 构建 | oxlint / node --test / tsc+vite | pass（0/0；15/15；built in 265ms） | 本报告命令输出 |
| 契约 | `create_app().openapi()` + `openapi-typescript 7.13.0` | pass（44/80 语义一致；`schema.ts` 逐字节相同） | `…\m5-c2-review-63267ae1\openapi-live.json` |
| browser（文档） | pager 入口 held run | pass | `…\m5-3-pager-review-20261128\browser-c5bbc457e99b\` |
| browser（PDF/检索） | PDF 入口 held run | pass | `…\m5-major-pdf-20261128\browser-2f9b8d7181ef\` |

计数：计划 9 项 → pass 9、fail 0、blocked 0、skipped 0、not run 0。

## 两处缺陷的修复验证

### 缺陷一：`limit` 在首个命中不可用时未补齐（已修复）

复现入口 `.tmp/m5-candidate-01-retrieval-review-20261128`（真实 FastAPI + 真实 PostgreSQL），`lookup-repro.json` 实测：

| 场景 | 候选 01 | 候选 02（本轮） |
|---|---|---|
| 两个不同资产同命中，排第一的 blob 删除后 `limit=1` | 0 条 | **1 条**，返回仍可用的 `de2a397f…` |
| 同上 `limit=2` | 1 条 | 1 条（仅剩 1 个可用） |

定向用例 `test_search_fills_limit_after_an_unavailable_batch` 通过：32 条不可用靠前命中后，`limit=1` 仍取到第 33 段的可用文档。

### 缺陷二：同资产新版不可用时未回退到旧版（已修复）

| 场景 | 候选 01 | 候选 02（本轮） |
|---|---|---|
| 同资产 v1/v2 均已索引，删除 v2 的 blob 后查共同词 | 0 条 | **返回 v1** |
| 只匹配 v1 的旧词 | 空 | **返回 v1** |
| 旧版原件可下载 | 200 | 200 |
| 固定引用指向 v2 | 409 | 409（仍精确绑定原版本，未替换） |

定向用例 `test_search_falls_back_to_an_intact_indexed_version` 通过，且恢复 v2 字节后行为复原。

### 实现要点核对（`knowledge.py:305-408`）

- 按资产聚合全部已索引版本（`:322-330`），逐资产取“最新且当前可用”的版本（`:373-383`），命中须 `current.target == target` 且摘要一致才计入（`:385-390`）。
- 分批扫描 `batch_size = max(limit, 32)`，累计到 `limit` 即返回（`:392-393`）；续扫前重新校验 `DocumentIndex.generation`，不一致抛 409“索引已更新，请重试检索。”（`:394-407`）。
- 固定引用仍走 `citation()` 按原 `input_sha256` 绑定（`:412` 起），撤回后 409，实测确认。

## 其余必测项

### retrieval（通过）

真实 Docling PDF + 已发布文本，同一矩阵复测：`热成像`/`逆变器 inv-204` → 文本第 2 段；`english revenue` → PDF 第 1 页 block 3；`98.76` → 第 2 页 block 8；`无匹配表述 999999` → 0 条。**Recall@5 = 1.0，误命中 0**，全部 `Cache-Control: no-store`。

### access（通过）

撤销文本来源许可 → `热成像` 立即 0 条；重新批准（带 `license_name`）→ 恢复 1 条；撤回 PDF 派生发布 → `98.76` 0 条、固定引用下载 409。与候选 01 行为一致。

### browser（通过）

pager 入口（文本/CSV/XLSX/COCO）：更新索引 → 搜 `INV-201` → 1 处引用 → 打开引用（第 1 段）→ 固定此引用 → 下载清单 → 切到表格再切到图片后重开交付清单，仍为原引用；390/320 无整页溢出，页头完整。检索失败与恢复：注入 503 后界面显示“操作未完成 / 服务暂不可用 / 重试”，解除后重试恢复“显示 1 处引用”。

### regression（通过）

全量 **594 passed**（较候选 01 的 592 增加 2 项新用例）；ruff/mypy/前端 lint/15 单测/tsc+vite build 全通过；OpenAPI 44 paths / 80 schemas 语义一致，重生成 `schema.ts` 逐字节相同。

## 增量双轴审查（并行子代理）

依据 `git diff --no-index candidate-01/files candidate-02/files`，两轴独立执行。

### Standards（4 项）

| 严重性 | 位置 | 发现 |
|---|---|---|
| 中（判断项） | `knowledge.py:396-407` | 注释称“same index snapshot”，实现是每批新开事务（各自 REPEATABLE READ），跨批一致性实际依赖“rebuild 必换 generation”这一隐式前提 |
| 低 | `knowledge.py:313` 与 `:399-401` | 同一 isolation 设置重复两处 |
| 低 | `knowledge.py:322-330, 374` | `versions`/`documents` 双字典冗余，`documents[target]` 缺显式防御 |
| 低 | `knowledge.py:405-406` | 新增 409 分支在测试中无引用（未覆盖） |

### Spec（4 项）

| 严重性 | 位置 | 发现 |
|---|---|---|
| 高（判断项，需复核） | `knowledge.py:373-390` | 交接要求“按每个资产仍可交付的**最新已索引**版本选择”。实现是“先取最新**可用**版本，再要求命中目标与之相同”，因此当最新可用版为 v2 时，只存在于 v1 的命中会被丢弃。复核指出的场景（新版**字节缺失**）已修复；但“新版未索引／未发布而旧版仍可交付”这一变体仍会返回空 |
| 中 | `knowledge.py:376-383` | `next(...)` 只取第一个可用版本，同资产存在多个更旧版本时不再继续回退 |
| 低 | `knowledge.py:394-407` | 分页 409 分支存在但两个新用例命中数均 < 32，`:394` 恒真，该分支未被真实触发 |
| 低 | `frontend/src/features/knowledge/KnowledgePage.tsx` | 前端复用通用 `ReadError`，标题“操作未完成”，未体现“可重试”（m5-1 spec:12 的界面要求） |

## 待复核项（本报告不自行判定为阻断）

1. **Spec 轴的“高”项**：交接原文是“按每个资产仍可交付的最新已索引版本选择”。我对代码的判断与子代理一致——实现先算“最新可用”，再要求命中等于它，语义上比“在该资产全部已索引版本里挑最靠前且可用的一个”更窄。复核认定的两个复现场景本轮均已修复并通过；剩余差异只影响“新版未索引/未发布”这一未在复核清单中的变体。是否构成阻断，请 GPT 按复核原文裁定。
2. **分页 409 分支无实测覆盖**：本轮尝试构造 33+ 命中并在扫描中途重建索引，未能在单次请求窗口内稳定触发（重建持 advisory lock 且请求很快完成）。记为 **not run（未覆盖）**，不记为通过。
3. 前端未针对 409 提供“索引已更新，请重试”的专门提示。

## 未覆盖与风险

- 未构造“同资产新版未索引/未发布、旧版仍可交付”的真实数据（需在重建前后精确控制索引内容）。
- 分页中途索引切换的 409 未实测。
- 表格与 COCO 链路沿用候选 01 证据（31 项逐字节一致，本轮未重跑破坏性序列）。
- 未测 Firefox/Safari、真实物理 320 px 设备。

## 证据位置

- 本报告：`docs/development/stages/m5/deepseek-incremental-test-report-m5-candidate-02.md`
- 增量双轴：`docs/development/stages/m5/deepseek-incremental-code-review-m5-candidate-02.md`
- 独立证据根：`E:\Codex存储\KEICurator\.tmp\m5-c2-review-63267ae1\`（截图、`fixed-citation.json`、`candidate-01-to-02.diff`、`openapi-live.json`、`schema-regenerated.ts`）
- 运行目录：`.tmp/m5-3-20261128/suite-44f5d7172bac`、`full-f3d5ea1518d2`、`.tmp/m5-candidate-01-retrieval-review-20261128/browser-448be8b7e14e`、`.tmp/m5-3-pager-review-20261128/browser-c5bbc457e99b`、`.tmp/m5-major-pdf-20261128/browser-2f9b8d7181ef`（均含 `lifecycle.json`）

## 下一角色

GPT 技术复核。重点裁定 Spec 轴“高”项是否阻断，以及分页 409 未覆盖是否接受。未授权 commit/push/合并。
