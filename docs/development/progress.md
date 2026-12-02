# 整体开发进度

本页记录已交付能力和验收证据索引（2026-11-17 整理）；当前候选、实际角色、门禁及下一合法动作统一维护于[当前状态](../collaboration/current-state.md)，不从历史节点推断当前可启动下一阶段。并行维护记录见 [H2 最终复核](stages/project-hardening/h2-codex-review-03.md)与 [H3 隔离修复交接](stages/project-hardening/h3-handoff.md)，不据此改变产品阶段门禁。

## 阶段进度

最新生产视觉沿用[8898首页与Portal银墨灰还原](stages/m3-visual-fidelity/spec.md)，有效独立结果与功能例外见[全量裁定](stages/m3/codex-full-acceptance-audit.md)及[M3最终验收](stages/m3/codex-final-audit.md)。实验方案B由DSH在独立demo分支推进。后续模块仍按[原型先行](../design/prototype-first-workflow.md)执行。

| 阶段 | 当前状态 | 已完成／拟交付能力 | 主要剩余工作 |
|---|---|---|---|
| P0 运行准备 | 已完成开发自检 | 本机运行入口、数据库与工程检查基础 | 不单列为大阶段验收 |
| M1 数据资产基础 | 已验收 | 来源与许可；文本、CSV、单帧PNG/JPEG导入；固定版本；完整性检查、隔离、发布、撤回、受控下载及哈希 | 更深入质量加工归M3；自动取数归M4 |
| M2 前端工作台 | 已验收 | 真实来源管理、导入、资产列表/搜索/筛选/分页、详情、预览、质量发布和下载；本机访问保护 | 非多用户账号或公网权限系统 |
| M3.0 首页与Portal | 本轮已验收，DSH下载单项获替代接受 | 8898银墨灰、CSS资料切片与可逆滚动；Portal七模块、真实来源/资产/质量；五尺寸对照及开发回归完成 | DSH环境异常保留；低端真机和更多浏览器未验 |
| M3.1 加工与血缘基础 | 小阶段已通过 | 固定输入、运行/尝试、输入清单与完整性报告、产物摘要/血缘、独立worker及中断恢复 | 语义质量not_evaluated，具体解析留M3.2以后 |
| M3.2 PDF与OCR | 小阶段已通过 | 独立Docling CPU环境、数字/扫描PDF、按需OCR、结构表格、页/块来源定位及四类产物 | 已完成独立测试及[GPT报告复核](stages/m3-2/codex-final-audit.md)；语义始终needs_review，不自动发布 |
| M3.3 XLSX | 独立测试及GPT报告复核通过 | 单元格原始XML与库解释、公式/已有缓存、格式/日期/合并/空值、单位/期间/外链线索；后端197、真实表格29及CLI链路通过 | 已完成报告复核；语义needs_review，未新增派生发布 |
| M3.4 图片与标注集 | 小阶段已通过 | COCO/YOLO保真/引用/坐标/类别/split/重复检查，质量失败证据，JPEG诊断与历史规则保留 | 已通过报告复核；无派生发布 |
| M3.5 质量发布贯通 | 随M3全量及增量验收通过 | 加工结果与问题、人工核对依据、固定派生清单发布/获取/撤回；原件发布及撤回历史 | 保留人工抽样与语义边界；DSH原始blocked不改写 |
| M4 持续取数与订阅 | 独立验收、技术复核和用户人审通过 | 官方来源、HF 与 Roboflow 的固定获取、日计划、限流恢复和订阅获取工作台 | 既有维护按阶段规则处理。[M4 最终复核](stages/m4-4/m4-final-review-2026-11-27.md) |
| M5 知识库与数据服务 | 整阶段独立验收与技术复核通过，用户已授权继续 | 已发布文本和 PDF 的检索与固定引用、CSV 和 XLSX 查询交付、COCO 筛选、原图和固定清单 | [M5 人审材料](stages/m5/m5-human-review-2026-11-29.md) |
| M6 Curator 对话取数 Agent | M6 大阶段独立验收、双轴审查与 GPT 终审（`M6/candidate-04`）通过，待用户人工审查与提交授权 | Portal 与业务 Agent 多轮检索已发布数据、只读外部缺口调查、显式许可白名单与两步准入/受控获取、持久进度追问与取消竞态保护、质量门禁固定证据交付与 shadcn 无障碍表格 | 待用户人工审查签收与分别授权提交/推送/合并；Roboflow 现场凭据留待具备 API key 时补测。[M6 人审材料](stages/m6/m6-human-review.md) · [M6.2 最终复核](stages/m6/m6-2-final-review.md) |
| M7 部署与运行 | 未开发 | 先Docker，再K8s；身份授权、监控告警、备份恢复及升级验证 | 当前仅本机运行，尚未容器化或上线 |

