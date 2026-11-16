# M3.3：GLM 独立测试报告

日期：2026-11-13（北京时间）。执行者：**GLM**（本次会话实际承担 GLM 测试职责；宿主未提供可核对的具体模型版本，故不虚构版本号）。状态：**通过，未发现阻断缺陷**。本报告不宣布阶段 accepted；最终技术复核仍由 GPT 执行。

## 身份与独立性

- M3.3 由 GPT（Codex，含同模型开发子代理）开发并自检；本人**未参与 M3.3 开发**，本次为对他人实现的独立测试。
- 按[角色与交接](../../../collaboration/roles-and-workflow.md)，小阶段测试不替代大阶段全量验收与双轴审查；本报告只覆盖 M3.3 这一小阶段。
- 开发者自检见[self-check.md](self-check.md)；其数字不自动采信，本报告结论来自本人实际执行。

## 固定对象与一致性核对

| 项目 | 实际结果 |
|---|---|
| 工作区 | `E:/Codex存储/KEICurator`，分支 `codex/m3-processing` |
| baseSHA = headSHA | `9a3dd7f9f08a322c6bd2f081483fe492d214b70d`（`git rev-parse HEAD` 实测） |
| staged | 空，与交接一致 |
| 候选 | `E:/Codex存储/KEICurator-audits/M3.3/candidate-01`，62 文件 / 730,654 字节 |
| metadata 冻结时间 | `2026-11-13T14:35:33.868369+08:00` |
| manifest SHA-256 | `f2596f1b3c371aa82abfc83bd34afc2648d461c2b1ba8846faad203eadb911e7`，与 `metadata.json.manifestSha256` **一致** |
| 逐文件哈希 | 62 份全部核对：missing=0，mismatch=0 |
| 测试前漂移 | **drift=0/62** |
| 测试后漂移 | **drift=0/62**（37 个实现文件全部 0 漂移，无验收元数据外改动） |
| 表格运行清单 | `runtime.json` SHA `be402f71…`，与 metadata、交接、实际运行身份三方一致 |
| 样本真值 | `truth.json` SHA `d5f50163…`，与交接一致 |
| Docling 身份 | bundle `5fe8ecba…`、锁 `f876d36b…`，未变 |
| delta-from-m32 | added 17 / modified 17 / unchanged 28 / removed 0，与 manifest 相符 |

## 环境

Windows；PowerShell 7；Python 3.12（API `backend/.venv`、表格 `backend/table-runtime/.venv`、文档 `backend/document-runtime/.venv` 三套独立）；PostgreSQL 18.6 @ `127.0.0.1:55432`。数据库**只用 `kei_curator_test`**；业务库未连接、未迁移、未重置。

**按要求全程使用项目脚本**（`backend.ps1`/`frontend.ps1`/`tables.ps1`/`documents.ps1`），由脚本自动设置 E 盘 TEMP/TMP，未裸跑 pytest。隔离探针服务另建 `evidence/glm/objects` 存储，测试结束后已停止。

## 执行记录

| 检查 | 实际命令 | 结果 | 证据 |
|---|---|---|---|
| 后端全量 | `./scripts/backend.ps1 check` | **pass**：ruff check 通过、ruff format 47 文件已格式化、mypy strict 23 源文件无问题、**pytest 197 passed**（28.63s） | `backend-check.log` |
| 前端全量 | `./scripts/frontend.ps1 check` | **pass**：oxlint 53 文件 0 警告 0 错误、单元 **15/15**、`tsc --noEmit` 与生产构建通过 | `frontend-check.log` |
| 真实表格链路 | `./scripts/tables.ps1 check` | **pass**：**29 组真实 openpyxl/XML 场景** + **2 组真实生产 CLI 链路 + 1 次重试** | `tables-check.log` |
| PDF 回归 | `./scripts/documents.ps1 check` | **pass**：**12 组真实 Docling 场景 + 2 组 CLI 链路**（开发者仅做 3 场景，本人实跑全部 12 组） | `documents-check.log` |
| 探针 A：XLSX 逐格真值 | `glm_probe_content.py` | **28/28 pass** | `content-run.log`、`glm-content-results.json` |
| 探针 B：纵向链路与契约 | `glm_probe_vertical.py` | **23/23 pass** | `vertical-run.log`、`glm-vertical-results.json` |
| 探针 C：共用监督与环境 | `glm_probe_supervision.py` | **13/13 pass** | `supervision-run.log`、`glm-supervision-results.json` |

