# H3 GLM 独立测试报告

> 只报告本轮真实执行结果。candidate-01/02、原DS相关记录及既有证据均不改写。执行者与身份见下。

## 测试对象与计划

- 任务／Spec 与验收条件：[H3 Spec](spec.md#h3补齐-pdfxlsx-运行身份)验收段（只改转换逻辑/辅助代码/锁/模型均有身份变化或拒绝；未变环境可重复执行；旧结果可读；环境不匹配的队列/重试不执行新代码；真实PDF/XLSX样本回归输出语义）+ [H3交接](h3-handoff.md)矩阵六面向 + HF看门狗误分类修复增量。
- 测试角色／实际模型版本：**GLM-5.3-Flash**（本DSH lead会话；模型家族按[H2最终复核](h2-codex-review-03.md)确立的"以原生模型路由核对、不按宿主品牌猜家族"原则记录；宿主未暴露会话ID，以报告时间戳与证据文件哈希为会话锚）。执行时间2026-11-18 01:05～01:35。
- 是否参与开发：**否**（H3开发者GPT/Codex/gpt-6.1-sol，源会话`01a1e943…`）。
- 分支／HEAD：主工作区`codex/m3-processing`/`1fb98dba2812771faf459e42c50c5f1fb55cf6c4`，dirty/untracked与暂存区保留未动；collaboration context/check本轮实际执行（revision=12，M4.2b与H2卡片一致）。
- 固定对象：开发位置为隔离副本`.tmp/project-hardening-h3/workspace`（非主工作区）；候选`.tmp/project-hardening-h3/candidate-03`。
  - 四份清单SHA逐项核对一致：implementation-03 `3f027d91…`✅、source-manifest `e0b74c79…`✅、developer-evidence-manifest `7e158bb1…`✅、patch `194727d7…`✅。
  - **93个candidate源文件逐文件SHA零漂移；13个实现成员在workspace逐文件零漂移**。
  - **11个核心成员与candidate-02逐字节一致**（实样证据复用基础成立）；仅新增`backend/src/kei/acquisition/huggingface.py`与`backend/tests/test_huggingface_http.py`（HF修复归属）。
  - **205个开发证据逐文件全通过**。
  - **主工作区M4.2b/candidate-03的179个实现成员逐文件零漂移**——H3未触碰产品验收对象。
- 环境：Windows；Python 3.12.10（backend/.venv执行runner与身份断言；真实解析分别用document-runtime/.venv与table-runtime/.venv既有E盘环境）；隔离数据库127.0.0.1:55433/`kei_curator_test`（角色kei_m3_audit，凭据受控pw文件不落报告）；55432全程未连接；demo未动；未运行backend.ps1 check。

## 执行记录

| 用例／套件 | 实际命令 | 结果 | 证据 |
| --- | --- | --- | --- |
| 数据库身份断言 | `run.py glm-h3-backend-001 … database_regression.py glm-001 'GLM independent tester'`（runner先核对m42b runner SHA `fb41fde6…`，再断言库名/端口/用户+advisory锁18031803后才启动pytest） | **507 passed / 1 skipped（149.89s，exit 0）**；skip=符号链接越界用例（Windows 1314无权限，如实为skip非通过）；JUnit 508用例0失败；其中HF 92项、identity 27项 | …\glm\h3\{glm-h3-backend-001.json/.log, glm-001-database-target.json, glm-001-backend-tests.xml} |
| 真实PDF回归 | `run.py glm-h3-pdf-001 … real_samples.py pdf glm-001`（隔离副本转换代码+models-02私有模型副本+document-runtime venv） | **12场景全pass**（数字/扫描/混合/旋转/blank/encrypted/damaged/ocr_off_scan/page_limit/timeout/force/external），OCR实际执行（PP-OCRv6 ch），`model_revision=d8ddc4d9…`（bundle-v2内容哈希）；**代表产物document.md重复执行字节一致** | …\h3\{glm-h3-pdf-001.json/.log} |
| 真实XLSX回归 | `run.py glm-h3-xlsx-001 … real_samples.py xlsx glm-001` | **27场景全pass**（含官方BPE三格真值/损坏/宏/加密/9类预算/超时），`runtime_sha256=fc9821a9…`（runtime-v2内容哈希）单一身份贯穿；**代表产物workbook.json重复执行字节一致** | …\h3\{glm-h3-xlsx-001.json/.log} |
| Ruff/format/mypy | `run.py glm-h3-{lint,format,mypy}-001`（隔离副本backend） | 全部exit 0（84文件格式/38源文件类型） | …\h3\glm-h3-{lint,format,mypy}-001.json |
| **GLM身份层探针** | `glm_identity_probe.py`：隔离副本直接调用`implementation_hashes`（X1-X4） | **X1** clean副本5文件哈希==冻结v2内嵌值（identity层可校验通过）；**X2** convert.py漂移后哈希`391cc12f…`≠冻结`c4ff859a…`；**X3** tables.py漂移后`1f10d273…`≠冻结`567b7868…`；**X4** 新身份≠冻结身份（排队/重试绑旧身份不可被新清单冒领的根基） | …\h3\glm-h3-identity-probes.json |
| **GLM端到端负例** | `glm_negative_probe.py`：真实子进程执行副本convert.py（N0/N1/N2/N3） | **N1 convert漂移→`processor_unavailable`**（PDF/XLSX同）；**N2 documents/tables漂移→`processor_unavailable`**（同）；**N0 clean基线**失败点在深层（解析/环境层），证明N1/N2拒绝发生在identity层而非fixture固有故障；N3磁盘清单被覆盖后请求仍冻结旧revision拒绝 | …\h3\glm-h3-negative-probes.json |
| **GLM旧进程冒领探针** | `glm_stale_process_probe.py`：单进程内先计算身份（LOADED快照成立）→磁盘源被改→再次计算 | **`ValueError("辅助实现已变化，须重启进程后使用新清单。")`**——旧进程不能冒领新辅助代码（与candidate-01两例冒领、candidate-02/03两例拒绝的开发者对照互证） | …\h3\glm-stale-process-probe.json |
| HF看门狗误分类修复 | 507内HF专项核对 | 92项HF用例全过，含**`test_watchdog_interrupts_slow_protocol_progress[headers/chunk_header × resolve/check/fetch 三入口]`6项**与**`test_proxy_watchdog_interruption_is_timeout_before_clock_deadline`×3**（修复前全部失败的用例）、`test_response_close_cancels_watchdog`；开发者的`hf-interrupt-red.log`（修复前三入口全失败）与green日志在候选证据中留存 | JUnit+候选developer-evidence |
| 准备幂等性 | `prepare_offline.py pdf`（document-runtime venv）+`xlsx`（table-runtime venv）各执行，前后字节比对 | **exit 0×2；`legacy_unchanged=true`（旧bundle.json `5fe8ecba…`/runtime.json `be402f71…`字节未变）；重复执行后v2清单字节一致**（pdf `d8ddc4d9…`、xlsx `fc9821a9…`） | …\h3\{glm-prepare-pre.json, glm-prepare-post.json} |

- 计数：507（全量pytest，含31官方/49订阅/92 HF/27 identity等）＋12（PDF场景）＋27（XLSX场景）＋身份探针X1-X4＋端到端N0-N3＋stale-process 1＋准备幂等2环境——**各门类独立计量不相加**。
- pass：上述全部。fail：无。blocked：无。
- skipped：1（`test_converter_symlink_cannot_escape_runtime`，Windows 1314无符号链接权限——如实记录，不写成越界实测通过；清单路径注入的拒绝另有通过用例覆盖）。
- not run：整套真实API→数据库→CLI→解析端到端链路（交接明示分开记录，不拼接冒称）；candidate-01的PDF 12项作为历史解析语义覆盖引用（本轮实际跑的是candidate-03的12项）；迁移往返（本轮无迁移变更）。
- 核对：计划=pass+skipped+not run；探针调试轮（负例构造三轮迭代：模型摘要校验顺序、v2原字节基座、identity层直接探针）全部保留在探针脚本与证据JSON中，最终结论以上述为准，不隐藏过程。

## 身份与独立性说明

- 本轮执行者GLM-5.3-Flash，未参与H3开发；`--role`文本不构成身份认证——实际身份以DSH原生模型路由为准，记录方式沿用H2复核确立的原则。
- 用户此前对H2的指定为本阶段绑定；H3为新的维护小步，本轮执行按当前状态卡"下一合法动作"（H3交接单即为GLM待执行入口）领取，未复用其它阶段授权。

## 发现与判定

1. **H3运行身份修复在本轮独立实测下成立**：转换入口、实际加载辅助模块（documents/tables/runtime_identity/contracts）任一字节变化都在identity层被拒（端到端`processor_unavailable`+identity层哈希值实测变化）；旧进程不能冒领新辅助代码（LOADED_HASHES进程级快照抛`ValueError`须重启）；磁盘清单被并发覆盖时冻结请求仍拒绝。
2. **未变环境可重复执行**：clean副本identity哈希与冻结v2一致（X1）；两种prepare重复执行字节一致；真实PDF/XLSX代表产物重复执行字节一致。
3. **旧清单保全与历史可读**：旧bundle/runtime.json字节未变；507全量内含历史读取与旧身份拒绝用例。
4. **HF修复归属隔离**：仅新增2个HF成员；11个身份核心成员与candidate-02逐字节一致；主工作区M4.2b 179实现零漂移——产品候选不含此修复，不能继承H3通过记录（交接单边界保持）。
5. 无新增缺陷；唯一skip为环境权限限制（符号链接），已有替代覆盖（路径注入拒绝用例通过）。

## 未覆盖与边界

- 未执行整套真实端到端链路（交接单明示分开记录；数据库服务回归与真实解析回归分别通过，不合并表述）。
- PDF旋转表格转置/双栏顺序等既有语义限制仍需人工核对；真实样本通过不表示任意文件语义正确。
- 未复现Windows计时器自然调度原因（交接单明示不声称）；DNS硬边界沿用Spec声明。
- 符号链接越界为skip（权限），非blocked（环境已确认）。

## 产物与复现

- GLM证据：`E:/Codex存储/KEICurator-audits/M3/evidence/glm/h3/`——**19文件含`evidence-manifest.json`（排除自身）**：五命令runner记录与日志、DB身份断言、JUnit、三份探针脚本与结果JSON、准备幂等前后比对。
- 开发者证据205文件在候选`developer-evidence/`（本轮逐文件核对通过），未改写。
- 探针全程在temp隔离副本执行；真实E盘源/清单/模型零改动（`legacy_unchanged=true`为直接证据）。

## 下一步

交GPT复核本报告与证据。通过前H3保持`awaiting_glm`，不进入H4；主工作区不自动应用补丁、不提交推送；M4.2b独立门禁保留。
