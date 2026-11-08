# M1 大阶段交接

状态：`awaiting_glm`，修复增量待复测。GPT 已复核原 GLM 报告，修复两项遗漏并完成 50 项开发者测试；下一角色为真实 GLM，完成增量后再由 GPT 复核，不进入 M2。

历史：candidate-01 对应原 GLM 测试/审查，candidate-02 仅补规划文档，详见 [PLANNING_UPDATE.md](PLANNING_UPDATE.md)。当前修复候选为 candidate-03；原报告保持原文，采纳/驳回/待验证/延后及新发现问题见 [CODEX_REPORT_AUDIT.md](CODEX_REPORT_AUDIT.md)。用户本轮授权本地提交修复，提交不等于 M1 验收通过。

## 固定验收对象

- 工作区：`E:\Codex存储\KEICurator`，分支 `main`。
- 基线提交：`93b0bd10612d554d6ed45c72fd47423d7917a236`。当前对象为本轮包含修复与复核记录的 M1 本地提交；接手记录实际 HEAD，并核对其文件与 candidate-03 清单一致。
- 基线快照：`E:\Codex存储\KEICurator-review\M1\baseline`，从该提交生成。
- 当前修复快照：`E:\Codex存储\KEICurator-review\M1\candidate-03`；原 candidate-01/02、清单与元数据保持原样。
- 对应清单：同级 `candidate-03-manifest.json`；逐文件 SHA-256。冻结时间、与 candidate-02 的实现/文档差异和原 GLM 报告哈希见 `candidate-03-metadata.json`。
- Spec：[SPEC.md](SPEC.md)；开发者结果：[SELF_CHECK.md](SELF_CHECK.md)。
- Standards：[AGENTS.md](../../../../AGENTS.md)、[角色流程](../../ROLES_AND_WORKFLOW.md)、[平台设计及目录约定](../../../architecture/KEI_PLATFORM_DESIGN.md)。

候选纳入所有 Git 非忽略的项目文件，包括未跟踪实现、迁移、测试和阶段文档；排除 `.agents/skills`、依赖、缓存、临时证据、凭据与原始运行数据。代码改变必须生成新候选；GLM 报告和交接状态新增/更新单列，不能借此掩盖实现变化。

candidate-03 以 candidate-02 文件范围加本轮 GPT 独立复核文档冻结；GLM 测试/审查报告单独追踪。原报告引用 candidate-01 时保持其原始对象，不能把它们改名为 candidate-03 测试。正式提交包含原报告，便于追溯。

## 本次 GLM 增量要求

1. 原进程 8877 可能仍加载旧规则，不据其结果验收修复。按清单核对修复提交，在新终端运行 `scripts/backend.ps1 serve -Port 8878`；记录实际进程、代码版本与新报告的 `m1-basic-2`。本轮 GPT 的临时 8878 服务会停止，接手先确认端口可用。
2. 复跑 `scripts/backend.ps1 check`，预期 50 项测试；重点审查 processing/quality.py、contracts/catalog.py 及三份测试文件相对 candidate-02 的差异。
3. 独立验证有效 APNG、第二帧损坏 APNG、帧数声明失真 APNG 均为 quarantined，`image.frames` 明确失败、发布 409、旧可用发布版不变；普通单帧 PNG/JPEG 仍可交付。
4. 超过 131072 字符的 ASCII 和中文 CSV 字段在 10 MiB 总限额内可导入/发布/下载，内容及哈希一致；总上传限制、幂等、旧报告不变等回归继续通过。
5. 在 DSH 使用指定插件记录 bcdp_status、插件实际版本和关键调用；截图需包含完整响应。至少补多帧拒收与单帧成功响应、长 CSV 发布交付，以及具体失败原因。原报告未留存的过程证据不能倒填为已保存，浏览器附件下载的未覆盖项单列。
6. 新增 `GLM_INCREMENTAL_TEST_REPORT.md` 和 `GLM_INCREMENTAL_CODE_REVIEW.md`（Standards/Spec 分开）；保留原报告，附脱敏日志/截图和实际哈希。新证据覆盖本次修复后再交 GPT 独立复核，不冒称已经完成增量验收。

## 本阶段能力与边界

