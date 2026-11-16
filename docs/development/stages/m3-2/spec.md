# M3.2：PDF 结构提取与按需 OCR

日期：2026-11-13。开发者：GPT（Codex）。状态：`accepted`，独立测试及[GPT最终复核](codex-final-audit.md)通过；不是整个M3通过。前置 [M3.1 小阶段](../m3-1/codex-final-audit.md)已通过报告复核，用户指示继续；上级范围见[M3](../m3/spec.md)，每步独立测试门禁见[角色规则](../../../collaboration/roles-and-workflow.md#大阶段与小阶段)。

## 用户价值与范围

在固定原件上提取可核对的正文、结构表格和页内位置，区分数字文本与真正执行的 OCR，保留处理器、规则、模型、配置和产物摘要。坏输入、模型缺失、超时或部分解析不会登记成功产物，不影响旧运行；解析完成仍需要人工判断内容和表格口径。

复用活跃的 Python Docling，采用前已核对官方稳定版、源码、模型许可及 Windows CPU 依赖，依据见[运行调研](../../../research/docling-runtime-2026-11-13.md)。本步仅 PDF；XLSX、标注包、新前端页面、人工决定接口、派生发布/下载分别在后续步骤实现。

## 固定契约

沿用 M3.1 的 API、独立 CLI、锁、尝试、恢复和 CAS。创建请求示例：

```json
{
  "processor_name": "docling-pdf",
  "processor_version": "2.150.0",
  "config": {"ocr_mode": "auto", "max_pages": 10, "timeout_seconds": 180}
}
```

- `processor_version` 对 PDF 省略时取 `2.150.0`；空请求 `{}` 仍选择 `input-manifest` 版本 `1`。配置按处理器严格检查；布尔值不能冒充整数，未知配置/不匹配版本拒绝。
- OCR 模式：`off` 只取原生文本；`auto` 按位图区域调用固定 `lang=["ch"]` 的 RapidOCR 配置；`force` 对整页 OCR。已测中英文样本，不宣称任意多语种或多模型联合识别。记录实际推理调用次数、生成文本单元数及方向观察，不把开关开启当作已执行的证据。
- 规则 `m3-pdf-1`，模型名 `docling-cpu-bundle`。运行固定 bundle 的 SHA-256；bundle 包含模型仓库 revision、许可、文件摘要及实际依赖版本。当前环境不匹配旧身份则失败，不能换模型后覆盖旧运行。同键指纹包含模型身份，身份变化须新键创建新运行。
- PDF 原件可以仍处于 Catalog 的 quarantined 状态，供内部加工；原件发布/许可规则不放宽。仅显示名 `.pdf` 可选择此处理器，真实内容仍由解析器验证；假扩展名无法代替合法 PDF。
- 每次成功产出 `docling-document.json`（完整原生结构含表格/单元格）、`document.md`、`source-map.json`、`document-quality.json`。产物关联固定输入版本；来源图按原生 ref 给出本文件内 1 起始页码、左上原点 PDF 点坐标、页尺寸及字符区间，原生坐标也保留在结构产物中。
- `succeeded` 仅表示完整提取与产物登记；质量始终 `semantic_status=needs_review`，数字/单位、顺序、行列及跨页关系需要人工对照。竖向长文本框或 OCR 方向变化产生 `orientation_review`，保存相关 ref；这是保守提示，不是已验证的通用旋转分类器。已知旋转样本存在表格转置和双栏顺序偏差，保留结果供核对，不自动转正或发布。
- 部分成功/错误、空正文、损坏/加密输入明确失败且无登记产物；已写但未登记的对象回收仍属既有未实现项。未支持密码输入、跨页表格自动合并或通用事实校验。

## 环境与预算

API 环境保持轻量。`backend/document-runtime` 有独立依赖清单、锁和 E 盘 `.venv`，锁定 Docling slim `2.150.0` 与 CPU PyTorch 来源；运行只使用预先校验的本地模型。默认 docling-parse 在本机中文路径访问资源失败，改用 Docling 官方 PDFium 后端，原始失败证据保留。

模型 `E:/Codex存储/KEICurator-data/models/docling`；模型包 13 文件、416,198,114 字节，bundle SHA-256 `5fe8ecba83b8414aafd965cc5480d0dd981e53735fbd84f53b58a19754967e60`。布局 Heron、TableFormer accurate、RapidOCR 的许可与固定 revision 见调研及 bundle。只在显式 `documents.ps1 sync/prepare` 时联网安装或取模型/字体；转换关闭远端服务、外部插件和 Python 网络连接，全部缓存、工作目录及产物留 E 盘，解析子进程不继承数据库变量。

| 预算 | 当前限制 |
|---|---|
| 输入 | 沿用 10 MiB |
| 页数 | 请求默认 10，允许 1～20，超出拒绝，不静默截页 |
| 页面 | 宽高至多 14,400 PDF 点；按 OCR 3 倍渲染估算至多 40,000,000 像素/页 |
| 时间 | 默认 180 秒，允许 1～300；父进程硬监督，包含子进程启动和加载 |
| CPU / 内存 | 2 推理线程；Windows Job 对整个解析进程树施加 8 GiB 提交内存预算，记录峰值；不是容量保证 |
| 输出 / 诊断 | 登记产物合计至多 16 MiB；诊断日志至多 1 MiB（轮询检查） |

Windows 子进程暂停创建，加入 Job 后才恢复；父进程退出、超时或异常时终止整树并等待退出后清理。其它操作系统的内存硬限制不在本机通过范围。

## 样本与自检/独立测试矩阵

原创中英数字 PDF（两页、双栏、3×3 表格）、扫描、数字/扫描混合、90°旋转、空白、加密、损坏样本由确定性脚本生成，真值与 SHA-256 保存在 E 盘样本目录。字体固定 Google Noto Sans SC 与 OFL 许可；不把合成小样本外推行业准确率。

外部取官方 DocLayNet-v1.2 test 第 0 行的一页 PDF，67,924 字节、CDLA-Permissive-1.0，固定 revision `0daf93102e2efce76c3e11a274a5e0d0969391d3`。PDF SHA-256 `15af12a9aff54722c410776d2c590d415cdd36cf0d0d04b18eb11d459e764d53`。只核对三个选定文字/数字片段及位置，坐标真值由 1025×1025 左上 xywh 转为 PDF 点；本地 PDF 第 1 页、原文档第 9 页、纸面页脚 8 分开记录。来源与许可保存在 `E:/Codex存储/KEICurator-data/samples/m3-2/external/manifest.json`，不是全页或全数据集准确率评估。

| 验收面 | 必须实际核对 |
|---|---|
| 数字/扫描 | 中英文、关键数字/单位、原生 3×3 单元格逐项真值、两页顺序、页/块坐标；数字 off 不运行 OCR，扫描 auto 实际运行 |
| 按需/旋转 | 混合文档只在扫描页产生 OCR 单元；force 实际执行；旋转偏差明确 needs_review 与位置提示，不能记语义通过 |
| 外部样本 | 固定附件/许可/hash、三选定片段及匹配块位置，区分页码和坐标系 |
| 错误/预算 | 空白、坏/加密、扫描 off、页数超限、真实超时、模型/依赖不匹配、部分失败、输出上限；无成功登记、旧结果保留 |
| 进程监督 | 禁数据库变量、E 盘环境、暂停后入 Job、超时整树退出并清理、实际较小 Job 内存预算拒绝分配，不靠模拟异常冒称硬限制 |
| 真实纵向 | HTTP 只入队→测试 PostgreSQL→新 CLI→真实 Docling→四产物 CAS/摘要/血缘；失败新运行不影响旧成功、原件不变且下载门禁仍阻断、发布事件不增 |
| 回归 | 后端既有及新增测试、Ruff/format/mypy；OpenAPI 全对象与生成类型、前端 lint/unit/type/build |

浏览器本步不新增流程；没有浏览器/DSH 通过声明。独立测试使用 `kei_curator_test`，避免同时占用同库。自检完成后固定含 M3.1 未提交实现的累计候选，并单列相对 M3.1 的增量；保留代码不提交，交实际独立测试及 GPT 报告复核，通过前停止 M3.3。
