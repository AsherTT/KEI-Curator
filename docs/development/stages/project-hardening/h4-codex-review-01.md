# H4 GLM 报告技术复核与补验裁定

日期：2026-11-18。复核者：GPT / Codex，当前会话 `01a1ead3-d9ea-7f81-a97c-306400050485`，继承 H4 开发参与历史。性质为已有报告及必要证据技术核对，不运行 code-review 技能、不重做双轴审查；同模型 High 子代理仅做只读摘要/JUnit机械校验，不占独立验收栏。

**裁定：采纳有效执行覆盖，H4/candidate-01 继续 `awaiting_glm`，整步未通过，不进入 H5。** 指定插件及视觉必测项未执行，Edge 下载仍失败，正式 PowerShell 整入口的 GLM 成功证据未建立。补验步骤见[增量交接](h4-incremental-handoff-01.md)。不应用 H4 补丁到主产品，不改变 M4.2b 门禁。

## 固定对象与实际执行者

核对[原 GLM 报告](h4-glm-test-report.md)、[原交接](h4-handoff.md)、[Spec H4](spec.md#h4统一测试入口并保护实例)、[角色规则](../../../collaboration/roles-and-workflow.md#glm--deepseek-的-dsh-浏览器测试)。实现清单 SHA-256 `ad3d3f32af30699d323fad871a09f38e5ef910359e04286d093c70155da1f258`；源及隔离运行副本均190/190一致，开发证据262/262，metadata五项引用、原receipt的22项引用均一致。没有发现被测实现漂移。

原身份文件使用描述性 `native-dsh-session-2026-11-18-h4-glm-acceptance`，并以测试报告本身充当host_record，不足以独立证明原生会话。本次从既有只读宿主记录找到实际 DSH 会话 **`df79ad5e-f131-4b7c-aa6d-c37a3142fb74`**，模型 **GLM-5.3-Flash**；相关执行调用及邻近模型来源均对应，支持其为本轮独立执行者。另查相邻DeepSeek会话，无本轮执行命中，不混算署名。

宿主依据为该会话 `session.v4.jsonl.zstd` 的本次读取 SHA-256 `4c6e6862ec037319c194371816444347a5c2c036c7f93c10bb6e5e7f011eb6bb`、seq/time/call ID 摘要，见复核目录 `host-execution.json` 与派生 `identity.json`。这是本地来源核验，不宣称密码学模型认证；原报告/receipt/身份文件保留。

## 采纳的覆盖

| 项目 | 裁定与范围 |
|---|---|
| 后端工程与测试 | 四个最终独立步骤日志 exit 0；Ruff格式85文件、mypy39入口、JUnit497 passed，0 failure/error/skip。采纳检查结果；不把直接uv分步调用写成正式backend.ps1整入口成功 |
| 数据库目标及占用负例 | 7组实际API/pytest入口均拒绝，7份SQL观察无写动词；查询计数0/0/0/2/3/3/2；owner/member异常及陈旧context恢复记录支持锁生命周期结论 |
| 启动身份负例 | 404与错runID在globalSetup拒绝，各只有身份GET、业务POST=0，采纳 |
| 前端工程 | 65文件lint、15单测、tsc/Vite通过，采纳 |
| Chromium自动化 | GLM新一轮XML/log/exit支持21/21通过，覆盖真实UI/API/DB/CLI/XLSX/ZIP校验及COCO负例；按真实Playwright CLI记录，不当作指定插件/人工视觉已通过 |
| Edge自动化 | JUnit21例中19通过、1 error（XLSX download事件15秒超时）、1 skipped（COCO串行未执行）；保留失败，不升格通过 |
| 串行与释放 | 两轮execution和lock-release记录支持自有服务退出后新owner取得租约。保留既有他人服务；本次复核不连接数据库、不运行测试 |

数据库表指纹证据包含一组指纹和脚本对before/after的相等断言，未分别保存两个快照；崩溃状态主要由执行脚本的断言与JSON记录支持，按该证据强度采纳，不扩成所有并发情形证明。

## 驳回或收窄的结论

1. **“DSH会话无浏览器插件工具”缺乏依据，且被原生工具定义反证。** 同一会话system/message seq22列出 `bcdp_status`、`bcdp_navigate`、`bcdp_screenshot`、`bcdp_download` 等；`bcdp_status`说明它是浏览器任务的首个入口，可解除懒加载层级。实际工具轨迹中未发现任何bcdp调用。`list_agents` seq99只返回root代理，不是插件清单。插件运行时是否可用尚未探测，故此必测项应记 **not run**，不能据此记blocked或要求安装插件。定义摘录与调用名统计见 `browser-tool-provenance.json` / `browser-tool-schema-excerpts.json`。
2. **“服务端200等于实际交付成功”不采纳。** Edge API日志两次200属服务端状态记录；同轮trace的 `2-trace.network` 显示UI下载响应 **204**、无附件摘要/长度头，失败截图显示“文件响应与固定记录不一致，已停止获取”。它证明浏览器所见响应与服务端状态不同，尚未证明客户端收到完整ZIP，也没有证明IDM就是原因。默认Edge仍失败，不能仅以相关性免验。对照Chromium21通过可保留为另一工具链的有效覆盖。
3. **005目录的失败截图/trace不属于005成功轮。** 该目录4文件与003逐一字节/摘要相同，包括失败PNG、error-context、trace和.last-run.json；来自harness复用结果目录的拷贝，不能当成成功视觉证据。005独有XML/log/执行退出码仍支持21通过。保存截图或DOM断言不证明GLM实际看过页面，指定插件和视觉检查仍not run。GPT本次只查看003失败截图用于核对错误状态，不代填GLM视觉验收。
4. **原receipt的 `real-browser-chain: 0` 不能表示整步已满足。** 它只锚定22项，不含完整JUnit及部分原始日志/trace，且将Chromium通过与Edge/指定插件要求合并。保留原receipt，后续应按工具、浏览器、交互和视觉分项记录；原“用户/GPT可裁定替代”收窄为只有用户明确接受替代工具，GPT不能自行豁免用户规定。
5. **正式入口通过表述收窄。** 最终 `glm_steps.py` 直接执行uv下Ruff/格式/mypy/pytest；早轮PowerShell入口存在环境失败。有效分步检查可复用，但还未证明新agent按README调用正式 `scripts/backend.ps1 check` 成功。H4正是修入口，补验应实际走一次该入口，不以伪造PATH失败或空exit0作为成功证据。

本次事先查阅成熟活跃的官方 [Playwright GitHub](https://github.com/microsoft/playwright)及[下载事件文档](https://github.com/microsoft/playwright/blob/main/docs/src/api/class-download.md)，用于区分服务器响应、浏览器下载事件及落地文件；沿用既有工具，无新增依赖。

## 证据与保全

复核产物位于 `E:/Codex存储/KEICurator/.tmp/project-hardening-h4/report-review-02/`：`verification.json`、原生来源摘要、工具定义摘录、`edge-network.json`、更正身份和裁定；84份实际原日志/receipt/harness另存 `original-evidence/` 并绑定 `original-evidence-manifest.json`。原报告和状态前像单独保留。凭据扫描覆盖756文件/ZIP成员，未发现实际连接URL或密码，未复制私密env、依赖或宿主完整对话。

当前产品candidate-04的179成员及其实现清单摘要核验一致；本次只更新维护任务next_action/notes，产品任务全字段保留。原候选和H4实现不改，无commit/push/merge/deploy，55432与demo不动。补验未完成前保持本步门禁；不通过换会话越过。
