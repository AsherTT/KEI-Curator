# M4.2b candidate-03：GPT对DS复测报告的技术复核

2026-11-17。执行者GPT（Codex）；本轮核对报告、固定源、原始证据及具体断言，补做三份原件的纯质量复算。High子代理协助清单核对，未运行code-review技能、未重复双轴审查，未重跑全量业务测试。

## 裁定

**candidate-03的修复技术结论通过，本轮无需再修改产品代码；M4.2b整步独立验收门禁仍未满足，保持awaiting_glm，不进入M4.2c开发。**

[DS报告](deepseek-incremental-03-test-report.md)的478后端、15前端、迁移/ORM、三份真实HF原件及幂等/超限/许可结果均有实测证据，不能继续标为“无人测试”。但DS是M4.2b原始开发者：其[开发记录](deepseek-developer-review-and-fix.md)明确承认candidate-01/02为开发自测。GPT后来修复candidate-03，不会消除同一小阶段的原开发参与历史。

[角色规则](../../../collaboration/roles-and-workflow.md#职责)要求“Deepseek开发的阶段交GLM或用户另行指定、未参与开发的独立验收角色”；[小阶段边界](../../../collaboration/roles-and-workflow.md#大阶段与小阶段)按Spec中的步骤划分，本步是M4.2b，不以每次修复候选重置。DS可以复测GPT增量，其实际执行结果全部保留；本报告不把它扩写为整步独立验收。用户本轮要求核对DS结果并继续，按此执行复核与后续准备，不推定为免除该独立性约束。GLM仍not run，GPT及同模型子代理亦不能补占独立栏位。

下一步由未参与M4.2b开发的GLM按[固定交接](incremental-handoff-03.md)完成实际验收，GPT再核对报告；无须改生产HTTPS规则或为DS自制探针重做产品实现。M4.2c目前仅做[开工准备](../m4-2c/preparation.md)，未进入开发。M4大阶段全量及双轴门禁另行保留。

## 固定对象与实证

| 对象 | 核对结果 |
|---|---|
| 仓库 | E:/Codex存储/KEICurator，codex/m3-processing；HEAD 1fb98dba2812771faf459e42c50c5f1fb55cf6c4，暂存为空 |
| candidate-03 | E:/Codex存储/KEICurator-audits/M4.2b/candidate-03；1082源成员/113,154,465字节；179实现成员、183开发证据及5份清单摘要匹配metadata |
| 候选源清单 | SHA-256 `4388c54ae22f9e9ef1cbb02046e76e10bbfa0ad57227017c476ea0cc5e102803` |
| DS证据 | E:/Codex存储/KEICurator-audits/M4.2b/deepseek-test-evidence-03-20261117T100643Z；938成员/4,314,335字节，逐文件与清单一致；清单自身除外 |
| DS证据清单 | SHA-256 `78d7e22f1202c14a8fb20f17f351f077f938eae4a56a706197a51903211666ad` |
| 执行记录 | migration/full/frontend/real四轮，共16条命令全部exit 0；实际署DeepSeek，均确认55433/kei_curator_test及同一HEAD |
| 后端 | JUnit 478 testcase，失败/错误/跳过均0，22组与报告逐项一致，163.492秒 |
| 前端及契约 | 单元15通过；lint/type/build通过；重新导出OpenAPI与生成类型同候选逐字节一致 |
| 实现保全 | 当前179实现成员与候选一致；DS入场后有状态Markdown及报告新增，完整源树不再笼统称零漂移 |
| 历史保全 | candidate-02的1076源成员及原GPT接回复核证据清单核对不变；未改写原候选或DS报告 |

DS每轮`source-before/after`各记录68项，两者逐字节相等，并与当前相应文件一致。它们覆盖runner定义的Python实现/测试/迁移及两个API文件，**不等于1082份完整源或179份完整实现**。完整树测试前核对有`probes/precheck.json`；报告声称测试后再次核对完整树，但冻结证据未见对应后置记录，该历史声明记为未获留证支持，不反推为“肯定没有做”。GPT本轮另核对当前179实现一致，不能补造DS当时的后置记录。

## 逐条处理

| 报告事项 | GPT裁定与依据 |
|---|---|
| F-1 默认main获取 | 采纳通过。真实三样本ledger中默认main检查/CLI获取成功；固定目标为main、snapshot为完整SHA；坏代理下获取仍成功的JSON补充CAS证据 |
| F-1 分支移动“未覆盖” | 更正覆盖范围。DS自制探针未完成该时序的记录保留；但其实际执行的全量JUnit包含`test_default_main_keeps_subscription_identity_and_cli_imports_frozen_bytes`，断言X检查→main移到Y→Y检查→旧/新任务真实CLI分别导入X/Y→CAS字节/SHA/大小匹配、获取无新增网络请求。因此产品验收项有实测，不因另一个fixture失败重列整体not run |
| HTTPS造成无法合成测试 | 驳回“必须增设TLS终止才能验证”的推论。现有fixture只替换`hf._open`网络边界，持久URL仍为canonical HTTPS，协议解析、HttpSnapshot、真实PG/CAS/CLI均执行。DS另一个探针把模板改为HTTP并绕过URL校验，冻结结果为failed/invalid_response，属于fixture不满足产品契约；不修改产品来迎合该探针 |
| F-2 截止 | 采纳有边界的通过。DS直接调用`_read_bounded(...,deadline=...)`的探针只能证明读取截止，单独不能证明TOTAL_TIMEOUT常量接入或跨阶段共用；全量中的`test_one_budget_covers_all_hf_check_requests`及慢body/header/chunk/CONNECT/TLS测试补充此覆盖。真实45秒慢网、DNS/TCP系统调用强制中断未证明，沿用Spec限制 |
| F-3 日期重试 | 采纳通过。JSON中秒数、未来/过去HTTP-date、异常及缺失结果与实现一致；全量三公共网络入口回归另有覆盖 |
| F-4 传输头 | 采纳通过。6类补充异常头均拒绝，56传输用例包含更多异常组合与合法chunked对照；不把分组另加到478 |
| F-5 超限归因 | 采纳通过。真实超限CLI预期exit 1/file_too_large，检查点0；错误码未变checker_failed；消息表及业务回归一致 |
| 目录文件、斜杠分支 | 采纳测试覆盖，修正“真实目录样本”措辞。三份真实网络文件均在仓库根目录；目录内文件和斜杠分支由DS实际执行的合成上游集成测试验证，不冒充真实HF目录样本 |
| 打包隔离 | 采纳通过，纠正定位。对应`test_releases.py::test_release_work_stays_in_configured_storage`，不是报告所写的test_huggingface_acquisition；在配置存储内创建、发布/下载与清理均有断言 |
| “三轮”前后摘要 | 文书更正为四轮；不影响原16条命令退出码 |
| 整步独立性 | 原报告署名和执行数据保留；只按实际开发历史裁定门禁，不能因最终修复作者换为GPT就将DS原开发阶段改名独立验收 |

## 真实原件及质量边界

三份原始响应均保存于DS证据`rounds/ds-real-003/responses/`，内容摘要与ledger、snapshot和版本一致：

| 样本 | 字节 | SHA-256 | DS记录状态／GPT纯质量复算 |
|---|---:|---|---|
| 默认main README | 1490 | `5e8b91b0c80be0af464727e1aca8eabb1dc63a1545dc03f36b9f94ef4d96f145` | ready／基础检查通过 |
| historical-a CSV | 74565 | `7d4318038b2e4594886fcd525c42fba0b87f2909a872483743d112a3c76831d3` | ready／基础检查通过 |
| historical-b CSV | 84053 | `f756716488f2a15b47f38175a3e39f4647f9c10c8e6b3b5a3224f32c8bf2b60d` | quarantined／csv.parse失败：CSV结构无法解析 |

第三份获取成功不等于质量合格。GPT用冻结原始字节及当前相同质量函数复算得到同一隔离原因，未联网、未写DB/CAS；这是符合既有门禁的结果，不修改文件、放宽质量或把它称可发布样本。三版本均未发布/加工，许可撤销200后新检查403与ledger相符。

## 后续与证据边界

本轮无新产品修改、提交、推送、合并、迁移、清库、服务重启或浏览器测试；demo与55432保持原样。GLM独立测试仍not run，未核实条件不写blocked。无需为本次纯文档裁定重跑478项。

本轮核验脚本、覆盖映射、纯质量复算及最终清单保存在E:/Codex存储/KEICurator-audits/M4.2b/gpt-report-review-03-20261117；以该目录manifest/metadata记录的确切身份为准。DS及candidate-03证据继续独立保留，不用本轮说明覆盖原报告。当前状态及下一项以[current-state](../../../collaboration/current-state.md)为准。
