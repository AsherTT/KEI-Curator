# H6 存储恢复复核与命令行入口修复

2026-11-21，GPT Codex。采纳 GLM 对 `H6/storage-restore-02` 的恢复主链路验证。补测发现命令行入口缺少必需参数时抛出 `IndexError`，已在 `H6/storage-restore-03` 修复并通过开发自检，待 GLM 验证新候选。[H6 约束](spec.md#h6后续阶段的设计约束) · [GLM 原报告](h6-storage-restore-02-glm-recheck-2026-11-21.md)

## GLM 报告复核

- 原生 DSH 会话 `e098668b-d633-4038-9ae5-e4088eda5ebe` 的实际模型为 GLM-5.3-Flash。序号 2274/2275 确认执行固定脚本并退出 0。31 个候选文件、4 项关联清单或回执，以及 H4 冻结源和运行副本各 192 项摘要吻合。
- 复算 dump 与 6 个 CAS 对象的摘要，核实恢复归档包含 16 个表数据项及 `0005_official_acquisition`。旧包 HTTP 200、仅恢复元数据、损坏包和已撤回 v2 的 409，以及后置清理均有实际证据。GLM 的 stdout 日志中撤回理由出现编码乱码，按 GBK 字节还原 UTF-8 后与 `result.json` 逐项一致。
- 原生序号 2299/2300 显示「缺测试配置」用例同时省略了输出目录参数，脚本在进入配置检查前抛出 `IndexError`。GLM 对该项的覆盖记为 `not run`。三个受保护路径的拒绝结论有效。GPT 用有效空目录和缺配置环境复跑原候选，得到预期提示、退出 1，未生成备份。

## 修复与自检

用标准库 `argparse` 声明必需的 `output` 参数。原有单参数调用方式继续可用。本次改动限于恢复演练的 CLI 入口，测试数据库守卫、dump、CAS 与交付验证沿用原逻辑。[Python argparse](https://docs.python.org/3.12/library/argparse.html)

| 检查 | GPT 实测 |
|---|---|
| 命令帮助 | `--help` 退出 0，说明输出目录参数。 |
| 缺参数或多余参数 | 显示用法和具体参数错误，退出 2。 |
| 缺配置及受保护路径 | 传入有效空目录且清除测试配置时提示设置 `KEI_TEST_ENV_FILE`，退出 1。指定三个候选目录或 H6 根目录均退出 1。八项命令检查均在离线时执行，输出目录仍为空。 |
| 完整演练 | 只在经核实的 `55433/kei_curator_test` 内运行。脚本退出 0，迁移版本、16 表行摘要、6 个 CAS 对象、下载门禁和清理均符合预期。解除租约后核实客户端、锁和临时 schema 均无残留，55433 停回离线。 |

Ruff 检查及格式校验通过。浏览器验收不适用，本轮改动限于本机演练命令。在线写入协调、生产权限、异机整库恢复、Roboflow 快照及恢复时限仍待相应阶段验证。

## 固定候选与 GLM 独立复验

候选为 `.tmp/project-hardening-h6/candidate-03/manifest.json`，开发会话 `01a1ef29-1b07-7630-be27-74f61da1aa81`。复核证据在 `.tmp/project-hardening-h6/gpt-review-2026-11-21/`，开发实跑证据在 `.tmp/project-hardening-h6/dev-run-03/`。独立实测与正式复核待执行。

1. 核对候选清单和脚本摘要。从仓库根目录准备新空目录与 E 盘 TEMP/TMP，沿用[隔离库与配置说明](h6-storage-restore-handoff.md#glm-独立复验)。先保持隔离实例离线，将脚本设为 `candidate-03/restore-drill.py`。
2. 清除 `KEI_TEST_ENV_FILE` 和继承的测试配置覆盖。分别运行下列两条命令，各自保存退出码及错误输出。第一条退出 2 并提示缺少 `output`，第二条必须退出 1 并提示设置 `KEI_TEST_ENV_FILE`。核对输出目录仍为空。另核对 `--help`、多余参数以及三个冻结目录和 H6 根目录的拒绝提示。

   ```powershell
   $base = '.tmp/project-hardening-h6'
   $script = "$base/candidate-03/restore-drill.py"
   $python = '.tmp/project-hardening-h4/workspace-03/backend/.venv/Scripts/python.exe'
   # $run 指向该次复验在 H6 下新建的有效空目录。
   & $python -B $script
   $missingArgumentExit = $LASTEXITCODE
   & $python -B $script $run
   $missingConfigExit = $LASTEXITCODE
   ```

3. 按[隔离库说明](h6-storage-restore-handoff.md#glm-独立复验)设置私有测试配置，使用同一个有效输出目录执行完整演练。复核迁移版本、既有交付及清理断言。保留执行者身份、两类负例、完整演练退出码与前后摘要，再交 GPT 复核。
