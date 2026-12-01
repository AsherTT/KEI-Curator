# M4.2b 新交接复核与执行入口更正

2026-11-17。执行：GPT Codex，会话 `01a1e943-5979-7343-a2c6-cadb29056855`。对象：[DS 交接](m42b-handoff-to-gpt-2026-11-17.md)及[交接核验](m42b-handoff-verification-2026-11-17.md)。两份文件均明确是前置核对，独立验收未完成；本记录采纳有效事实并更正文书，不把候选改为通过。

**M4.2b/candidate-03 保持 awaiting_glm，独立测试及其报告复核仍 not run。** 未发现需要修改产品代码的新缺陷；M4.2c 未启动。

## 已核实与采纳

| 事项 | 本轮证据及边界 |
|---|---|
| 五份清单 | 实际 SHA-256 全部匹配 candidate-03 metadata；候选源规模为清单统计 1082 份 / 113,154,465 字节，本轮未重新散列全部源文件 |
| 实现身份 | 179 份成员在工作区和候选 files/ 中逐项 SHA-256、字节数均匹配，共 2,241,376 字节；实现清单摘要仍为 `0709e99e7d57782c80010c4a59e48fee865ccdd9aaaa15d32bf79f0260e506c7` |
| 增量 | 原增量清单为新增 6、修改 15、删除 0；其中产品/测试实现增量为新增测试 2、修改产品 4 与既有测试 1，其余为文档 |
| 既有全量证据 | DS 冻结证据中的 JUnit 为 478 项，失败、错误、跳过均 0；属于既有执行，本轮没有重跑，也不把分组数量叠加 |
| 打包隔离 | `test_release_work_stays_in_configured_storage` 明确验证临时目录位于配置存储、发布可下载、ZIP 摘要一致和结束清理；该具名用例在上述 JUnit 中通过 |
| 执行入口 | 工作区 runner 与候选副本逐字节一致，并匹配 developer-evidence 清单；四种 mode 和显式 role 参数存在。没有启动 runner 或读取凭据 |

## 必须更正的两点

### 执行脚本摘要仍抄错

实际文件 `.tmp/m42b-fix-20261117/run_checks.py`、候选 `developer-evidence/work/run_checks.py` 及候选证据清单三方一致，正确 SHA-256 为：

```text
fb41fde6ad5c5fe0dcc6145b5ab352f93f0ae57b36e2243ed55acdad0ea946c5
```

新 DS 交接写作末段 `…ed55ccadad0…`，完整字符串是 **65 位**，不是合法 SHA-256。新核验报告第五节仍写 `…ed55cadad0…`，虽为 64 位，但值也不匹配。两份文件的“已核实前次更正”没有准确落实到正文；[前次 GPT A 线复核](codex-a-line-review-2026-11-17.md)中的完整实测值是正确的。原报告保留，后续执行以本节实测值为准。

### 替代授权不取消开发者独立性限制

两份报告中“若希望由 DS 验收，补 replacement_authorization 即可”的建议不成立。按[角色规则](../../../collaboration/roles-and-workflow.md#角色认领与接替)，替代者仍须未参与本步开发；M4.2b 已记录 DeepSeek 和 GPT 两个开发家族。

[receipt_check](../../../../scripts/collaboration/runtime.py)先拒绝开发者本人、开发者同模型家族或同会话执行者，之后才检查 tester_family 和替代授权。即使提供本步 replace_glm 授权，也不会跳过前面的独立性拒绝。报告脚本 direct_logic.py 的三条打印属于源码推导，不是实际调用 receipt_check 的拒绝测试；不把它们写作运行时实测。

因此保留现有开发历史和 tester_family=glm，由未参与本步开发的 GLM 领取。H2 的验收者选择和 H1 的单次特例均不外推到本产品阶段。

## 下一位直接执行

1. 运行 `scripts/collaboration.ps1 context` 与 `check`，读本记录及[原 candidate-03 固定交接](incremental-handoff-03.md)，核对候选和上面的 runner 摘要。
2. 使用新的、各不相同的 ROUND 名，按原交接执行 **migration、full、frontend、real 四轮**，覆盖其九组矩阵，保存 GLM 实际版本/会话、命令、退出码、日志及前后摘要；不再重复 DS 的只读文书核验。
3. 只使用经 runner SQL 确认的 `55433/kei_curator_test`；报告所记端口在线是当时观察，不能代替执行时的数据库身份断言。保留 55432、demo 和历史候选。
4. 关键词命中比例是检索线索，不是覆盖率；打包隔离直接核对上述具名用例与本轮输出。保留 DNS/TCP 系统调用的截止边界与 historical-b 正确隔离结果。
5. 保存 `glm-incremental-03-test-report.md` 并登记索引，交 GPT 核对报告和必要证据；失败项回本阶段修复。通过前不进入 M4.2c，不自动提交或推送。

本轮只新增复核文档、更新导航及状态领取指针；H2 整项状态保留。前像、收到的核验脚本副本、摘要和检查记录位于项目 `.tmp/m42b-gpt-handoff-review-20261117/`，原 DS 文件及冻结候选不改写。没有运行产品测试、数据库迁移、真实 HF 链路或前端构建。
