# M2 独立验收交接

> **2026-11-11最终状态：M2 accepted**。DS局部复验和[GPT最终复核](codex-final-audit.md)通过，验收实现固定candidate-03。D-10已证实为探针未消费日志管道造成阻塞，非FastAPI或候选缺陷；相关计数与证据限制以最终复核为准。下文保留原冻结交接历史，后续进度见CURRENT_STATE。

日期2026-11-10。状态：**awaiting_glm**，含义为等待GLM或Deepseek独立全量测试和双轴审查。开发者为GPT（Codex，宿主未提供可核对的具体模型版本）；实际独立验收者尚未执行，不预填通过结论。当前停在M2，不进入M3，不提交或push。

> **2026-11-10 后续补充（验收元数据，不改动原交接内容）**：Deepseek（`deepseek-v4.1-flash`）已作为未参与开发的实际验收者完成全量测试与Standards/Spec双轴审查，见 [DEEPSEEK_TEST_REPORT.md](deepseek-test-report.md) 与 [DEEPSEEK_CODE_REVIEW.md](deepseek-code-review.md)。候选190个实现文件在测试前后SHA-256未变。结论：六条验收条件逐条判通过，另记 D-01～D-06 缺陷与Standards轴**10行**（经GPT重数与Deepseek复算确认；原报告汇总句误写「11条」，以此处10行为准），等待GPT最终技术复核裁定。本交接单下方的「验收矩阵」「下一角色交付」按原样保留，作为本轮实际执行的依据；执行状态以 CURRENT_STATE 为准。
>
> **2026-11-10 candidate-02 增量复测**：Deepseek已完成增量独立复测与双轴审查，见[DEEPSEEK_INCREMENTAL_TEST_REPORT.md](deepseek-incremental-test-report.md)与[DEEPSEEK_INCREMENTAL_CODE_REVIEW.md](deepseek-incremental-code-review.md)。220项中219 pass / 1 fail；实现/测试/Spec类193文件哈希未变。1 fail 为未捕获异常500响应缺三项安全头（Starlette `ServerErrorMiddleware` 在 user middleware 之外）。详情与观察项见CURRENT_STATE。

## 固定对象

- 工作区：`E:/Codex存储/KEICurator`，分支`main`，dirty；无staged变更，有unstaged及untracked实现。
- baseSHA/headSHA均为`f10f4d3f3293274c19f7bfb1807d1642e7ee157e`。本轮没有新提交；仅比较Git HEAD会遗漏整个M2增量。
- 开发前基线：`E:/Codex存储/KEICurator-audits/M2/baseline-20261110/files`；原清单同目录`manifest.json`，157文件。它包含开发前已有的第二轮设计产物，不是纯Git提交树。
- 待验收候选：`E:/Codex存储/KEICurator-audits/M2/candidate-01/files`；同目录`manifest.json`逐文件记录SHA-256、大小和Git状态，`metadata.json`记录实际冻结时间、文件数量、HEAD及工作区状态。
- 测试前后核对候选清单与工作区文件，包含新增未跟踪代码。实际实现、测试或Spec变化须产生新候选；不能用旧报告覆盖新实现。
- 冻结后仅允许独立验收报告、GPT复核记录及协作状态/HANDOFF更新，作为验收元数据单列。candidate-01原件和清单保持不变；若工作区状态文件因此与候选不同，明确列出，不声称全部哈希仍一致。

候选包含后端目录摘要/访问保护、全部前端源码/生成类型/OpenAPI/锁文件/测试/图片fixture、运行脚本、设计产物和相关文档。每个文件的staged/unstaged/untracked分类见清单及`git-status.txt`。排除本地skills、依赖、构建输出、缓存、凭据、原件与运行数据；这些不应复制进Git或候选源码树。

## 需求与标准

- Spec：[M2 SPEC](spec.md)。视觉基准：[用户选择A](../../../design/direction-approved.md)。访问依据：[本机访问决策](../../../decisions/0002-local-access-and-deployment.md)。
- Standards：根`AGENTS.md`、[角色与交接](../../../collaboration/roles-and-workflow.md)、[平台设计](../../../architecture/platform-design.md)的目录/依赖约定、前后端README及[中文提交规范](../../../collaboration/commit-convention.md)。本仓未找到额外的CODING_STANDARDS.md或CONTRIBUTING.md。
- 本地审查技能：`.agents/skills/code-review/SKILL.md`（DSH插件命令可能为`/zh-code-review`，先核实实际宿主）。按项目已约定的“未提交代码验收”使用快照diff，Standards与Spec分别审查；不要因为HEAD相同就声称无变更。

```powershell
git diff --no-index -- E:/Codex存储/KEICurator-audits/M2/baseline-20261110/files E:/Codex存储/KEICurator-audits/M2/candidate-01/files
```

退出码1表示存在差异。报告标注“未提交快照审查”，不冒称本轮执行了非空的三点Git diff。两个审查轴按技能并行独立执行，报告分别列出，不把维护建议自动当作缺陷。

## 运行环境

Windows、PowerShell7；实际检查为Node24.21.0、npm11.19.0、Python3.12.10、uv0.11.7、PostgreSQL18.6、Edge157.0.4341.42。依赖使用`backend/uv.lock`、`frontend/package-lock.json`；Starlette1.10.0及前端具体版本见锁文件。

当前是本机脚本运行，尚无Docker镜像/Compose/K8s部署文件。用户已确定后续Docker打包再K8s上线；那部分属于M7，不计入M2通过项。本机入口无账号系统，同机进程可信，不能冒称已经实现网络身份认证。

先核实实际DSH模型和`dsh-browser-cdp`插件版本与可用工具；浏览器全量验收须由实际GLM或Deepseek在DSH执行。Codex的Playwright自检不能改署名为指定插件测试。只有确认环境缺失才记录blocked；未尝试为not run。

