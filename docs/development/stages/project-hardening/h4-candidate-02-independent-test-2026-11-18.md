# H4 candidate-02：独立测试报告（DeepSeek）

2026-11-18，DeepSeek（`deepseek-v4.1-flash`，本 DSH 会话）。对象：**H4/candidate-02**，交接见 [h4-incremental-handoff-02.md](h4-incremental-handoff-02.md)。开发与自检由 GPT-6.2-Sol 执行，DeepSeek 此前仅做过 candidate-01 的增量补验，**未参与 candidate-02 开发**，故本轮可占独立测试栏。

## 结论

**全部必测项通过。** COCO 缺图禁批与驳回原记 blocked（标注运行时未准备），已于 2026-11-18 22:35 复用已准备运行时补验完成，见第十二节。

| 面向 | 结果 | 依据 |
|---|---|---|
| 候选身份（191 源 / 17 实现） | **passed** | 191/191、17/17 逐字节匹配，实现运行前后零漂移 |
| 正式 PowerShell `check` 入口 | **passed** | 507 passed，Ruff/format/mypy 全通过，exit 0 |
| 入口回归 10 项 | **passed** | test_backend_entrypoint 10/10 |
| 受保护 API + 租约 + 同 run_id | **passed** | 直连与 UI 代理返回同一 run_id |
| XLSX UI 入队 → 真实 worker | **passed** | 加工完成，产物 workbook.json 14453B / table-quality.json 2696B |
| 人工核对 → 发布 | **passed** | 17/17 核对项，发布 cc85aa23… 绑定决定 289b8966… |
| 固定 ZIP 下载 | **passed** | 23165B，SHA `ee3d263f…`，manifest 与产物摘要全匹配 |
| 许可撤销 → 拒绝 → 恢复 | **passed** | 撤销后 409 且 download_allowed=false；恢复后 200 |
| 撤回后 409 与 UI 禁取 | **passed** | API 409「已永久撤回」，UI「获取派生包」disabled |
| 503 提示与恢复 | **passed** | 租约失效 503 + UI 红色提示；重启后新租约可用 |
| 桌面/窄屏/键盘焦点 | **passed** | 桌面 2562px 与窄屏 500px 无溢出；焦点环 3px 实线 |
| **COCO 缺图禁批与驳回** | **passed**（2026-11-18 22:35 补验） | 复用已准备运行时后完整验证：硬失败 blocked、批准 409、驳回 201、驳回后发布 409 |

## 一、固定对象

| 项 | 值 |
|---|---|
| 分支 / HEAD | `codex/m3-processing` / `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`（前后未变） |
| 候选 | `.tmp/project-hardening-h4/candidate-02` |
| 源清单 | 191 成员，`source-manifest.json` SHA-256 `125beb84a9f7317b8d8fc66b48abcfc3c2c0d5167656203ecda6b334e2db5e48` |
| 实现清单 | 17 变更，`h4-implementation-02.json` SHA-256 `99b56d594cbfe9bb3eec4a7f9fa3226e91218256b9d736210af64603daee7d41` |
| 运行副本 | `.tmp/project-hardening-h4/workspace-02` |
| 数据库 | `127.0.0.1:55433/kei_curator_test`，`kei_m3_audit`，`system_identifier=7708048035022225280`，注释 `KEICurator disposable test database v1` |

**零漂移**：正式 check 与全部浏览器流程结束后，17 个实现成员与 191 个源成员仍逐字节匹配原清单。

## 二、环境清理（开始前）

发现 GPT 自检遗留的服务仍占用资源，先取证再清理：

| 项 | 发现 | 处理 |
|---|---|---|
| 8014 / 5184 | 17:49–17:52 由 `browser-api.ps1 -Port 8014` 与 `frontend.ps1 dev -Port 5184` 启动的进程仍在监听 | 记录 `leftover-services.json` 后停止 |
| 测试库租约 | 18:43 起有 `serve_api.py` 持有排他锁 18031803/18031804 | 停止后确认 `pg_locks` 为空 |

**并发争用**：期间多次出现「测试实例已被另一轮占用」。前两次 check 分别得到 213 passed/294 errors 与 5 failed/234 passed/268 errors。经核对，锁由遗留的 `serve_api.py` 持有；清理干净后同一命令 **507 passed**。故先前失败**不是产品缺陷**，是环境争用，证据见 `concurrent-session.json`。

## 三、正式入口

```powershell
$env:KEI_TEST_ENV_FILE='E:/Codex存储/KEICurator/.tmp/m42b-c04-ds-20261118/h4-independent/test-database.env'
./scripts/backend.ps1 check
```

结果 exit 0：`All checks passed!` / `86 files already formatted` / `Success: no issues found in 39 source files` / **`507 passed in 189.12s`**，0 failed 0 error。

前端（候选 README 口径，含父 `.tmp` 忽略绕行）：显式文件 lint **65 文件 0 warnings 0 errors**、单测 **15 passed**、`tsc --noEmit` exit 0、build 通过。

## 四、浏览器链路（dsh-browser-cdp）

