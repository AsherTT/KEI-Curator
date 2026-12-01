# H4 candidate-03：独立测试报告（GLM）

2026-11-19，GLM（`zcode-start-plan/GLM-5.3-Flash`，本 DSH 原生会话，宿主工具清单含 `run_code` 与嵌套 `dsh-browser-cdp` `bcdp_*` 工具面）。对象：**H4/candidate-03**，固定交接见 [h4-incremental-handoff-03.md](h4-incremental-handoff-03.md)。开发与自检由 GPT-6.2-Sol 执行，本会话未参与 H4 任何开发，占独立测试栏。

## 结论

**全部必测项通过。** 增量修复经红/绿换文件闭环复现，浏览器必测项经 `dsh-browser-cdp` 实际 UI 操作完成，测试前后实现与源清单零漂移。

| 面向 | 结果 | 依据 |
|---|---|---|
| 候选身份（192 源 / 21 实现 / 62 开发证据） | **passed** | 三份清单逐成员 SHA-256 全匹配；运行副本与冻结源 192/192 一致 |
| HF 看门狗红相（旧实现） | **复现** | resolve/check/fetch 三入口均 `upstream_unavailable` ≠ `request_timeout`，3 failed |
| HF 看门狗绿相（candidate-03 实现） | **passed** | 3 passed |
| Windows CAS 红相（旧 BlobStore） | **复现** | 3 failed / 3 passed（延长前缀误拒绝） |
| Windows CAS 绿相 | **passed** | 6 passed；并发导入 2 passed |
| 正式 PowerShell `check` 入口 | **passed** | exit 0：Ruff、87 文件格式、39 源文件 mypy、**516 passed**（193 秒） |
| XLSX UI 入队 → 真实 worker | **passed** | UI 新建加工 → worker `lease_verified` → succeeded |
| 人工核对 17 项 → 发布 | **passed** | UI 逐项勾选 17/17，approved 决定 `8b2095db…`，发布 `ee44b9e3…` |
| 浏览器原生下载事件 + ZIP 核对 | **passed** | `bcdp_download` 捕获原生 download 事件；23,050 字节，SHA-256 `820cf10f…` 与发布记录一致；manifest 产物摘要逐项匹配 |
| COCO 缺图硬失败 | **passed** | `image.missing`「引用图片不存在」；门禁 `blocked` 三条 blockers；UI 批准按钮 disabled |
| COCO 驳回与发布禁止 | **passed** | UI 点击驳回 → rejected 决定已记录；驳回后发布 409「标注硬质量失败、评估缺失或检查记录截断。」 |
| 旧固定包复取 | **passed** | COCO 驳回后 XLSX 旧包仍「当前可获取」，再次原生下载 SHA 一致 |
| 桌面/窄屏/键盘焦点 | **passed** | 桌面 1264px 与窄屏 500px 无横向溢出；键盘 Tab 导航 focus-visible outline 3px solid |
| 租约生命周期 | **passed** | 服务停止后实际取得新租约两次；8014/5184 释放，55432 未触碰 |

## 一、固定对象

| 项 | 值 |
|---|---|
| 分支 / HEAD | `codex/m3-processing` / `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`（测试前后未变） |
| 候选 | `.tmp/project-hardening-h4/candidate-03` |
| 运行副本 | `.tmp/project-hardening-h4/workspace-03` |
| 源清单 | 192 成员，`source-manifest.json` SHA-256 `ddcca401…` |
| 实现清单 | 21 变更，`h4-implementation-03.json` SHA-256 `1cea4747…` |
| 开发证据清单 | 62 成员，SHA-256 `9eb7396a…` |
| 数据库 | `127.0.0.1:55433/kei_curator_test`，`kei_m3_audit`，`system_identifier=7708048035022225280`，注释 `KEICurator disposable test database v1` |

