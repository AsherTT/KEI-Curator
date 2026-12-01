# H4：测试入口与实例保护开发自检

日期：2026-11-18。状态：`awaiting_glm`，候选 `H4/candidate-01`。实际开发：GPT / Codex（源会话及原同模型 High 子代理 h4_entry_map，接续会话继续开发验证）；独立 GLM 测试 `not run`，独立报告复核 `not run`。

## 范围与设计

按 [Spec H4](spec.md#h4统一测试入口并保护实例) 实施。H3 已按 [GPT 复核](h3-codex-review-01.md)采纳；H4 从并行产品 HF 最小修复迁入前的 candidate-03 前像另建隔离副本，未叠加 H3。全部运行与缓存位于 E 盘。

沿用此前核实的活跃开源 [pytest](https://github.com/pytest-dev/pytest)（MIT）、既有 [Psycopg](https://github.com/psycopg/psycopg)（LGPL-3.0）和 PostgreSQL 原生会话 advisory locks，无新增依赖。保护入口在测试配置解析、只读身份核验和取得锁之后才允许迁移/清表；业务配置不参与测试目标解析。

- 统一 `scripts/test_database.py`、后端 check、pytest fixture、浏览器 API 与真实 CLI 子进程的目标和租约。限定 127.0.0.1:55433/kei_curator_test、测试角色、预期实例 system ID 和用途注释；55432 连接前拒绝。
- owner/member 连接分别持 PostgreSQL 会话锁；旧 JSON 不代表活锁。owner 异常退出但成员尚活时仍拒绝新 owner，全部退出后自动恢复，不按文件年龄抢占。
- 浏览器 globalSetup 先核验真实租约，再比对 UI 代理与直连 API 的运行 ID；错误服务在业务用例前拒绝。测试身份端点只属于测试 API。
- 真实 XLSX worker 曾卡在全局 table-work 的目录创建权限重试。最小红绿循环证明本 run 私有 work_root 可正常转换；测试 wrapper 通过可选 processing_factory 构造真实处理器，生产默认调用保持原行为。未放宽文件完整性、许可或 ZIP 摘要断言。

固定源 190，实现变更 16，脱敏开发证据 262。实现清单：[h4-implementation-01.json](h4-implementation-01.json)，SHA-256 `ad3d3f32af30699d323fad871a09f38e5ef910359e04286d093c70155da1f258`。冻结目录 `E:/Codex存储/KEICurator/.tmp/project-hardening-h4/candidate-01/`，含源、补丁、证据清单、保全核验、凭据扫描及 metadata。主工作区只做 apply --check，未应用补丁。

## 实际验证

所有结果属于 GPT 开发自检，不冒称 GLM、DSH 或 Edge 独立验收。原始命令、退出码和耗时在冻结证据同名 JSON，完整 stdout/JUnit 同名日志/XML。

| 检查 | 结果 | 原始证据 |
|---|---|---|
| 最终正式隔离 backend.ps1 check | Ruff 85文件、mypy 39入口、497 passed | backend-check-08.json / .log / .xml |
| 最终前端检查 | 显式65文件lint、15单测、tsc与Vite build通过 | frontend-check-04.json / .log |
| 实际入口七组数据库负例 | 错库、55432、错端口、错实例ID、缺标记、API/pytest占用均拒绝；0写SQL，public表指纹不变 | guard-final-001/entry-negatives.json及逐项SQL记录 |
| 真实进程终止/成员存续 | owner死后成员活时拒新owner，陈旧context拒绝，全部退出后可重新取得锁 | guard-final-001/crash-recovery.json |
| 浏览器启动负例 | 真实DB租约下，404/错runID均启动前失败；只有身份GET，业务POST为0 | preflight-negative-01/results.json、两个原始.log |
| 真实XLSX最小红绿 | 全局目录PermissionError复现；私有目录真实CLI succeeded | worker-loop-red-01及worker-loop-green-01相关日志；directory-probe证据 |
| Chromium完整21项浏览器链路 | 21 passed，真实API→DB→CLI→XLSX、审核/发布、ZIP下载摘要、COCO负例、许可/撤回、窄屏恢复通过 | browser-05.json；browser-005/playwright.log / .xml |
| 结束释放 | 本轮API/Vite服务树退出；新owner实际可取得租约 | browser-005/lock-release.json；最终停止证据 |

497 = 旧产品基线478 + H4新增19，不与 H3 的507或当前产品candidate-04的481混算。H4没有继承 H3 runtime identity 通过结论。

## 失败历史与限制

默认 msedge 配置保留。Edge browser-001：14 passed、4 failed、3 not run；browser-004：端口负例通过，XLSX真实转换/审核/发布已完成，但ZIP下载事件得到204，COCO串行未执行。原失败日志、trace和response均保留，不改成通过。lifecycle端口写死和worker工作目录问题已在本步修复；首页和publication-history在Chromium全链路通过，没有据此修改UI。

独立诊断配置只把浏览器执行文件替换为已有 E 盘 Chromium headless shell 158.0.8127.18；browser-005全21项通过，XLSX下载响应200、23081字节，ZIP SHA与固定发布一致。浏览器二进制路径/摘要见 chromium-identity.json，实际版本见 browser-version-01.log。该对照支持Edge环境相关差异，**不能证明IDM就是原因**；未关闭或重配第三方程序，也未改变候选默认Edge配置。实际Edge下载恢复和GLM/DSH指定工具完整链路仍待独立验收记录，旧M3的替代授权不能复用为本次验收豁免。

早轮UV缓存权限、导入格式、fixture污染、并发锁拒绝及cmd管道失败按原日志保留；check05/06因另一任务活锁在迁移前安全拒绝，不算产品功能失败。最后版本的497/15/21通过见上表。凭据、依赖、junction、模型和历史生成fixture树不打包；冻结证据及ZIP成员执行实际连接URL/密码扫描，仅输出计数与通过标记。

## 保全与停点

preservation.json核验当前并行产品candidate-04的179成员、旧candidate-03冻结179成员、H3当前13变更及冻结93源/205开发证据，并核对本步16路径的主工作区基线一致。M4.2b仍awaiting_glm，其所有任务字段保持原样。保留55432与demo；不提交、推送、合并或部署。

下一合法动作见 [H4固定交接](h4-handoff.md)：由实际GLM独立执行约定矩阵并交GPT复核；本会话停在本步，不进入H5或M4.2c。