## 七个产品模块的实际可用范围

| 产品模块 | 现在真实具备 | 仍待实现 |
|---|---|---|
| 来源与订阅 | 来源许可、批准与撤销，持久订阅、暂停和检查，官方来源、HF 与 Roboflow 接入已验收 | 周期触发的独立验收、正式订阅页面 |
| 采集与更新 | 手工导入、固定获取与恢复，Roboflow COCO/YOLO 原包及成员清单 | 持续调度的独立验收 |
| 加工与质量 | 基础完整性、隔离、运行/产物/血缘与PDF/XLSX/标注检查；M3.5人工核对及派生发布闭环已完成开发自检 | [A「并排核对」前端布局](roadmap.md#加工与质量并排核对)已选定，待排期。现有语义与浏览器验收边界见[最终验收](stages/m3/codex-final-audit.md) |
| 资产、版本与权限 | 固定原件/版本、坏新版保留旧可交付版、发布/撤回、许可门禁与下载 | 网络身份、多用户及更细权限 |
| 知识库与数据服务 | 文档检索与固定引用、已发布表格查询和交付、COCO 筛选与固定交付 | [整阶段技术复核](stages/m5/codex-review-candidate-02-2026-11-29.md) |
| Curator数据Agent | 配置本机模型与授权后，从 Portal 或 Agent 工具发起多轮检索、外部候选对比、许可门禁与两步授权受控获取、进度追问追踪并按质检门禁交付固定证据（已实测 GOV.UK OGL 与真实 Hugging Face 远端交付） | 待用户 M6 大阶段人工审查签收；Roboflow 现场凭据（`KEI_ROBOFLOW_API_KEY`）未配置 |
| 运维治理 | 本机脚本、基本健康检查与自检工具 | 调度监控、成本/告警、备份恢复及生产运维 |

## 验收依据与当前入口

[M1 最终复核](stages/m1/codex-retest-05-audit.md)、[M2 最终复核](stages/m2/codex-final-audit.md)、[M3 最终验收](stages/m3/codex-final-audit.md)、[M4.1 最终复核](stages/m4-1/codex-final-audit.md)及[M4.2a 授权代理复核](stages/m4-2a/deepseek-final-audit-03.md)记录各自真实对象、执行者和证据边界。原 GLM 署名与用户指定 DS 的历史差异按原报告说明，不回写身份。

M4.2b/candidate-04 与 M4.2c/candidate-02 已通过独立实测及 GPT 复核。2026-11-24，M4.3/candidate-01 按用户指定的独立轮完成正式验收及 GPT 复核。M4.4/candidate-02 的三类真实上游均已有开发侧证据，正式独立验收见任务卡。[M4.2b 最终复核](stages/m4-2b/codex-final-audit-04.md) · [M4.2c 最终复核](stages/m4-2c/codex-final-audit-02.md) · [M4.3 最终复核](stages/m4-3/codex-final-review-2026-11-24.md) · [产品任务卡](../collaboration/current-state.md#当前产品任务)


维护任务 H3、H4 已验收。H4/candidate-03 的正式入口 516 项、HF/CAS、XLSX 原生下载及同资产 COCO 新旧版本在独立测试与复核中通过。H5 量测已通过 GLM 独立复验及 GPT 复核，发布列表与发布事务改造暂缓。[H3 复核](stages/project-hardening/h3-codex-review-01.md) · [H4 最终复核](stages/project-hardening/h4-codex-review-06.md) · [H5 最终复核](stages/project-hardening/h5-codex-final-review-02.md)

2026-11-18 H4 [GLM报告复核](stages/project-hardening/h4-codex-review-01.md)：采纳497后端/15前端/Chromium21及保护负例覆盖；正式PowerShell整入口、指定插件调用与实际视觉仍须按[增量交接](stages/project-hardening/h4-incremental-handoff-01.md)补验。原生会话已暴露bcdp工具，“插件缺失”结论不成立；保持awaiting_glm，不进入H5。
