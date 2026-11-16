# M3.2 Docling 本地运行核查

2026-11-13（北京时间）。本记录由调研与模型准备子任务编写，依据本地 research 技能及[加工底座调查](m3-processing-foundation-2026-11-11.md)。对象为 Python `docling-project/docling`。子任务负责一手来源核查、模型准备脚本、下载与清单验证；主任务负责依赖安装、PDF 后端选择及全文解析验证。本文不承担阶段验收，也未审查 M3.1 报告。

## 项目与安装

[GitHub API](https://api.github.com/repos/docling-project/docling)核查为 70,501 Star、未归档；最近真实提交是 [336e9dd](https://github.com/docling-project/docling/commit/336e9dde255237a3bf68abaea727d9782f7417a9)，UTC 2026-11-12 08:15，优化 DOCX 单元格处理。最新非预发布为 [v2.150.0](https://github.com/docling-project/docling/releases/tag/v2.150.0)，2026-11-10 发布，本文源码固定到 `6852c27fb87dafaaa1a564545a8ce78d4565b186`。

[官方安装说明](https://github.com/docling-project/docling/blob/6852c27fb87dafaaa1a564545a8ce78d4565b186/docs/getting_started/installation.md)声明支持 Windows；[包元数据](https://github.com/docling-project/docling/blob/6852c27fb87dafaaa1a564545a8ce78d4565b186/packages/docling/pyproject.toml)支持 Python >=3.10，列出 3.12。`docling` 已是依赖同版 `docling-slim[standard]` 的元包，包含 Office/Web/email/CLI 等本步无关能力。[slim 的依赖声明](https://github.com/docling-project/docling/blob/6852c27fb87dafaaa1a564545a8ce78d4565b186/pyproject.toml)允许选取 PDF、本地模型与 ONNX OCR。

本步使用的窄集合为 `docling-slim[convert-core,format-pdf,models-local,feat-ocr-rapidocr-onnx]==2.150.0`；`models-onnxruntime` extra 在 Windows 会选择 GPU 包，不用于当前 CPU 路径。主任务从[官方 CPU 索引](https://download.pytorch.org/whl/cpu/torch/)解析 PyTorch，实际锁定版本如下。

独立环境在 `backend/document-runtime/.venv`，与 API 环境分开；主任务完成依赖安装，模型准备子任务核查实际元数据并写入 bundle：

| 包 | 已装版本 |
| --- | --- |
| docling-slim / docling-core | 2.150.0 / 2.106.0 |
| docling-ibm-models / docling-parse | 4.0.4 / 7.25.0 |
| torch / torchvision | 2.15.0 / 0.29.2 |
| rapidocr / onnxruntime | 3.10.0 / 1.31.1 |
| pypdfium2 / transformers | 5.15.2 / 5.22.2 |

## 固定模型

| 用途 | 仓库与固定 revision | 权重大小／许可 |
| --- | --- | --- |
| 布局 Heron（Transformers CPU） | [docling-project/docling-layout-heron](https://huggingface.co/docling-project/docling-layout-heron/tree/8f39ad3c0b4c58e9c2d2c84a38465abf757272d8)；`8f39ad3c0b4c58e9c2d2c84a38465abf757272d8` | 171,658,996 字节；固定模型卡 Apache-2.0 |
| 表格 TableFormer V1 accurate | [docling-project/docling-models](https://huggingface.co/docling-project/docling-models/tree/fc0f2d45e2218ea24bce5045f58a389aed16dc23)；`v2.3.0` 解到 `fc0f2d45e2218ea24bce5045f58a389aed16dc23` | 212,758,388 字节；该 revision 模型卡为 CDLA-Permissive-2.0 |
| 中英 OCR：PP-OCRv6 small det/rec + v4 行方向分类 | [RapidAI/RapidOCR v3.10.0](https://github.com/RapidAI/RapidOCR/tree/bd941dae09da793e76c6ba15c7aaf40f8424232a)；`bd941dae09da793e76c6ba15c7aaf40f8424232a`，权重来自已装 wheel | det 9,929,594；rec 21,234,383；cls 585,532 字节；[官方模型许可声明](https://rapidai.github.io/RapidOCRDocs/main/en/model_licenses/)为 Apache-2.0，字典和字体另行授权 |

固定 TableFormer 模型卡与当前 main 的许可标记不同，不能统称为 MIT。Docling [V1 实现](https://github.com/docling-project/docling/blob/6852c27fb87dafaaa1a564545a8ce78d4565b186/docling/models/stages/table_structure/table_structure_model.py)默认下载的是 v2.3.0；本步不切换 TableFormerV2。

## 接口建议与离线边界

- 布局用 `LayoutObjectDetectionOptions.from_preset("layout_heron_default")`，将 `model_spec.revision` 改为上述 SHA；旧 `LayoutOptions` 已弃用。表格用 `TableStructureOptions(mode=TableFormerMode.ACCURATE)`。[固定布局配置](https://github.com/docling-project/docling/blob/6852c27fb87dafaaa1a564545a8ce78d4565b186/docling/datamodel/pipeline_options.py)、[模型预设](https://github.com/docling-project/docling/blob/6852c27fb87dafaaa1a564545a8ce78d4565b186/docling/datamodel/stage_model_specs.py)。
- `PdfPipelineOptions.artifacts_path` 指向 `E:/Codex存储/KEICurator-data/models/docling`，`AcceleratorOptions.device=CPU`，显式关闭 `enable_remote_services`、`allow_external_plugins` 及图片描述／分类、代码／公式增强。数字 PDF 可关闭 OCR，扫描样本按需开启；转换输入只接收项目已验证的本地 Path，Docling 的 [convert API](https://github.com/docling-project/docling/blob/6852c27fb87dafaaa1a564545a8ce78d4565b186/docling/document_converter.py)本身也接受 URL。
- `RapidOcrOptions(backend="onnxruntime", lang=["ch"], model_size="small", det_model_path=..., cls_model_path=..., rec_model_path=...)` 三路径由 bundle 的 `ocr_paths` 解析到模型根内；可用 `rec_keys_path`、`font_path` 指定其它资源。PP-OCRv6 small 是同一多语种权重，覆盖中英；Docling 只取 lang 第一项并警告其余项，不把 `["ch","en"]` 当作两套识别联合运行。可移植语言写法为 `iso:zh-Hans` / `iso:en`。[固定 OCR 语言文档](https://github.com/docling-project/docling/blob/6852c27fb87dafaaa1a564545a8ce78d4565b186/docs/concepts/OCR.md)。
- [RapidOCR 适配源码](https://github.com/docling-project/docling/blob/6852c27fb87dafaaa1a564545a8ce78d4565b186/docling/models/stages/ocr/rapid_ocr_model.py)在有 artifacts_path 时检查所需文件，缺件直接失败；无该路径且未给模型路径时允许库自动下载。底层 [ONNX 实现](https://github.com/RapidAI/RapidOCR/blob/bd941dae09da793e76c6ba15c7aaf40f8424232a/python/rapidocr/inference_engine/onnxruntime/main.py)会通过 requests 取 ModelScope 资源；因此 `enable_remote_services=False` 不能阻止权重下载。
- 设置 `HF_HUB_OFFLINE=1`、`TRANSFORMERS_OFFLINE=1`，所有 HF、TEMP/TMP、torch、Docling 缓存固定在 E 盘；HF 开关的保证只覆盖 [Hub 请求](https://huggingface.co/docs/huggingface_hub/en/package_reference/environment_variables#hfhuboffline)。本次 ONNX 字表嵌入权重；其它模型若缺字表可能自动下载字典。RapidOCR 默认字体仅在[可视化访问](https://github.com/RapidAI/RapidOCR/blob/bd941dae09da793e76c6ba15c7aaf40f8424232a/python/rapidocr/utils/vis_res.py)时获取，应避免调用该可视化或显式使用 E 盘已知许可字体。要对“解析不隐式联网”给出实测结论，仍需正常与缺模型两条路径在禁网条件下运行。

## 本机中文路径下的 PDF 后端适配

主任务在本机 Windows、含中文的 E 盘安装路径使用 `docling-parse 7.25.0` 时，得到 `RuntimeError: filename does not exists`，目标为 `docling_parse/pdf_resources/glyphs/standard/additional.dat`，见[首次错误日志](E:/Codex存储/KEICurator-audits/M3.2/evidence/docling-debug-01.log)。调研子任务随后只读核实该资源实际存在、大小为 3,515 字节；因此不能将报错简单解释成资源未随包安装。

主任务选择 Docling 官方 [PyPdfiumDocumentBackend](https://github.com/docling-project/docling/blob/6852c27fb87dafaaa1a564545a8ce78d4565b186/docling/backend/pypdfium2_backend.py)，继续保留 E 盘运行目录；[后续调试日志](E:/Codex存储/KEICurator-audits/M3.2/evidence/docling-debug-02.log)记录模型加载过程。这是本机中文路径下的实际问题及项目适配，现有两份日志不足以确认所有 Windows 环境都存在同类缺陷，也不能单凭模型加载进度宣布全文解析通过。

本步保留既有依赖和模型包，避免因更换依赖重新准备模型；锁文件仍包含 `docling-parse`，主任务实际 PDF 路径使用 PDFium。全文解析的输入、结果与质量对照由主任务另行验证和记录。原始日志 SHA-256：`docling-debug-01.log` 为 `64ee08ecfd1dc335c3e308a73525522ed2998d29542689b06718dea1b38fe91d`；`docling-debug-02.log` 为 `c074e39b838fb52c29a414bf6ffa8ce14c3e9a9bd998b10ff88b962530ac8fce`。

## 已准备的模型包与未测项

[模型准备脚本](../../backend/document-runtime/prepare_models.py)由模型准备子任务编写并实际运行，仅在显式准备时下载固定 SHA 文件，布局／表格权重另与官方 LFS SHA-256 比对；OCR 三权重从主任务安装的锁定环境复制。保留模型卡、RapidOCR Apache 许可和[官方 CDLA 2.0 文本](https://raw.githubusercontent.com/Community-Data-License-Agreements/Releases/05f5005e2e06ea22c8877ee87ecfcb924c3d2e1c/CDLA-Permissive-2.0.txt)。冲突拒绝，不覆盖既有 bundle；已有 bundle 逐文件复验后可完全离线复用。

最终 bundle 有 13 文件、416,198,114 字节，SHA-256 `5fe8ecba83b8414aafd965cc5480d0dd981e53735fbd84f53b58a19754967e60`；runtime uv.lock SHA-256 `f876d36b5d2bd4a9436cedf85a480aea15bf3991226539bff0aacda32d5abce6`。日志见[模型准备证据](E:/Codex存储/KEICurator-audits/M3.2/evidence/prepare-models.log)。模型准备子任务实际通过下载准备、禁 socket 联网复用、冲突文件不被覆盖及 Ruff 检查。首份未含 packages 的清单保留在同目录 `prepare-models-initial-bundle.json`，最终清单增加 10 项实际版本；该调整没有更换模型文件。

调研与模型准备子任务没有执行全文 PDF/OCR 解析，未将中文数字与单位、扫描旋转、复杂表格、冷暖耗时、内存及中断恢复改记为通过。主任务负责实际解析与样本对照，结论以其执行记录和原始证据为准；安装成功、模型齐备和模型卡指标不能替代这些测试。
