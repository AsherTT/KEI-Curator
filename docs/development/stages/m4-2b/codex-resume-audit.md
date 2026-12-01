# M4.2b：GPT 接回后的证据核验与当前进度

2026-11-17，GPT（Codex）。按用户要求核验 DeepSeek 临时代开发的模块及进度；本轮为已有报告、实现和证据的最终技术判断及针对性复现，**没有运行 code-review 双轴技能、没有重复全量测试，也不冒充 GLM 独立验收**。

**结论：M4.2a 已验收的结果保留；M4.2b candidate-02 复核不通过，需要先修复下列问题，再固定新候选交独立复测。当前仍在 M4.2b，不能进入 M4.2c。** `awaiting_glm` 的独立验收门禁没有解除；当前先完成修复，不把本轮针对性探针当作阶段验收。

## 当前做到哪里

| 范围 | 实际状态 | 依据或剩余工作 |
|---|---|---|
| M1、M2、M3 | 已验收 | M3 多模态加工、人工核对与固定版本发布已收口；保留原语义和浏览器边界。 |
| M4.1 订阅与检查基础 | 已验收 | GLM 实测及 GPT 报告复核有效。 |
| M4.2a 官方来源 | 已验收，GPT 本轮证据复核认可 | DS 修复观测快照读/恢复问题；candidate-03 有 GLM 独立实测和 DS 授权代理复核，本轮核对原始证据通过。 |
| M4.2b Hugging Face | 已有实现、开发自检及开发方修复；**尚未独立验收，且本轮发现缺陷** | 公开非 gated dataset 单文件、固定 SHA、CAS、CLI 获取已有实现；默认分支闭环与传输边界须整改。 |
| M4.2c Roboflow | 未接入 | 等 M4.2b 修复、独立复测及报告复核通过。 |
| M4.3 Dagster、M4.4 正式订阅工作台 | 未接入 | 自动周期、调度恢复与生产订阅 UI 仍未交付。 |
| M5 知识服务、M6 Curator、M7 部署 | 未开发 | 不以首页演示或设计稿计入实现进度。 |

没有用“已完成小阶段数”换算产品完成百分比，各阶段工作量不同。M4 小阶段通过也不替代 M4 整体全量与双轴验收。

## 固定对象与证据

主工作区 `E:/Codex存储/KEICurator`，分支 `codex/m3-processing`，HEAD `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`，暂存为空。M3/M4.1 的四条中文实现/文档提交及一条裁定记录提交已存在；本轮没有创建提交、推送、合并或修改实验 demo。

逐文件机器核对结果：

| 对象 | 核对结果 |
|---|---|
| M4.2a candidate-03 | 1068 文件完整，manifest `cc5463fff03a6b091670c4c7f196ae2d30caaca283bd848735365818184353f6`。 |
| M4.2a GLM 证据 | 30 条清单成员全部 SHA 一致，**含清单自身为 31 文件**；三轮执行全部退出 0，源码前后相同。JUnit 为全量 388、官方 targeted 31，均无失败/错误/跳过；31 包含在 388 中。前端 15 项记录有效。 |
| M4.2b candidate-01 | 1074 文件完整，manifest `672097b88a23da2fde0352272807b5bddbfdcc41216032dc0820dd4eccf29eb8`。 |
| M4.2b candidate-02 | 1076 文件完整，manifest `8aea328305f4f1be902e2d0b15c1ebc19cd927c99e1664849c562aeedb1bd6fb`；**177 实现成员与接回时工作区零漂移**，两处状态文档另有更新。 |
| M4.2b DS 自测证据 | 969 文件/4,334,940 字节逐项 SHA 一致，manifest `798d8c4f20c18b27af4b6e6240f68f8ef208cb924a2e6c91e0acbc9f865cee69`。四轮退出码、前后哈希及 394 全量/6 传输/56 恢复与官方 JUnit 记录有效，前端 15 项有效；均属于 **candidate-01 同模型自测**。 |
| candidate-02 的“400 项通过” | `.tmp/fix.xml` 确有 400 项，失败/错误/跳过均 0；但没有相邻的结构化命令、退出码及前后哈希链，不能提升成独立验收，也不能据此排除漏测。 |

采纳 [M4.2a GLM 报告](../m4-2a/glm-test-report.md)与[代理最终复核](../m4-2a/deepseek-final-audit-03.md)的有效范围。采纳 [HF 自测报告](deepseek-self-test-report.md)中两个固定历史 SHA 能取得不同内容、预算拒绝、幂等和许可门禁的实际记录；其独立性声明保持不变。固定 SHA 可用，**不能证明产品的可变分支订阅能完成获取闭环**。

原件证据边界：DS证据目录保留了74,565字节版本的CAS原文，摘要与实测账本一致；84,053字节版本仅有传输返回的摘要/长度记录，没有对应响应原文成员。不能把两份传输结果都说成在该轮完成了产品导入并留有原文证据。

[开发方修复](deepseek-developer-review-and-fix.md)中的 HF `ready` 误报修复和 CSV 措辞修正予以采纳，仍需独立复验。文件统计更正：相对 candidate-01，新测试文件只有 `test_hf_connector_status.py` 一个；`test_huggingface_transport.py` 是修改既有文件，并非第二个新文件。