**复用前提核实**：c02→c03 实现清单对应 13 项成员逐字节未变；两个新增实现文件（`huggingface.py`、`adapters/blobs.py`）的旧版本取自 `candidate-02/source`，与 c03 清单 `base_sha256` 匹配。`table-runtime`/`annotation-runtime` venv 为 junction 复用主工作区已准备环境，`AnnotationProcessor.identity()` = `4c084d03…`（与 M3.4/M4.2b 记录一致），`TableProcessor.identity()` = `be402f71…`（与发布 manifest 内 `runtime_sha256` 一致）。

**零漂移**：全部后端测试、浏览器链路与服务启停结束后，21 个实现成员与 192 个源成员逐字节匹配原清单。

## 二、红/绿换文件实测（候选修复增量）

旧实现换入运行副本（现场 SHA 记录 `red-swap-record.json`），绿相换回后与清单一致后才继续：

| 用例 | 红相（旧实现） | 绿相（c03） |
|---|---|---|
| `test_proxy_watchdog_interruption_is_timeout_before_clock_deadline[resolve/check/fetch]` | 3 failed（`upstream_unavailable`） | 3 passed |
| `test_windows_resolved_blob_path_preserves_storage_boundary`（6 参数化） | 3 failed / 3 passed | 6 passed |
| `test_concurrent_imports_have_stable_ids_and_numbers` 等 2 项 | — | 2 passed |

红相现象与交接描述、开发证据 `hf-before.log`/`cas-red.log` 逐项一致。

## 三、正式入口

`pwsh -NoProfile -File scripts/backend.ps1 check`（KEI_TEST_ENV_FILE 指向 workspace-03 专用配置）exit 0：`All checks passed!` / `87 files already formatted` / `Success: no issues found in 39 source files` / **516 passed in 193.30s**。

## 四、环境事件（不影响候选，均留证）

1. **宿主 PATHEXT 异常**：DSH 宿主向子进程传 `PATHEXT=.CPL`，pwsh 无法解析裸名 `uv`。首次 check 失败（日志归档 `glm-c03-full-check-uvmissing-archived.log`）；修正方式为运行器给子进程显式设标准 PATHEXT，**未改动候选脚本**（`env-pathtext-fix.json`）。
2. **run_code 进程组回收**：每次调用结束后子进程被宿主回收，浏览器测试期间改用 WMI `Win32_Process.Create` 启动 API/Vite 独立进程（`wmi-service-ids.json`），租约、代理与 UI 同源核对不受影响。
3. **误杀宿主 GUI 进程**：清除浏览器视口 override 时按命令行匹配 `ego-browser` 误匹配到宿主 `DSH NEXT.exe`（PID 18012）并 taskkill。宿主 GUI 壳退出，DSH 运行时与会话未中断，浏览器自动重建为默认 1264×805 窗口；桌面截图在重建后补拍完成。此为测试操作失误，与候选代码无关（`incident-host-gui-process.json`）。
4. **首次 COCO 运行失败**：本人按常见 train 目录结构声明 `train/_annotations.coco.json`，worker 报「声明文件不存在」。核对样本实际结构（`annotations/train.json` + `images/train`）并按 m3-4 spec 的 `coco_splits` 映射重建运行后执行。该失败属测试者配置错误，非产品缺陷（`release-state.json` 保留）。

## 五、浏览器链路（dsh-browser-cdp）

`bcdp_status` available=true，toolFace live=30。实际调用 `bcdp_navigate/snapshot/click/js/key/screenshot/download/cdp`。

