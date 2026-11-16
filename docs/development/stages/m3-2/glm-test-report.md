# M3.2：GLM 独立测试报告

日期：2026-11-13（北京时间）。执行者：**GLM**（本次会话实际承担 GLM 测试职责；宿主未提供可核对的具体模型版本，故不虚构版本号）。状态：**通过，未发现阻断缺陷**。本报告不宣布阶段 accepted；最终技术复核仍由 GPT 执行。

## 身份与独立性

- M3.2 由 GPT（Codex，含同模型开发子代理）开发并自检；本人**未参与 M3.2 开发**，本次为对他人实现的独立测试。
- 按[角色与交接](../../../collaboration/roles-and-workflow.md)，小阶段测试不替代大阶段全量验收与双轴审查；本报告只覆盖 M3.2 这一小阶段。
- 开发者自检见[self-check.md](self-check.md)；其数字不自动采信，本报告所有结论来自本人实际执行。

## 固定对象与一致性核对

| 项目 | 实际结果 |
|---|---|
| 工作区 | `E:/Codex存储/KEICurator`，分支 `codex/m3-processing` |
| baseSHA = headSHA | `9a3dd7f9f08a322c6bd2f081483fe492d214b70d`（`git rev-parse HEAD` 实测） |
| staged | 空，与交接一致 |
| 候选 | `E:/Codex存储/KEICurator-audits/M3.2/candidate-01`，45 文件 / 569,932 字节 |
| metadata 冻结时间 | `2026-11-13T12:49:25.729597+08:00` |
| manifest SHA-256 | `35b8085ae0734bf8933d15d1679af632401f72da654d22379ee4fdf3ceebe7a5`，与 `metadata.json.manifestSha256` **一致** |
| 逐文件哈希 | 45 份全部核对：missing=0，mismatch=0 |
| 测试前漂移 | **drift=0/45** |
| 测试后漂移 | **drift=0/45**（26 个实现文件全部 0 漂移，无验收元数据外改动） |
| 模型 bundle | `bundle.json` SHA-256 `5fe8ecba…`，与交接、metadata、运行记录三方一致 |
| delta-from-m31 | added 18 / modified 15 / unchanged 12 / removed 0，与 manifest 相符 |

## 环境

Windows；PowerShell 7；Python 3.12（API 环境 `backend/.venv`，解析环境 `backend/document-runtime/.venv` 独立）；PostgreSQL 18.6 @ `127.0.0.1:55432`；Node.js 24.21.0。数据库**只用 `kei_curator_test`**；业务库未连接、未迁移、未重置。

隔离方式：独立 uvicorn 监听 `127.0.0.1:8012`，`KEI_STORAGE_ROOT` 指向 `evidence/glm/objects`；迁移只对测试库执行到 head 并 TRUNCATE 测试库业务表。测试结束后服务已停止。

## 执行记录

| 检查 | 实际命令/方式 | 结果 | 证据 |
|---|---|---|---|
| 后端全量 | `./scripts/backend.ps1 check` | **pass**：ruff check 通过、ruff format 39 文件已格式化、mypy strict 22 源文件无问题、**pytest 171 passed**（22.21s） | `backend-check.log` |
| 前端全量 | `./scripts/frontend.ps1 check` | **pass**：oxlint 53 文件 0 警告 0 错误、单元 **15/15**、`tsc --noEmit` 与生产构建通过 | `frontend-check.log` |
| 真实样本链路 | `./scripts/documents.ps1 check` | **pass**：**12 组真实 Docling 场景** + **2 组真实生产 CLI 链路** | `documents-check.log` |
| 探针 A：内容真值独立核对 | `glm_probe_content.py` | **19/19 pass** | `content-run.log`、`glm-content-results.json` |
| 探针 B：纵向链路与契约 | `glm_probe_vertical.py` | **26/26 pass** | `vertical-run.log`、`glm-vertical-results.json` |
| 探针 C：进程监督与预算 | `glm_probe_supervision.py` | **15/15 pass** | `supervision-run.log`、`glm-supervision-results.json` |
| 探针 D：子进程环境隔离 | `glm_probe_env.py` | **11/11 pass** | `env-run.log`、`glm-env-results.json` |

计数单位：pytest 171 例、前端单元 15 例、真实文档场景 12、真实 CLI 链路 2、探针断言 71 条（19+26+15+11），**互不相加**。

**计划总数 171+15+12+2+71 = 271；pass 271；fail 0；blocked 0；skipped 0；not run 0。**

## 覆盖映射（Spec 矩阵 → 实测）

