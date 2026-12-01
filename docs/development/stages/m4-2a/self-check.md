# M4.2a 开发自检

2026-11-16，GPT（Codex）及同模型High开发子代理。**开发自检通过，`awaiting_glm`；GLM本步独立测试 `not run`。** [Spec](spec.md)确定范围，[交接单](handoff.md)确定下一角色步骤。M4.1已经[最终验收](../m4-1/codex-final-audit.md)，不把其GLM结果冒称本步验收。

## 实现与固定对象

官方Content API正文JSON和XLSX分别作为两个受控资源；检查通过真实HTTPS取得原样响应并写CAS，以响应SHA固定revision。现有检查事务原子登记快照依据、观察和发现任务，再推进游标。获取只使用已固定CAS字节，独立尝试/锁/恢复，沿用Catalog幂等导入和质量规则；来源在导入事务重新加锁核验。没有自动发布、加工、Dagster或新生产页面。

工作区`E:/Codex存储/KEICurator`，分支`codex/m3-processing`；base=head=`9a3dd7f9f08a322c6bd2f081483fe492d214b70d`，暂存为空，未提交/推送/合并。预实现哈希基线1050源成员，`E:/Codex存储/KEICurator-audits/M4.2a/baseline-01/manifest.json` SHA `8043a8f4771049a3314cbf44de2e65086b6669655ef6cbc6985fd08ab2ab65b7`。完成后完整候选`E:/Codex存储/KEICurator-audits/M4.2a/candidate-01`，其metadata/manifest记录最终源范围、字节和摘要；不回写M4.1候选。

## 实际执行

原始证据`.tmp/m42a-20261116/`，冻结副本位于候选`developer-evidence/work/`。每轮`execution.json`保存命令、时间、退出码及脱敏日志；`source-before.json`和`source-after.json`保存实际前后代码哈希。所有缓存、对象、临时目录及pytest产物在E盘，无新增依赖。

| 轮次 | 结果及覆盖 |
|---|---|
| `targeted-001` | 目标连接未完成即人工结束：既有55433隔离实例已停止，pg_ctl status确认无服务。没有执行迁移/用例。 |
| `targeted-002` | 目标连接超时，未执行用例。首次恢复未带旧启动参数，隔离实例短暂启动在5432；随后只关闭该实例并显式按127.0.0.1:55433重启，日志保留。没有改55432业务实例。 |
| `targeted-003` | 55433身份确认、upgrade→降0004→重升通过；31项中30通过、1失败，27.36s。时间语义修复见下文。 |
| `full-001/002` | 工程检查分别发现过长行/混合换行格式；未执行pytest。修复后新轮重跑，原日志保留。 |
| **`full-003`（最终）** | **355 passed，81.28s**＝324既有+31新增；Ruff、75文件格式、36源文件mypy、全部ORM列/类型/索引/FK/唯一约束及M4具名CHECK集合对照全部退出0。前后代码哈希一致。 |
| `frontend-001` | OpenAPI重导出及TypeScript重生成、lint、**15单元**、tsc和Vite build全部退出0。之后仅修复内部获取元数据和CLI类型标注/格式，外部契约未变；封存前另核对最终API契约。 |
| **`real-001`** | **2个真实官方资源、35个具名HTTP/CLI步骤**通过。每种资源实际检查两次：首次changed、第二次unchanged且仅一个任务；HTTP申请只排队，生产CLI fetch关联固定原件；重复申请/CLI不增加版本。JSON为ready但未发布，XLSX为quarantined；发布事件数前后不变。 |

全部数据库轮先断言`current_database()=kei_curator_test`和`inet_server_port()=55433`，使用隔离role及既有E盘私密pw文件。PG恢复只使用独立`pg-data`目录，原PID/启动参数和启动日志另记；没有清理/迁移55432。旧API8022/Vite5183及demo服务均未重启，不代表已加载本步代码。

31项新增集成用例通过真实本机HTTP服务器返回确定性内容，仅替换底层连接目的地，生产HTTPS/域名/响应校验仍实际执行。覆盖相同ETag下改内容的新revision、固定旧快照失败重试不联网、429等待、权限撤销与导入事务间隙、超量/截断/压缩/206/越界跳转/错误JSON、并发排队与活动锁、CAS损坏、坏新XLSX不替换旧发布。两个真实子进程中断场景分别在导入前和Catalog提交后实际退出，再用生产CLI恢复、重试并核对只有同一原件版本及完整尝试历史。fixture修订/故障是原创测试，不是官方服务器自然故障。

## 自检中更正

首个失败暴露了把HTTP Last-Modified/API updated_at传成`source_published_at`的问题：前者是修改时间，不能充当发布日期。已让获取导入保留发布日期缺失，同时在任务/观察中保存实际修改依据；测试明确断言发布日期为null及上游修改时间独立，最终全量通过。没有改全局Catalog时间显示来掩盖语义问题。

实际HTML响应存在csrf/csp随机标记，摘要变化不能推导统计正文修订。本步据此改用[官方Content API](https://content-api.publishing.service.gov.uk/)原始JSON，不删除字段或拼装纯文本；JSON内容/元数据变化仍会形成新快照。真实JSON首轮两次探针均93502字节、SHA `6fb3e7bb21fa8c90f18786aeedb5eacdeabf91ccebbadf067149f127091af0e6`，XLSX634622字节、SHA `223790dfd61d41d5866b747f2ea24535cef0db754ee261ae9a2d88bba9f478d7`；正式链路实际SHA以`real-ledger.json`与冻结响应为准，探针不覆盖其执行事实。许可/署名及原始HTML初选证据见[调研](../../../research/official-http-acquisition-2026-11-16.md)。

## 未覆盖和门禁

未取得同一官方URL的真实历史修订对，不称两次GET为修订实测；算法变化由原创fixture验证，真实上游历史修订仍`not run`。限流/超时/故障生产上游未主动制造；测试服务器覆盖受控响应，不代表真实GOV.UK配额或可用性保证。标准库系统DNS解析不受45秒HTTP watchdog覆盖，准确边界见Spec。

本步新增浏览器流程不适用，没有重跑完整DSH/解析语义环境；现有后端全部pytest已实跑。HF/Roboflow、调度、正式订阅UI均尚未实现，本步也不自动加工/发布。**固定待测版本后停在M4.2a，GLM实测及GPT报告复核通过后才进入M4.2b。**