**XLSX**：UI 选中资产 → 新建加工（固定输入 `v1 · semantic-1900.xlsx`、SHA `46cb0cc1…`、`xlsx-semantic@3.1.5`）→ 加入队列 → worker `succeeded` → UI「核对与发布」勾选全部 17 项必需项（含 A13/A14 无公式缓存、A15–A17 特殊公式、A20 1900 闰日、C1/D1 单位冲突）→ 填写本机核对人/范围/说明 → 「通过全部必需项」记录 approved `8b2095db…` → 「核对发布清单」对话框显示许可 CC0-1.0 与两产物 → 「确认发布派生结果」→ 发布 `ee44b9e3…`（ZIP 23,050 B，`820cf10f…`）→ 点击「获取派生包」由 `bcdp_download` 捕获**浏览器原生 download 事件**（suggestedFilename `derived-ee44b9e3-….zip`），落盘文件 SHA 与发布记录一致，解包成员 `manifest.json + artifacts/table-quality.json(2696B) + artifacts/workbook.json(14453B)`，产物 SHA `b99cd6ed…`/`681c1f19…` 与 manifest 匹配。

**COCO**：导入 `coco-missing-image.zip`（SHA `ab4282b1…` 与 m3-4 truth 一致）→ 重建正确 split 声明运行 → worker succeeded（检查完成）→ 质量硬失败：`release-state` `automatic_status=blocked`，blockers 含「标注硬质量失败、评估缺失或检查记录截断。」「标注含硬错误或未知问题，不能人工覆盖。」「标注问题计数与记录不一致。」，`issue/0`「引用图片不存在。」（`images/train/scene.png`，指针 `/images/0`）→ UI「问题与定位」显示阻断与缺图定位 → 「核对与发布」批准按钮 `disabled=true` → 填写驳回表单点击「驳回本次范围」→「驳回决定已记录」（API decision=rejected）→ 驳回后发布 409 → XLSX 旧固定包仍「当前可获取」，再次原生下载 SHA 一致。

**视觉与键盘**：桌面 1264×805 与窄屏 500×881（Emulation override）均无横向溢出；键盘 Tab 导航 focus-visible `outline: 3px solid`（`跳到主要内容`、按钮等逐一核对）。

## 六、未覆盖与边界

- 未复测 55432；未触碰 demo 与 H3 证据。
- 下载项在重建后的 ego 浏览器完成（此前的 IDM 驱动问题经 candidate-02 处理后本会话未见复现；浏览器 fetch 全程 200）。
- 开发自检声称的 Playwright 用例文件属开发证据，本报告浏览器结论全部来自 `dsh-browser-cdp` 实际 UI 操作。
- 首次 COCO 运行（声明错误）与首次发布前服务中断重试各自留证，不计为通过项。

## 七、证据位置

证据根 `.tmp/project-hardening-h4/glm-c03-evidence/`：

| 内容 | 路径 |
|---|---|
| 清单核对与红/绿换文件 | `red-swap-record.json`、`hf-c03-red-watchdog.*`、`hf-c03-green-watchdog.*`、`cas-c03-red-boundary.*`、`cas-c03-green-boundary.*`、`cas-c03-concurrent-import.*` |
| 正式 check | `glm-c03-full-check.{log,json}`、`glm-c03-full-check-uvmissing-archived.log` |
| XLSX 链路 | `browser-xlsx/`（`run-created.json`、`worker-execution.json`、`download-verification.json`、`derived-ee44b9e3.zip`、`unzip/`、截图 ×5） |
| COCO 链路 | `browser-coco/`（`setup.json`、`gate-summary.json`、`reject-result.json`、`old-release-recheck.zip`、截图 ×4+1 桌面 redo） |
| 服务与租约 | `browser-services/wmi-service-ids.json`、`postflight-lease-final.json`、`postflight-zero-drift-final.json` |
| 环境事件 | `env-pathtext-fix.json`、`incident-host-gui-process.json`、`diag-path-001.*` |

## 八、门禁与下一步

1. candidate-03 的增量修复（HF 看门狗、Windows CAS、`BlobStore`）经独立红/绿闭环实测通过；正式入口与浏览器必测项全部通过。
2. H4 独立验收建议交 GPT 复核本报告与原始证据；复核通过前 H4 保持 `awaiting_glm`。
3. 未提交、未推送、未合并；未应用补丁到主产品；M4.2b/candidate-04 状态未动。
4. 55432 保留实例全程未连接；55433 只在核实身份后经受保护入口使用。
