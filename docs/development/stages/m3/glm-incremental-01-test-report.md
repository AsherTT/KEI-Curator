# M3修复增量独立复测报告

> 只报告真实执行结果。未运行、受阻和跳过分别列明。本报告只覆盖M3修复候选（仓库外冻结元数据：`E:/Codex存储/KEICurator-audits/M3/candidate-01/metadata.json`）增量与受影响范围；原[全量报告](glm-full-acceptance-test-report.md)与[双轴报告](glm-full-acceptance-code-review.md)保持原样，按[codex-full-acceptance-audit](codex-full-acceptance-audit.md)裁定的继承范围引用。

- 测试角色／实际模型版本：**GLM**（本DSH会话实际执行；宿主未提供可核对的具体模型版本，不虚构）。执行时间2026-11-15 15:59～16:25。
- 是否参与开发：未参与修复（修复由GPT Codex实施）。本轮为对修复增量的独立复测。
- 分支／base=head=`9a3dd7f9f08a322c6bd2f081483fe492d214b70d`，分支`codex/m3-processing`，暂存为空；未提交实现为当前工作区118条目。
- 固定对象核对：`E:/Codex存储/KEICurator-audits/M3/candidate-01`——manifest SHA `8b3ee199631457e1edcda4db5b3a4874eb986ceb1fb47c82ecb291c2940ff674`✅；**1028/1022+6文件逐文件SHA全通过**（112,533,167字节一致）；开发者证据**1456/1456全通过**（`ec933222…`，18,376,982字节）；delta 6增/12改/0删与声明一致；候选↔工作区**漂移0**（测试后复核仍为0）。
- 增量范围：产品文件4（`annotation-runtime/prepare.py`、`annotation-runtime/convert.py`、`src/kei/processing/annotations.py`、`tests/test_annotation_worker.py`）+分页测试`lifecycle.spec.ts`+M3.2 Spec措辞；其余为文档与验收记录。
- 测试环境：第二PG实例55433（pytest专用）；**真实验证服务8022 API/5183 Vite**（当前工作区最新源码，PID/端口与`review/services/identity.json`一致，API进程15:45启动加载修复后代码），连接55432的`kei_curator_test`**未重置**；8012/5173旧服务未动，按交接不作为v2验收对象。

## 执行记录

| 用例／套件 | 实际命令 | 结果 | 证据 |
| --- | --- | --- | --- |
| 后端ruff/format/mypy | backend venv（KEI_TEST_DATABASE_URL→55433） | pass | …\m3-incremental\backend\ruff-*.log、mypy.log |
| 后端pytest全量 | `pytest -v --basetemp <E盘>`（55433新实例TRUNCATE） | **pass（275 passed，37.89s）**＝原262+新增13 | …\backend\pytest.log |
| 新门禁19项逐名核对 | `pytest tests/test_annotation_worker.py -v -rA`（275中独立复跑取具名清单） | **19 passed**：两代码漂移×2、旧schema/缺键/多键×3、真实子进程负例×6（含clean正路到`annotation_invalid`）、prepare不覆盖/保旧字节、坏子进程结果不成为部分成功×2、原有门禁×5 | …\backend\worker-named2（具名清单存报告正文） |
| 标注真实样本 | 原verify_samples语义断言不动、输出目录隔离到GLM证据区（runpy注入EVIDENCE） | **66 passed / 0 failed**；**全部结果`runtime_sha256=4c084d03…`（v2）贯穿**；truth `b13a0fcd…`未变；落run-001不覆盖旧run-008 | …\annotation\samples\run-001\ |
| 标注真实链路 | 原verify_pipeline+独立输出（TestClient→55433→真实CLI→CAS） | **pass（3场景+1重试）** | …\annotation\pipeline\ |
| 独立漂移负例 | 隔离layout复制真实convert.py/image_structure.py/uv.lock+发行元数据夹具→真实子进程执行，冻结manifest身份下分别篡改两代码 | **clean无误伤**（通过身份校验走到格式拒绝）；**convert漂移/shared漂移均`processor_unavailable`拒绝、无产物**。过程轮（child/child2，把漂移哈希写回清单导致自洽通过）保留为方法摸索记录 | …\drift-negative\summary.json、layout\child3-* |
| 旧发布兼容（真实8022只读） | 3个绑定旧runtime `791a43b7…`的未撤回发布下载+原GLM 9,543字节固定包 | **4/4：200、字节与SHA逐字节匹配**（含X-Content-SHA256头）；旧`runtime.json`文件SHA仍`791a43b7…`原字节未变 | …\legacy-compat\legacy-compat.json |
| 旧运行不静默升级 | 55432测试库直查：33个标注运行按身份分组（27旧/6新v2），旧身份尝试状态 | 旧身份27个运行全部succeeded/failed终态，**无queued/running未完成项**；retry路径读原`run.config["runtime_sha256"]`（processing.py:427-432），新运行入队才采`identity()`现值（:126,138）——旧运行重试仍绑旧身份，身份不一致由`annotations.convert:79-80`显式拒绝 | 本报告SQL记录 |
| 前端工程 | lint/单元/tsc/构建沿交接（本轮不重复，前端产品源码0改动） | 继承candidate-01自检（4项pass） | candidate-01 developer-evidence\review\checks\ |
| 隔离Chromium完整回归 | `npx playwright test --config <独立配置>`（baseURL 5183、KEI_E2E_ISOLATED=1、E盘环境、workers=1、**保留数据**） | **21 passed / 0 failed / 0 did not run（1.2m）单次串行**——含修复后分页用例（第10项）与XLSX/COCO/撤回历史 | …\browser-regression.log |
| DSH ZIP获取复测 | dsh-browser-cdp对5183新服务：fetch+同页octet-stream/JSON对照；变量矩阵（8012旧/8022新、legacy/v2、zip/octet-stream/json、5173/5183/直连、DSH/Playwright Chromium/msedge） | **204在全新代码+新runtime+新端口同样复现**（zip attachment特异，octet-stream同页200；json 200）。排除了服务器代码/runtime变量；Playwright Chromium真实下载成功为对照。**指定环境成功保存仍`blocked`**（未保存成功文件；未做DSH宿主无系统级拦截的排除实验） | …\dsh-zip-204-retest.json、dsh-5183-204-confirm.png |

