# M3.4 COCO/YOLO矩形标注前置来源核查

日期：2026-11-13。执行者：GPT（Codex）研究子代理；使用本地 research 技能的一手来源流程。仅研究和下载明确授权的极小外部样本；未安装依赖、运行数据库或修改产品实现。先读项目协作入口、当前状态、M3 Spec、既有底座调研及 M1 JPEG 裁定，再核查 GitHub。研究时，M3.3 的独立测试报告由主代理另行复核。本文件不构成 M3.4 实测或独立验收。

状态补记：M3.3 已通过[独立测试报告的 GPT 最终复核](../development/stages/m3-3/codex-final-audit.md)，当前 [M3.4](../development/stages/m3-4/spec.md) 正在开发；本记录仅说明前置研究与样本来源，不表示 M3.4 已完成自检或独立验收。

## 选型结论

采用独立 annotation-runtime 的 **Pillow 13.0.0 + PyYAML 6.0.3**，再用少量本地规则严格读取 JSON/YOLO 文本，是当前范围的合理最小实现。Supervision 是成熟、活跃的格式工具，但其目标是生成统一 Detections，而非保全原文件语义及决定 KEI 质量门禁；不直接将 reader 成功视为检查通过，也无需为了用候选库而安装其全部运行依赖。依据见下表及 reader 核查。

