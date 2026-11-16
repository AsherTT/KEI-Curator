# M3.4：开发者自检

日期2026-11-13。执行者GPT（Codex，含同模型开发子代理）。结论：**本步开发者自检通过，awaiting_glm，停下交实际独立测试。** 不是GLM/Deepseek验收，不代表整个M3已完成；未提交或推送。范围见[Spec](spec.md)，复验见[交接单](handoff.md)。

## 行为与身份

`detection-package@1`、`m3-detection-1`，无模型；HTTP只建任务，生产CLI监督独立解析进程。COCO原类别ID/全部字段、原split、原始标注UTF8原文/字节摘要及JSON pointer保留；YOLO原行/行号、原类别和声明保留，有效矩形另给像素xyxy，不改框/类别/split。COCO的area不强判为矩形面积；分割/crowd/关键点/额外YOLO列等明确阻断质量。

完整检查但标注或图片不合格时，仍保存两份证据，运行可为succeeded、`validation_status=failed`；ZIP损坏、安全/预算/声明无法解析时failed且无部分登记。两者均`semantic_status=needs_review`、`release_eligible=false`。M3.5必须按质量状态决定交付，运行成功不能代替审核。

独立环境`backend/annotation-runtime/.venv`：Python3.12.10、Pillow13.0.0（MIT-CMU）、PyYAML6.0.3（MIT）。运行清单`E:/Codex存储/KEICurator-data/runtimes/annotations/runtime.json` SHA `791a43b7184125e5b66c662160e017aa8b8107cff376a787cafd6b9e27f7281f`；锁SHA `15e782f2f325a9dba1d612d7f7db535745716bde5a5a034bf5dc652fe2c3eb73`。实际依赖/锁/运行身份核对，客户端不能指定内部runtime_sha256。所有新环境、缓存、样本、工作目录和证据使用E盘；本轮未重复前轮C盘TEMP问题。只用`kei_curator_test`，业务库未迁移/重置。

## 实际检查

证据根`E:/Codex存储/KEICurator-audits/M3.4/evidence/`。单位不同分别记录，不混加为通过率。

| 检查 | 结果与边界 | 原始证据 |
|---|---|---|
| 后端全量 | Ruff/57文件格式/mypy strict 25源文件通过，**229 passed，33.86秒**；既有197、标注集成20、标注适配短进程6及图片新增6 | `backend-check-first.log` |
| 前端/契约 | 生成OpenAPI和前端类型，lint、**15单元测试**、类型与构建通过；沿用既有Three场景大包提示 | `frontend-check.log`，完整契约等值及摘要见`entry-check.json` |
| 真实标注样本 | **64场景+2适配器身份检查，共66项符合预期**；含有效、质量failed、执行failed，不把预期拒绝称数据合格 | `real-samples/run-006/summary.json`、`results.json`、每场景实际产物 |
| 真实链路 | HTTP应用→测试PostgreSQL→新生产CLI→真实Pillow/JSON/YAML规则→两产物CAS；合格检查/硬质量失败/损坏包执行失败 **3场景**，另一次失败重试保留两尝试；旧成功不变、原件字节不变、下载409、发布事件不增 | `pipeline-check-first.log`、`pipeline/results.json`、CLI日志及产物 |
| 图片诊断/历史规则 | 结构/实际解码区别、两类容错JPEG继续隔离、标准JPEG/FF填充允许；旧图片报告m1-basic-4及同键重试不重算，新键使用m3-image-1；既有PNG/APNG/MPO/Exif/渐进/重启JPEG回归仍通过 | `image-regression-first.log`、`image-regression-final.log`；历史规则DB测试在229中 |
| 进程与预算 | 共用监督机制未改；标注短进程6项验证两产物/硬质量failed保留/合计预算/身份漂移/部分结果清理。额外46开发诊断保留原始输入/结果，非另一套独立验收计数 | `annotation-supervisor.log`、`runtime-smoke/` |

集成20项替换转换adapter但HTTP/数据库/CAS真实；6项适配测试运行合成短子进程，不能叫真实标注解析。真实64场景及CLI另行覆盖实际库与规则。HTTP用FastAPI TestClient，未声称新启网络服务或浏览器/DSH。无新页面，本轮不重跑不受影响的真实Docling/XLSX矩阵；其既有API/worker回归仍在229项内，锁/模型身份未变。

