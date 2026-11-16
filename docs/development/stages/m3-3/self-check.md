# M3.3：开发者自检

日期：2026-11-13。执行者：GPT（Codex，含同模型开发子代理）。结论：**本步开发者自检通过，状态 awaiting_glm，交实际独立测试。** 不代表 GLM/Deepseek 已验收或整个 M3 完成。范围见[Spec](spec.md)，固定对象与复验见[交接单](handoff.md)。本步代码未提交、未推送。

## 实现与固定身份

`xlsx-semantic@3.1.5` 沿用已有入队/尝试/重试/CAS/血缘流程，规则 `m3-xlsx-1`，不使用模型。请求只能声明表格配置；服务端把运行清单摘要写入已存配置并纳入请求指纹，执行时核对身份及依赖。身份变化不能替换旧运行，同幂等键冲突，新键建立新运行。

保留包内文件摘要、sheet/地址、XML存储类型/词法值/格式索引、公式文本及属性、缓存节点存在性/原文、inline/shared string，以及 openpyxl 公式和 data_only 解码视图。解码数值以带类型的字符串表达，日期保留原序列及 epoch；合并从属格不填顶格值，缺缓存不转 0。单位/期间只保留声明和明确标签候选，冲突、重复文本字段线索、特殊公式、外链及未解析部件仍待人工核对，语义一律 `needs_review`。不重算、不访问外链、不发布或新增派生下载。

独立环境 `backend/table-runtime/.venv`：Python **3.12.10**、openpyxl **3.1.5**、defusedxml **0.7.1**、et-xmlfile **2.0.0**。锁摘要 `1856812b6172229d2606daab1b50915b3603613b592717caa55c3e8f9793dad7`；`E:/Codex存储/KEICurator-data/runtimes/xlsx/runtime.json` 摘要 `be402f714050d0e0ced89384e3f26c4bf38dbcedc26e9585377cf1be054f6ab8`。真实链路已验证当前 Python 组合，不推广为所有 Python/Excel 版本兼容。

## 实际结果

证据根 `E:/Codex存储/KEICurator-audits/M3.3/evidence/`，冻结副本见交接单。不同单位分别记录，不相加成测试总数。

| 检查 | 实际结果 | 证据 |
|---|---|---|
| 后端全量 | Ruff、47文件格式、mypy strict 23源文件通过；**197 passed，29.41秒**，含既有171、表格集成19及表格进程边界7 | `backend-check-first.log`；最后格式复验见 `entry-check.json` |
| 前端与契约 | 重新生成完整OpenAPI及类型，快照与实际应用对象相等；lint、**15单元测试**、类型/构建通过；保留既有Three场景大包提示 | `frontend-and-contract.json`记录命令、结果与哈希；完整控制台只在会话工具输出，未伪称留有原始日志 |
| 真实表格 | **29场景通过**，覆盖22附件及额外配置/环境/真实超时条件 | `runtime-final-verify-samples.log`、`runtime-final-results.json`、`real-samples/` |
| 真实纵向链路 | HTTP应用入队→测试PostgreSQL→新生产CLI→真实openpyxl/XML→CAS；成功两产物；超单元格失败、一次重试仍保留两次尝试，无部分登记、旧成功不变 | `pipeline-check-first.log`、`pipeline/results.json`和CLI日志 |
| 原件/门禁 | 链路原件字节不变，XLSX仍隔离、下载409，发布事件数不变；不据此单独声称已区分所有许可拒绝原因 | `pipeline/results.json`；既有M1/M2回归仍提供许可覆盖 |
| 监督边界 | 共用PDF的暂停入Job、整树退出、硬超时、日志/内存及E盘环境机制；表格适配器另核对两产物、合计预算、身份漂移、错误/部分输出与清理 | `shared-supervisor.log` 15项、`table-supervisor.log` 7项（均在197中，不重复累计） |
| 受影响PDF | 数字PDF OCR off、扫描auto、真实1秒超时 **3场景通过**；文字/9个表格格值/来源位置/OCR调用核对；模型与Docling锁不变 | `pdf-regression/results.json`及产物，`probes/pdf-regression.py`保留执行脚本 |

后端集成19项在真实HTTP/测试数据库上替换表格转换边界；进程边界7项运行合成子脚本，不冒称真实表格解析。29场景和CLI单独提供真实库/原始XML证据。HTTP使用FastAPI TestClient，未执行浏览器/DSH，本步无新页面。

