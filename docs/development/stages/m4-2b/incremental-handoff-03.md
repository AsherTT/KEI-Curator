# M4.2b candidate-03：独立复测交接

2026-11-17。状态awaiting_glm。原实现DeepSeek，本轮修复GPT（含High同模型开发子代理）；GLM当前not run。本文供未参与开发的GLM实际复测，之后GPT核对报告及原始证据。**不继续M4.2c、不自动提交或推送。**

## 领取固定对象

1. 先读[当前Spec](spec.md)、[修复前5项复现](codex-resume-audit.md)、[本轮自检](self-check-03.md)。旧candidate-02不能作为本轮待验对象。
2. 候选`E:/Codex存储/KEICurator-audits/M4.2b/candidate-03`；核对metadata中的源树、实现、增量及developer-evidence清单摘要，再逐文件核对。base=head=`1fb98dba2812771faf459e42c50c5f1fb55cf6c4`，主分支codex/m3-processing，暂存为空。源码含未跟踪实现，不仅看git diff。
3. `delta-from-candidate-02.json`是本轮增量（2测试新增、4产品与1既有测试修改及文档）；`change-manifest.json`含此前M4.2a/b全部未提交范围，两者不可混称。metadata/manifest为确切源成员数与身份；不向文档回填哈希造成冻结循环。
4. 工作区与候选实现须一致。若不同，先记录实际差异与固定对象，不自行改写原候选。旧candidate、DS报告、GPT接回复核证据保留。

## 环境与执行

只使用127.0.0.1:55433/kei_curator_test；55432、实验demo、旧服务和原型保持原样。禁止直接运行会加载保留库配置的scripts/backend.ps1 check。全部临时目录、缓存、下载、证据位于E:/Codex存储。

候选`developer-evidence/work/run_checks.py`保留开发方受保护入口，可先检查源码，再由独立执行者选择新的ROUND使用；入口显式`--role`记录实际模型，不沿用GPT署名。它读取既有私密测试配置而不输出/复制凭据，先SQL确认数据库名与端口，记录命令、退出码和源哈希；若该配置不可用，实际核实后记录blocked，不把未尝试写成blocked。不要覆盖已有轮次。

```powershell
# 在主工作区执行；先核对脚本与候选清单一致，临时产物全部在E盘。
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONUTF8='1'
$env:TEMP='E:/Codex存储/KEICurator/.tmp'
$env:TMP=$env:TEMP
& .\backend\.venv\Scripts\python.exe -B .tmp/m42b-fix-20261117/run_checks.py glm-migration-001 migration --role 'GLM independent tester'
& .\backend\.venv\Scripts\python.exe -B .tmp/m42b-fix-20261117/run_checks.py glm-full-001 full --role 'GLM independent tester'
& .\backend\.venv\Scripts\python.exe -B .tmp/m42b-fix-20261117/run_checks.py glm-frontend-001 frontend --role 'GLM independent tester'
& .\backend\.venv\Scripts\python.exe -B .tmp/m42b-fix-20261117/run_checks.py glm-real-003 real --role 'GLM independent tester'
```

上述是可复验入口，不是已执行GLM结果。`--role`同时写入新生成的real-ledger，按实际执行者填写，不能把旧开发ledger改署GLM。数据库业务测试与真实链路依次执行，避免TRUNCATE清理彼此数据。执行migration会往返隔离库；生产保留库不可使用。

## 必测矩阵

| 面向 | 独立验证内容 |
|---|---|
| F-1 固定性 | 默认main→check→acquire→真实CLI成功；分支移动后旧/新任务各导入固定字节；失败重试、实际中断recover/retry不访问可变上游；显式SHA旧快照兼容及篡改拒绝 |
| 元数据精确性 | data/train.csv等目录文件不依赖根tree/第一页；paths-info POST仅目标路径；feature/data整体编码，逃逸拒绝 |
| F-2 截止 | resolve/check/fetch/redirect共用45秒；持续慢body/header/chunk、CONNECT/TLS受剩余预算约束；成功/失败不留活动计时器。区分缩短预算回归和实际45秒测试；评估并记录DNS/TCP系统调用边界，不把它们虚称硬截止通过 |
| F-3/F-4 HTTP | 429秒数/未来和过去HTTP-date/无效值；单值合法chunked；多值TE/CL、TE+CL、非法TE/CL均拒绝 |
| F-5 错误语义 | 超1 MiB明确file_too_large、不推进检查点、不留获取任务/CAS；真实main prompts.csv超预算仍拒绝 |
| 真实链路 | main README与两份历史CSV：真实HF/API/CLI/PG/CAS，保存三份原始字节及摘要/许可/固定SHA，重复同版本；不发布/不加工、许可撤销拒绝 |
| 工程回归 | 后端全量（当前478项，不能和分组叠加）；Ruff/format/mypy/ORM/迁移往返；OpenAPI导出和生成类型与候选一致；前端lint/15单元/类型/构建 |
| 打包隔离 | 派生交付只在当前配置的存储根内建临时目录、发布下载正常且结束后清理；不写共享硬编码目录 |
| 范围保全 | 官方来源源码不变、原M4.2a观测恢复回归通过；无SDK/依赖/API字段/迁移增量；仅55433，demo/55432不动 |

结果按实际情况填passed/failed/not run/blocked，并附提交、工作区与候选身份、执行脚本哈希、命令/时间/退出码、JUnit及原始响应。新增报告建议`glm-incremental-03-test-report.md`，在阶段索引登记；独立角色可补针对性反例，不能仅抄开发通过数。大阶段双轴审查仍按[角色规则](../../../collaboration/roles-and-workflow.md)另行完成。

独立测试失败先修本步；通过后交GPT核对报告、代码及证据再决定M4.2b门禁。当前保持未提交与awaiting_glm。