## 样本、质量与资源

样本`E:/Codex存储/KEICurator-data/samples/m3-4/`，清单登记61个文件；truth SHA `b13a0fcd51dbdc57da1d56c4550e96f3f942fb67c6fe5ce3fdf2808aa579ccd9`。原创真值来自独立矩形/像素常量，不从加工输出反推。原始类别7/42与YOLO0/1的显式样本映射、双格式框对照、明确空负样本、缺txt的negative_unconfirmed、坏图/引用/类别/重复ID/非法及非有限坐标、严格JSON/YAML、未知任务、大小写/路径/符号链接/解压预算等均实际检查。

跨split区分字节重复、同尺寸RGBA精确重复、dHash相似候选；透明度差异不硬判相同像素，有损重编码只作人工候选。dHash阈值4为本地启发式，不能当通用同图证明。候选/问题截断显式提示且质量failed，不静默放过。真实覆盖5000问题记录/1000候选、单20MP/累计100MP、成员/ZIP/YAML/标注数量及流式64MiB输出预算。500张440²渐进JPEG（96.8MP）在1秒预算实际超时并清理，60秒预算正常完成；不是吞吐/生产容量保证，8GiB只是复用的进程树预算。

外部来源取自官方DocLayNet-v1.2 test两行，revision `0daf93102e2efce76c3e11a274a5e0d0969391d3`、CDLA-Permissive1.0，原始响应/头/许可/官方预览JPEG保留。source-manifest SHA `a56005ceccdedac2319b6494be3bf15000c24e36430de9dc1975336268cced6d`。row1的10框合法，row0第2框真实越界不clamp；原分割语义另测unsupported。COCO/YOLO为从固定row显式派生的bbox-only输入，原COCO类别1～11/名称保留，YOLO用id-1的本地转换写明映射；**不是上游双格式原导出，也不是原ZIP逐字节PNG**。仅证明与所选row一致，不证明所有视觉标签正确。

## 失败与修正

1. 原创JPEG容错测试最初把junk插在文件识别前缀，Pillow根本不能识别。改放APP0段之后，两种确实可容错解码但平台继续隔离；保留首次失败日志，不改变平台门禁。
2. runtime开发时发现getexif会影响PNG verify调用顺序，已按先verify、重开load后再读方向修正；另补合法带引号`<<`类别不当merge、巨大整数坐标局部判无效、空数据集质量失败，程序异常保留独立worker错误。开发诊断原始工作目录留在runtime-smoke中，不把静态研究称实测。
3. 首轮真实`run-001`为58通过/1失败，仅超时负载过轻（500纯色小PNG能在1秒内完成）；更换渐进JPEG负载，`run-002`正向/真实超时及2身份检查通过。未为过测试缩短产品预算或插入sleep。
4. 新预算首轮`run-003`有3个探针问题：65,268,378字节仍小于64MiB、全局截断说明location可为空却被误判；增加原始文字负载并放宽仅全局说明的定位期望，`run-004`通过。均保留各轮独立目录，没有覆盖失败JSON。
5. 外部派生初用source-category-N占位名；根据固定官方README补全1～11原名及YOLO显式映射后重跑最终全量。来源查询曾排除带叠层的DocLayNet截图，未拿它套用1025坐标；Roboflow需要key，未申请密钥或启用连接器。

## 未覆盖与停止点

首批仅矩形检测；分割/关键点/crowd不支持，图像方向/ICC/感知候选仍需人工核对。没有训练质量、全数据集准确率、完整格式通用兼容性、模糊近重识别保证、恶意代码沙箱、8GiB极限/并发、跨平台/断电验收或派生发布/下载。JPEG M3-Q1诊断与严格策略已实现、自检通过，仍待独立测试；旧报告不改写。

本步固定候选后停止M3.5，GLM或用户明确指定的独立角色实际测试、GPT报告复核通过后才继续。整个M3仍须完整闭环后的独立全量验收与双轴审查。
