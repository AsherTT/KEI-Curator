# H3 独立实测报告技术复核

2026-11-18，GPT / Codex，源会话 `01a1e943-5979-7343-a2c6-cadb29056855`。结论：**H3/candidate-03 accepted，可以进入 H4 隔离开发**。原始 [GLM 报告](h3-glm-test-report.md)、候选与日志保留；复核依据为 [H3 固定交接](h3-handoff.md) 和 [Spec H3](spec.md#h3补齐-pdfxlsx-运行身份)。

## 对象、执行与结论

- 四份顶层摘要一致；13 个当前实现成员、93 个冻结源、205 个开发证据逐文件验证。主产品 M4.2b 的 179 个实现成员仍匹配原候选。
- DSH 原生会话 `87b3b297-e89b-42b9-87f7-a894d11060ac` 的实际模型为 `GLM-5.3-Flash`；命令标签、调用时间与原始结果对应。另一个 DeepSeek 会话随后读取报告，不作为独立测试执行者。身份结论限本机宿主路由记录，不宣称密码学认证。
- JUnit 为 508 项：**507 passed、1 skipped**，无失败或错误。唯一跳过是 Windows 1314 无符号链接权限；不记为越界实测通过。
- 真实 PDF **12** 场景通过；XLSX 原始 `results.json` 为 **27 个解析场景加 2 个适配层检查，共 29 项**，全部通过。两种代表产物重复执行字节一致，v2 身份分别为 `d8ddc4d9…` / `fc9821a9…`。
- Ruff、格式、mypy 退出码为 0；两环境准备的旧、新清单字节均未变化。独立全量包含转换实现漂移、清单协议、排队/重试身份、旧进程辅助代码变更拒绝和 HF 看门狗回归。

## 对报告的裁定

采纳全量、真实解析、准备幂等、旧进程快照与工程检查结果。额外探针需要收窄解释：

1. `glm_identity_probe.py` 的 X2/X3 证明摘要改变；其 `rejected=false` 符合哈希函数职责，不能单凭它宣称转换被拒绝。
2. `glm_negative_probe.py` 的 XLSX 干净对照本身已经 `processor_unavailable`，因此 N1/N2 不能区分漂移拒绝与 fixture 固有故障。PDF N3 与干净对照均为 `document_worker_failed`，没有证明冻结请求命中身份拒绝分支。**驳回这些分支证明的表述**，不据此报实现失败。
3. 上述要求由 GLM 实际运行的全量用例 `test_drift_rejected_for_actual_loaded_sources`、`test_new_manifest_cannot_replace_queued_or_retried_revision`、`test_running_process_rejects_new_manifest_for_changed_helpers` 等覆盖，结合真实解析通过，满足本步验收。没有为额外探针重复跑整套验收。
4. GLM 证据清单包含 **19 个成员，另加清单本身共 20 文件**；原报告“19 文件含清单”的计数更正在本复核，不回写原报告。

真实整套 API→数据库→CLI→解析链路在 H3 为 `not run`，不能由分开的回归拼成通过；本步未改迁移。符号链接跳过及这些边界保留，不扩张为所有环境都已验收。

## 证据与下一步

复核证据：`E:/Codex存储/KEICurator/.tmp/project-hardening-h3/report-review-01/`，含 `verification.json`、`host-execution.json`、`identity.json`、`acceptance.json`、原状态/状态页/报告前像及 Git 状态。独立证据保持在 `E:/Codex存储/KEICurator-audits/M3/evidence/glm/h3/`。

收到的状态页被追加了 GLM 结果，但 state.json 仍为 revision 12；前像已保存，后续使用状态提案和生成投影同步。H3 独立维护记录由本复核收口，不回写 H2 已验收候选。

H4 从当前主产品前像另建项目内隔离副本，仅修复测试目标、身份与占用保护；不把尚未整合的 H3 转换器、v2 模型和测试一并混入。H3 源、M4.2b/candidate-03、55432 和 demo 保留。H3 补丁尚未应用到主产品，M4.2b 独立验收仍 `not run`，不能继承本步结果；不进入 M4.2c，不提交或推送。


2026-11-18 后续并行变更补充：产品candidate-04后来仅迁入H3的HF看门狗归因实现及HTTP回归两路径，未整合整个H3。上文179成员未变为复核当时事实；当前产品独立门禁见协作状态。H4使用迁入前candidate-03前像隔离开发，见[H4交接](h4-handoff.md)。