| Spec 验收面 | 本人实际覆盖 | 结论 |
|---|---|---|
| 数字/扫描 | `digital.pdf` OCR off：中英文字、`1,234.50`/`12.5%`/`12,345,000`/`98.76`/`kg` 全部命中；**3×3 表格 9 单元格逐项一致**；阅读顺序单调；OCR 调用 **0**。`scanned.pdf` auto：真值 4 项全中，**3 次推理、14 个单元** | pass |
| 按需/旋转 | `mixed.pdf`：原生页 OCR 单元 **0**、扫描页 **14**，两页关键数字保留。`force`：两页均实际 OCR（2 次调用、16 单元）。`rotated.pdf`：产出 `orientation_review` 且带 5 个具体 `#/texts/*` ref，语义仍 `needs_review`，方向观测值全为 0（说明未可靠识别整页旋转），**未记语义通过** | pass |
| 外部样本 | DocLayNet 单页：13 个附件摘要与 manifest 全一致；**3 个选定片段文字与坐标中心均命中**（±2pt，page=1） | pass |
| 错误/预算 | 6 类错误路径独立复验：损坏/加密→`document_invalid`、空白→`document_empty`、扫描 off→`document_empty`、页数超限→`document_limit_exceeded`、1 秒预算→`document_timeout`；**均 failed、错误码正确、产物 0、CLI rc=1**；后续失败不改写先前成功记录 | pass |
| 进程监督 | 真实 Job 峰值 **1.29 GiB**、预算 8 GiB；超时 1.28s 结束且临时目录清理；**256 MiB 小 Job 下 512 MiB 分配被拒（rc=3 MEMORYERROR）**；`CREATE_SUSPENDED`（`creationflags=0x8000004`）加入 Job 后才恢复；产物 4 份共 14,672 字节 ≤ 16 MiB | pass |
| 真实纵向 | HTTP 只入队（queued、0 产物）→ 真实 CLI → 真实 Docling → **四产物 CAS 摘要/字节/血缘/可用性 4/4 正确**；固定 `docling-pdf@2.150.0` / `m3-pdf-1` / `docling-cpu-bundle` / revision 摘要 | pass |
| 回归 | 后端 171（含既有 143）、前端 15 + lint/type/build；空请求 `{}` 仍选 `input-manifest@1`；`docling-pdf` 省略版本取 `2.150.0`；**9 类非法契约全部 422** | pass |

## 我主动加测的定向项

| 疑点 | 实测结论 |
|---|---|
| 解析子进程是否真的不继承数据库变量 | 拦截 `subprocess.Popen` 捕获产品实际传入的 env：**19 个变量，无任何 `KEI_*`/`PG*`/`DATABASE_URL`/`PYTHONPATH`**；父进程确实持有 `KEI_*`（对照组有效） |
| 缓存是否真的落 E 盘 | `HF_HOME`/`TORCH_HOME`/`XDG_CACHE_HOME` 全部指向 `E:\Codex存储\工具缓存`；`TEMP`/`TMP` 指向 E 盘工作目录 |
| 是否真的强制离线 | `HF_HUB_OFFLINE=1`、`TRANSFORMERS_OFFLINE=1`、`OMP_NUM_THREADS=2`、`MKL_NUM_THREADS=2` |
| `source-map` 的 `charspan` 语义 | 实测为**块内、按原始文本（含空格）**的字符区间，每块从 0 起算且长度等于该块文本长度；表格块为 `[0,0]` |
| 隔离 PDF 能否被加工绕过发布门禁 | 不能。PDF 以 text 类型导入时因 UTF-8 检查处于 `quarantined`，发布返回 409「质量检查失败的版本不能发布」——符合 Spec「原件发布/许可规则不放宽」 |

## 探针自身缺陷（如实记录，不计为产品缺陷）

执行中出现 4 次失败，经复现确认**均为本人探针缺陷**：

1. `glm_probe_content.py` 首轮把 `charspan` 当全文偏移 → 实际是块内区间，修正后通过。
2. 次轮按去空格后的长度比对 → 实际按原始文本（含空格）长度，修正后通过。
3. `glm_probe_vertical.py` 首轮幂等键含中文 → HTTP header 只能 latin-1 抛 `UnicodeEncodeError`，改用序号后通过。
4. 次轮假设可发布 PDF 版本 → 实际隔离版本按规则不可发布（409），这是**正确产品行为**，修正断言后通过。

此外一次工具调用被外部中断（发生在首个真实 Docling 解析期间），重跑后通过；服务全程未重启。

4 次首轮失败日志均保留（`content-run.log`、`vertical-run.log` 为最终版；失败过程见本报告记录），不删改。

## 未覆盖与限制

- 未执行浏览器/DSH：本步无新增前端页面，Spec 明确「没有浏览器/DSH 通过声明」。
- 未验证复杂跨页表格合并、其它旋转角度/竖排、更多字体与语言、全行业文档或全 DocLayNet 准确率——Spec 已声明不在此步范围。
- 未验证 8 GiB 预算被真实撑爆时的全部原生错误分类（只验证了 256 MiB 小 Job 的拒绝分配路径）。
- 未验证 Linux 内存硬限制、断电、恶意代码沙箱、垃圾回收、多实例部署。
- 未验证派生发布/下载与人工核对接口（本步无此入口）。
- 未做首次联网下载冷启动或吞吐压测；峰值内存为单次解析观测，不是容量保证。
- 记录级限制：`api-8012.log` 因服务仍在写入未纳入证据哈希清单。

## 结论与交接

- 对 M3.2 小阶段验收条件的结论：**通过**，271/271 实测通过，0 失败，未发现阻断缺陷。
- 关键限制已确认被诚实标注：旋转样本的表格转置/双栏顺序偏差**保留并提示待核对**，所有解析语义一律 `needs_review`，未冒称内容正确或允许发布。
- 建议（非阻断，供 GPT 裁定）：`documents.py` 的 `identity()` 每次 convert 都重算全部 13 个模型文件摘要（416 MB），单次约数百毫秒；当前正确性优先，若后续需要高频解析可考虑按 mtime/size 缓存，但须重新评估摘要语义。
- 证据：`E:/Codex存储/KEICurator-audits/M3.2/evidence/glm/`，`manifest.json` 登记 19 份文件的字节与 SHA-256。
- 下一角色：GPT 按[复核规则](../../../collaboration/roles-and-workflow.md#gpt-独立复核)核对本报告与证据。通过前不开发 M3.3、不提交本步代码、不推送。本人未提交、未 push、未部署。
