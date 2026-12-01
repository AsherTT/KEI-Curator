# M4.2b candidate-03：GPT修复开发自检

2026-11-17。实际修复者GPT（Codex），High同模型子代理协助传输修复与测试编写；均属开发方。原HF开发者DeepSeek。**状态awaiting_glm，GLM独立测试not run，本报告不是独立验收。**

## 固定对象与范围

- 工作区E:/Codex存储/KEICurator，分支codex/m3-processing，HEAD 1fb98dba2812771faf459e42c50c5f1fb55cf6c4，暂存为空；未提交、推送或合并。
- 新候选E:/Codex存储/KEICurator-audits/M4.2b/candidate-03，源树及证据确切身份见metadata.json和各manifest；相对candidate-02新增2个测试文件、修改4个产品文件和1个既有测试文件，无删除。
- 仅55433/kei_curator_test迁移/清理；55432、实验demo、原型及既有服务未改。无SDK、依赖、锁、API字段或迁移变化；官方来源传输源码保持一致。
- 旧candidate-01/02、DS报告及[修复前核验](codex-resume-audit.md)保持历史对象。

## 修复与原因

| 修复前问题 | 本轮处理 | 反例与验证 |
|---|---|---|
| F-1 默认main检查成功、获取409 | 从固定requested_url读取解析后的完整SHA，验证canonical repo/path/final_url；显式SHA仍须匹配订阅。目标main保持原值，恢复只用CAS | main、分支移动、新旧任务、失败重试、真实worker中断恢复；固定SHA旧格式兼容及11种篡改拒绝 |
| F-2 45秒常量未参与执行 | 元数据→目标查询→内容→受控跳转共用单调时钟截止；读取/CONNECT/TLS截止监视，刷新剩余socket超时，关闭取消计时器 | 连续慢body、响应头/分块头、累计调用、慢CONNECT/TLS及成功清理；缩短预算测试，非完整45秒等待 |
| F-3 HTTP-date Retry-After错误回退60秒 | 同时支持秒数和HTTP-date，过去日期钳到当前时刻，异常回退 | 三个公共网络入口的日期/秒数/过去/异常/缺失场景 |
| F-4 异常TE/CL被接受 | 拒绝多值TE/CL、TE+CL、异常TE及非法CL；保留合法chunked | 18组异常头及合法对照，贯穿元数据与下载 |
| F-5 超预算错误变checker_failed | 业务错误消息表保留file_too_large | 真实PG检查后错误码明确、检查点不动、无任务/原件；真实HF超限样本复验 |
| 根目录tree漏掉目录内文件 | 官方paths-info POST只查唯一目标路径 | 根目录只含data目录的合成上游，实际获取data/train.csv |
| 斜杠分支被错误拒绝 | 安全分量校验后整体URL编码revision | feature/data按一个编码revision发送，路径逃逸仍拒绝 |
| 既有交付打包写死共享目录 | 改为当前BlobStore配置根下的release-work，保留临时文件清理 | 发布/下载实际成功、工作目录不越出当前存储且结束后为空 |

## 开源参照与实现边界

