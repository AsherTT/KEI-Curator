# M4.2a candidate-02：损坏快照恢复的增量复测

2026-11-16。状态 **`awaiting_glm`**（等待独立复测的通用状态）；用户已指定Deepseek完成本阶段测试，本轮可由其继续复测并署实际角色，GLM本步仍`not run`。GPT对[原DS报告](deepseek-test-report.md)的[复核裁定](codex-report-audit.md)已完成，正常矩阵证据有效，但坏快照恢复问题须修复后复测；**当前不进入M4.2b、不提交/推送**。

## 修复范围和预期

原候选`candidate-01`、原DS报告及`deepseek-evidence-20261116T062838Z`均不改写。新完整候选固定于`E:/Codex存储/KEICurator-audits/M4.2a/candidate-02`，以其metadata/manifest为确切身份，`delta-from-candidate-01.json`只标本轮差异，不将全部M3未提交代码算作新增。工作区仍`codex/m3-processing`，base=head=`9a3dd7f9f08a322c6bd2f081483fe492d214b70d`，暂存为空。

本轮仅修改三个后端文件、同步两个API生成文件，新增一个测试文件；无数据库迁移、无网络传输或生产UI变化：

- `AcquisitionTaskRead`新增`snapshot_status=not_saved/available/invalid`。非法结构或revision/representation不符时返回`invalid`和`snapshot=null`，历史及尝试仍可读；available只表示该元数据校验，不保证CAS完整、来源准入或所有业务绑定。
- 获取申请/执行对快照缺失、结构非法、固定URL/文件名/版本不符归`snapshot_unavailable`；权限/来源错误保留`source_not_allowed`。申请拒绝409；queued尝试执行后持久failed，CLI输出固定JSON退出1，不输出验证堆栈或坏数据原文。
- `recover-fetch`即使快照无法解析，也可将无活执行者的running收为interrupted，保留完整历史和原损坏JSON；原快照无效时重新申请仍409。没有自动修复、重抓上游或替换latest。

## 开发自检及继承

实际结果以候选`developer-evidence/`中的原始执行日志/JUnit/前后哈希为准，工作轮次为`.tmp/m42a-20261116/checks/codex-snapshot-full-001/`和`codex-snapshot-frontend-001/`。完整后端380项通过，耗时147.96秒，含原355项及新增25项，无失败/错误/跳过；Ruff、格式、mypy及ORM对照通过。前端15单元、lint/tsc/build和契约重生成通过，两轮全部退出0。上述均为开发自检。

新增测试`backend/tests/test_acquisition_snapshot_recovery.py`：8种损坏分别覆盖申请前、queued后真实CLI fetch、SQL构造遗留running后真实CLI recover-fetch，另含成功历史损坏后仍可读，合计25项。该组running由SQL明确构造，**不是实际杀进程试验**；原31项官方用例中的两个真实子进程中断与其余355项均保留在全量回归。每项核对状态提交、固定错误、原JSON未改、无新版本/发布、错误时不联网换目标。

原DS四轮的31/355后端、15前端、真实2资源35步骤已逐文件核实；源1060、开发证据936及DS证据1237摘要一致。原真实来源/HTTP传输/迁移与本轮未变范围可按证据继承；本轮没有重复真实上游下载或迁移往返，不把旧事实说成新执行。新候选的独立复测尚未执行。

## 独立复测步骤

1. 核对candidate-02的完整源树及实现清单与工作区，记录实际角色和测试前后哈希。单独记录新增报告/状态变化；原冻结对象不回写。
2. 只使用127.0.0.1:55433的`kei_curator_test`；55432和demo不操作。与其它同库测试串行，沿用原[交接单](handoff.md)的E盘配置、凭据引用、禁止回显秘密及环境防护。
3. 原冻结`run_checks.py`未改，可从仓库根运行新轮次：

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONUTF8 = '1'
$env:PYTHONIOENCODING = 'utf-8'
$env:TEMP = 'E:/Codex存储/KEICurator/.tmp'
$env:TMP = $env:TEMP
& .\backend\.venv\Scripts\python.exe -B .tmp/m42a-20261116/run_checks.py deepseek-snapshot-full-001 full
& .\backend\.venv\Scripts\python.exe -B .tmp/m42a-20261116/run_checks.py deepseek-snapshot-frontend-001 frontend
```

每条退出非0先停下保存失败证据，不以最后一步成功掩盖前一步失败。全量预计380项＝355既有+25新增，按实际收集结果记录。生成后的OpenAPI/schema应与新候选一致，不与旧candidate-01比较。

4. 针对DS原`probe-execute-attribution`和`probe-recovery-path`的根因自行复验：非法SHA/路径文件名等不再返回模型异常；queued→failed必须真正提交，未导入版本；坏元数据的遗留running可恢复而不用先改DB，之后申请仍拒绝。合法形状但固定URL/摘要版本不匹配同样归snapshot_unavailable。读取不得暴露非法对象，原JSON保留，不要为了让获取成功而修坏行或切latest。
5. 本目录新增`deepseek-incremental-02-test-report.md`（实际是其它指定角色则按实际署名），保存E盘原始执行、JUnit、CLI输出/退出码及前后哈希；证据清单排除自身。复测前未核实环境记not run，确实无法执行才记blocked。

GPT核对新报告和原始证据通过后才推进HF；小阶段复测不代替整个M4全量与双轴验收。HF本轮仅只读调研准备，无SDK安装或生产接入。
