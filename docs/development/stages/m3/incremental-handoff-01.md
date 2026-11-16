# M3全量复核修复交接

2026-11-15；开发及报告最终技术复核：GPT Codex。状态`awaiting_glm`；未提交、推送、合并或部署，不进入M4。原GLM报告和证据保持原样，逐项裁定见[全量报告复核](codex-full-acceptance-audit.md)。

## 对象与分支

新完整待验对象：`E:/Codex存储/KEICurator-audits/M3/candidate-01`。以该目录实际`metadata.json`、`manifest.json`、`developer-evidence/manifest.json`核对冻结时间、文件数及SHA；缺失时不能开始验收。`files/`含完整源树及未跟踪实现，`delta-from-visual-02.json`固定相对视觉candidate-02的增量，`git-state.json`固定累计状态。原Git基线仍为`9a3dd7f9f08a322c6bd2f081483fe492d214b70d`，分支`codex/m3-processing`，暂存为空。

仅在`E:/Codex存储/KEICurator`工作。实验分支`codex/frontend-demo-impeccable`位于`E:/Codex存储/KEICurator-demo`，由DSH并行修改；本次未进入、切换、合并或修改该工作区，不实施方案B，不改生产视觉或原型。

## 实际修复

1. `annotation-runtime/prepare.py`生成独立schema 2的`runtime-v2.json`，保留旧`runtime.json`原字节。新增固定键`implementation_files_sha256`，恰含`annotation-runtime/convert.py`和`src/kei/processing/image_structure.py`两份实际执行代码摘要。重复准备不会覆盖冲突清单。
2. `processing/annotations.py`默认读取v2，并在入队/运行身份核对中验证两代码摘要。`annotation-runtime/convert.py`在解析配置和输入前再次验证清单、实际依赖、锁及实际代码；避免只校验父进程、却让独立执行器使用另一份规则。
3. `test_annotation_worker.py`新增代码/清单漂移与旧schema拒绝、真实转换脚本独立子进程负例、prepare不覆盖测试。子进程门禁用发行元数据夹具，不冒称这些单元测试已完成真实图片解析；真实Pillow/JSON/YAML样本另测。
4. `lifecycle.spec.ts`的“来源创建响应丢失”核对按`limit=100&offset=...`取全部分页，再保留“恰好1条”断言。未提高API分页上限、未清库、未减少重复登记核心断言。
5. M3.2 Spec将OCR明确为固定`lang=["ch"]`且已测中英文，不宣称任意语言；未更换模型、依赖或OCR实现。其余更改为审查裁定、角色与交接索引。

v2完整清单SHA为`4c084d03d0650379f54d48a0608c97b02b906511b80a8f8396c435dc70565172`。旧schema 1清单SHA仍为`791a43b7184125e5b66c662160e017aa8b8107cff376a787cafd6b9e27f7281f`。真实清单位于E盘`KEICurator-data/runtimes/annotations/`，冻结副本在新候选证据中；配置凭据不入库。

兼容边界：旧成功运行和旧发布继续根据原报告、配置、CAS、许可及撤回状态交付，不依赖当前解析器身份，不重新解释旧结果。旧排队/待重试标注运行仍绑定原身份，不能静默使用v2重跑；身份不一致须明确失败并新建运行。算法和输出格式未变，`processor_version`及规则版本保持；新运行用新的`runtime_sha256`区分执行代码身份。run列表状态表示最新尝试，旧尝试与发布独立保存。

## 开发自检

冻结证据`review/checks/`保存原始日志、执行脚本和结果；当前工作目录为`.tmp/m3-production-resume-20261115/`。

