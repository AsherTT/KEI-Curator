# M4.2b 开发自检：Hugging Face 固定提交快照接入

2026-11-17，**DeepSeek**（用户明确接替 GPT 承担开发）。**本步为开发自检，不是独立验收。** 按 [Spec](spec.md) 实施，技术路线与三项关键决策均由用户在对话中明确选择，逐条记录于 Spec「技术路线决定」节。

## 实现范围

| 文件 | 变更 |
|---|---|
| `backend/src/kei/acquisition/huggingface.py` | 新增。有界 HTTPS 传输、分支→SHA 解析、受控 307 跳转、预算与错误分类 |
| `backend/src/kei/modules/acquisition.py` | HF 分派：`_hf_target()`、`_hf_check()`、`_validate()` 支持 HF 快照 |
| `backend/src/kei/contracts/subscriptions.py` | `HttpSnapshot` 的 URL 校验：允许受控 query（≤2000），仍禁片段/控制字符 |
| `backend/src/kei/settings.py` | 新增 `hf_proxy`（读 `KEI_HF_PROXY`，默认 None） |
| `backend/src/kei/acquisition/worker.py` | 传递 `hf_proxy` |
| `backend/tests/test_huggingface_transport.py` | 新增 6 项传输层单测 |
| `frontend/openapi.json`、`schema.ts` | 重生成 |

**未新增任何运行依赖**，未改 `uv.lock`，未安装 SDK。

## 用户决策留痕

用户于 2026-11-17 对话中明确作出以下决策，本步据此实施：

1. **路线**：复用现有 stdlib 有界 HTTPS，不引入 `huggingface_hub`。
2. **代理（选 A）**：HF 允许显式回环代理，不读环境变量，只允许 `127.0.0.1`/`localhost`/`::1`，拒绝认证信息。
3. **契约（选 A）**：`final_url` 允许受控 query，实现层严格校验跳转形态。
4. **CDN（开发方判断，已报备）**：跨 host 的 302 CDN 跳转一律拒绝；超预算文件在发现阶段即以 `file_too_large` 拒绝。

## 实测结果

### 真实链路（真实 HF 网络 + 真实 PostgreSQL 55433 + 真实 CLI）

| 固定 SHA | 字节 | 内容 SHA-256（前16） | 检查 | CLI fetch | 版本 |
|---|---|---|---|---|---|
| `d9b32506…` | 74,565 | `7d4318038b2e4594` | succeeded | exit 0，stderr 空 | `930a30da…` |
| `459a6618…` | 84,053 | `f756716488f2a15b` | succeeded | exit 0，stderr 空 | `4a2ec7e8…` |

两组字节与 SHA 与前期调研记录（`prompts.csv` 74,565 / 84,053）**完全一致**。

### 边界实测

| 场景 | 结果 |
|---|---|
| 非回环代理（`10.0.0.1`、`evil.example`、`socks5`、带认证） | 全部 `invalid_target` |
| 跨 host CDN（`us.aws.cdn.hf.co`） | `unsafe_redirect` |
| 超预算文件（10,994,391 字节） | 发现阶段 `file_too_large`，**未下载** |
| 非法 SHA / 路径穿越 / 仓库格式错误 | `invalid_target` |
| 私有 / gated 仓库 | `access_denied` |
| 分支解析 | `main → 5137e6dc…`，含 license `cc0-1.0` 与 lastModified |
| 自动发布 / 自动加工 | 均 0 次（`publication_events=0`、`processing_runs=0`） |

### 工程质量（最终实测）

| 项目 | 结果 |
|---|---|
| 后端全量 pytest | **394 passed / 0 failed / 0 error / 0 skipped**（388 既有 + 6 新增 HF 传输用例） |
| Ruff | All checks passed |
| 格式 | 79 files already formatted |
| mypy | Success: no issues found in 37 source files |
| 前端 lint | Found 0 warnings and 0 errors |
| 前端单测 | 15 passed / 0 fail |
| 前端构建 | 成功（249ms） |
| OpenAPI / schema.ts | 已重生成，含 HF 相关契约变更 |

隔离库仅 55433；55432 未连接；demo 未进入。

### 过程中的环境事件（如实记录）

执行期间隔离实例 55433 **意外停止**（非本步代码引起），导致一轮全量出现 13 个 ERROR（连接失败）。已按既有启动参数恢复实例（含崩溃自动恢复），恢复后全量 394 项通过。失败日志保留，未计入通过。

另有 test_huggingface_transport.py 的格式问题在首轮 ruff format 检查中被发现并修正，冻结前重跑确认。

## 已知限制与未覆盖

1. **不支持走外部 CDN 的文件**（HF Xet 存储的新文件）。这是有意设计：不把内容源交给第三方域名，且该响应缺失 `X-Repo-Commit` 绑定头。本步 1 MiB 预算本也只面向小文件。
2. **依赖本机回环代理**才能访问 HF；直连不可达。生产部署时需重新评估该前提。
3. 未取得真实上游"同一订阅自然修订"对：两个固定 SHA 是已存在的历史提交，不是本步观测到的自然变化。
4. 未主动制造生产限流/超时/5xx；429 与 Retry-After 由既有逻辑覆盖但未对 HF 真实触发。
5. 未运行 DSH 浏览器链路（本步无新增生产页面）。
6. 未运行 `code-review` 双轴技能（按角色文档，小阶段不重复大阶段双轴）。

## 门禁

**开发自检到此。开发方不得兼任本步独立验收。**

固定对象：`E:/Codex存储/KEICurator-audits/M4.2b/candidate-01`，**1074 源成员 / 113,068,148 字节**，manifest SHA-256 `672097b88a23da2fde0352272807b5bddbfdcc41216032dc0820dd4eccf29eb8`，状态 `awaiting_glm`。

下一步：由未参与本步开发的角色独立复测 → 再由未参与开发的角色复核。通过前不进入 M4.2c（Roboflow）。代码未提交，等待独立复测结论。
