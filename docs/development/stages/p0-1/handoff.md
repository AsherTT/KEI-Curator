# P0.1 交接给 GLM

> 历史记录：用户已改为大阶段验收。P0.1 按开发者自检完成归档，下文保留当时交接信息，不再作为当前小阶段门禁，也不追补独立 GLM 测试报告。

状态：`awaiting_glm`。GLM 已完成 candidate-01 的静态代码审查，运行测试尚未执行；GPT 已复核报告并更新协作说明。下一角色为实际 GLM，补齐测试链路。尚未 commit、push 或合并，下一阶段尚未开始。

## 验收对象

- 项目：`E:\Codex存储\KEICurator`。
- Spec：[SPEC.md](spec.md)。按其中 P01-01 至 P01-08 执行，不把未实现功能纳入通过统计。
- Standards：[AGENTS.md](../../../../AGENTS.md)、[角色与流程](../../../collaboration/roles-and-workflow.md)、[平台目录约定](../../../architecture/platform-design.md)。
- 分支：main；baseSHA/headSHA 均不存在，仓库尚无首次提交，全部项目文件仍未跟踪。
- 基线：`E:\Codex存储\KEICurator-review\P0.1\baseline`。
- 基线清单：`E:\Codex存储\KEICurator-review\P0.1\baseline-manifest.json`。
- 当前候选：`E:\Codex存储\KEICurator-review\P0.1\candidate-02`（文档更新；后端与启动脚本和 candidate-01 相同）。
- 当前候选清单：`E:\Codex存储\KEICurator-review\P0.1\candidate-02-manifest.json`，逐文件 SHA-256；冻结时间及实现一致性见 `E:\Codex存储\KEICurator-review\P0.1\candidate-02-metadata.json`。
- 原候选 candidate-01、其清单及原 GLM 报告保留，供追溯；GPT 处理意见见 [CODEX_REPORT_AUDIT.md](codex-report-audit.md)。

快照保存 Git 非忽略的项目文件，包含未跟踪文件。skills、虚拟环境、缓存、凭据与运行证据都不在候选代码内。候选生成后实现保持不变；GLM 测试记录及报告可以新增，完成后更新 CURRENT_STATE。任何实现修复都要生成新候选。

## 本次实现

- `backend/pyproject.toml`、`uv.lock`：可安装 Python 包、兼容本机 3.12 的依赖和检查工具。
- `backend/src/kei/bootstrap.py`、`api/health.py` 及包文件：应用工厂与健康接口。
- `backend/tests/test_health.py`：健康 HTTP 与 OpenAPI 契约两项测试。
- `scripts/backend.ps1`：按锁文件同步、检查和只监听本机的启动入口，显式使用 E 盘环境/缓存/临时目录。
- `.gitignore` 的 skills 排除规则在冻结基线前已准备，本次沿用；基线与候选中的该文件相同。协作文档及模板进一步落实每阶段等 GLM、中文提交说明与未提交快照审查。

无前端页面、数据库、采集或 Agent 实现；没有为后续模块创建空架构。开发者自检见 [SELF_CHECK.md](self-check.md)。

## GLM 操作顺序

1. 确认实际模型为 GLM，阅读 Spec、GPT 复核意见与规则；先核对工作文件和 candidate-02 清单，记录 dirty 状态。原静态审查结论可按未变实现复用，文档更新需知情。
2. 从项目根目录运行：

   ```powershell
   .\scripts\backend.ps1 sync
   .\scripts\backend.ps1 check
   .\scripts\backend.ps1 serve
   ```

   `serve` 是持续运行命令，在另一个终端做请求/浏览器操作。默认端口 8000，如冲突使用 `-Port 8001`。

3. 请求健康接口、OpenAPI；在 DSH 中确认 `dsh-browser-cdp` 已加载，再实际打开 `http://127.0.0.1:8000/docs` 并执行健康接口；保存截图和调用记录。Ctrl+C 停止，再启动检查恢复。没有 DSH/插件则记录 blocked，不冒称已测。
4. 复核测试前后实现哈希一致，再按本地 `.agents/skills/code-review/SKILL.md` 的 Standards/Spec 双轴进行审查。因用户要求先不提交，本阶段使用项目已明确适配的快照方式：

   ```powershell
   git diff --no-index -- 'E:\Codex存储\KEICurator-review\P0.1\baseline' 'E:\Codex存储\KEICurator-review\P0.1\candidate-02'
   ```

   退出码 1 代表存在差异。无 HEAD，不执行虚构的三点 diff；双轴分开记录，可用时独立并行审查。

5. 使用 [测试模板](../../../collaboration/templates/test-report.md) 生成本阶段 `GLM_TEST_REPORT.md`；原 `GLM_CODE_REVIEW.md` 保留，新增补充审查记录或明确文档差异已复核。逐项记录实际结果、证据、未测与阻塞，不能只引用开发者自检。
6. 测试与审查完成后交 GPT 独立复核，证据与验收条件都满足再设为 `accepted`；失败则 `changes_requested`，保留原证据。不要自动提交/推送。

## 哈希核对示例

```powershell
$projectPath = 'E:\Codex存储\KEICurator'
$candidateFiles = Get-Content -LiteralPath 'E:\Codex存储\KEICurator-review\P0.1\candidate-02-manifest.json' -Raw | ConvertFrom-Json
foreach ($entry in $candidateFiles) {
    $actual = Get-FileHash -LiteralPath (Join-Path $projectPath $entry.path) -Algorithm SHA256
    if ($actual.Hash -ne $entry.sha256) { throw "候选已改变：$($entry.path)" }
}
```

同时查看 `git status --short`，新增实现文件也需纳入范围；哈希示例不自动发现清单以外的新文件。新增测试报告与日志同新增实现分别列明。

## 当前已知限制

- 已有 GLM 静态审查，尚无其运行测试报告；DSH 浏览器项未执行，插件是否可用仍需该会话实际确认。报告不能预填通过。
- 健康接口只是进程响应，不检查任何外部依赖。
- `/docs` 使用 FastAPI 默认 Swagger UI 资源；浏览器资源加载情况需要 GLM 实测，不能以开发者得到 HTML 200 替代交互验证。
- 当前只验证最小后端；后续数据和 Agent 依赖仍需阶段验证。
- GitHub 远端已配置但本轮不提交/推送；之前的连接器权限和网络问题尚未作为本阶段上传任务解决。
