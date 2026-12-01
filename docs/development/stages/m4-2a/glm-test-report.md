# M4.2a candidate-03 独立增量复测报告

> 只报告本轮真实执行结果。candidate-01/02、原DS报告、GLM记录及既有证据均不改写。本轮为`_check_view`观测快照恢复修复的独立增量复测。

## 测试对象与计划

- 任务／Spec 与验收条件：[lead-proxy-review-and-strip](lead-proxy-review-and-strip.md)裁定三（`_check_view`观测快照修复，范围与`_task_view`对齐）+ [deepseek-incremental-03-self-check](deepseek-incremental-03-self-check.md)声明 + [增量交接](incremental-handoff-02.md)复测要求 + [Spec](spec.md)补充边界（"存储快照元数据结构不合法时也应明确失败并可恢复尝试"）。
- 测试角色／实际模型版本：**GLM**（本DSH会话实际执行；宿主未提供可核对的具体模型版本，不虚构）。执行时间2026-11-16 23:59～2026-11-17 00:25。
- 是否参与该阶段开发：**否**（candidate-03修复由DeepSeek开发；candidate-01/02由GPT开发）。GLM在本步此前的各轮均`not run`，本轮为GLM首次实际执行。
- 分支／HEAD／暂存：`codex/m3-processing`；HEAD=`1fb98dba2812771faf459e42c50c5f1fb55cf6c4`（含M3/M4.1四条已授权提交+1条裁定记录提交）；暂存为空。
- 候选与固定对象：`E:/Codex存储/KEICurator-audits/M4.2a/candidate-03`。
  - `manifest.json` SHA-256 `cc5463fff03a6b091670c4c7f196ae2d30caaca283bd848735365818184353f6` 与metadata一致✅；**源树1068/1068逐文件SHA全通过**（113,010,563字节一致）。
  - **candidate-03↔工作区漂移：3个状态文档**（current-state.md、stages/README.md、m4-2a/spec.md）——均为candidate-03冻结后写入的真实状态更新（M4.2a尚未通过独立复测、candidate-03指针、自检链接），**产品源码零漂移**；测试后复核漂移集合不变。
  - 与candidate-02差异核对：**added 4**（test_observation_snapshot_recovery.py + 3份本轮文档）、**changed 7**（contracts/subscriptions.py、modules/subscriptions.py两处修复 + AGENTS.md + 2生成契约 + 2状态文档）、removed 0——与自检声明"仅2个后端文件各1处+1个新测试"一致；**candidate-02未被回写**（1064成员逐文件完整性复核通过）。
  - candidate-02原五清单哈希按其metadata引用不变（本轮未重复全量校验candidate-01）。
- 测试时间与环境：Windows；Python 3.12.10（backend/.venv，无新依赖）、Node 24、PostgreSQL 18.6；隔离目标**127.0.0.1:55433/`kei_curator_test`**（每轮首步断言库名与端口），55432业务库全程未连接未改动；demo工作树未进入。复验脚本`.tmp/m42a-20261116/run_checks.py`未改动（本轮直接使用，与candidate-02轮相同的冻结入口）。
- 计划范围：三轮复验入口（targeted/full/frontend）+GLM独立负例探针（复现裁定场景）+修复未回退核对。
- 不在本轮范围：真实上游下载与迁移往返之外的重新执行按交接继承；DSH浏览器（本步仅契约字段新增，无生产页面行为变化，不适用）；HF/M4.2b。

## 执行记录

| 用例／套件 | 实际命令或操作 | 结果 | 证据 |
| --- | --- | --- | --- |
| 候选身份 | 逐文件SHA校验1068源文件+与c02差异+c02完整性 | pass（见上） | 本报告记录 |
| 目标确认 | `run_checks.py`首步断言`current_database()=kei_curator_test AND inet_server_port()=55433` | 3/3轮pass | checks\glm-03-*\target.log |
| `glm-03-targeted-001` | 迁移head→降0004→重升（旧M3/M4.1表保留）+ `pytest tests/test_official_acquisition.py` | migration exit 0；**31 passed（24.55s）** | checks\glm-03-targeted-001\{migration,pytest-targeted}.log |
| `glm-03-full-001` | Ruff/format/mypy/ORM对照/全量pytest | 全部exit 0；**388 passed（118.83s）＝380既有+8新增**；0失败/0错误 | checks\glm-03-full-001\{ruff,format,mypy,orm-schema,pytest}.log |
| 388组成核对（JUnit） | observation_snapshot_recovery **8**、acquisition_snapshot_recovery **25**、official_acquisition **31**、subscriptions **49**、其余既有 | 与声明一致；0失败 | checks\glm-03-full-001\pytest.xml |
| `glm-03-frontend-001` | 重导出OpenAPI→重生成schema.ts→lint/test/build | **6步全部exit 0**；重生成`openapi.json`与`schema.ts`与candidate-03冻结版本**逐字节一致**；15单元通过、构建237ms | checks\glm-03-frontend-001\execution.json+各日志 |
| 三轮源码漂移 | 每轮`source-before.json` vs `source-after.json` | 3/3轮**零漂移** | checks\glm-03-*\source-*.json |
| **GLM独立负例探针** | 自写`probe_observation_recovery.py`：官方受控fixture成功检查产生观测→直写DB损坏观测快照（非法SHA/路径文件名/哨兵值）→复现裁定场景 | **全过**（见下） | …\m42a-03\probe-observation-summary.json |
| c02修复未回退核对 | `_task_view`仍带try/except+snapshot_status；`_check_view`改用`_observation_snapshot`、不再直接`model_validate`观测行；25项task快照测试在full轮全过 | pass | 代码核对+JUnit |

