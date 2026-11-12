# M2 candidate-02 增量验收交接

2026-11-10。状态`awaiting_glm`，实际下一角色可为GLM或Deepseek，需未参与本轮开发。GPT已完成原DS报告技术复核与修复自检；这次只复测修复范围，复用candidate-01未受影响的有效覆盖。

先读[GPT逐项复核](codex-deepseek-audit.md)、[M2 Spec](spec.md)、[角色规则](../../../collaboration/roles-and-workflow.md)。原始完整矩阵仍在[第一轮交接](handoff.md)，不重新要求全部执行。

## 固定对象

- 分支`main`，HEAD=`f10f4d3f3293274c19f7bfb1807d1642e7ee157e`；仍为未提交快照验收，所有untracked实现纳入。
- 增量base：`E:/Codex存储/KEICurator-audits/M2/candidate-01/files`。
- 本次candidate：`E:/Codex存储/KEICurator-audits/M2/candidate-02/files`，同目录`manifest.json`和`metadata.json`记录哈希、大小、实际冻结时间、HEAD与Git状态；`changes-from-candidate-01.json`列出变化。
- 使用`git diff --no-index -- <candidate-01/files> <candidate-02/files>`审查本轮全部差异，退出码1表示有差异。完整M2上下文仍可比对`baseline-20261110/files`，无需重新把未变化代码判一遍。
- 执行前后核验清单；只有验收报告、CURRENT_STATE/HANDOFF及GPT复核追加属于冻结后元数据变化，单列说明。实现变化须重新固定候选。

## 实际执行的增量矩阵

| 范围 | 必须实际验证的结果 |
|---|---|
| D-01本机入口 | 回环正常；非回环、畸形Host、外部/null/重复Origin、Fetch Metadata、预检均拒绝；所有到达ASGI的响应有CORP same-origin、nosniff、no-store且无跨源放行；重复Host在HTTP解析层拒绝单列。复跑原19项原始请求并保存完整响应头，不能只记录状态 |
| D-02状态恢复 | 详情保持打开，从另一接口发布后原按钮仍旧；主动刷新即可获取。外部撤销后旧按钮请求被服务端409拒绝，刷新后预览移除/获取禁用；重新批准并刷新恢复。UI变化与真实API/下载字节相互核对 |
| D-03文本边界 | 中文3字节和表情4字节跨64KiB边界不引入U+FFFD；未截断的完整文本保留。完整原件下载摘要/长度匹配，HTML样本文本仍安全呈现 |
| D-06服务恢复 | 来源查询503后有明确错误与重试入口，恢复后可重新读取来源及版本；版本查询错误原恢复路径继续有效 |
| 共用文件获取回归 | 预览/下载仍执行HTTP拒绝、长度、响应摘要、实际内容摘要验证；至少CSV与PNG/JPEG正常预览/获取，撤回/许可拒绝仍有效 |
| 轻量清理/命名 | PAGE_SIZE不改变筛选分页/末页行为，状态显示一致；页面标题为资产库；刷新入口桌面/手机和键盘可操作、无横向溢出 |
| 文档/双轴审查 | 分别审Standards与Spec增量；确认完整功能地图没有声称M3～M7已完成，D-05明确延后M3-Q2。依据实际影响判断，不把所有smell当硬性违规 |

建议后端check、前端check覆盖共享逻辑；可使用现有Playwright的相关用例辅助，指定DSH浏览器实测仍须真实执行，不能把GPT日志改署名为DS。

## 环境、证据与交付

运行仍是本机脚本、真实PostgreSQL，未打包Docker/K8s。按前端README启动隔离API8012和Vite5173，重置只允许独立`kei_curator_test`；勿重置业务库。测试样本只写隔离库及`.tmp/m2-browser/objects`。

GPT最终自检日志位于`E:/Codex存储/KEICurator-audits/M2/evidence/codex-review-01`：后端123、前端14单元及构建通过，浏览器9组通过、最后文案及用例隔离修正后新增组单独通过。开发者自检不是本轮独立验收结论。

在DSH现场记录实际模型、插件版本、工具清单，并保存至少状态确认、关键导航/点击/读取和下载的原始`bcdp_*`调用参数及返回，配合截图、API日志和下载摘要。证据全部在E盘；输出`DEEPSEEK_INCREMENTAL_TEST_REPORT.md`和`DEEPSEEK_INCREMENTAL_CODE_REVIEW.md`，或对应实际GLM署名，不覆盖原报告。清单据实计算数量与哈希。

完成后写入CURRENT_STATE，下一角色GPT复核；全部门禁满足再进入M3。提交/push仍按用户分别授权，不自动执行。