先核实官方[huggingface_hub仓库](https://github.com/huggingface/huggingface_hub)：本轮API记录4057 Star、2026-11-17仍更新、Apache-2.0；时间点证据在developer-evidence/work/open-source-reference.json。沿用用户选择的stdlib路线，不安装SDK。

精确路径查询参考官方固定v2.4.0源码的[get_paths_info](https://github.com/huggingface/huggingface_hub/blob/3739729b86489e4ae28b5a62e622be320b141493/src/huggingface_hub/hf_api.py)，POST表单paths与expand=false；旧根目录tree默认不递归，不能保证找到子目录文件。内容仍为固定SHA的有界无条件GET；不放宽跨host、Xet CDN、gated/private或官方来源规则。

## 实际自检

| 检查 | 最终结果 | 证据目录（candidate-03/developer-evidence/work） |
|---|---|---|
| 最终业务回归 | 21通过 | checks/lifecycle-green-002 |
| 最终全量后端 | 478通过，失败/错误/跳过均0；包含新增56传输+21业务+1打包隔离用例，不能另行累加 | checks/full-002 |
| 后端工程 | Ruff、format、mypy、ORM全列/类型/索引/外键/唯一约束一致 | checks/full-002 |
| 迁移往返 | head→0004→head通过，既有M3/M4.1表保留 | checks/migration-001 |
| 前端 | lint、15单元、类型检查与构建通过；OpenAPI重新导出/生成，与candidate-02逐字节一致 | checks/frontend-002 |
| 真实上游闭环 | 默认main README、两个历史CSV经真实HF→检查CLI→固定CAS→获取CLI→版本，重复获取同版本；3版本/0发布/0加工；许可撤销403 | checks/real-003 |
| 真实超限 | main prompts.csv明确file_too_large，检查点0、无获取任务 | checks/real-003/real-ledger.json |

各轮执行前后实现哈希一致；最终full-002、frontend-002及real-003对应当前实现。前期21项业务与迁移轮次之后仅有独立记录的release路径/测试修复，未将它们冒称最终源全量；每条命令、目录、时间和退出码保存在execution.json，478项JUnit保留测试名称。新增业务用例真实使用55433与CLI；中断用例实际终止子进程后recover-fetch→retry，网络上游为合成fixture，不冒充真实HF。传输CONNECT/TLS用本地实际socket及代理握手验证；未改变默认TLS信任。

## 红绿过程与失败记录

- 传输初轮50用例：35失败/15通过；修复后50+旧7通过。CONNECT/TLS补测6用例初轮3失败/3通过，修复后新56+旧7通过，见transport/red、green、connect-red、connect-green相关命令/退出码/XML。
- lifecycle-red-001为7失败/11通过，其中1项是测试错误地预期未发布下载返回403；实际既有契约为409。更正测试后，以未修改candidate-02实现跑lifecycle-red-002：6失败/12通过；固定SHA对照通过。首次修复后18通过。
- metadata-red-001：目录内文件、斜杠分支2失败（19未选中），修复后纳入最终全量。
- targeted-green-001：21失败/126通过；新增POST fixture漏传request.data导致业务测试全部失败，已补齐。该轮期间仍在修改源，source-before/after有漂移，**不作为最终通过证据**，完整失败记录保留。
- full-001在既有派生发布用例卡住，采样定位tempfile.mkdtemp；共享E盘release-work无创建权限，触发标准库PermissionError重试。仅停止本轮所属pytest进程，保留输出/退出码/进程栈和mkdir对照，不记录通过。隔离回归release-red-001修复前1失败，改跟随配置根后release-green-001为1通过。此项是既有M3路径问题，不归咎DS本轮HF改动。
- real-001默认main实际获取已成功，但开发脚本记录了不存在的quality_status字段而失败；更正后real-002的三份原件/幂等/超限均成功，但撤销许可调用遗漏既有/approval路由。两次均为开发脚本错误，完整日志/已有原件保留，不冒充整轮通过。按现有API更正后以real-003完整重跑，产品代码未因此改变。
- 最终full-002和真实链路以最后固定实现执行；旧轮次不叠加为总通过数。诊断使用官方py-spy v0.4.3便携程序（发布wheel SHA核对），仅保存E盘工具目录，未安装C盘或项目依赖。

## 真实下载体

- default-main-readme：1490字节，SHA-256 `5e8b91b0c80be0af464727e1aca8eabb1dc63a1545dc03f36b9f94ef4d96f145`；原件`checks/real-003/responses/default-main-readme-README.md`，目标与固定URL见real-ledger.json。
- historical-a：74565字节，SHA-256 `7d4318038b2e4594886fcd525c42fba0b87f2909a872483743d112a3c76831d3`；原件`checks/real-003/responses/historical-a-prompts.csv`，目标与固定URL见real-ledger.json。
- historical-b：84053字节，SHA-256 `f756716488f2a15b47f38175a3e39f4647f9c10c8e6b3b5a3224f32c8bf2b60d`；原件`checks/real-003/responses/historical-b-prompts.csv`，目标与固定URL见real-ledger.json。

三个原件均保留实际响应字节，两个历史CSV摘要不同；main目标仍为main，成功版本使用当次检查固定的SHA。ETag仅作证据，不替代内容SHA。文件未发布，download_allowed=false；使用服务端CAS完整性验证保存开发证据，不绕过产品下载门禁。

## 未覆盖与门禁

DNS解析及TCP系统建连仍受系统调用边界限制，不能宣称整个进程在精确45秒强制中断；本轮没有做系统DNS故障注入，也未跑完整45秒慢网。共用截止/HTTP/CONNECT/TLS覆盖与此限制必须一并交独立验收，不把常量存在等同完整硬时限。

UI未改，本轮浏览器测试not run；前端工程与API契约重新核对。新GLM实测、M4大阶段全量双轴验收均未完成；开发自检不能代替。Roboflow、Dagster和生产订阅UI尚未开发；在本步独立复测及GPT报告复核通过前停下，按[交接单](incremental-handoff-03.md)继续。
