# M2 candidate-03：500响应的局部独立复验

2026-11-10。`awaiting_glm`，实际可由未参与开发的GLM或Deepseek执行。先读[GPT对candidate-02复核](codex-incremental-02-audit.md)。本轮只有一个产品修复：未捕获500响应的三项保护头；不重新做全阶段验收。

## 固定对象

- 分支`main`，HEAD=`f10f4d3f3293274c19f7bfb1807d1642e7ee157e`，无新增提交；包含所有untracked实现的未提交快照。
- base：`E:/Codex存储/KEICurator-audits/M2/candidate-02/files`；候选：`E:/Codex存储/KEICurator-audits/M2/candidate-03/files`。同目录manifest/metadata记录实际文件范围、SHA、时间和Git状态，changes清单记录差异。
- 审查`git diff --no-index -- <candidate-02/files> <candidate-03/files>`，退出1为有差异。计划补充及DS报告的追加变化单列；原candidate-01/02和证据保持不变。
- 实际产品增量是`backend/src/kei/api/local_access.py`与`backend/src/kei/bootstrap.py`；测试增加5项异常回归及1项非法UTF-8单元，frontend/README同步说明。前端业务、API契约和原有授权规则不变。

## 只执行这些复验

1. 核对候选清单及前后实现一致性；新测试路由仅在测试/临时进程中注入，不加入生产源码。
2. 同步及异步路由抛未捕获异常：TestClient关闭raise_server_exceptions时实际返回500，CORP=same-origin、nosniff、no-store齐全、无ACAO，正文仍为`Internal Server Error`，没有异常诊断内容；默认TestClient仍抛原异常。
3. 已处理CatalogError、BlobIntegrityError及OperationalError保留原状态/说明；正常、本机拒绝、404和405响应保护头仍有效。按需用现有`test_local_access.py`运行入口回归，不要求重跑数据库生命周期和浏览器全套。
4. Standards与Spec分别审新handler、共享头及异常传播，确认未改create_app返回类型/中间件栈、未放宽许可或入库规则；README为9组、严格UTF-8保留，D-09当前已被DS更正为10行。
5. 只补证据缺口：保存实际模型、DSH插件状态及可用工具的原始返回，能取得上轮关键bcdp调用记录就补存；无法取得则明确保留该限制，不回填或伪造历史。无需为了补工具元数据再走一遍M2全场景。

既有DS有效的刷新、下载、预览、窄屏/键盘证据继续使用。没有新增前端功能，不新增必须重跑浏览器的门禁；TextDecoder实现未改，非法字节新单元在frontend check中验证即可。

## 自检与交付

GPT自检证据：`E:/Codex存储/KEICurator-audits/M2/evidence/codex-review-02`；后端128通过，前端15及构建通过，异常专项5通过，生产OpenAPI语义未变。这是开发者自检，尚不是candidate-03独立通过。

测试只允许独立测试库；异常专项本身不查询数据库。已有测试服务未由GPT启动，无需重置业务库。所有证据/临时目录放E盘。

两份简短结果使用`DEEPSEEK_INCREMENTAL_03_TEST_REPORT.md`、`DEEPSEEK_INCREMENTAL_03_CODE_REVIEW.md`或实际GLM署名，分别记录执行/证据与两轴裁定。清单按实际数计算，套件/场景分开，不混算220项；范围、命令、退出码、未覆盖项写清。

冻结后只有验收报告、CURRENT_STATE/HANDOFF和GPT复核追加属于元数据，单列差异；实现变动须重新确认范围。完成后交GPT最终复核；本轮通过即可收口M2，随后按开发路线准备M3前置设计。未获相应授权时不自动提交、push或合并。