| 候选 | 已核实事实及来源 | 本步判断 |
|---|---|---|
| Supervision | [GitHub](https://github.com/roboflow/supervision)约51.6k Star、MIT；[0.31.7 正式发布](https://github.com/roboflow/supervision/releases/tag/0.31.7)于2026-11-11，含真实 mAP、关键点输入和COCO导出修复。与PyPI最新稳定版一致。 | 成熟对照候选，不作为保真门禁。最近提交/发布不是单纯文档维护。 |
| Pillow | [GitHub](https://github.com/python-pillow/Pillow)约14k Star；[13.0.0](https://github.com/python-pillow/Pillow/releases/tag/13.0.0)于2026-10-16发布，含图像处理及依赖修复；[许可](https://github.com/python-pillow/Pillow/blob/13.0.0/LICENSE)为MIT-CMU，不能写成普通MIT。 | 复用成熟解码器；平台仍负责容器/帧数/预算策略。 |
| PyYAML | [GitHub](https://github.com/yaml/pyyaml)约3k Star、[MIT](https://github.com/yaml/pyyaml/blob/6.0.3/LICENSE)；[6.0.3](https://github.com/yaml/pyyaml/releases/tag/6.0.3)于2025-09-25发布，支持Python3.14/free-threading。主分支[2026-06-17合并#937](https://github.com/yaml/pyyaml/pull/937)处理merge alias指数展开；[2026-10-07的f5e4504](https://github.com/yaml/pyyaml/commit/f5e4504a92f169f65350a1047dccb23bc97028be)是Python3.15 CI更新。 | 仍有维护，但稳定版较旧且早于上述merge修复。须在构造前拒绝alias/anchor/merge，不把safe_load等同于资源安全。 |

Star为查询时网页约数，GitHub匿名API本轮实际返回限流，未编造精确API数值。主分支维护和已发布稳定能力分开记录，不建议直接采用开发分支。

### Python3.12与实际依赖

已直接读取官方PyPI JSON及固定tag元数据；没有安装或声称完整解析依赖链已在本机运行。来源：[Supervision元数据](https://pypi.org/pypi/supervision/0.31.7/json)、[固定pyproject](https://github.com/roboflow/supervision/blob/0.31.7/pyproject.toml)、[Pillow元数据](https://pypi.org/pypi/Pillow/13.0.0/json)、[PyYAML元数据](https://pypi.org/pypi/PyYAML/6.0.3/json)。

- Supervision要求Python>=3.10，提供py3-none-any wheel；默认依赖为av>=14.2、defusedxml>=0.7.1、matplotlib>=3.6、numpy>=1.21.2、Pillow>=9.4、pydeprecate>=0.9,<0.15、PyYAML>=5.3、requests>=2.26、scipy>=1.10、tqdm>=4.62.3。Python3.12符合包声明，但其二进制传递依赖仍须另行解析/实测；不再照旧资料声称必须有opencv-python。
- Pillow13.0.0要求Python>=3.11；PyYAML6.0.3要求Python>=3.8，两者均有 **cp312-cp312-win_amd64** wheel；默认无额外Python运行依赖，Pillow extras另算。二进制wheel内含的本地库与许可不能误写成“完全没有底层依赖”。
- Pillow wheel SHA-256：`ff3fe9eb621fbb9db4c4be33ab946f6bac5f98ab50ca8d3260503653656c961b`。
- PyYAML wheel SHA-256：`5fcd34e47f6e0b794d17de1b4ff496c00986e1c83f7ab2fb8fcfe9616ff7477b`。

## 为什么仍须自己守住输入规则

以下为对 **Supervision 0.31.7 固定源码**的静态核查，没有安装该库后伪称运行测试：[COCO reader](https://github.com/roboflow/supervision/blob/0.31.7/src/supervision/dataset/formats/coco.py)、[YOLO reader](https://github.com/roboflow/supervision/blob/0.31.7/src/supervision/dataset/formats/yolo.py)、[文件读取](https://github.com/roboflow/supervision/blob/0.31.7/src/supervision/utils/file.py)、[尺寸/类别工具](https://github.com/roboflow/supervision/blob/0.31.7/src/supervision/dataset/utils.py)。

1. COCO以类别名建映射，按原ID排序后重映射为内部0起ID；导出重新生成ID。输入annotation ID、所有image/category元数据和未知自定义字段并非统一Detections的完整保全模型。类别同名也不能依赖这种映射保持不同原ID。
2. 0.31.7已能保留部分raw segmentation，不能笼统声称所有分割都会丢失；但load_coco_annotations遇非空segmentation会自动解码mask。polygon栅格化与float32坐标不能代替原始数值证据。YOLO的kpt_shape路径明确会丢弃关键点，只留前五项矩形。
3. YOLO reader接受6项矩形行，矩形解析只取前五项；更多项可按polygon读入。缺txt直接生成空Detections。它们都不满足本步“额外语义明确报告、缺失不冒称负样本”的策略。
4. COCO已有resolve/包围目录和重复规范路径检查，这是应认可的防护；但reader只按images遍历annotation分组，孤立image_id记录可能不进入返回结果，且不提供ZIP成员/解压/总像素等KEI预算。YOLO尺寸工具会按EXIF四分之一转向交换宽高。
5. 两个reader的矩形读取路径中未见对坐标越界自动clamp；不能据此误称已完整验证边界。COCO extent检查明确接受零宽高，本步正宽高策略仍须自行守住。JSON使用普通json.load，YAML使用safe_load，均未提供本项目所需的重复键拒绝/数量预算。

Ultralytics官方高层读取器也不适合直接当保全检查器：[data/utils.py](https://github.com/ultralytics/ultralytics/blob/main/ultralytics/data/utils.py)存在JPEG重新编码修复、标签1%容差及去重、自动下载/执行download代码路径。本步只依据其官方格式说明，自行按受限本地声明读取，不执行上游配置指令。

## 官方格式与KEI额外策略要分清

[COCO官方格式源码](https://github.com/cocodataset/cocodataset.github.io/blob/master/dataset/format-data.htm)定义bbox为左上原点、0起像素坐标的`[x,y,width,height]`；ID为整数，类别映射来自categories。没有要求自定义COCO类别ID必须连续或重新变成YOLO编号。官方原始COCO类别ID本身存在空缺，见[官方API](https://github.com/cocodataset/cocoapi/blob/master/PythonAPI/pycocotools/coco.py)。

- 保留images/categories/annotations所有原字段、原JSON全文与hash；标准矩形只作为额外派生表示，不覆盖原bbox或原类别。ID检查须排除Python中bool被当int的情况，重复ID/未知引用需明确失败。
- area可能反映分割面积，不能一律要求等于bbox的w*h。iscrowd和segmentation、keypoints、skeleton等有独立含义；不支持时保留证据并阻断，不能删字段后当普通检测通过。
- [Ultralytics检测格式](https://docs.ultralytics.com/datasets/detect/)规定每目标一行`class cx cy w h`，坐标按图宽/高归一化到0..1，类别0起；names映射的顺序与数值必须保全。只检查四个数字各自0..1还不够，本地须另查矩形边界与正面积；不做裁剪。
- **官方YOLO允许负样本没有txt**；因此KEI的“空txt明确negative，缺txt记negative_unconfirmed并阻断”是更严格的本地证据策略，不是官方格式判错。COCO已列图片无annotation是可表达的空目标。
- train/val/test、path及download是官方配置能力的一部分，KEI当前仅支持包内目录是有意收窄。raw YAML保留，但网络、绝对路径、逃逸、外部列表/脚本明确不执行；不能自动把valid改为val或随机重划分split。

## JSON、YAML、ZIP和资源边界

[Python JSON文档](https://docs.python.org/3.12/library/json.html)说明默认接受NaN/Infinity、同名键后值覆盖前值，并建议限制不可信输入大小。应使用object_pairs_hook拒绝重复键、parse_constant拒绝非标准常量；进一步检查有限数值（`1e999`也可能变Infinity）、严格类型、深度/记录数和文件字节预算，输出使用allow_nan=False。普通json.loads成功不代表本步schema合法。

[PyYAML文档](https://pyyaml.org/wiki/PyYAMLDocumentation)的safe_load只允许安全类型，不保证重复键、alias、merge和资源预算符合本项目。[6.0.3 constructor](https://github.com/yaml/pyyaml/blob/6.0.3/lib/yaml/constructor.py)的mapping赋值可覆盖重复键，[composer](https://github.com/yaml/pyyaml/blob/6.0.3/lib/yaml/composer.py)支持alias。结合[#937](https://github.com/yaml/pyyaml/pull/937)，alias/anchor/merge必须在构造/flatten前拒绝；之后再拒绝已展开对象已经太晚。限制输入字节、token/node、嵌套及执行时间，并拒绝names中自动推断出的bool/日期/非字符串等类型。merge key `<<`单独拒绝，不能只禁alias。

[Python ZIP文档](https://docs.python.org/3.12/library/zipfile.html)明确不可信档案需先检查，解压可能耗尽磁盘。KEI本地应枚举成员并检查压缩/展开字节、成员数、重复及大小写冲突、NUL/反斜线/绝对路径/盘符/UNC/`..`等异常、加密、symlink、压缩方法和实际读取长度/CRC；逐成员受限读取，不把成员名交给extractall写任意位置。预算错误或声明无法解析时不登记部分成功产物；可检查但业务质量失败时报告必须明确failed和定位，不发布。

本步数量/字节/像素/进程预算来自本地产品边界及后续实测，并非官方格式提供的生产容量保证。

## 跨split重复与JPEG M3-Q1

[Pillow Image API](https://pillow.readthedocs.io/en/stable/reference/Image.html)提供解码、颜色转换及像素字节；[ImageOps](https://pillow.readthedocs.io/en/stable/reference/ImageOps.html)说明EXIF转置会改变图片方向。推论与实现建议：先保留字节SHA，再以明确尺寸/模式/方向策略计算规范解码像素SHA。无损重编码可能字节不同、像素相同；有损JPEG重编码通常改变像素，所以精确像素SHA不能覆盖所有重编码。

[ImageHash一手说明](https://github.com/JohannesBuchner/imagehash)区分颜色/结构感知hash及Hamming距离。小型dHash可用于候选定位，不需因此增加另一套运行依赖；`64位距离<=4`属于本地暂定阈值，必须用正/负对校准，不能声称官方通用阈值或同图证明。均色图/低纹理等可碰撞。EXIF、ICC和alpha也影响“同图”的含义，纯RGB会丢alpha，建议规范RGBA或额外核对alpha。候选只报告needs_review，原split不改。

已读[现有图片门禁](../../backend/src/kei/processing/quality.py)及[M1最终裁定](../development/stages/m1/codex-retest-05-audit.md)。M3-Q1是已知P3诊断/兼容问题，不是未修多图逃逸。继续严格拒绝段间junk和扫描外FF00；将结构不符合平台门禁与真正Pillow解码失败分别解释。不得重新编码、截断、放宽原件或改写历史规则报告。标准Exif缩略图内的SOI/EOI、普通/渐进/重启JPEG继续按原门禁回归，不用子串计数判多图。

## 外部轻量样本：已取得可复用同源证据

最初候选[Roboflow aerial-cows v2](https://universe.roboflow.com/roboflow-100/aerial-cows/dataset/2)标CC-BY4.0，但[RF100官方获取方式](https://github.com/roboflow/roboflow-100-benchmark)需要API key；本轮未找到无需key的固定少量原图+原标注直链，未申请密钥或启用连接器。[DocLayNet GitHub assets](https://github.com/DS4SD/DocLayNet/tree/main/assets)的示例PNG实际是700x906的标注界面截图，**不能匹配**README里1025x1025的COCO坐标，已排除。`cocoapi/results/fakebbox*`是预测示例而非真值；COCO8也不能仅凭代码AGPL替代每图版权，未用它补位。

最终复用既有M3.2已核实的官方[DocLayNet-v1.2固定数据卡](https://huggingface.co/datasets/docling-project/DocLayNet-v1.2/blob/0daf93102e2efce76c3e11a274a5e0d0969391d3/README.md)和[CDLA-Permissive-1.0许可](https://github.com/DS4SD/DocLayNet/blob/66947398f04d050fed84e89e5509828f2ee17ecf/LICENSE)，本轮只请求test中row0/row1及各自官方预览图，共约0.55MB本地文件；未下载整包。GET rows API无key返回200，响应x-revision均核对为`0daf93102e2efce76c3e11a274a5e0d0969391d3`，不把跟随main的URL误称固定数据。

- 本地目录：`E:/Codex存储/KEICurator-data/samples/m3-4/external/`；`source-manifest.json`固定来源URL、revision、许可、全部附件hash；原响应、响应头、两份README和许可全文均保留。
- [row0接口](https://datasets-server.huggingface.co/rows?dataset=docling-project%2FDocLayNet-v1.2&config=default&split=test&offset=0&length=1)：image_id=1、8个bbox；第2个bbox的y为`-0.4906348977078778`，是可用真实越界负向，不能clamp后当原真值。
- [row1接口](https://datasets-server.huggingface.co/rows?dataset=docling-project%2FDocLayNet-v1.2&config=default&split=test&offset=1&length=1)：image_id=2、10个bbox均在界内；原文档`OTC_NSANY_2004.pdf`第83页、page_hash=`2b49edc9d0a47e4efaaeabf907a8b8b84b747c295dd10a639e2b5265ac258cf5`。解码及查看确认1025x1025无标注叠层，印刷页码82不等同原文档页序83。
- 图片均为官方HF缓存返回的**预览JPEG**原样字节，1025x1025/RGB/EXIF方向1，Pillow verify+load已完成；不是原ZIP的逐字节PNG，未本地转码。row0图片SHA为`d3bd3f4c294df0fb4e935131eea95f74098dffa3858ad1b585d64cdbccb972e7`；row1为`5656ecefa76a77fd4c3c79f9e404d09a2f5578fb24c6433a88228dcefab2d7d0`。
- v1.2官方数据卡明确放弃COCO容器，但保留真实bbox/category_id/segmentation/area。后续COCO/YOLO只能称“从固定官方row显式派生的bbox-only测试输入”，保留原row/segmentation反例和映射，不冒称上游COCO/YOLO双导出。真值检查仅能证明与所选row一致，不证明全数据集标注准确或所有视觉类别正确。
- `source-inspection.json`记录实际开发侧来源检查。`source-manifest.json` SHA：`a56005ceccdedac2319b6494be3bf15000c24e36430de9dc1975336268cced6d`。正式样本派生及M3.4执行证据交后续fixtures/验收链路负责。

结论支持当前[M3.4 Spec](../development/stages/m3-4/spec.md)的最小设计：原始COCO/YOLO证据+额外矩形表示，类别/split原样保全；未知、不支持、失败及未评估清楚表达，全部保持`release_eligible=false`。本文件中的来源检查不替代实际实现、自检或GLM独立测试。
