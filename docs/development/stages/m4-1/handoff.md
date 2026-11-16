# M4.1 交给 GLM：订阅与检查任务基础

2026-11-15。状态 **`awaiting_glm`**。开发者 GPT（Codex）已完成 [自检](self-check.md)；独立测试 **not run**。用户已用“可以的，开发吧”批准 [M4 原型](../../../design/direction-approved.md#m4来源订阅与持续取数流程2026-11-15)，本次在开发后交 GLM 实测，不再等待设计确认。**不要进入 M4.2、创建提交或推送。**

## 先固定测试对象

1. 读取 [M4.1 Spec](spec.md)、[M4总体范围](../m4/spec.md) 及 [角色规则](../../../collaboration/roles-and-workflow.md#大阶段与小阶段)。主工作区 `E:/Codex存储/KEICurator` / `codex/m3-processing`，base=head=`9a3dd7f9f08a322c6bd2f081483fe492d214b70d`，暂存为空；HEAD diff 包含已验收但未提交的 M3，不能将全部差异算成 M4.1。
2. 待测对象为 `E:/Codex存储/KEICurator-audits/M4.1/candidate-01`：`files/` 是完整源树，`manifest.json` 固定全部源成员；`delta-from-baseline.json` 相对本步开工基线列明新增/修改/删除；`implementation-manifest.json` 固定后端/前端/scripts实现范围。文件数、摘要、时间以 `metadata.json` 为准。
3. 预实现基线 `E:/Codex存储/KEICurator-audits/M4.1/baseline-01/manifest.json`，1038成员，SHA-256 `e9395d95f665b981b08b05e09a1315d539c4cbbd3ad69b1d6b774cd10d06bd9b`，只有哈希，没有完整文件副本。既有源码可结合 M3候选及M4原型固定对象追溯。候选完整包含所有本步未跟踪实现和测试，不依赖先创建 commit。
4. 测试前核对候选及工作区文件哈希，测试后再核对实现清单；新报告/日志/当前状态变化另记，源代码发生变化就先重新固定待测对象。候选原始字节不回写。开发者清单在自检之后生成，不能冒称开发者每轮都留存了完整测试前哈希快照；GLM本轮须记录自己的前后核对。

## 本步改动和预期

产品增量为五张表及迁移、输入/读模型、持久业务服务、HTTP路由、独立检查CLI、bootstrap接入、测试清库顺序、49项新增测试及OpenAPI/TypeScript生成文件。具体路径以增量清单为准；既有数据库模型只追加，生产页面没有改动。

这是**订阅/检查持久化基础**。默认生产 CLI 未接外部连接器，`run` 应持久记录 failed / `connector_unavailable` 并退出1；内部可信 checker 的成功测试证明 PostgreSQL 原子提交与恢复契约，不证明已联网。API只排队/查询，不接收checker结果，不提供execute/recover接口；发现任务仅 `discovered`，不写原件、版本、CAS或发布事实。不要为了让默认CLI“通过”伪造外部响应、开放HTTP结果注入或放宽许可。

## 隔离环境与复验入口

本轮只允许对 **127.0.0.1:55433 / kei_curator_test** 的可丢弃样本运行迁移、回退及TRUNCATE。既有55432中有要保留的数据；不要直接使用会加载原backend.env并覆盖连接的 `scripts/backend.ps1 check`。不要并行运行共享该测试库的其它套件。

凭据沿用本机受控文件 `E:/Codex存储/KEICurator-audits/M3/independent-runtime/secrets/pw.txt`，不复制到报告。现有复验脚本 `E:/Codex存储/KEICurator/.tmp/m41-20261115/run_checks.py` 及其 `check_migration.py`、`check_schema.py` 在候选 `developer-evidence/work/` 有不可变副本；如原临时脚本缺失，只恢复这三份到该E盘位置，并先核对其冻结哈希。它们硬性查询端口/库名，所有日志和临时目录写E盘，运行前仍需确认环境身份。以下从仓库根目录执行，输出目录使用从未存在过的新轮次名：

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:TEMP = 'E:/Codex存储/KEICurator/.tmp'
$env:TMP = $env:TEMP
& .\backend\.venv\Scripts\python.exe -B .tmp/m41-20261115/run_checks.py glm-targeted-001 targeted
& .\backend\.venv\Scripts\python.exe -B .tmp/m41-20261115/run_checks.py glm-full-001 full
& .\backend\.venv\Scripts\python.exe -B .tmp/m41-20261115/run_checks.py glm-frontend-001 frontend
```

每条命令结束后检查退出码，失败先停止并记录，再决定下一步；不要以最后一条退出0掩盖前项失败。`targeted` 实际迁移往返及新增集成；`full` 执行 Ruff/format/mypy、ORM对照及全部后端pytest；`frontend` 会重新生成OpenAPI/类型，再跑lint/单元/tsc/build，生成文件必须与冻结契约一致。当前预计49项新增、324项后端、15项前端单元，**以GLM实际收集执行结果为准**。

旧API8022/Vite5183是M3验证服务，尚未加载本步代码；不能用它们的404判定新接口失败，也不能据此冒称新接口已测。本步 TestClient/独立子进程直接加载当前源码；若另起API，使用E盘独立配置/日志和空闲新端口，记录PID、源码、库与存储身份。实验 `KEICurator-demo` 及其服务保持原样。本步没有新增生产页面，DSH新增UI流程不适用；M4.0原型点击结果不能充当业务实测。

## 必须核对的链路

按 Spec 验收表逐项执行并记录具名用例、关键断言与未覆盖项。尤其核对：

- 创建/查询/暂停和恢复；同键幂等、异请求冲突、跨来源资产拒绝；HTTP不能提交游标、版本观察或执行结果。
- 实际PG成功提交五类事实，0新任务为unchanged；同版本多次观察但不重复任务；上游时间缺失保持空，系统成功检查时间独立；内部opaque游标保留首尾空白。
- 许可在排队、运行及checker回调中撤销；非法/超量/重复结果、未知异常均不部分提交，错误不泄漏原文；成功execute重放不重复checker。
- 并发创建/排队只保留一份；活动执行锁不能被recover抢走；真实worker子进程终止后running残留可由生产CLI恢复，再重试并由新服务读取完成；尝试历史和原游标保留。
- 后续成功推进checkpoint revision后，旧失败检查不能重试回退；没有原件/资产版本/发布写入；迁移降级不删除旧表；最终ORM和生成API一致。

开发者原始日志、JUnit、失败轮次和临时产物在候选 `developer-evidence/`。原始首轮43通过5失败及后续修复均保留；最终完整结果为 `full-002` 的324通过。开发者没有逐操作SQL/控制台全账本，GLM若形成更细证据应注明本次新执行，不补造旧记录。

## 交回条件

在本目录新增 `glm-test-report.md`（或清楚命名的实际模型报告），保存E盘原始执行/日志/关键产物及SHA清单，记录实际模型、时间、库/服务、测试前后实现哈希、每项结果和范围。未执行 `not run`，确认环境阻塞才写 `blocked`。本小阶段不要求重复整个M3双轴审查；M4.4大阶段仍须独立全量和Standards/Spec审查。

报告交回 GPT 核对代码、结论与证据。失败在 M4.1 修复并复测；**GLM通过且GPT复核通过后才开始M4.2a真实官方来源接入**。真实外部连接器、Dagster及生产UI在本轮报告单列尚未实现；不得据本次自检填成通过。提交、推送仍分别按用户授权。