插件：`dsh-browser-cdp`，`bcdp_status` 返回 available，toolFace live=30。实际调用 `bcdp_navigate/snapshot/click/js/screenshot/scroll/http` 等。

1. **租约一致性**：API 直连与 UI 代理 `/api/v1/_test/run` 均返回 `run_id=90c476b5a2e84de29ae15175b6eed117`、`owner_pid=35260`、同一 storage_root。
2. **XLSX 入队**：UI 选中资产 → 新建加工 → 固定输入 `v1 · semantic-1900.xlsx`、处理器 `xlsx-semantic@3.1.5`、输入 SHA `46cb0cc1…`（与 m3-3 truth.json 一致）→ 加入队列 `e7a157bb…`。
3. **真实 worker**：`test_database.py worker --context … run e7a157bb…` → `succeeded`；产物 `workbook.json`(14453B) 与 `table-quality.json`(2696B) 落库。
4. **人工核对**：17 项必核对，逐项对照 `workbook.json` 实际单元格：A13`=1+1`/A14`=2+2` 确无缓存；A15/A16/A17 均有缓存；B1/B3 单位声明冲突。核对人、范围、说明均实际填写。决定 `289b8966…` approved。
5. **发布**：发布 `cc85aa23-bf0e-46b6-b429-1167a2998231`，manifest SHA `7f38333e…`。

## 五、固定 ZIP 下载（关键项）

**根因定位**：UI 报「文件响应与固定记录不一致，已停止获取。」而服务端日志为 `200 OK`。逐层取证：

| 观测 | 结果 |
|---|---|
| uvicorn 访问日志 | `GET …/download HTTP/1.1` **200 OK** |
| curl 经 5184 代理 | 200，23165 字节 |
| 浏览器内 fetch | **204**，content-length null，body 0 字节 |

**根因：IDM 的 WFP 内核驱动 `IDMWFP`（`idmwfp.sys`，Start=2）在浏览器侧改写了下载响应。** 注意：代理浏览器配置（`ego-lite-linux`）**从未安装 IDM 扩展**，因此不是扩展问题，而是驱动层拦截。

按用户 2026-11-18 明确授权处理后：`bRmGUCfEx` 1→0、`EnableDriver` 1→0、停止 `IDMan.exe`、`sc stop IDMWFP`、重启浏览器。处理后浏览器 fetch 立即恢复 **200 + `PK` 开头完整内容**，UI 提示「派生包已校验并交给浏览器保存。」（原注册表已备份 613,660 字节）

**下载验证**：

| 项 | 值 |
|---|---|
| 文件名 | `derived-cc85aa23-….zip` |
| 字节 | 23,165 |
| SHA-256 | `ee3d263f5379bfe2858d6f2853c9c10e34e320400ed24597214653b53090b7fe` |
| 与 release 记录一致 | **是** |
| manifest SHA-256 | `7f38333eb9a0263b59ea03647c24ada7de01399930974025b84246c08db98890`（与记录一致） |
| 产物摘要 | `table-quality.json` b99cd6ed…、`workbook.json` 681c1f19…，**均与 manifest 匹配** |
| ZIP 内容 | `manifest.json` + `artifacts/table-quality.json` + `artifacts/workbook.json`（不含原件二进制） |

## 六、权限与生命周期

| 场景 | 实测结果 |
|---|---|
| 许可撤销 | `PATCH approval {approved_for_use:false}` → 200；随后下载 **409**「来源未批准使用或许可不明确。」；`download_allowed=false` |
| 许可恢复 | 按契约需同时带 `license_name`（缺则 422「批准使用前需要明确许可」）；恢复后下载 **200**，23165 字节 |
| 发布撤回 | `POST …/withdraw` → 200；下载 **409**「派生发布已永久撤回。」 |
| UI 禁取 | 撤回后「获取派生包」按钮 `disabled=true`，与 API 一致 |
| 503 保护 | 终止租约持有连接后，`/api/v1/assets` 与 `/_test/run` 均 **503**「测试数据库保护已失效，请停止本轮测试并重新启动服务。」；UI 显示红色提示 + 「重新读取」 |
| 503 恢复 | 重启受保护 API，取得**新 run_id `246c34da…`**，接口恢复 200 |

## 七、视觉与键盘

- 桌面 2562×1305：工作台、资产库、加工与质量、资产详情均无遮挡/溢出。
- 窄屏 500×881：导航折叠、表格横向滚动、状态徽标清晰，无溢出。
- 键盘焦点：遍历 12 个可聚焦元素，均为 `outline: solid 3px`；截图确认「来源与许可」焦点环可见。

## 八、COCO 缺图禁批 —— passed（22:35 补验，原为 blocked）

| 项 | 内容 |
|---|---|
| 已做 | 导入 `coco-missing-image.zip`（SHA `ab4282b1…`，与 m3-4 truth 一致）→ 版本 `quarantined`、`download_allowed=false`（201） |
| 阻塞 | 创建 `detection-package` 加工返回 **503**「标注运行环境未准备完整，请先准备并校验。」 |
| 直接证据 | `backend/annotation-runtime/` 下**没有 `.venv`**；prepare 步骤需联网安装锁定依赖 |
| 判定 | **blocked**，不计为通过；不把未执行写成 passed |

