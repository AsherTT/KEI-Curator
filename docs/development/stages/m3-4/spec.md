# M3.4：矩形检测标注包与图片检查

日期2026-11-13。状态`accepted`，已完成开发者自检、用户指定DS独立测试及[GPT报告复核](codex-final-audit.md)，开发者GPT（Codex）。前置[M3.3报告复核](../m3-3/codex-final-audit.md)通过，用户已授权继续。按[M3范围](../m3/spec.md)本步已通过独立测试及GPT复核，可进入M3.5；原报告保留GLM署名，执行身份差异与证据局限见最终复核。

## 用户价值和范围

读取固定ZIP内的图片及COCO/YOLO矩形检测标注，保留原件、原标签/类别/split、来源文件和定位；指出引用、格式、尺寸、类别、坐标及跨split重复问题。检查完成与质量通过分开，不能把“处理成功”当可训练、事实正确或已发布。

本步不训练/推理、不访问数据集下载指令或外部路径、不接Roboflow持续连接器、不变更图片/框/类别/split、不生成新的COCO/YOLO训练导出、不新增页面/人工确认/派生下载和发布。分割、多边形、关键点、crowd及其它不支持语义必须保留原证据并明确阻断，不静默降为普通矩形。

先核查活跃GitHub项目。Supervision0.31.7的读取接口会重建类别映射、接受额外YOLO行类型或把缺标签转空目标，且引入较重依赖；这些不能代替本步保真门禁。采用成熟Pillow13.0.0解码图片、PyYAML6.0.3读取受限声明，少量JSON/文本检查留在项目内。稳定版本/许可/接口见[本步调研](../../../research/annotation-runtime-2026-11-13.md)，实际验证见[自检](self-check.md)和[交接单](handoff.md)；不安装Supervision或另一套数据集治理服务。

## 请求、身份与输入

处理器`detection-package@1`，规则`m3-detection-1`，无模型。使用独立`backend/annotation-runtime`和锁定依赖清单；服务端将`runtime_sha256`写入已存配置/指纹，客户端不可指定。环境变化需新运行，不覆盖旧身份；沿用队列、CLI、CAS、尝试/重试/恢复和输入10MiB上限。

严格配置：`format`为coco/yolo；`max_images`默认/上限500，`max_annotations`默认/上限50,000，`timeout_seconds`默认60上限120。COCO必须声明`coco_splits`，映射原split名到`{annotations: ZIP内JSON路径, images: ZIP内图片目录}`；最多10组，目录可为`.`。YOLO必须声明`yolo_yaml`的ZIP内路径，不允许混用另一格式的配置。不给COCO猜测train或重命名valid/val。

YOLO读取YAML声明的train/val/test目录及names/nc，按images→labels对应目录查同名txt；本步支持目录声明，列表文件、下载脚本、远程路径等明确不支持。路径相对YAML和可选内部path解析，只接受最终在包内的目标；任何本机绝对路径、URL或逃出包根的路径均拒绝。类别名列表或连续0起整数映射原样保留，nc若存在须一致。所有YAML原文及未解释字段仍保留；anchor、alias、merge在构造对象前拒绝，限制token/node和大小，safe_load不能独自保证预算。

## 保留与检查

输出`detection-dataset.json`与`annotation-quality.json`，嵌入输入摘要/包内清单、原始标注文件UTF8原文及sha、原类别/图片/标注数据、split及来源文件/JSON pointer/文本行号。有效矩形另给像素xyxy，不舍入/裁边或覆盖原数值；无效项保持原始记录、normalized为空并附问题位置。

