# H6 存储恢复演练与独立复验

2026-11-20，GPT Codex 开发自检通过。`H6/storage-restore-01` 待 GLM 独立复验。演练在已验收的 H4/candidate-03 上验证 PostgreSQL 元数据与 CAS 引用文件成对恢复。[H6 存储约束](spec.md#h6后续阶段的设计约束) · [H4 最终复核](h4-codex-review-06.md)

## 开发自检结果

使用现有 PostgreSQL 18.6 的 `pg_dump --format=custom --schema=...` 和 `pg_restore --single-transaction`。备份前结束合成场景的写入，逐对象校验 SHA-256 与大小。恢复到空 schema 和空对象根，随后通过现有 API 核对交付策略。PostgreSQL 官方实现与本机工具匹配，pgBackRest 的物理备份和 WAL 归档留待部署范围评估。[PostgreSQL 源码](https://github.com/postgres/postgres) · [导出](https://www.postgresql.org/docs/18/app-pgdump.html) · [恢复](https://www.postgresql.org/docs/18/app-pgrestore.html) · [pgBackRest](https://github.com/pgbackrest/pgbackrest)

| 用例 | 实际结果 |
|---|---|
| 元数据备份与空 schema 恢复 | `pg_dump`、`pg_restore` 均退出 0，15 张表的行数和排序后的行内容摘要逐项一致。 |
| CAS 备份与还原 | 6 个对象、9,134 B，覆盖本场景中被元数据引用的原件、产物以及两个发布 ZIP。未引用对象与暂存文件留在合成源目录，备份对象清单无这两项。 |
| 同一资产的 v1 旧发布 | 只有元数据时下载返回 409。CAS 补齐后 API 返回 200，下载 4,220 B，版本、发布 ID、ZIP、manifest 和成员摘要与备份前一致。 |
| 同一资产的 v2 已撤回发布 | 恢复后历史保留撤回理由及时间，下载继续返回 409。 |
| 恢复对象损坏 | 修改恢复副本的 ZIP 一个字节后下载返回 409。由校验通过的备份重取后恢复 200 和原摘要。 |
| 隔离与收尾 | 演练退出 0，临时 schema 与工作对象目录均移除，备份包留证。`public` 的 15 张表内容摘要前后一致，取得新测试租约并停回离线。Ruff lint 与格式检查通过。 |

脚本复用现有发布测试的合成元数据，发布 API、PostgreSQL 与 CAS 为实测。引用枚举覆盖本次已填充的原件、加工输入、产物和发布 ZIP 字段。在线写入时的跨系统快照协调、源权限与角色恢复、真实 Roboflow 获取快照、异机恢复、规模及恢复时限尚未实测。当前交付是本机演练，完整恢复能力仍按 M7 的目标环境验证。浏览器验收不适用，本轮验证运维恢复及 API 行为，浏览器流程无变化。

## 固定对象

- 分支 `codex/m3-processing`，HEAD `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`。开发会话 `01a1ef29-1b07-7630-be27-74f61da1aa81`，GPT-6.2-Sol / max。独立实测与报告复核均 `not run`。
- 冻结脚本及清单 `.tmp/project-hardening-h6/candidate-01/restore-drill.py` 和 `manifest.json`。清单绑定已验收 H4 固定源的 192 项清单、实际脚本、开发证据和本交接。产品实现改动范围为空。
- 开发证据 `.tmp/project-hardening-h6/dev-run-01/`。`result.json` 记载表指纹、CAS 体量和各 HTTP 结果，`run-exits.json` 记录候选摘要与进程退出码，`backup/manifest.json` 关联 dump 和 CAS。PostgreSQL 启停与导出、恢复日志同目录。

## GLM 独立复验

1. 复核候选清单中的摘要，确认 H4 运行依赖。先核实 `127.0.0.1:55433/kei_curator_test`、`kei_m3_audit`、实例 ID `7708048035022225280` 和测试标记 `KEICurator disposable test database v1`。离线时核对固定 `pg-data` 的 `pg_controldata`，仅按已有回环启动方式启动该测试实例。与产品测试错开执行，保持 `55432` 和 demo 隔离。[隔离库交接](h4-incremental-handoff-03.md#独立复验) · [已实测的离线启停先例](h5-codex-final-review-02.md#执行与证据)
2. 从仓库根目录运行下列命令。脚本持 H4 排他租约，写入一次性 schema 和新 E 盘目录。保留命令、退出码和运行日志。

   ```powershell
   $base = '.tmp/project-hardening-h6'
   $run = Join-Path $base ('glm-' + [Guid]::NewGuid().ToString('N'))
   New-Item -ItemType Directory -Path $run | Out-Null
   $env:TEMP = (Resolve-Path -LiteralPath $run).Path
   $env:TMP = $env:TEMP
   $env:PYTHONUTF8 = '1'
   foreach ($name in @('KEI_TEST_DATABASE_URL', 'KEI_TEST_DATABASE_SYSTEM_ID', 'KEI_TEST_STORAGE_ROOT', 'KEI_TEST_RUN_CONTEXT', 'KEI_DATABASE_URL', 'KEI_STORAGE_ROOT', 'PYTHONPATH')) {
       Remove-Item -LiteralPath "Env:$name" -ErrorAction SilentlyContinue
   }
   $env:KEI_TEST_ENV_FILE = (Resolve-Path -LiteralPath '.tmp/project-hardening-h4/workspace-03/.tmp/test-database.env').Path
   $python = '.tmp/project-hardening-h4/workspace-03/backend/.venv/Scripts/python.exe'
   & $python -B "$base/candidate-01/restore-drill.py" $run *> "$run/restore-drill.log"
   $exitCode = $LASTEXITCODE
   Set-Content -LiteralPath "$run/restore-drill.exit" -Value $exitCode -Encoding utf8NoBOM
   if ($exitCode -ne 0) { throw '演练失败，查看本轮日志' }
   ```

3. 核验 dump 与各 CAS 成员、恢复前后行指纹、v1/v2 身份及四个下载状态。确认暂存清理、`public` 指纹一致与新租约。本轮记录不同的合成 ID 和摘要，判断同一轮备份前后一致。若本轮启动测试实例，确认已释放自有连接后将其停回原先状态。候选前后摘要核对后，提交独立报告供 GPT 复核。
