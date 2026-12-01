# H6 Roboflow 原包与成员清单恢复

2026-11-22，GPT Codex 开发自检通过。固定候选为 **H6/storage-restore-04**，状态为 **awaiting_glm**。GLM 独立测试与 GPT 报告复核均为 **not run**。[H6 存储约束](spec.md#h6后续阶段的设计约束) · [M4.2c 验收](../m4-2c/codex-final-audit-02.md) · [前序 H6 验收](h6-storage-restore-03-final-review.md)

## 开发自检

前序演练从原件、加工输入、加工产物和发布 ZIP 四处枚举引用。Roboflow 在导入前已把原包和成员清单的引用写入获取任务快照，此时这四张表都没有记录。本轮在这一停点读取数据库已登记的两个引用，使用前序的 PostgreSQL 导出、事务恢复、行指纹和 CAS 复制方法验证成对恢复。

使用已验收 M4.2c/candidate-02 的 161 个冻结源文件、Packages v5 COCO 真实原包和原成员清单。发现结果取自固定样本，导出接口和下载传输由本地替身提供。实际运行冻结版本的离线检查器、获取服务、Catalog、PostgreSQL 和 CAS。通过受控异常停在 Catalog 导入之前，快照已登记，尝试仍为 running。

| 项目 | 自检实测 |
|---|---|
| 样本与备份 | 原 ZIP 2,652,645 B，清单 23,872 B。两个 CAS 对象共 2,676,517 B。复算 110 个 ZIP 成员的 CRC、大小及 SHA-256，均与固定清单核验通过。 |
| 空 schema 恢复 | 从空 schema 和空 CAS 目录开始。归档含 16 个表数据项，导出前、恢复后和再次执行迁移后均为 `0006_roboflow_export_state`。恢复后的 16 项表指纹及任务的两个对象引用与备份前一致。 |
| 只有成员清单 | 恢复中断尝试后申请获取，结果为 `failed / snapshot_unavailable`，无 Catalog 导入、无版本登记。 |
| 只有原 ZIP | 第二次申请同一固定任务，结果为 `failed / snapshot_unavailable`，无 Catalog 导入、无版本登记。 |
| 补齐与重复获取 | 补齐后获取成功。再次申请返回 HTTP 200，复用同一成功尝试与版本 ID。仅调用 Catalog 导入一次，只登记一个带 `acquire:<task_id>` 键的原件版本，重复获取前后各表指纹一致。恢复及重复请求期间的上游导出和下载调用均为零。 |
| 隔离与收尾 | 只在核实后的 `127.0.0.1:55433/kei_curator_test` 上持排他测试租约运行。两份临时 schema 和工作目录已移除，新租约可用，后置检查为零其它客户端和零其它测试锁。`public` 的 16 表指纹前后一致，迁移版本为 `0007_acquisition_schedule`。55433 停回离线，55432 监听状态与入场一致。 |
| 入口与格式 | 五项离线入口检查通过，包括帮助、缺少输出参数、受保护输出目录、有效空目录缺测试配置、参数冲突。固定输入核验、Ruff 检查和格式校验通过。 |

直接调用启动控制程序时，55433 已启动，调用端仍等待输出关闭。核实进程、端口和空闲租约后停回离线，再沿用隐藏控制进程启动并完成演练。首次启动与安全收尾保存在初次运行记录。

本步涵盖一个真实 COCO 样本的本机成对恢复。在线写入协调、生产权限、异机整库、规模和恢复时限归 M7。浏览器验收不适用，本轮通过本地 API 和获取服务演练固定存储数据。已核对 pgBackRest 的物理备份与 WAL、restic 的文件完整性校验和 Roboflow 官方 SDK 的上游操作。本次沿用项目现有 PostgreSQL 18.6、CAS、测试租约和离线检查器。[pgBackRest](https://github.com/pgbackrest/pgbackrest) · [restic](https://github.com/restic/restic) · [Roboflow Python](https://github.com/roboflow/roboflow-python)

## 固定对象与原始证据

- 分支为 codex/m3-processing，baseSHA 与 headSHA 均为 1fb98dba2812771faf459e42c50c5f1fb55cf6c4。本轮开发实际为 gpt-6.2-sol / max。原生接续会话 `01a202d9-44dc-7071-b194-364dd7c8fcce`，源会话 `01a1ef29-1b07-7630-be27-74f61da1aa81`，两者均计入开发参与历史。
- 固定对象位于 E 盘项目 `.tmp/project-hardening-h6/candidate-04/`。`manifest.json` 的 `files` 绑定演练脚本、源和样本清单、已验收前序回执、当前交接及开发原始证据。产品源码增量为空。GLM 按协作状态中的清单摘要核对固定对象。
- `.tmp/project-hardening-h6/roboflow-dev-04-retry/` 保存 `result.json`、归档目录列表、命令退出及 `backup/`。同级 `roboflow-dev-04-retry-control/` 保存启停、离线入口、后置检查、完整退出码及 `evidence-recheck.json`。首次启动和安全收尾在同级 `roboflow-dev-04-control/`。

## GLM 独立复验

1. 记录实际测试模型、原生会话、分支与 HEAD。核对候选清单摘要及 `files` 的路径、大小和 SHA-256。用 `--verify-inputs` 核对 161 个产品源文件、证据中的快照、真实原包、原清单及 110 个 ZIP 成员。独立保存命令、输出和退出码。
2. 按[前序隔离库与启停说明](h6-storage-restore-handoff.md#glm-独立复验)检查 55433 空闲、磁盘实例标识 `7708048035022225280`、用户 `kei_m3_audit` 和用途标记 `KEICurator disposable test database v1`。使用既有 E 盘 PostgreSQL 18.6 与 H4 固定运行环境。离线时使 `pg_ctl` 在单独的隐藏控制进程中启动现有测试实例，只监听 `127.0.0.1:55433`。记录离线状态、PID 与监听归属。与其它测试错开。
3. 从项目根目录按下列方式运行。输出目录须为空，启动及运行日志在同级控制目录。`KEI_TEST_ENV_FILE` 指向现有私有测试配置。

   ~~~powershell
   $base = (Resolve-Path -LiteralPath '.tmp/project-hardening-h6').Path
   $run = Join-Path $base ('roboflow-glm-' + [Guid]::NewGuid().ToString('N'))
   $logs = $run + '-control'
   New-Item -ItemType Directory -Path $run,$logs | Out-Null
   $env:TEMP = $logs
   $env:TMP = $logs
   $env:PYTHONUTF8 = '1'
   foreach ($name in @('KEI_TEST_DATABASE_URL','KEI_TEST_DATABASE_SYSTEM_ID','KEI_TEST_STORAGE_ROOT','KEI_TEST_RUN_CONTEXT','KEI_DATABASE_URL','KEI_STORAGE_ROOT','KEI_ROBOFLOW_API_KEY','PYTHONPATH')) {
       [Environment]::SetEnvironmentVariable($name, $null, 'Process')
   }
   $env:KEI_TEST_ENV_FILE = (Resolve-Path -LiteralPath '.tmp/project-hardening-h4/workspace-03/.tmp/test-database.env').Path
   $python = '.tmp/project-hardening-h4/workspace-03/backend/.venv/Scripts/python.exe'
   $script = Join-Path $base 'candidate-04/restore-roboflow.py'
   & $python -B $script --verify-inputs *> "$logs/input-check.log"
   $inputExit = $LASTEXITCODE
   Set-Content -Encoding utf8NoBOM -LiteralPath "$logs/input-check.exit" -Value $inputExit
   if ($inputExit -ne 0) { throw '固定输入校验失败' }
   & $python -B $script $run *> "$logs/restore.log"
   $restoreExit = $LASTEXITCODE
   Set-Content -Encoding utf8NoBOM -LiteralPath "$logs/restore.exit" -Value $restoreExit
   if ($restoreExit -ne 0) { throw '演练失败，查看原始日志' }
   ~~~

4. 核对备份 SHA-256 和两份 CAS 内容。用 `pg_restore --list` 确认 16 个 TABLE DATA 项，独立查看归档中的 `alembic_version` 行和任务的两个固定摘要。核对两个缺件状态、零恢复期上游调用、补齐后一个原件版本及重复请求。记录临时资源、连接、租约和 `public` 前后指纹。
5. 收尾时仅停止本轮启动且 PID 仍匹配的测试实例，确认停回离线或保持入场状态。重新核对固定对象摘要。保存 GLM 原始报告与证据，交 GPT 复核。
