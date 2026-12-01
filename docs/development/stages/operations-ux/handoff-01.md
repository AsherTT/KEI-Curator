# M-UX.1 第一批独立验收

候选 `M-UX.1/candidate-01`。从仓库根目录执行。固定清单在 `.tmp/ops-ux-01/candidate-01/manifest.json`，181 项实现和测试原字节在同级 `files/`。相对 `baseline-manifest.json` 的 18 项改动列在清单的 `changed`。开始和结束运行 `./scripts/collaboration.ps1 check`。本轮开发方为 GPT，指定独立验收方为 KEICurator 工作区的 DSH GLM。

## 独立执行

| 检查 ID | 操作与预期 |
| --- | --- |
| catalog | 在真实 PostgreSQL 核对 PDF、XLSX 的原件隔离与可用派生发布同时存在。核对引用或发布链接指向固定版本。撤回发布或撤销来源许可后，列表移除派生入口，历史获取受控。 |
| subscription | 使用已准入、无资产的来源保存首条计划，验证只有一个目标资产且没有原件版本。覆盖同键并发、冲突、写入后失败回滚、来源与目标不符、旧 asset_id 请求。 |
| browser | 必须在本轮使用 DSH 的 dsh-browser-cdp。浏览器从 /portal 工作台进入 PDF 引用，再从资产库进入园区月报 XLSX 的固定派生发布及已完成的人工核对。检查获取入口及核对人。通过新增订阅填写草稿、补登记来源、返回、选择新目标、保存首条计划。检查导入表单格式说明、撤销许可后固定链接拒绝和 390px 布局。保存本轮插件调用、桌面与窄屏截图、失败操作及回收记录。 |
| regression | 复跑下方受保护套件和前后端静态检查、15 个前端单测、生产构建，记录命令与退出码。 |

PowerShell 中先将 TEMP、TMP、TMPDIR、NODE_COMPILE_CACHE 指向本阶段自己的 E 盘证据目录，并设置 PYTHONDONTWRITEBYTECODE=1。以下两个数据库运行须串行，每次完成后核对新目录的 lifecycle.json，要求临时 schema 已清理、public 指纹一致、55433 正常离线、55432 状态与之前一致。保留 demo 和用户工作区。

```powershell
$env:KEI_M53_DETACHED='1'
backend/.venv/Scripts/python.exe -X utf8 -B .tmp/ops-ux-01/guarded-run.py suite tests/test_subscriptions.py tests/test_releases.py tests/test_catalog.py tests/test_knowledge.py
Push-Location backend
.venv/Scripts/ruff.exe check --no-cache src tests
.venv/Scripts/mypy.exe --cache-dir ../.tmp/ops-ux-01/glm-mypy src
Pop-Location
Push-Location frontend
node_modules/.bin/oxlint.cmd src tests
node_modules/.bin/tsc.cmd --noEmit
node --experimental-strip-types --test tests/unit/*.test.ts
node node_modules/vite/bin/vite.js build --outDir "$((Resolve-Path ../.tmp/ops-ux-01).Path)/candidate-web"
Pop-Location
$env:KEI_M53_BROWSER_HOLD='1'
$env:KEI_M5_REVIEW_TTL_SECONDS='900'
backend/.venv/Scripts/python.exe -X utf8 -B .tmp/ops-ux-01/guarded-run.py browser
```

最后一条以独立后台进程运行。等本次新目录写出 browser-endpoints.json 后，使用其 8918 端口访问 /portal。生成的是可撤销许可的隔离样本，浏览器结束后在该目录创建 browser-stop.flag，然后等待正常退出。证据用本轮独立运行的路径和哈希。将实际模型、会话、四项结论、原始证据引用、已知限制写入本轮报告，按原请求号回传，供 GPT 技术复核。

## 开发自检

2026-11-29 最终受影响套件 139 通过，见 `.tmp/ops-ux-01/suite-0b3f11d49bd1` 的 pytest.xml、check.log 和 lifecycle.json。Ruff、52 个源文件的 mypy、前端 oxlint、tsc、15 项单测及构建通过。运行时 OpenAPI 与仓库 JSON 一致，再生成的 TypeScript 文件逐字节一致。开发浏览器 7 项检查及 4 张截图在 `.tmp/ops-ux-01/browser-1bcd8f8cfb85`。该浏览器运行早于最终类型标注及回归断言修改。大阶段全量回归与独立验收各按实际执行记录。[阶段范围](spec.md)
