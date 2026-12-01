# M4.4 候选 02 第五次补验复核

2026-11-25，GPT Codex。第五次补验的更正经实证核对，另完成当前候选的真实 Roboflow 后端业务验证。冻结清单的 179 个源、29 个实现和 17 个证据成员全部一致。[DeepSeek 第五次补验原报告](deepseek-supplementary-05-candidate-02-2026-11-25.md) · [M4.4 Spec](spec.md)

## 补验裁定

- 原生 DSH 会话 `d2c98e1a-581e-4a2d-8c39-3626463fc82e` 的 `deepseek-v4.1-flash` 第 25 轮完成更正。序号 8950 写入更正记录，8955 更新双轴结果，8975、8980 核对既有 HF 证据，8985 写入第五次报告。复算 HF 的 CAS 原件为 74,565 字节，后端 18 步记录和摘要一致，实际执行业务链的角色为上一轮 GPT 开发者。
- 从 Spec 14 项原状态重算为 10 项通过、2 项附条件、2 项未独立验证。按冻结清单建立 29 文件与 60 个区块的逐文件索引，8 个领域与更正后的文件总数相符。当前 `exact_file_reconciliation` 记录领域计数，逐文件名单见本轮复核清单。文件对账完成，正式双轴审查仍按仓库要求验收。
- 采纳撤回 `AcquisitionStatus` 误判的结论。数据库非空与状态约束以及 Pydantic 拒绝未知值均有依据。保留双轴旧版和更正版本的摘要。通过还原前一版字段复算的两份副本与 rev88 时记录的原始 SHA-256 一致。[第四次补验复核](codex-supplementary-04-review-candidate-02-2026-11-25.md)

## 本候选真实 Roboflow 开发验证

- 已授权的项目临时凭据可用于既有公开样本 `joseph-nelson/packages-g0ton`。只读预检确认项目和 v5 返回 200，许可为 Public Domain，v5 COCO 已列为缓存导出。现有临时注入入口保留凭据在运行进程内。
- 首两轮通过真实检查发现了获取任务，取包工作进程退出码为 1。第二轮持久结果为 `package_inspector_unavailable`。同一历史 v5 原包在冻结目录复现 `annotation_runtime_missing`，在已配标注运行环境的主工作区通过包检查。第三轮加载与冻结候选逐项同摘要的工作区源码，使用正常运行环境，179 个源在运行前后均匹配。[样本与原始归档约定](../m4-2c/preparation.md#2026-11-20-真实导出核查)
- 第三轮从订阅、真实发现、工作台列表、申请固定获取到真实 worker 登记完整走通。固定任务为 `rf-version-5:coco`。CAS 原包为 2,652,645 字节，SHA-256 `5187da50a5baeee6e1cb5c10f8e9280d8d68f08aee6874b9584a0ba346bb4223`，与已验收原包一致。成员清单与 ZIP 的 110 项逐一核对，实际图片为 train 95、valid 4、test 3，独立于上游元数据报告的 250 张。
- 原包保持 `quarantined`，直接下载返回 409，未产生加工记录。重复获取复用同一资产版本，再次检查返回 `unchanged`，固定任务集合保持一致。仅使用经身份与租约核验的 55433 独立 schema，收尾已回收、正常停库。

复核清单、前后版本副本和 Roboflow 的三轮实测位于 E 盘 `.tmp/m44-supplementary05-review-20261125/`。开发侧已有官方真实上游、真实 HF 和真实 Roboflow 分别对应的证据。正式 GLM 独立实测、DSH 浏览器和完整 Standards／Spec 结果仍须按阶段要求收录，再由 GPT 最终复核。[候选固定交接](codex-recheck-candidate-02-2026-11-24.md) · [当前任务](../../../collaboration/current-state.md#当前产品任务)