| 检查 | 实际结果 |
|---|---|
| 新门禁定向测试 | 19项通过，包括两个源码漂移、旧schema/缺键/多键、真实脚本子进程及不覆盖清单；不是图片语义测试。 |
| 后端全量 | Ruff、格式、mypy通过；**275 passed / 49.09s**，在第二PG实例55433的`kei_curator_test`，包含原262项及新增13项。目标库与端口先实际查询确认，执行退出码另存。没有使用会覆盖环境的`backend.ps1 check`。 |
| 标注真实样本 | **66 passed / 0 failed**，含64语义场景及2身份检查，新v2摘要贯穿结果，输入/真值未变。输出重定向到本次目录，未覆盖旧run-008。 |
| 标注真实加工链路 | **3场景+1重试通过**，TestClient→第二PG55433→真实CLI→CAS，输出独立保存。 |
| 四类发布闭环 | **7场景/133个应用HTTP步骤通过**，真实parser/worker/CAS、固定ZIP、许可恢复、永久撤回及硬失败门禁。是TestClient调用，不混称真实网络请求。 |
| 旧发布兼容 | 最新API8022只读获取3个绑定旧标注runtime身份的未撤回发布，均200、字节与已存SHA匹配；另原GLM9543字节固定包逐字节相同。旧runtime清单摘要不变。 |
| 前端工程 | lint、15项单元、tsc及构建通过。 |
| 浏览器完整回归 | **21 passed（1.3m）**，单次串行隔离Chromium；唯一旧失败分页用例及XLSX/COCO/撤回历史均实际执行。测试数据保留，非GLM独立复测。 |

独立验证服务为API **8022**、Vite **5183**（代理8022），运行本次最新源码，连接原55432的`kei_curator_test`且不重置数据；原8012/5173、8898原型及demo服务没有重启或修改。后端pytest只在55433清理自己的测试夹具。旧8012进程加载的代码/默认runtime可能仍为旧版本，**不能拿它当v2验收对象**；须核实实际服务身份。

准备脚本和隔离Chromium配置保存在冻结`review/start-services.ps1`及`review/playwright.config.cjs`；脚本端口已占用时拒绝盲目重启。当前服务身份在`review/services/identity.json`，接手先核实PID与端口。所有TEMP、下载、缓存、数据库、模型和日志仍在E盘。

## GLM增量复测要求

1. 校验完整源清单、实际分支及待测服务。记录实际运行角色/版本、精确命令、退出码、实现文件测试前后摘要；报告与日志更新单列。原全量证据摘要未提供成员哈希，本次冻结只能固定现存内容，不倒推历史完整性。
2. 用真实v2准备/转换环境复测两代码漂移阻断及缺失/旧清单；负例在隔离复制件中执行，不改真实固定代码、清单、输入或旧发布。确认旧已发布对象依然可校验获取，旧未完成运行不得静默升级，新COCO/YOLO运行与发布绑定v2。
3. 复测新增19项门禁测试、受影响后端/标注样本与链路。原PDF/OCR、XLSX及未变业务可按清单哈希和影响复用，引用GLM原全量报告的实际覆盖；无需为文档修改重跑所有模型。
4. 在来源超过100条的现存测试库复测分页用例，保留单POST、成功响应、阻断提示、禁用按钮及全量恰1条断言；完整21项回归可一起执行。不得清库消除边界。使用实际8022/5183或另行明确记录的最新源码服务。
5. **DSH ZIP成功获取仍为blocked**。直连/代理/隔离Chromium通过不冒充指定插件成功保存；继续在指定环境定位204并保存实际状态、响应头、体长和文件SHA。只有用户明确接受工具替代，才可记录替代验证。不得改MIME、attachment、长度或摘要门禁来绕过失败。
6. 双轴原报告20项已逐条裁定，复审聚焦本次身份修复与分页测试，不重新照单实施维护性建议或实验视觉。DSH“17项”须补可复核的原子映射或改用12具名条目口径；原失败trace与调试轮日志缺失如实注明，不能补造。

独立增量通过、报告证据经GPT复核且大阶段剩余门禁满足后，才决定M3验收。当前停在`awaiting_glm`，不继续M4或自动提交。