## 样本真值与预算

样本及真值 `E:/Codex存储/KEICurator-data/samples/m3-3/`。22个XLSX含21原创和1官方附件，逐文件大小/哈希固定；`truth.json` 摘要 `d5f501639602699273893cbe66436e24b6072b3fb4dbdeeab3d9889eba457afb`，原创语义样本摘要 `46cb0cc189cc384b71eb9de1473797d0a81bbf8d262508bbff841249944579de`。生成器固定ZIP时间/文档时间，测试不保存回输入。

真值覆盖多sheet/隐藏、数字词法和大整数/前导零、显式空格/空字符串/缺格、合并、布尔/错误、1900/1904日期、serial60、普通/共享/数组公式及数值/字符串/空/缺缓存。serial60保留原序列，库解码1900-02-28，另标 `excel_1900_leap_day`；不当作原始日期事实。缺缓存与空缓存都不可用，但原始节点存在性仍有区别。

真实拒绝覆盖损坏/加密成员/宏/DTD、重复或异常包路径、工作表/显式格/合并与超链接展开面积/XML节点/ZIP项/单项及累计展开大小/产物预算。20,000格引用单个4000字shared string的108,448字节附件，在输入预算内触发实际64MiB产物上限；失败不返回可登记产物。虚大dimension样本仅1格，未密集展开。官方附件实际1秒预算得到 `document_timeout`，新工作目录已清理。

外部附件为英国DBT BPE2025，OGLv3、来源/许可及固定哈希见[调研](../../../research/xlsx-runtime-2026-11-13.md)与 `truth.json` 的external字段。原件SHA `223790dfd61d41d5866b747f2ea24535cef0db754ee261ae9a2d88bba9f478d7`；真实33sheet、82,932显式格，**仅Table1的B5/F5/F4三格及单位文本做内容真值核对**，另核对外链存在。最终3.723秒、Job峰值247,324,672字节，产物32,133,362及279,082字节；不是全表事实验收、准确率或容量保证，8GiB只是进程树预算。

## 失败与证据限制

1. 根代理首次直接启动监督测试时遗漏TEMP/TMP，pytest在默认C盘创建空临时目录，15项因E盘路径断言提前失败；读取检查未见该次目录中的普通文件，未运行转换子进程。该操作违反存储约定；随后统一E盘环境重跑15项通过，后续197项也覆盖通过。原始失败输出仅留在会话，没有完整原始日志；`entry-check.json`记录此次目录清单。未对C盘进行进一步清理写操作，不声称本轮完全没有触及C盘。
2. 首轮真实表格出现document/table错误码、可选上下文null、空工作簿及MergedCell解释衔接问题，均修复。**最初结果JSON被后轮覆盖，只有会话输出与说明，不伪造原始日志。** 后一轮28通过/1失败有完整 `runtime-first-results.json`、`runtime-verify-samples.log`。
3. 上述单项失败来自原创外链XML空`sheetDataSet`。实际读取Ecma官方XSD确认该容器可省略、若出现则至少1个sheetData，原样本不合法；纠正生成器而未删除外链。保存 `ecma-external-schema.json`（官方源及XSD摘要/类型）、`runtime-external-diagnostic.log`；最后29场景通过。库加载阶段的常见损坏输入错误局部映射 `table_invalid`，程序异常仍保留诊断，不全局吞成输入错误。
4. 最后静态格式检查发现新增XML后缀行混合换行，已格式化并复验；无语义改动。环境重复prepare核对通过，没有覆盖不匹配的运行清单。

## 未覆盖与停止点

不解析旧XLS/XLSB、宏/ActiveX、图表/透视业务语义、公式求值或自动口径转换；保留原件和未解析部件提示。未做通用Excel显示渲染、全OOXML一致性校验、大量恶意变体、8GiB极限/并发容量、Linux硬预算、断电/沙箱或全行业准确率验收。PDF回归仅上述3场景，不冒称本轮重跑原12场景或独立测试。

本机测试仅用 `kei_curator_test`，不迁移/重置业务库。M3.1/M3.2冻结候选不变；共用监督抽取属于本步增量。M3.4停止，等待实际GLM测试和GPT报告核对；整个M3仍保留大阶段独立全量测试与双轴审查。