| 方面 | 约定 |
|---|---|
| COCO | images/categories/annotations保留全部字段；ID须严格整数且唯一，类别ID不重编号；file_name相对声明图片目录；宽高与实际解码一致；image/category引用必须存在；bbox为有限数值[x,y,w,h]，正宽高且完整位于图像内；area若存在须有限非负，不强称等于矩形面积 |
| YOLO | 标签每行严格5项class/cx/cy/w/h，class为0起类别整数，坐标有限且归一化，宽高正、框边界在图内；额外字段、分割/姿态行不静默忽略；保留原行与行号，不裁剪/随机重划分 |
| 负样本 | COCO无annotations的已列图片是明确空目标；YOLO空txt为明确负样本。官方YOLO允许缺txt，但KEI将缺txt记negative_unconfirmed并阻断质量，避免把资料缺失当已知负样本；说明这是本地更严格证据策略 |
| 图片 | 单帧PNG/JPEG，复用本机容器门禁、完整解码及20MP单图上限；保留字节SHA、实际尺寸、统一RGBA像素SHA（包含alpha）、EXIF方向；非默认方向提示人工核对，不偷偷旋转图片或框 |
| 重复 | 不同split的字节SHA相同或尺寸/RGBA像素SHA相同，明确重复问题；重编码/相似候选用64位dHash距离≤4，此为本地待校准候选阈值，仅提示needs_review，不称已证明同图或标签泄漏；比较至多500图，候选对至多1000，对截断有明确提示 |
| 未引用文件 | 包内清单保留所有文件，未引用图片/孤立标签明确问题；不补造空标签，不把合法负样本当丢失 |

结构可读但标注/引用/图片失败时，完成检查并登记两份报告，运行状态可为succeeded；`validation_status=failed`、硬错误及位置同时存在。没有硬错误时为passed；`semantic_status`始终needs_review、`release_eligible=false`。M3.5必须按质量而非运行成功决定后续交付。包损坏、安全/资源超限、声明无法解析等无法可靠检查时尝试failed，不登记部分产物。

## 安全、预算与JPEG待办

ZIP最多1000成员、总展开64MiB、单成员32MiB；拒绝重复/大小写冲突/异常路径/加密/符号链接，不解压到成员指定路径。JSON拒绝重复key、NaN/Infinity和超深嵌套；YAML最多1MiB且10,000节点/token级限制。所有引用只读ZIP内部，不访问网络/本机目标。图片累计解码像素不超过100MP，图片/标注计数含无效项；产物合计64MiB，问题记录/候选数有预算并明确截断，不把部分检查称passed。复用既有E盘环境、进程树8GiB预算/超时/诊断与清理，不改已验收Docling/XLSX锁或模型身份。

M3-Q1继续保守隔离段间junk/扫描外FF00，不因为Pillow能容错就放行；明确`image.jpeg_structure`与实际`image.decode`失败，保留原件。新导入图片使用新规则`m3-image-1`；文本/CSV仍m1-basic-4，已存报告与同键重试不改写。PNG、正常/渐进/重启JPEG及标准Exif缩略图回归必须通过，不新增重编码或隐式修复。

## 验收矩阵

原创同图COCO/YOLO真值对照、非连续COCO类别ID、明确负样本、多split、原标签/类别/框位置及原始字节逐项核对。构造缺图/缺标签/未知类别、非有限/越界/负面积/重复ID/重复JSON键、非法YAML、未知类型字段、不支持标注、跨split同字节/无损重编码/有损相似候选、损坏图片/方向/JPEG容错等。外部小样本仅在许可/来源/固定附件确认后采用，无法拿到授权附件如实记录，不请求密钥或虚构实测。

实际HTTP入队→测试PostgreSQL→新CLI→真实库/本地规则→两产物CAS、固定身份/配置、硬质量失败与执行失败区别、失败重试/旧成功/原件/发布事件不变。真实安全预算拒绝、超时及清理、环境漂移、产物缺失，后端全量、前端契约/类型/构建及受影响图片门禁回归分别留证据。无新页面不冒称浏览器/DSH；未覆盖的样本或生产规模单列。完成自检后设awaiting_glm并停下，不自动提交或推进M3.5。