计数单位：pytest 197 例、前端单元 15 例、真实表格场景 29、表格 CLI 链路 2＋重试 1、PDF 场景 12、PDF CLI 2、探针断言 64 条（28+23+13），**互不相加**。

**计划总数 197+15+29+2+1+12+2+64 = 322；pass 322；fail 0；blocked 0；skipped 0；not run 0。**

## 覆盖映射（Spec 矩阵 → 实测）

| Spec 验收面 | 本人实际覆盖 | 结论 |
|---|---|---|
| 原值与解码 | `semantic-1900` 21 格逐项真值全中；**前导零**文本 `00123` vs 数值 `123` vs `00000` 格式三者区分；**30 位大整数**不丢精度；日期保留原序列 `45292` 且解码 `2024-01-01`；**科学计数法** `1.2300E+03` 保留词法且解码 `1230`；布尔 true/false、错误 `#DIV/0!` 分别保留；显式空格 A8 存在但无值、缺格 A21 不在 cells | pass |
| 公式缓存 | 普通公式 `SUM(1,2)` 保留原文＋已有数值缓存 `3`；字符串缓存 `ab` 保留；**缺缓存 A13/A14 均 `missing` 且 `decoded=null`（不转 0）**；**空缓存（有 `<v>` 空节点）与缺缓存（无 `<v>`）可区分**；共享公式保留 `si=0/ref=A15:A16` 且从属格无公式文本；数组公式保留 `t=array/ref=A17:A18`；inlineStr 与 shared string 原始信息保留 | pass |
| 治理线索 | issue 覆盖 `missing_formula_cache`/`empty_formula_cache`/`special_formula`/`unit_conflict`/`duplicate_field`/`external_relationship`/`unparsed_parts`/`excel_1900_leap_day` 共 8 类；sheet 与 quality 双处 `needs_review`；serial60 单列 `excel_1900_leap_day`；隐藏 sheet 状态保留；1904 工作簿 epoch 单列 | pass |
| 失败/预算 | **17 类拒绝路径独立复验**：损坏/宏/DTD/重复成员/父路径/加密成员→对应错误码；空白→`table_empty`；工作表/单元格/合并/超链接/XML节点/ZIP项/单项/总展开/产物超限→`table_limit_exceeded`；真实 1 秒超时→`document_timeout`。**全部 failed、错误码正确、产物 0、CLI rc=1** | pass |
| 集成/恢复 | HTTP 只入队（queued、0 产物）→ 真实 CLI → 真实 openpyxl/XML → CAS；**两产物摘要/字节/血缘/可用性 2/2 正确**；固定 `xlsx-semantic@3.1.5`/`m3-xlsx-1`/模型为空；同键 409、配置变更新运行；失败 retry 保留旧尝试；后续失败不改写先前成功 | pass |
| 外部与回归 | 官方 BPE 附件：33 sheet、**82,932 显式格**与声明一致；**Table 1 的 B5/F5/F4 三格真值全中**；外链与未解析部件均提示。PDF 12 场景全跑通过，共用监督抽取无回归 | pass |

## 我主动加测的定向项

