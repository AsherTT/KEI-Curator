# M3.5 前置一手来源核查与最小适配建议

核查时间：2026-11-13 19:15（Asia/Shanghai；UTC 11:15）。执行者：GPT/Codex 同模型研究助手。用途：M3.5前置设计输入，非实现、测试或验收报告；M3.4已经完成独立测试和GPT报告复核。仅阅读本地代码和官方来源，未安装依赖、运行数据库或修改正式文档/产品代码。

## 结论与前提

**建议只借用成熟系统的约束，沿用当前 FastAPI/PostgreSQL/CAS 实现。** 现有平台没有已验证的多用户审阅、复杂工作流或调度需求，整套安装 Dagster/OpenMetadata/Label Studio 会引入当前闭环之外的运维与同步成本。这是适配判断，不是对这些平台能力的否定。

M3 Spec 已明确：自动检查和人工抽检分开；人工只解除对应人工项，不覆盖硬格式/引用错误和许可；交付必须固定输入、加工结果和质量依据。不能从“运行 succeeded”跳到“质量 passed”，也不能从“有人批准”跳到“内容已全量验证”。依据：[M3 Spec](../development/stages/m3/spec.md)、[当前架构](../architecture/platform-design.md)。当前前端沿用已批准的 shadcn Portal；本研究不重新选择视觉和模块，依据[最新前端决定](../design/frontend-brief.md)。

## GitHub 成熟度与维护核查

以下是当日 GitHub REST API 直接返回值，不是长期固定事实。三个仓库均 `archived=false`、`disabled=false`；Star 只表示关注度，不能证明适配或内容质量。最近提交可能只改 UI/日志，不能据此宣称核心能力当日更新。

