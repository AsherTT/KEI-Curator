# M3最终技术复核与验收

2026-11-15。**M3已验收，允许进入M4。** 本结论覆盖多模态加工、质量核对、固定派生交付及本轮首页/Portal银墨灰修订。依据GLM实际全量测试、双轴审查、修复增量复测、GPT逐项报告复核，以及本节记录的用户单项替代验收决定。没有新增产品代码，也未宣称DSH下载故障已经修复。

## 用户决定及验收范围

在GPT说明“认可GLM独立浏览器下载结果、DSH异常单独保留”后，用户回复：

> 可以，glm通过的话先直接过吧，你看看后续的开发任务是什么，继续吧，同时看看是否到可以提交代码的情况？按照md文档规定

该决定仅接受**本次M3的ZIP成功下载条目**由GLM隔离Chromium实际下载与SHA校验替代DSH成功保存，满足[角色规则](../../../collaboration/roles-and-workflow.md)的替代工具接受条件。原DSH结果仍为`blocked`，原因尚未确定；此例外不自动免除后续阶段的指定环境测试或跨模型验收。

## 对象与证据

- 实现固定于`E:/Codex存储/KEICurator-audits/M3/candidate-01`，1028文件/112,533,167字节，源码清单SHA-256为`8b3ee199631457e1edcda4db5b3a4874eb986ceb1fb47c82ecb291c2940ff674`。开发证据1456成员，清单`ec9332228ab26ebe31e9a7e23ca0fbd7f46cbd960e1ba6a4707f732c7a9183b8`。
- GLM增量证据`E:/Codex存储/KEICurator-audits/M3/evidence/glm/m3-incremental`有393列名成员，清单`9441073c0996436247008cac6c237057da7e970b59a912b274c836897f6f2c3a`。原manifest、报告及候选保持不可变。
- 真实Chromium下载附件位于该证据树`browser-round-1/processing-XLSX真实UI入队、定位核对、固定ZIP获取、许可与503恢复、窄屏键盘和撤回历史/attachments/真实浏览器派生ZIP-363b77d7be5fdcbfdcf4a800eb4d855ee2382298.zip`，**23,081字节，SHA-256 `b5e97763f553fc194bab6c453fef96cce061748799c034522b77296b9512154d`**。本次重新计算文件摘要一致；对应21项成功日志与固定测试源码支持真实下载事件、保存后与发布对象SHA/大小比较。它不表示DSH保存成功。
- GLM原[全量报告](glm-full-acceptance-test-report.md)、[双轴报告](glm-full-acceptance-code-review.md)及[增量报告](glm-incremental-01-test-report.md)保持署名及原文。GPT的[全量逐项裁定](codex-full-acceptance-audit.md)和[增量证据复核](codex-incremental-01-audit.md)说明具体采纳、误报、延后和证据限制。
- 原复核归档`E:/Codex存储/KEICurator-audits/M3/report-review-01`清单SHA为`f7d0f8d0abf95b47bb64c5f75c2b9277974fd321486f1b6422b46603a06a7886`。本次用户决定及收口文档另存`E:/Codex存储/KEICurator-audits/M3/acceptance-01`，不覆盖原归档；实际存在及身份以新manifest/metadata为准。

## 最终裁定

| 范围 | 结论及边界 |
|---|---|
| M3.1～M3.4 | 沿用各小阶段独立测试及GPT复核，GLM全量未变覆盖按全量裁定继承。 |
| M3.5加工核对与固定派生发布 | 全量及增量实际链路支持通过；人工范围仍为填写记录，不是身份认证或全量语义正确保证。原件隔离、未知/未评估、硬失败、许可及撤回门禁保留。 |
| v2身份与分页修复 | 275项后端、64语义样本+2身份拒绝、3条CLI链路+1重试、最终子进程漂移负例及单次21项浏览器回归支持增量通过。各计量分别理解，不相加；19具名复跑/旧下载体/历史账本等缺口按增量复核保留。 |
| Home/Portal视觉修订 | 接受candidate-02有效视觉复测及GPT裁定。1024宽原生横滚带来的+10px为已说明的功能例外；真实业务内容不同于原型合成数据，不声称每个真实内容区像素恒等。 |
| DSH ZIP保存 | 原环境仍blocked；按上述用户明确决定接受GLM Chromium替代此项。本次阶段门禁闭合，未修改MIME、attachment或完整性校验。 |
| 双轴审查 | 原20项已逐条裁定；身份缺口已修复并独立复测，维护性建议延后；实验方案B不属于本分支整改范围。没有重复运行另一套GPT双轴审查。 |

当前结论不覆盖持续采集、外部来源实际更新、知识服务、Curator、生产部署、低端真机或所有浏览器。旧成功运行和旧发布不静默迁移，运行身份不符的重试明确拒绝。已知环境问题、维护性建议和历史证据保存不足继续可检索，不通过更改原报告消除。

## 后续工作与提交资格

主工作区保持`codex/m3-processing`；实验`codex/frontend-demo-impeccable`及服务不动。验收实现相对`9a3dd7f9f08a322c6bd2f081483fe492d214b70d`仍未提交，暂存为空。

按[中文提交规范](../../../collaboration/commit-convention.md)，**测试和技术复核条件已满足，可以准备逻辑拆分提交**。本次用户要求核对是否可提交，尚未明确授权创建新的提交；历史已完成4条提交的授权不扩大到未来全部改动。故本轮只完成资格/范围清单，不执行commit、push或合并；这不阻止已授权M4调研与原型准备。拆分建议与本次未提交边界见[提交准备记录](commit-readiness.md)。

下一步按[M4 Spec](../m4/spec.md)完成开源与来源核查、可操作订阅原型，取得关键流程批准后再实现M4.1。后续每个小阶段仍保留代码等待GLM实测和GPT复核。
