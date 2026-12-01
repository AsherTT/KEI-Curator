# H6 storage-restore-03 DeepSeek 实测复核

2026-11-21，GPT Codex。DeepSeek 的八项入口检查和两轮恢复演练通过技术复核。`H6/storage-restore-03` 继续等待 GLM 独立复验。本轮增加 E 盘复验辅助脚本，演练的固定对象仍以 candidate-03 清单为准。[DeepSeek 原报告](h6-storage-restore-03-deepseek-test-2026-11-21.md) · [固定交接](h6-storage-restore-handoff-03.md)

## 证据核对

| 检查 | 复核结论 |
|---|---|
| 执行者与候选 | 原生 DSH 会话 `e5ac10a2-b7a1-4108-95c7-37bfb7d1b89a` 的实际模型为 `deepseek-v4.1-flash`，未参与本候选开发。33 个固定成员、4 项前序引用，以及 H4 冻结源与运行副本各 192 项摘要匹配。 |
| 两项不同的负例 | 原生序号 1254 显示，无参数退出 2 并提示缺 `output`，传入有效空目录且无测试配置退出 1 并提示设置 `KEI_TEST_ENV_FILE`。8 个用例后目录为空。序号 1389 确认旧候选同一无参数调用抛出 `IndexError`。 |
| 两轮实际恢复 | 原生序号 1309 与 1352 分别确认退出 0。逐轮复算 dump、16 条 `TABLE DATA`、版本行、CAS 6 个对象共 9,134 B，以及 v1 ZIP、清单和产物摘要。两轮 v1 下载均为 200，元数据单独恢复、损坏 ZIP 和撤回 v2 均为 409。 |
| 数据与租约 | 两轮各自的脚本断言核对了 `public` 的 16 表指纹。DeepSeek 自行枚举并二次计算的独立指纹覆盖第二轮，见序号 1345、1361。结束时另一客户端与 advisory 锁计数均为 0，两个工作目录都无 scratch 残留。停库命令返回 0。 |

原生记录显示 DeepSeek 在 C 盘临时目录写过辅助脚本。恢复产物位于 E 盘，归档与执行证据可复算。后续使用下方辅助入口，将输出与进程临时目录都设在 E 盘。用户原始指令授权 DeepSeek 实跑，尚无该候选替代 GLM 的明确决定。

## E 盘复验入口

`check-entry.py` 对固定的 `candidate-03/restore-drill.py` 执行八项离线检查，分别记录实参、诊断和退出码。GPT 已实跑 8/8，Ruff 检查与格式校验通过。辅助脚本、结果、原生记录索引和两个恢复归档的复算记录位于 `.tmp/project-hardening-h6/gpt-review-2026-11-21-deepseek/`。

1. 按[固定交接](h6-storage-restore-handoff-03.md#固定候选与-glm-独立复验)核对候选与数据库身份。先在 55433 离线时从仓库根目录运行以下命令。核对 `missing_output` 与 `missing_test_config` 各自的参数和诊断，保存标准输出与退出码。

   ```powershell
   $base = '.tmp/project-hardening-h6'
   $run = Join-Path $base ('glm-entry-' + [Guid]::NewGuid().ToString('N'))
   New-Item -ItemType Directory -Path $run | Out-Null
   $env:TEMP = (Resolve-Path -LiteralPath $run).Path
   $env:TMP = $env:TEMP
   $env:PYTHONUTF8 = '1'
   $env:PYTHONIOENCODING = 'utf-8'
   $python = '.tmp/project-hardening-h4/workspace-03/backend/.venv/Scripts/python.exe'
   $helper = "$base/gpt-review-2026-11-21-deepseek/check-entry.py"
   & $python -B $helper $run *> "${run}-entry.json"
   $entryExit = $LASTEXITCODE
   $entryExit | Set-Content -LiteralPath "${run}-entry.exit" -Encoding utf8NoBOM
   if ($entryExit -ne 0) { throw '检查失败，查看该次入口日志' }
   ```

2. 按原交接启动或加入已核实的隔离测试实例，使用原 `candidate-03/restore-drill.py` 在新运行目录执行完整演练。核对迁移版本、CAS、下载状态与清理，将执行回执交 GPT。线上并发写入期间的跨系统快照、生产权限和异机恢复仍按后续阶段验证。