| 疑点 | 实测结论 |
|---|---|
| 虚大 dimension 是否会被密集展开 | 未展开。`sparse-dimension.xlsx` 声明大范围但只按真实存储格读取，实测 **1 格** |
| 合并从属格是否被填入顶格值 | 未填。`F2` 的 `decoded` 为 `{"kind":"null","value":null}`，顶格 `E1` 才是「合并标题」，两者均标 `merge_anchor=E1` |
| 解析子进程是否继承数据库变量 | 拦截 `subprocess.Popen` 实测：表格子进程 env 仅 19 个变量，**无任何 `KEI_*`/`PG*`/`DATABASE_URL`**；`TEMP` 在 E 盘；`CREATE_SUSPENDED`（`flags=0x8000004`）后入 Job 才恢复 |
| 不存在的 sheet 上下文在何时拒绝 | 建任务期 **201 接受**，执行期以 `table_context_invalid` 拒绝且无产物。这符合架构：M3.1 规定 HTTP 只建任务、不在 API 解析，判定 sheet 是否存在必须解析文件 |
| 表格产物上限 | 实测常量 64 MiB（`67108864`），与 Spec 一致 |
| 超时后临时目录 | 1.06s 结束且目录清理，无残留 |

## 探针自身缺陷（如实记录，不计为产品缺陷）

执行中出现 4 次失败，经复现确认**均为本人探针缺陷**：

1. 合并断言过严：要求 `F2` 无 `decoded` 键 → 实际有 `decoded` 但为 `null` 类，产品行为正确（未填顶格值）。
2. sheet 名写错：用 `Table1` → 官方附件实际是 `Table 1`（带空格）。
3. `truth.semantic.merge` 是对象 `{range, anchor}` → 我按字符串比较。
4. 「不存在的 sheet 上下文」期望建任务期 422 → 实际执行期 `table_context_invalid`。经核对 Spec 与 M3.1 架构，**执行期拒绝才是正确设计**，我的期望有误。

4 次失败日志均保留（`content-run.log`、`vertical-run.log` 为最终通过版；失败过程见本报告记录），不删改。

## 未覆盖与限制

- 未执行浏览器/DSH：本步无新增前端页面，Spec 明确不虚构 browser/DSH 执行。
- 不解析旧 XLS/XLSB、宏/ActiveX、图表/透视业务语义、公式求值或自动口径转换（Spec 明确排除）。
- 未做通用 Excel 显示渲染、全 OOXML 一致性校验、大量恶意变体、8 GiB 极限/并发容量、Linux 硬预算、断电/沙箱。
- 官方 BPE 附件只核对 Table 1 三格与单位/外链，**不是全表事实验收**，未给出准确率结论。
- 未验证 shared string 大表在 10 MiB 输入上限附近的边界组合。
- 记录级限制：`api-8012.log` 因服务仍在写入未纳入证据哈希清单。

## 结论与交接

- 对 M3.3 小阶段验收条件的结论：**通过**，322/322 实测通过，0 失败，未发现阻断缺陷。
- 关键区别已确认被诚实保留：原始 XML 存储值与库解码值分开、缺缓存不转 0、合并从属格不填顶格、前导零与大整数不丢、公式不执行、外链不访问、语义一律 `needs_review`。
- 建议（非阻断，供 GPT 裁定）：`TableProcessor.identity()` 只校验运行清单与锁摘要，不像 `DocumentProcessor.identity()` 那样逐文件校验模型摘要——表格侧无模型文件，这样做是对的；但若将来表格运行清单引用外部资源，需补等价校验。
- 证据：`E:/Codex存储/KEICurator-audits/M3.3/evidence/glm/`，`manifest.json` 登记 17 份文件，SHA-256 `90288511333e2198f0ef9c52cb34d69d2b891461281ced1708fca09aad8b010e`。
- 下一角色：GPT 按[复核规则](../../../collaboration/roles-and-workflow.md#gpt-独立复核)核对本报告与证据。通过前不开发 M3.4、不提交本步代码、不推送。本人未提交、未 push、未部署。