按项目开源检索要求，本轮再次核实 [HF 官方客户端仓库](https://github.com/huggingface/huggingface_hub)：4056 Star，未归档，2026-11-17 仍有推送，Apache-2.0。沿用当前 Spec 的 stdlib 技术路线，只读参照官方实现，不重新安装 SDK。Star 与近期活动不作为本地实现正确性的证明。

## 针对性复现与裁定

本轮上游和响应均为**合成 fixture**，业务路径使用真实应用与 PostgreSQL `127.0.0.1:55433/kei_curator_test`。只新增本轮唯一标识记录，没有迁移或清库，不连接 55432，不访问 demo。没有重新下载真实 HF，也没有跑真实 45 秒慢网络试验。

### F-1：默认 main 检查成功后无法获取（P1，须修）

复现：不填写 revision，采用契约默认 `main`；合成上游将其解析为完整 SHA，真实检查成功、任务 `snapshot_status=available`。随后 `POST /acquisition-tasks/{id}/acquire` 返回 **409 snapshot_unavailable**。相同内容以完整 SHA 建订阅，对照结果为申请 200、实际导入 `succeeded`。

原因：`modules/subscriptions.py:574,624` 将原订阅目标（revision 仍是 main）保存为任务 target；`modules/acquisition.py:280` 却把该值传给要求 40 位 SHA 的 `snapshot_matches()`。解析后的 SHA 虽在快照 URL/检查点中，获取校验没有使用它。问题不依赖上游自然更新即可触发。

修复应保留原订阅身份校验，同时正确持久化并校验解析后的固定提交；获取与恢复不能重新解析 main。补齐“默认分支 → 固定任务 → 分支改变 → 获取/重试仍使用原字节”的真实持久化测试。

### F-2：45 秒总截止没有生效（P1，须修）

`acquisition/huggingface.py:84` 声明 `TOTAL_TIMEOUT=45.0`，AST 核对发现 **0 次读取引用**；`_open()` 只有 socket timeout，`_read_bounded()` 没有累计时间检查或 watchdog。缩短声明值到 0.02 秒，用逐次延迟读取的响应 fixture，约 0.156 秒后仍成功返回。该探针只验证时间控制未接入，不冒称实际 45 秒网络实验。

推论：上游在每次 socket timeout 前持续送少量数据时，可以长期占用 worker 和订阅执行锁；单次读超时不能充当总截止。须为元数据、跳转和内容获取落实 Spec 中的任务预算，并以可控慢响应验证截止及失败持久化。

### F-3：HTTP 日期形式 Retry-After 被缩成约 60 秒（P2，须修）

`acquisition/huggingface.py:178` 只解析数字。输入合法 HTTP-date `Tue, 01 Jan 2030 00:00:00 GMT`，返回了 2026-11-17 的当前时间加约 60 秒，未遵守上游指定时间。官方源实现已经有日期处理，HF 复制实现时遗漏了该行为。当前无自动调度，不宣称已经造成线上重试风暴；但所记录的最早重试时间不正确。

### F-4：异常传输头未拒绝（P2，须修）

`acquisition/huggingface.py:254` 不检查 `Transfer-Encoding`。针对响应 fixture，同时带 `Transfer-Encoding: gzip` 和 `Content-Length: 31` 时，完整 31 字节被接受；与 Spec“拒绝 Transfer-Encoding 异常组合”和官方源现有检查不符。应补齐非法/多值传输头及长度冲突拒绝的用例；本项没有推断为已可利用的公网安全漏洞。

### F-5：文件超预算在业务层丢失明确归因（P2，须修）

合成 HF `check_file()` 抛 `file_too_large`，真实检查最终持久化为 `failed`，但错误码是 **checker_failed**。原因是 `modules/subscriptions.py:589` 只保留 `MESSAGES` 中的错误码，HF 新码未登记。超预算内容确实没有导入，此项是失败原因与 Spec 不符，不能称为大小限制已绕过。

## 当前裁定与下一步

- 采纳：DS 已修观测快照安全读取；M4.2a 的 GLM 实测有效；HF 固定 SHA 小文件链路及状态修复有开发证据。
- 驳回：“HF 核心验收面已完整满足”的外推。默认分支闭环与上述边界未被现有测试覆盖；400 项通过没有覆盖这些反例。
- 保留限制：显式回环代理、公开非 gated dataset 单文件、1 MiB 内容上限、跨 host CDN 拒绝；当前不能称通用 HF 下载器或 SDK 实测。
- 下一步：在 **M4.2b 内**修复 F-1～F-5，增加能在修复前失败的回归，重验受影响全量、迁移/契约/前端和真实小样本链路，固定新候选；交未参与相应开发的独立角色复测，再由 GPT 核对。修复前不直接进入 Roboflow。

本轮未改产品源码、未生成新实现候选；candidate-01/02 和原报告保持原样。仅更新当前状态、索引及接手指针，明确报告中的事实、边界和待办。

机器核对、针对性探针与其源码固定于 `E:/Codex存储/KEICurator-audits/M4.2b/gpt-resume-review-20261117/`；确切身份见该目录的 `manifest.json` 与 `metadata.json`。这是 GPT 技术核验的证据，不是 GLM 全量验收报告。
