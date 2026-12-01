# H6/storage-restore-04 最终复核：第三方核验（DeepSeek）

2026-11-23，DeepSeek（`workbuddy/deepseek-v4.1-flash`，原生 DSH 会话 `e5ac10a2-b7a1-4108-95c7-37bfb7d1b89a`）。对象：[h6-storage-restore-04-final-review.md](h6-storage-restore-04-final-review.md)：GPT 对 H6/storage-restore-04 的验收复核。**本轮是核验已有复核结论，不是重新执行独立验收**；我未参与 H6 任何开发，也未参与候选 04/05/06 的验收。

## 结论

**GPT 的验收复核结论成立，可采纳。** 哈希链闭合、数据可复算、停库结论的边界表述准确。补一处**角色说明**与一条**跨候选观察**，不改变 04 的 `accepted`。

| 核验项 | 结果 |
|---|---|
| 验收回执链路 | **passed** — acceptance → review-receipt → test-receipt 三级摘要全部匹配 |
| 候选清单 | **passed** — `candidate-04/manifest.json` 52/52 成员零漂移；清单自身 SHA `2bf46a1d…` 与验收记录一致 |
| 161 项冻结源 | **passed** — 在 `candidate-02/files/` 下 161/161 零漂移（见下文「我的第一次读数错误」） |
| 归档与表覆盖 | **passed** — 两轮 dump 各 16 条 TABLE DATA，含 `alembic_version`；`--data-only` 各 16 个 COPY 块 |
| 迁移版本 | **passed** — 归档内实测 `0006_roboflow_export_state` |
| CAS 成对 | **passed** — 两轮各 2 对象，`6/6 逐字节自洽（内容 SHA == 路径摘要、字节数匹配）` |
| ZIP 成员 | **passed** — 110 成员与 inventory 路径集合完全相等；107 个文件的 SHA 与大小全部吻合；`testzip()` 为 None |
| 任务的两个引用 | **passed** — 归档数据中直接检出原包摘要 `5187da50…` 与清单摘要 `56829da3…` |
| 缺件与补齐 | **passed** — `missing_zip`/`missing_inventory` 均 `failed / snapshot_unavailable` 且 `asset_version_id=null`；补齐后 `succeeded` |
| 幂等与上游零调用 | **passed** — 重复申请 HTTP 200、`asset_version_rows=1`、`catalog_import_calls=1`；恢复期 `export_endpoint=0`、`download=0` |
| 停库结论表述 | **passed** — 见下文「停库证据的边界」 |
| 浏览器验收适用性 | **不适用**（已按你的要求判断，理由见末节） |

## 一、哈希链（我逐级复算）

```
acceptance.json  candidate_manifest.sha256 = 2bf46a1d…  == 实测 manifest  ✔
                 independent_test.sha256  = 46945219…  == 实测 test-receipt ✔
                 review.sha256            = 354a8a99…  == 实测 review-receipt ✔
review-receipt   test_receipt_sha256      = 46945219…  == 同一文件         ✔
                 3 条 evidence 文件摘要   全部匹配                        ✔
test-receipt     9 条 evidence 文件摘要   全部匹配                        ✔
```

review-receipt 的 `actor=gpt-codex`、`session_id=01a202d9-44dc-7071-b194-364dd7c8fcce`、`model=gpt-6.2-sol`，与交接记录的接续会话一致；test-receipt 的 `actor=glm-h6-restore-04-dsh`、`session_id=e098668b-…`、`actual_model=GLM-5.3-Flash`。

**另核实 GLM 原生执行属实**：直接解压 `session-e098668b-…`（2538 条记录，`model/selection` 为 `GLM-5.3-Flash`），报告与复核引用的序号全部能对上：

| 序号 | 内容 |
|---|---|
| 2429 | 读候选清单 |
| 2459/2460 | 记录入场状态并启动，输出「入场 55433 离线: false / 磁盘实例标识匹配」 |
| 2464/2465 | 复核 `pg-start.log`，确认 140008 由本轮 `pg_ctl`（19:14:58）启动 |
| 2479/2480 | 发现 runner 无输出，改前台直跑 `--verify-inputs` |
| 2484/2485 | 完整演练 `drill exit: 0` |
| 2495 | TOC 首判「alembic_version 无」 |
| 2499/2500 | 自我更正为 16 项含 `alembic_version` |
| 2504/2505 | 独立资源普查：`clients_other_than_me=[]`、`advisory_locks=0`、`h6_rf_schemas_left=[]` |
| 2509/2510 | `taskkill` 停 140008，输出「55433 停回离线: 否」 |
| 2514/2515 | 复查 TCP 已释放，确认 UDP 55432/55433 属 MSI Center(PID 7540) |

复核文档所述「序号 2495 首次判断漏识别迁移条目，2500 更正」——**完全属实**，是一次真实的自我纠正，未被隐去。

## 二、我独立复算的数据

