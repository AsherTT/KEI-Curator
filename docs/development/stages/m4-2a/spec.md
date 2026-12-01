# M4.2a：官方来源的固定快照与获取

2026-11-17，**M4.2a 已通过**：candidate-03 经 GLM 独立实测并经代理复核逐项核验原始证据与独立复现，见[GLM 报告](glm-test-report.md)与[最终复核](deepseek-final-audit-03.md)；可进入 M4.2b。观测快照恢复修复见[自检](deepseek-incremental-03-self-check.md)；candidate-02 代理复核见[裁定](lead-proxy-review-and-strip.md)，其"残余风险"定性被驳回；原DS独立矩阵已由GPT[复核](codex-report-audit.md)，损坏快照恢复问题修复及开发自检完成，下一步按[增量交接](incremental-handoff-02.md)独立复测。前置[M4.1验收](../m4-1/codex-final-audit.md)通过；[M4原型批准](../../../design/direction-approved.md#m4来源订阅与持续取数流程2026-11-15)沿用。本步开发者GPT及同模型High子代理，GLM仍`not run`；原[自检](self-check.md)与[交接](handoff.md)保留candidate-01范围。不改实验demo，不提交/推送，不进入M4.2b。

## 范围与策略

先接入英国DBT的Business population estimates 2025官方Content API正文JSON和XLSX附件，作为同一官方来源的两个受控资源；JSON完整保留，包含HTML正文与元数据，不抽取/改写为纯文本。实际HTML存在csrf/csp随机标记，主任务据实改选官方内容API，避免将页面随机渲染当正文变化。许可、出处、实际URL及SHA见[本步调研](../../../research/official-http-acquisition-2026-11-16.md)。OGL允许不等于数据内容已正确，也不保证采集时发生自然修订。真实来源正常/无变化与原创故障/修订fixture分开记录，不以两次同文件下载冒称历史修订。

只接受代码中核实的资源配置及其官方来源origin_url、对应资产种类；HTTP不能填写任意网址、改下载目标或注入响应。先使用Python标准库有界HTTP，核查成熟HTTPX/CPython参考后决定，不新增爬虫框架/SDK/调度器。生产页面、HF/Roboflow、Dagster和自动加工/发布不在本步。

上游文件没有不可变版本地址，故每次**完整、有界、无条件GET**，将响应字节SHA-256作为revision `sha256-<摘要>`，ETag只作证据；不靠ETag冒称内容哈希，不实现Range或304缓存捷径。相同内容不新增固定任务/原件版本；同URL内容或元数据改写形成新revision，即使Last-Modified或ETag相同，不声称语义diff。正文API检查最小内容结构；更新时间优先带时区`updated_at`，没有时只可引用有效HTTP Last-Modified，均无则保留空；XLSX使用HTTP Last-Modified，仅是表示修改时间。均不拿检查时间补造上游时间或把修改时间当发布日期，原件发布日期保持缺失。

检查阶段先保存不可变CAS响应，再随现有检查事务原子登记观察/任务及响应依据，最后才推进检查点；中断可能留下无引用CAS对象，不能当作成功事实。任务同时保存该响应的摘要、字节数、受控URL、原定文件名、MIME、ETag、Last-Modified及获取时间。已存在任务的首次响应依据不改写，当次观察另留自己的响应依据。

## 获取与恢复

新增持久获取尝试表，状态`queued/running/succeeded/failed/interrupted`；发现任务仍表示discovered事实，获取状态在独立详情中返回。HTTP只申请获取及读取，CLI执行固定任务的CAS快照导入；获取阶段不再次请求可变上游URL。重复申请复用活动/成功尝试，失败/中断后再申请新增尝试；取得同一任务的PG执行锁后才能recover，不能抢走活执行者。

使用Catalog既有导入/质量/原件版本规则及稳定任务幂等键，下载成功不自动发布；XLSX等既有基础导入不支持的原件继续quarantined，后续由M3显式解析和人工核对。进程在Catalog导入已提交但获取状态未提交时中断，恢复重试仍返回同一版本，不重复导入。新增内部许可门禁须在Catalog导入事务中重验并持有来源锁；不改变既有手工导入语义。许可失效、快照丢失/摘要不符、目标或资产不匹配，明确失败并保留历史及旧可交付版。

DS报告后补充明确异常边界，裁定见[GPT复核](codex-report-audit.md)：存储快照元数据结构不合法时也应明确失败并可恢复尝试。任务读取返回`snapshot_status=not_saved/available/invalid`，invalid不输出非法快照，原数据库记录不自动改写；available只表示元数据结构及固定revision/representation一致，不保证CAS或许可。失败归因`snapshot_unavailable`，不能因返回视图异常回滚失败/恢复状态。恢复仅记录interrupted；坏快照仍阻止重新申请，不能重抓latest覆盖旧任务。

## 网络和预算

仅HTTPS及已核实官方host/资源；禁环境代理、认证继承和自动重定向，每跳重验并限制跳数。强制identity编码，明确HTTP状态/Content-Length/实际流式字节边界，拒绝超量、截断、意外压缩、206和非法响应。默认每资源不超过10MiB，连接/TLS的socket timeout10秒，HTTP响应头/正文由45秒watchdog中断，逐跳另核对总耗时；标准库系统DNS解析不受该watchdog覆盖，不承诺DNS卡死时硬45秒终止。不在HTTP请求处理器中运行检查，不自动无限重试。

429保存脱敏rate_limited及Retry-After推导出的最早重试时间；显式retry在该时间前拒绝。401/403及不受控目标不自动重试；所有错误固定中文说明，不把原异常、响应正文或凭据写入API。无Retry-After或无效值时采用明确的有限冷却；很长有效值按实际时间记录，不能提前重试。

## 验收条件

| 面向 | 必须实际验证 |
|---|---|
| 真实来源 | 官方Content API JSON和XLSX从网络取得，记录许可/头/字节/SHA；重复检查无新任务，固定快照获取后关联真实原件版本。 |
| 变化策略 | 原创受控HTTP服务器同URL/同验证器改内容→新revision；旧任务重试获取旧字节；不得称fixture为真实上游修订。 |
| 网络边界 | 重定向越界、URL/资产不匹配、压缩/超量/截断/206、错误响应、超时；429及Retry-After等待，失败不推进checkpoint。 |
| 事务/许可 | 创建、检查、结果提交、获取与Catalog入库许可重验；无部分任务/观察；快照损坏不导入；不自动发布，新坏批次保留旧可交付版。 |
| 幂等/恢复 | 重复/并发申请及执行；真实子进程中断→recover→重试；导入已提交后中断不新增版本，全部尝试保留。 |
| 回归 | 隔离55433实际迁移往返、ORM对照、后端全部回归、OpenAPI/生成类型及前端单元/类型/构建；无新生产UI，本步新增浏览器流程不适用。 |

开工基线`E:/Codex存储/KEICurator-audits/M4.2a/baseline-01/manifest.json`，1050源成员，SHA`8043a8f4771049a3314cbf44de2e65086b6669655ef6cbc6985fd08ab2ab65b7`（哈希基线，不是完整副本）。只对55433的kei_curator_test迁移/测试，55432保留。所有原件/临时/证据在E盘。必要自检及修复完成后固定待测版本，`awaiting_glm`并停下；GLM或用户指定的独立DS实际复测及GPT核对通过后才接HF。