从仓库根目录运行，缓存/临时文件都由脚本放E盘：

```powershell
./scripts/postgres.ps1 start
./scripts/backend.ps1 check
./scripts/frontend.ps1 check
# 后端pytest结束后，再独占使用同一独立测试库
./scripts/browser-api.ps1 -ResetTestDatabase
# 另一终端
./scripts/frontend.ps1 dev -BackendPort 8012
```

浏览器入口`http://127.0.0.1:5173`，测试API`http://127.0.0.1:8012`，PG回环55432。API/前端已在交接前停止，PG仍运行；需由验收者实际重新启动。旧8890离线原型服务与验收无关，不用它冒充正式应用。

`browser-api.ps1`明确只允许`kei_curator_test`；Reset会清空该独立库，不能与pytest或其它验收并行。对象在`.tmp/m2-browser/objects`，不要向业务库写合成样本。配置读取`E:/Codex存储/KEICurator-data/config/backend.env`中的测试连接；只记录字段名称，不复制/打印凭据。

开发者自动浏览器回归可用：

```powershell
$env:KEI_E2E_ISOLATED='1'
./scripts/frontend.ps1 browser
```

每轮从空测试库开始；自动化会创建合成资料，手工全量验收可另起一次重置。DSH的实际浏览器操作、截图、附件保存及原始插件调用证据仍须独立留存。

## 验收矩阵

下列独立验收状态全部为**not run**；GPT自检覆盖不替代实际验收。

| 范围 | 必须核对的行为 |
|---|---|
| 固定对象 | HEAD/dirty/完整文件清单，尤其新增前端、脚本、测试；执行前后实现哈希一致 |
| 基础回归 | 完整后端检查；前端lint、单元、类型、构建；迁移及独立测试数据隔离 |
| 本机保护 | 正常前端代理/接口页/CLI可用；非回环peer、非法Host/端口、重复头、null/跨源Origin、跨站Metadata/预检被拒绝；伪造转发头无效 |
| 真实网页攻击 | 另一个来源普通form POST不能发布ready版本；GET/fetch不能读取API或Vite代理数据；拒绝后正常工作台仍可操作 |
| 来源与许可 | 无许可不能批准；登记/批准/撤销可恢复；撤销后旧已发布版本及旧页面操作不能越过后端；来源登记响应丢失不盲目重复POST |
| 导入与恢复 | 文本/CSV/PNG/JPEG；UTF-8、空文件、超限、格式错误；来源上游时间未知不伪填；新资产登记结果不确定可回到空资产继续导入；上传响应丢失重试仍只一版 |
| 版本与发布 | 201隔离不误报通过；坏新版保留旧交付版；最新/可交付分别展示；发布、历史固定版本、撤回及不能重发；来源门禁实时生效 |
| 内容与附件 | CSV引号/逗号/多行单元格；文本HTML不执行；PNG/JPEG可预览；真实浏览器保存各类附件，核对文件名、字节和SHA，拒绝响应不能保存成数据文件 |
| 损坏与故障 | 原件缺失/篡改导致503，浏览器显示可理解错误；恢复后可重试；数据库暂不可用不会被健康200误报成数据服务正常 |
| 查找与分页 | 全库名称、类型/最新状态组合，大小写/字面%/_；跨页；最后一页发布导致筛选数量下降后自动回有效页 |
| 界面与无障碍 | 空/加载/失败/重试；1440桌面、375窄屏；键盘打开/关闭/提交、焦点恢复；无意外横向溢出；长弹窗关闭可达 |
| 范围真实性 | 无虚假实时采集或质量分；无未实现的Agent/OCR/Roboflow入口；不将本机方案当公网认证，不把构建等同部署 |

原件损坏的浏览器实际反馈/恢复尚未在自动Edge流程单独模拟，独立验收须补齐；后端相关pytest及前端文件访问单测已经覆盖拒绝规则。任意未覆盖项如实列出，不笼统宣布“全量通过”。

## GPT开发者自检证据

证据目录：`E:/Codex存储/KEICurator-audits/M2/evidence/codex-final`。`manifest.json`为日志、截图和下载文件的哈希清单；这些是测试证据，不是源码候选。

- `backend-check.log`：Ruff/格式/严格mypy及123项测试通过。
- `frontend-check.log`：lint、7项单元测试、严格类型及生产构建通过。
- `browser-check.log`：8组Edge流程通过，含真实CSV/文本/PNG/JPEG附件、许可、恢复、分页和跨站拒绝。
- `browser-api.log`、`vite.log`：实际启动/HTTP日志；`browser-artifacts/`：截图、下载、最后运行状态。
- `browser-check-initial-failure.log`记录开发过程中一次测试脚本超时：跨源fetch已被服务器403及浏览器CORS阻断，脚本却等待不会出现的response事件；已改为核对requestfailed、读取失败和服务端403，再全量8组通过。它不是被隐瞒的业务失败，也不当作最终通过日志。

M1已知P3的JPEG容错/诊断M3-Q1保持既有裁定，不在本轮伪称已修复。

## 下一角色交付

由一位未参与开发的实际GLM或Deepseek执行；建议沿前轮Deepseek接手，用户也可在DSH使用GLM。具体执行模型/版本在报告中据实填写，当前尚未调度或执行。

产出`DEEPSEEK_TEST_REPORT.md`和`DEEPSEEK_CODE_REVIEW.md`，或实际GLM对应命名；采用协作模板，包含命令/退出码、DSH插件调用、步骤/截图/附件哈希、未覆盖项与Standards/Spec两轴结论。证据放仓库外E盘并给出清单。GPT收到报告后逐条独立核实，修复实际问题；通过前不推进M3。