### GLM独立负例探针结果（不复用开发者用例）

复现[lead-proxy-review](lead-proxy-review-and-strip.md)驳回candidate-02时的原缺陷场景（观测快照损坏）：

| 断言 | 原缺陷（candidate-02，裁定实测） | candidate-03本轮实测 |
|---|---|---|
| `GET /subscription-checks/{id}`（观测损坏后） | **500** | **200**；`snapshot_status=invalid`、`snapshot=null` |
| `GET /subscriptions/{id}/checks` | **500** | **200**；invalid |
| 哨兵值/Traceback/pydantic泄漏 | — | **无泄漏**（读详情与列表正文均干净） |
| CLI `recover`（SQL构造遗留running） | 退出1+pydantic堆栈；**滞留running** | **退出0**；stdout固定JSON（`interrupted`/`worker_interrupted`）；**stderr为空**；尝试状态**真正提交interrupted** |
| 再次recover | — | **退出1**（409语义，无第二次恢复） |
| 原损坏JSON | 未改写（此项原本正确） | **逐字段保留**（dict语义比对，JSONB键序不敏感） |
| 恢复后详情读取 | — | **200**；`interrupted`+invalid+snapshot=null；`SubscriptionCheckRead`契约校验通过 |

探针经真实受控官方fixture（本地HTTP服务器+`official._open`接管）成功检查产生观测，再直写DB损坏——与裁定探针同方法；未修改真实代码、迁移或真实清单位置。

- 计数：31（targeted官方用例）含于388（全量）不累加；前端15单元独立计量；探针1场景组14项断言独立计量。
- pass：上述全部。fail：无。blocked：无。
- skipped/not run：真实上游重新下载与迁移往返（交接明确"本轮未变范围继承"，且targeted轮已实际执行迁移往返）；同URL真实历史修订对；DSH浏览器（不适用）；HF/M4.2b。
- 核对：计划=pass+not run；无未说明增减。探针调试轮（checker签名/响应结构/JSONB键序比较）均保留在探针脚本修正过程与55433样本库追加记录中，最终结论以summary.json为准，不隐藏过程。

## 发现与判定

1. **`_check_view`观测快照修复在本轮独立实测下生效**：读路径与恢复路径均不再依赖观测行可解析，与`_task_view`修复同模式对齐；"available只表示元数据可解析"边界在`_observation_snapshot` docstring与契约中书面保留。
2. **c02的task快照修复未回退**：`_task_view`代码与25项测试均保持。
3. **修复实现范围与裁定一致、无蔓延**：净增量4文件+7改动，仅观测快照读取/恢复及契约字段；未触碰HTTP传输、来源清单、CAS或发布规则。
4. 契约同步完整：`ObservationRead`/`SubscriptionCheckRead`新增`snapshot_status`，重生成契约与冻结版本一致。

## 未覆盖与证据边界

- 本轮未重新执行真实上游下载（candidate-01轮的2资源35步真实链路证据按交接继承，未变范围）；targeted轮的迁移往返为本轮新执行。
- 恢复场景running由SQL构造，非杀进程试验；真实子进程中断用例仍在388全量内（本轮0失败）。
- GLM本步此前轮次`not run`的事实保留；本轮为GLM首次实际执行本步测试。

## 产物与复现

- 证据目录（仓库外E盘）：`E:/Codex存储/KEICurator-audits/M3/evidence/glm/m42a-03/`——**30文件**含`evidence-manifest.json`（**排除自身**，避免自引用）、三轮完整checks、探针脚本与summary；探针过程脚本`check-preserved.py`同存。
- 秘密处理：凭据仅从受控pw文件读取，未写入任何证据文件。
- 未提交、未推送、未合并；未进入M4.2b/HF。

## 交回

按[增量交接](incremental-handoff-02.md)交未参与开发的角色复核。结论：**candidate-03的观测快照恢复修复在GLM独立实测下通过**（388后端+15前端单元+31官方+25+8快照回归+GLM独立负例14断言），裁定场景（读500/堆栈/滞留running/需修行）全部消除且边界保持。M4.2a是否整体通过并进入M4.2b，由复核方与GPT按门禁裁定。