- 计数：275（pytest用例）＋66（标注语义场景）＋4（链路+重试）＋3（独立负例场景）＋4（旧发布下载）＋21（浏览器）＝各门类独立计量，**不相加**。
- fail：无（本轮范围）。
- blocked：**DSH ZIP成功保存**——204在指定环境持续复现；已按交接要求保存实际状态/响应头缺失/体长0/变量矩阵，未找到可保存路径，未以其它工具冒充。
- skipped：无。
- not run：PDF/OCR、XLSX真实环境（本轮未改其代码，按[codex裁定](codex-full-acceptance-audit.md)引用原全量报告实际覆盖继承）；方案B实施（用户范围裁决后属实验分支，不在本轮）。
- 核对：计划=实际执行+上述not run；失败轮（探针/负例方法摸索）如实单列不混入最终计数。

## 修复实现复核（双轴聚焦）

按[codex-full-acceptance-audit](codex-full-acceptance-audit.md)裁定逐项核对实际代码（diff证据`…\fix-diff.patch`，351行）：

1. **v2身份修复忠实**：`prepare.py`生成独立`runtime-v2.json`（schema 2）+`implementation_files_sha256`恰含两份实际执行代码；旧`runtime.json`原字节保留。`annotations.py`父进程identity()校验两哈希；`convert.py:76-107`子进程在选项解析**之前**重算实际代码哈希与冻结清单比对（实测clean走到`annotation_invalid`证明校验先于选项；漂移场景`processor_unavailable`）。`prepare`重复运行不覆盖（冲突ValueError"未覆盖"）。
2. **分页测试修复忠实**：`lifecycle.spec.ts:240-247`改`limit=100&offset`全分页遍历后保留"恰好1条"断言；未提高API分页上限、未清库、核心断言（单POST/201/阻断提示/按钮禁用）原样保留。在超100来源的现存库实测通过。
3. **OCR措辞收紧忠实**：M3.2 Spec改为"固定`lang=["ch"]`的RapidOCR配置；已测中英文，不宣称任意多语种"，与实现一致，未改模型/依赖。
4. **无范围蔓延**：6文件增量全部对应裁定项；未引入新依赖、未动后端契约、未改生产视觉、未触碰demo工作树（`E:/Codex存储/KEICurator-demo`未进入）。
5. **兼容边界兑现**：旧成功运行/旧发布不依赖解析器当前身份（下载只查CAS+许可+撤回状态，实测4/4可获取）；旧排队/待重试不静默升级（retry复用原config身份+identity差异显式拒绝）；`processor_version`与规则版本未变。

## 结论与交接

- 对增量验收条件的结论：**通过**。修复增量在隔离负例、真实样本、真实链路、旧兼容、完整浏览器回归各面均实测通过；实现与裁定一致、无蔓延；测试前后实现零漂移。
- “全量”边界：本轮为修复增量+受影响回归；原全量矩阵（后端262/三parser/闭环/探针）按未变范围继承自GLM 2026-11-15全量报告，PDF/OCR与XLSX本轮未重跑（not run，继承引用）。
- 剩余风险／未闭合项：
  1. **DSH ZIP成功保存仍blocked**——204在DSH环境（新代码/新runtime）持续复现，变量矩阵指向DSH嵌入浏览器网络栈对application/zip的处理；需在指定环境继续定位或由用户裁决接受替代工具后记录替代验证。产品MIME/attachment/SHA门禁未动。
  2. lifecycle:222核心断言本轮单次通过，但DSS边界（>200来源）未专项构造——分页遍历逻辑上覆盖，实测止于当前118来源规模。
  3. 双轴原20项中延后/驳回的维护性建议（注册表统一、IO放大等）按裁定不阻塞验收，留待后续阶段评估。
- 报告、日志和截图位置：`E:/Codex存储/KEICurator-audits/M3/evidence/glm/m3-incremental/`（393文件，清单manifest.json；backend/、annotation/、drift-negative/、legacy-compat/、browser-regression.log、dsh-*、fix-diff.patch）。
- 下一角色与任务：GPT最终复核本报告与证据；通过后按[角色门禁](../../../collaboration/roles-and-workflow.md)决定M3大阶段剩余门禁（DSH blocked项处置）与验收判定。不自动提交、不推送、不进入M4。
