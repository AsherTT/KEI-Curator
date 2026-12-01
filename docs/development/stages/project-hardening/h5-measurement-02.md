# H5 measurement-02 发布量测复跑

2026-11-20，GPT Codex 开发自检通过，待 GLM 独立复验。继续沿用 H4/candidate-03 固定源码和既有 COCO 发布，修正量测入口与临时对象清理，并补测单条大包列表。H5 暂缓改造发布列表、分页和发布事务。现有一个真实小包的量测不足以判断业务历史的规模或包大小分布。[H5 首轮量测](h5-measurement.md) · [H5 Spec](spec.md#h5发布列表与分页优化先度量)

## H4 补验复核

本次指定的 GLM 报告来自原生 DSH 会话 `e098668b-d633-4038-9ae5-e4088eda5ebe`。原生序号 1964、1988、2060 记录正确 COCO v2 的缺图、驳回和窄屏检查面板。已查看 500×918 的三张截图。序号 2009、2011、2012 记录同一资产的 v1 原生下载，落盘 9,574 B，ZIP、manifest 及两个产物摘要匹配。H4 先前已凭另一轮 GLM 原生补验完成正式复核，本次报告补充旁证。[本次指定报告](h4-c03-glm-supplement-review-05-2026-11-19.md) · [H4 最终复核](h4-codex-review-06.md)

## 量测与边界

| 负载 | 单次读取字节 | SQL / 请求 | 中位耗时 |
|---|---:|---:|---:|
| 已有 COCO v1，1 条 | 27,964 B | 10 / 1 | 8.71 ms |
| 合成历史，2 条 | 20,366 B | 18 / 1 | 13.53 ms |
| 合成历史，20 条 | 14,353,820 B | 162 / 1 | 108.60 ms |
| 合成历史，105 条 | 82,039,575 B | 844 / 2 | 547.18 ms |
| 上述 105 条只取最新 20 条 | 15,926,060 B | 162 / 1 | 111.35 ms |
| 单条合成大包，ZIP 为 8,392,726 B | 25,175,707 B | 10 / 1 | 29.00 ms |

每组预热后取七次。应用使用 TestClient、真实 PostgreSQL 和文件，SQL 与读字节口径沿用首轮。大包发布事务约 59.77 ms，端点约 63.20 ms。人为持有来源行锁约 75 ms 后，首条加锁查询约 77.07 ms。数据支持随历史条数和包大小增长的成本，实际业务分布和并发耗时仍未量测。

本轮脚本与异常清理探针退出 0，Ruff 检查和格式校验通过。正常结束与中途受控异常均清理本轮 schema 和临时对象目录，测试库 `public` 的计数均为 2 资产、1 发布、9,574 ZIP 字节。事后取得新租约，遗留 H5 schema 数为 0。首轮留下的两个对象目录保留用于历史复查。进程被强制终止后的清理未测试。

## 固定候选与 GLM 复验

固定证据位于 `.tmp/project-hardening-h5/measurement-02/`。核对 `measurement-manifest.json` 各成员摘要。生产实现范围为空。浏览器验收不适用，本轮仅修改量测工具，复跑范围为 API、文件和数据库。

从仓库根目录运行以下 PowerShell。私有配置文件指向 H4 的 COCO v1 对象目录。先按 [H4 固定交接](h4-incremental-handoff-03.md#独立复验)确认隔离实例 `127.0.0.1:55433/kei_curator_test`，本轮使用既有 H4 候选依赖，TestClient 使用锁定的 `httpx2`。

```powershell
$fixed = '.tmp/project-hardening-h5/measurement-02'
$run = Join-Path '.tmp/project-hardening-h5' ('glm-' + [Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $run | Out-Null
Copy-Item -LiteralPath "$fixed/measure-release-history.py", "$fixed/probe-cleanup.py" -Destination $run
$env:TEMP = (Resolve-Path -LiteralPath $run).Path
$env:TMP = $env:TEMP
$env:PYTHONUTF8 = '1'
foreach ($name in @('KEI_TEST_DATABASE_URL', 'KEI_TEST_DATABASE_SYSTEM_ID', 'KEI_TEST_STORAGE_ROOT', 'KEI_TEST_RUN_CONTEXT', 'KEI_DATABASE_URL', 'KEI_STORAGE_ROOT', 'PYTHONPATH')) {
    Remove-Item -LiteralPath "Env:$name" -ErrorAction SilentlyContinue
}
$env:KEI_TEST_ENV_FILE = (Resolve-Path -LiteralPath '.tmp/m42b-c04-ds-20261118/h4-c03-independent/test-database.env').Path
$python = '.tmp/project-hardening-h4/workspace-03/backend/.venv/Scripts/python.exe'
& $python -B "$run/measure-release-history.py" *> "$run/measurement.log"
if ($LASTEXITCODE -ne 0) { throw '量测失败，查看已保存日志' }
& $python -B "$run/probe-cleanup.py" *> "$run/cleanup.log"
if ($LASTEXITCODE -ne 0) { throw '清理复验失败，查看已保存日志' }
```

核对 `baseline.json` 的列表计数、读字节、分页范围、发布事务和人为锁竞争。核对 `failure-cleanup.json` 的异常清理与新租约。保留本轮采样和日志，记录实际测试模型、会话、脚本摘要和退出码后交 GPT 复核。