| 项目及一手 API | Star | 许可（仓库 API） | 默认分支最近提交（UTC） | 本次用途 |
|---|---:|---|---|---|
| [Dagster](https://api.github.com/repos/dagster-io/dagster) | 16,419 | Apache-2.0 | [0405e5f](https://github.com/dagster-io/dagster/commit/0405e5f52f52f1efe6367bb8eb807f4b531c217a)，2026-11-12 20:01:17，1.13.30 changelog | 检查结果与实际阻断分开、输入/代码版本血缘 |
| [OpenMetadata](https://api.github.com/repos/open-metadata/OpenMetadata) | 15,763 | Apache-2.0 | [cb55c98](https://github.com/open-metadata/OpenMetadata/commit/cb55c981c72fcda6616c43ce895ac9d80b30f816)，2026-11-13 10:53:18，应用卡片操作 | 自动结果与人工处置记录分开 |
| [Label Studio](https://api.github.com/repos/HumanSignal/label-studio) | 28,687 | Apache-2.0 | [ad1ccb4](https://github.com/HumanSignal/label-studio/commit/ad1ccb4d41b75b74e904b125b17c71ec753e3c05)，2026-11-13 09:18:52，按钮/徽章命名 | 机器预测与人工结果分开、固定导出对象 |

这里只借鉴概念，未复制源码，未引入任何依赖。软件仓库许可不等于底层数据使用许可；第三方商业功能不能当作 OSS 代码已提供的能力。

## 已核实的可借鉴事实

1. **Dagster 的失败显示与阻断是两件事。** 当前官方指南要求显式 `blocking=True` 才阻断下游；固定提交的 `AssetCheckSpec` 还明确：阻断适用于失败且 ERROR 的结果，同一步骤中的多资产要自行执行阻断；未产生结果会继续下游并记录警告。因此 KEI 的“未评估不可发布”必须在中央业务服务拒绝，不能只把调度器检查配置为 blocking。来源：[官方检查指南](https://dagster.io/docs/guides/test/asset-checks)、[固定提交源码](https://github.com/dagster-io/dagster/blob/0405e5f52f52f1efe6367bb8eb807f4b531c217a/python_modules/dagster/dagster/_core/definitions/asset_checks/asset_check_spec.py)。

2. **Dagster 的数据版本是血缘标识，不自动证明文件完整。** 源码中的 `DataVersion` 是字符串；`DataProvenance` 保存代码和输入版本，计算逻辑版本时结合代码与输入版本。KEI 应复用已存在的输入/配置/模型版本信息，同时继续实际验证 CAS 的 SHA-256/字节数，不能把版本 ID 当内容校验。前两句为事实，后一句为适配推论。来源：[固定提交 data_version.py](https://github.com/dagster-io/dagster/blob/0405e5f52f52f1efe6367bb8eb807f4b531c217a/python_modules/dagster/dagster/_core/definitions/data_version.py)。

3. **OpenMetadata 分开保存自动结果和人工处置。** `TestCaseResult` 含执行时间、Success/Failed/Aborted/Queued、结果/失败样本和 incidentId；该关联在事件解决后仍保留。独立 `TestCaseResolutionStatus` 用 New/Ack/Assigned/Resolved，含操作者与时间；`resolved.json` 要求原因和说明。KEI 可以借鉴独立追加人工决定，不能把“已处置”改写成原自动测试通过。前两句为事实，后一句为推论；没有从 schema 推断整个平台所有写入行为。来源：[basic.json](https://github.com/open-metadata/OpenMetadata/blob/cb55c981c72fcda6616c43ce895ac9d80b30f816/openmetadata-spec/src/main/resources/json/schema/tests/basic.json)、[resolution schema](https://github.com/open-metadata/OpenMetadata/blob/cb55c981c72fcda6616c43ce895ac9d80b30f816/openmetadata-spec/src/main/resources/json/schema/tests/testCaseResolutionStatus.json)、[resolved schema](https://github.com/open-metadata/OpenMetadata/blob/cb55c981c72fcda6616c43ce895ac9d80b30f816/openmetadata-spec/src/main/resources/json/schema/tests/resolved.json)。

4. **Label Studio 将预测与人工结果分别建模。** 固定源码中 Prediction 含 score/model_version；Annotation 含 result、completed_by、创建时间和 parent_prediction。官方导出先创建 snapshot 得到 ID，再按该 ID 查询/下载；部分格式只有标注、不含数据。KEI 应固定实际交付清单及全部必要附件，不能假定“导出成功=数据完整”。前两句为事实，后一句为推论。来源：[固定提交模型](https://github.com/HumanSignal/label-studio/blob/ad1ccb4d41b75b74e904b125b17c71ec753e3c05/label_studio/tasks/models.py)、[官方导出说明](https://labelstud.io/guide/export.html)。

5. **Label Studio 的审阅产品边界需保留。** 官方版本比较将 reviewer 分配、审阅等能力标为付费产品能力，OSS 不含对应完整流程；不能把企业文档的功能直接当开源依赖接入。这里只借鉴预测/人工结果分离与导出身份，不推荐安装标注平台。来源：[官方版本比较](https://labelstud.io/guide/label_studio_compare.html)。

## 现有 KEI 接口与数据事实（静态读取，未运行）

| 已有对象/接口 | 已确认事实及适配入口 |
|---|---|
| `ProcessingRun` | 已有 version_id、输入 hash/size、处理器/规则、模型 revision、config/config_sha256；见 [database.py](../../backend/src/kei/adapters/database.py)、[processing.py](../../backend/src/kei/modules/processing.py) |
| `ProcessingAttempt` / `ProcessingArtifact` | 尝试 ID/编号/状态、质量 JSON，与特定尝试相连的产物 hash/size/name/media/source_locator；输出可用性由 `_view` 实际验证；同上 |
| CAS | [BlobStore.verify](../../backend/src/kei/adapters/blobs.py) 实测文件摘要及字节数后才返回路径；读不到/损坏抛错；写入按摘要定位 |
| 已有质量形态 | PDF/XLSX 为 integrity_status + semantic_status；标注为 validation_status + semantic_status + error_count，且现均 needs_review；input-manifest 语义 not_evaluated。不同处理器字段不可用缺省真值合并；见各 runtime 的 convert.py 及 [processing.py](../../backend/src/kei/modules/processing.py) |
| `Catalog` | `_source_allowed` 集中检查来源批准和明确许可；原件 publish/download 使用该门禁及 CAS 验证；`PublicationEvent` 已存发布时间、撤回原因和许可，但现有公开读取契约没有事件历史，见 [catalog.py](../../backend/src/kei/modules/catalog.py)、[API](../../backend/src/kei/api/catalog.py) |

**关键适配边界（推论）：** PDF/XLSX/ZIP 原件可在 M1 基础检查中保持隔离，加工仍能产生可审阅结果。因此派生发布不能要求原件先变 published，也不能为发布派生结果把原件基础质量改 passed。原件下载维持现有语义；派生结果交付检查原件身份/完整性、结果质量、当前来源许可和自己的发布记录。处理器始终不负责发布。

## M3.5 最小实现建议（均为推论/设计建议，尚未实施）

1. **一处发布服务。** 沿现有 modules 边界增加派生核对/发布逻辑，API、未来 worker/Agent 复用同一个方法。将来源门禁提取为可共享函数，避免不同下载路径自行实现略有不同的许可规则；不新增平台、调度器或账户系统。

2. **自动报告不可被人工改写。** 由服务器按处理器和规则版本规范化当前质量报告；只允许明确支持且字段完整的报告参与发布。PDF/XLSX 必须 integrity passed；标注必须 validation passed 且 error_count=0；失败、缺字段、未知规则、not_evaluated 一律不能因人工批准变可发布。`succeeded` 只说明运行完成。原报告及报告 artifact 保持原样。

3. **人工记录绑定固定对象。** 最小记录包含 attempt_id、输入/config hash、规则/处理器/模型身份、quality-report hash、artifact 清单 hash、核对范围/来源定位、决定、说明、时间及本地操作者标识。由服务端计算并验证绑定值，不能信任客户端传来的“已校验”。当前单人本机场景可以如实写本地操作者，不把自由文本当已认证身份。不需要复杂多人审批。

4. **批准只解决对应人工范围。** 基础语义审阅及报告内 required 人工项均须明确覆盖；抽样批准保存样本/范围/对照依据与剩余局限，不能显示“全量正确”。人工核对引用页/块、sheet/cell 或图片/标注位置；不以模型分数、转换成功、另一模型说通过作为原文真值。换 attempt/config/rule/artifact 后旧批准不自动继承；拒绝后保留拒绝记录。M3.1 input-manifest 的 not_evaluated 不通过通用“批准”按钮变为已验证的语义结果。

5. **固定发布清单。** 发布对象显式包含 input version/hash、run/attempt、配置和规则/模型身份、确定的 artifact ID/name/kind/hash/size/media、自动报告 hash、人工依据/范围和发布时间许可快照。清单应有稳定规范化序列化与 hash；使用所有必要产物，不能允许客户端通过少选质量报告/定位文件绕过检查。核对、发布均重新验证清单所需 artifact；missing/corrupt 立即拒绝。

6. **许可快照供历史解释，当前许可决定当前交付。** 来源撤销后，派生清单、单附件、预览/内容读取和下载须走同一当前来源门禁；旧 release 记录和撤回依据仍可读取，不靠删除历史实现撤销。当前许可不明即拒绝交付；发布时的许可快照不能成为永久通行证。CAS 路径不能直接暴露为静态文件。已经下载到客户端的数据无法追回，应把承诺限定为撤销生效后的服务端交付控制。没有证据证明外部治理平台能自动保护 KEI CAS，因此这项必须由 KEI 实现。

7. **追加事件及旧可用版。** 发布和撤回追加事件，撤回要求原因；新坏 run/attempt 不改变旧 release 的 artifact 与审阅依据。当前可交付查询选择仍有效的已发布固定清单；撤回新版可回落旧版，但来源撤销则同来源全部交付受阻。为原件 `PublicationEvent` 和派生 release 开放只读历史，展示时间、action、reason、许可快照和固定对象，完成 [M3-Q2](../development/roadmap.md)。相同发布请求幂等；撤回后不静默复活原 release。

8. **并发只做必要保护。** review/release/withdraw 的短事务锁定同一固定发布对象；发布与来源变更对同一来源按一致顺序加锁，检查后再登记。下载在服务端交付前重新查当前许可/撤回状态并验 hash；需定义“已开始的下载”的撤销边界，不能声称数据库行锁可以追回已发送字节。无需为此建立额外总线。

## 应优先验证的闭环

以下是后续测试输入建议，不是已执行结果：

- 自动硬失败 + 人工批准仍拒绝；未知/缺失报告、input-manifest not_evaluated 仍拒绝。
- 人工只覆盖部分 required 项时仍待核对；错误 attempt/config/report/artifact 绑定被拒绝；换新 attempt 不继承旧批准。
- 发布前或下载前删除/篡改任一必需附件或报告，拒绝交付且历史可读。
- 固定清单发布后换新运行，旧下载摘要保持；坏新版不遮盖旧可用版。
- 先发布再撤销来源：原件和派生入口均拒绝；撤回原因/许可快照/旧事件仍可读取。
- 重复发布不重复事件；撤回后同 release 不复活；并发撤销来源与发布不产生越权交付状态。
- 真实 PDF/XLSX/COCO/YOLO 从加工→定位/人工依据→发布/隔离→按摘要取回→撤回；前端显示自动检查、人工范围和发布状态三类事实。

## 未验证项

未部署或运行上述开源系统，未测试其访问控制和导出实现，不宣称它们提供 KEI 所需的不可变 CAS/撤销传播保证。GitHub 固定提交只用于本次来源核查，非采用的运行版本。本地事实为静态源码读取，不是业务测试。正式 spec、接口与 UI 由根代理按阶段批准和验收流程决定。