已实现来源许可/批准、资产登记、本地 UTF-8 文本/CSV/单帧静态 PNG/JPEG 导入、原件与固定版本、基础质检/隔离、显式发布/撤回、许可撤销、最新发布版查询和固定版本下载。数据库是真实 PostgreSQL；不是内存演示。生产 API、质量规则、存储和事务在同一包内按接口/业务/适配器分层，没有创建未使用的微服务。

尚未实现外部来源采集、定期更新、Roboflow/Hugging Face 订阅、PDF/OCR、知识检索、Agent、自建前端、认证、多租户和公网部署。基础格式门禁不能代替事实、标注语义和业务适用性验收。

## GLM 执行顺序

1. 确认实际模型为 GLM，读取本单、Spec 与角色规则，记录真实工作区/Git 状态。开始前核对候选哈希及清单以外的新文件，保留他人改动。
2. 按 [运行说明](../../../../backend/README.md) 在 PowerShell 7 执行。当前本机数据库为 `127.0.0.1:55432`；修复复测 API 使用 `http://127.0.0.1:8878`，接手先确认，不要重复绑定端口。配置仅在 E 盘外部配置目录读取，不写进报告。

   ```powershell
   .\scripts\postgres.ps1 start
   .\scripts\backend.ps1 migrate
   .\scripts\backend.ps1 check
   # 如 API 未运行，在另一终端执行：
   .\scripts\backend.ps1 serve -Port 8878
   ```

   `check` 清理 `kei_curator_test` 的 M1 表，不能将业务数据放进测试库。服务停止用 Ctrl+C，数据库按说明正常 stop/start，禁止删除集群或覆盖凭据。
3. 独立执行 Spec 矩阵，记录命令、退出码、具体 HTTP 请求/结果和脱敏证据。开发者 50 项测试和 HTTP 记录可作参考，不能直接改写为 GLM 通过。原实现未变部分可在核实后复用旧报告，修复差异须实际复测。
4. 在 DSH 确认 `dsh-browser-cdp` 的实际版本与可用工具，打开 `http://127.0.0.1:8878/docs`。通过 Swagger 完成来源/资产创建、二进制文件选择及幂等头填写、导入、报告查看、发布、下载；再验证坏文件隔离、撤回或许可拒绝。保存步骤、截图和结果。HTML 200 不代表浏览器交互通过；尚未尝试为 `not run`，确认的环境缺失才为 `blocked`。
5. 使用本地 `.agents/skills/code-review/SKILL.md`，分别完成 Standards 和 Spec 两轴审查。因 M1 有未跟踪代码，不能只执行 `git diff HEAD`；使用冻结快照审查完整差异：

   ```powershell
   git diff --no-index -- 'E:\Codex存储\KEICurator-review\M1\candidate-02' 'E:\Codex存储\KEICurator-review\M1\candidate-03'
   ```

   退出码 1 表示存在差异。报告标明“基线提交与未提交候选快照审查”，包含新增文件，说明是否实际使用独立并行子审查。
6. 测试后再核对实现哈希。用模板创建上述增量报告，不得覆盖原报告或预填通过。记录已测/失败/未测/阻塞，两个审查轴分开，报告交回 GPT 独立复核。门禁完成前不将 M1 设为 accepted、不进入 M2；本轮本地提交已有用户授权，后续提交/推送分别按新授权执行。

## 哈希与新增文件核对

```powershell
$projectPath = 'E:\Codex存储\KEICurator'
$manifest = Get-Content -LiteralPath 'E:\Codex存储\KEICurator-review\M1\candidate-03-manifest.json' -Raw | ConvertFrom-Json
foreach ($entry in $manifest) {
    $actual = Get-FileHash -LiteralPath (Join-Path $projectPath $entry.path) -Algorithm SHA256
    if ($actual.Hash -ne $entry.sha256) { throw "候选已改变：$($entry.path)" }
}
git status --short
git ls-files --cached --others --exclude-standard
```

哈希循环发现已列文件变化；后两项还需对照清单，检查未纳入的新实现。正式报告与状态更新单独记录，敏感信息不进入候选或报告。

## 下一步条件

用户已授权保存 M1 修复的中文本地提交；没有授权 push。待真实 GLM 增量测试/审查、GPT 独立复核通过后，才进入 M2 的 Huashu 三方向选择环节，用户选定及确认关键页面/流程后再实现正式前端。