- **归档**：两轮 dump 各 52,254 / 52,246 B，SHA 与各自 `backup/manifest.json` 一致；`pg_restore --list` 各 16 条 TABLE DATA；`--data-only` 各 16 个 COPY 块、12,125 / 12,124 B。
- **CAS**：每轮 2 对象共 2,676,517 B（2,652,645 + 23,872）。逐对象验证「内容 SHA-256 == 路径摘要」且「字节数 == 清单」，两轮 2/2 全中。
- **ZIP**：打开原包，110 个成员与 inventory 的路径集合**完全相等**（无单边多出）；107 个非目录成员逐字节 SHA 与大小全中；`testzip()=None`。
- **inventory**：23,872 B，JSON 可解析，含 `images_by_split {test:3, train:95, valid:4}`、`members[110]`（每项带 `path/bytes/sha256/split/role`）。
- **两个引用**：归档数据里直接检出 `5187da50…` 与 `56829da3…`，说明任务快照的两个对象引用确实随元数据恢复。
- **恢复语义**：`legacy_reference_table_rows` 四表（asset_versions / processing_runs / processing_artifacts / derived_releases）均为 0，正是交接所说的「Roboflow 在导入前已把引用写进获取任务快照，四张表都还没有记录」的停点特征。
- **公开库**：`public_fingerprints` 与 `restored_table_fingerprints` 各 16 表；`public_fingerprints_unchanged=true`。

## 三、我的第一次读数错误（如实保留）

我第一次核对「161 项冻结源」时用错了基准目录，把清单里的相对路径接到了**主工作区** `E:/Codex存储/KEICurator/backend/...`，得到「6 项摘要不符」，并一度当成真漂移。

排查后确认是我的错误：清单的相对路径基准是 `.tmp/m42c-development-20261120/candidate-02/files/`（脚本里 `SOURCE = M42C / "candidate-02/files/backend"`），不是仓库根。改到正确基准后：**磁盘 161 文件、清单 161 项、路径集合完全相等、零漂移**。主工作区那 6 个文件确实是既有未提交改动（`git status` 里 43 个 ` M` 之一），但它们不属于本步冻结对象。

记录此事的理由是：如果后来者同样按仓库根去复算，会得到同样的假阳性，最好在交接里点明基准。

## 四、停库证据的边界（复核表述准确）

复核文档的三点判断我都验证了，且都是**恰当的收窄**，不是回避：

1. **`entry-state.json` 的 `offline_at_entry=false` 不能当离线证据** —— 属实。该文件 mtime 为 19:15:22，晚于 `pg-start.log` 的 19:14:58 启动时刻；原生 2469 明确记录了这次「事后更正」，说明字段本身是被改写过的读数。
2. **启动归属由原生 2459–2465 与监听 PID 核实** —— 属实。`pg-start.log` 的 140008 与 netstat 唯一 LISTENING 一致。
3. **`taskkill /T /F` 不能作正常停库证据** —— 属实。2510 的输出是「55433 停回离线: **否**」，只是进程被杀后 TCP 才释放；GLM 自己的 `test-receipt.json` 也如实写了 `shutdown_method: "taskkill /T /F"`。

另一轮（`roboflow-glm-e012dadc…`）的 `teardown.json` 同样如实记录了停前 `other_sessions=1`、身份未捕获、随后用 `pg_ctl -m fast` 净停。复核把它定位为「恢复结果的交叉验证」，措辞准确。

## 五、我要补的一条跨候选观察

H6 走到 06 时，**同一个「`pg_controldata` 输出语言」问题又出现过一次**：候选 06 的入口用英文标签正则匹配（`^Database system identifier:`），在本机中文区域下不匹配，我在 06 的复验里是靠外层设 `LC_ALL=C` 绕过的，并已建议显式化。

本轮的 04 也用 `pg_controldata` 做实例身份核实。建议把「区域设置」列为 H6 入口的显式前置条件（入口内固定 `LC_ALL=C`，或改为按行位置/数值解析），否则换机或改区域就会重现。这不影响 04 的结论，属于 05/06 已暴露的维护项。

## 六、浏览器验收适用性：不适用

按你的要求做了判断，结论是**不适用**，依据可核验：

1. `candidate-04/manifest.json` 的 `changed_product_files` 为 `[]`；
2. 52 个成员中**没有任何前端文件**（我按 `frontend/`、`.tsx`、`.ts`、`openapi`、`schema.ts` 逐一筛过，命中 0）；
3. 本轮验证的是 PostgreSQL 归档 + CAS 文件 + 冻结源 CLI 演练，不改变任何页面、路由、接口字段或组件；
4. 交接与复核均明确「浏览器验收不适用」。

因此我没有调用浏览器插件，也没有把「无 UI 变更」包装成视觉通过。若后续候选涉及 `frontend/` 或接口行为变化，我会按[浏览器验收规则](../../../collaboration/roles-and-workflow.md)实际调用插件并留截图与交互证据。

## 七、未覆盖与门禁

- 功能未覆盖：在线写入协调、生产角色权限、异机整库恢复、规模与恢复时限 —— 均按交接归 M7。
- 停库维护项：正常停库路径的**正向**证据尚未由独立轮次建立（04 的两次都是 `taskkill` 或 `-m fast`，其中一次带未识别会话）。候选 05/06 补的正是这条路径，其独立验收仍待 GLM 或书面替代授权。
- 角色说明：本报告是**第三方核验**，不是独立验收，也不改写 04 的 `accepted`。当前 `state.json` revision 56，`check` 为 `passed`；H6 仍无独立 task 节点，验收挂在 H2 notes 下。

## 八、证据位置

本轮产物在 `.tmp/project-hardening-h6/ds-r04-verify-2026-11-23/`；被核验对象为 `.tmp/project-hardening-h6/gpt-rf-04-review-2026-11-23/`。未提交、未推送、未合并；未修改任何产品代码或既有证据文件。