## 九、未覆盖

- COCO 加工级禁批与驳回（上述 blocked）。
- 未执行「驳回本次范围」的负向流程（发布路径已覆盖，驳回路径未走）。
- 未复验 55432；未改动 demo 与 H3 证据。

## 十、结论与门禁

1. candidate-02 的**入口修复本身通过**：正式 PowerShell check 507 通过，10 项入口回归全通过，替换/拒绝发生在读取业务配置与派发 uv 之前（`test_backend_entrypoint` 验证）。
2. **ZIP 下载 204 的根因已定位并排除**：IDM WFP 驱动，非产品缺陷；处理后在浏览器取得完整且校验一致的固定 ZIP。这与此前两次「204 未解决」的记录一致——此前未定位到驱动层。
3. **COCO 缺图禁批已补验通过**（见第十二节），原 blocked 已解除。
4. 建议：由 GPT 复核本报告与原始证据；COCO 项在准备标注运行时后补验，再决定 H4 门禁。
5. 未提交、未推送、未合并；55432 与 demo 未触碰。

## 十一、证据位置

| 内容 | 路径 |
|---|---|
| 证据根 | `.tmp/m42b-c04-ds-20261118/h4-independent/` |
| 正式 check 日志 | `check-run-05.log`（507 passed） |
| 入口回归 JUnit | `entrypoint-db-tests.xml`（10/10） |
| 遗留服务/并发记录 | `leftover-services.json`、`concurrent-session.json` |
| IDM 根因与备份 | `idm/idm-findings.json`、`idm/DownloadManager-backup.reg` |
| ZIP 下载与解包 | `downloads/browser-ui.zip`、`downloads/direct.zip`、`unzip/` |
| 许可/撤回/503 | `license-check.json`、`withdraw-check.json`、`lease-503-check.json`、`restart-check.json` |
| COCO blocked | `coco-blocked.json`、`coco-setup.json` |
| 收尾 | `teardown-check.json` |
| 截图 | `shots/01–07*.png` |

---

## 十二、COCO 缺图禁批与驳回 —— 补验通过（2026-11-18 22:35）

原第八节记为 `blocked`（标注运行时未准备）。本节补验并解除该阻塞。

### 阻塞解除方式（未联网安装）

发现主工作区 `backend/annotation-runtime/.venv` 已存在（M3.4 时期准备）。核对两处关键文件：

| 文件 | 主工作区 vs workspace-02 |
|---|---|
| `uv.lock` | **SAME** |
| `pyproject.toml` | **SAME** |
| `prepare.py` | **SAME** |
| `convert.py` | **SAME**（SHA `4e4169d0…`） |

用 Junction 复用该 `.venv` 到 workspace-02。依赖版本与运行清单 `runtime-v2.json` 一致：pillow 13.0.0、pyyaml 6.0.3。

`AnnotationProcessor.identity()` 返回 `4c084d03d0650379f54d48a0…`，**与 M3.4 记录一致，身份校验通过**。

### 实测链路

| 步骤 | 结果 |
|---|---|
| 导入 `coco-missing-image.zip`（SHA `ab4282b1…`，与 m3-4 truth 一致） | 201，`status=quarantined`，`download_allowed=false` |
| 创建 `detection-package` 加工 | **201**（原为 503，阻塞解除） |
| 真实 worker 执行 | `lease_verified` → **succeeded** |
| 质量报告 | 识别 `image.missing`「引用图片不存在」，counts: images=3, decoded=2 |

### 核心断言（硬失败不可批准）

`release-state` 的 attempt 级门禁：

| 字段 | 值 |
|---|---|
| `automatic_status` | **`blocked`** |
| `blockers` | 3 条，首条「标注硬质量失败、评估缺失或检查记录截断」 |
| 第 2 条 blocker | 「标注含硬错误或未知问题，**不能人工覆盖**」 |
| `requirements` | 5 项，含 `issue/0` =「引用图片不存在」 |
| `release` | `null`（无发布） |

### 拒绝与驳回路径

| 操作 | 结果 |
|---|---|
| 提交 **approved** 核对（5 项全勾） | **409**「标注硬质量失败、评估缺失或检查记录截断。」 |
| 提交 **rejected** 驳回 | **201**，决定 `d87bef7b…` |
| 驳回后尝试发布 | **409**，同样错误信息 |

**结论**：COCO 缺图被正确识别为硬失败，人工核对**不能覆盖**，驳回路径可用，驳回后仍不能发布。**该项通过。**

### 证据

`E:/Codex存储/KEICurator/.tmp/m42b-c04-ds-20261118/h4-independent/coco-supplement/`：

| 文件 | 内容 |
|---|---|
| `coco-setup.json` | 来源/资产/版本（quarantined） |
| `coco-run.json` | 加工运行（succeeded） |
| `coco-release-state.json` | attempt 级门禁（automatic_status=blocked，5 requirements） |
| `coco-approve-probe.json` | approved 被 409 拒绝 |
| `coco-reject-result.json` | 驳回 201 + 发布 409 |
