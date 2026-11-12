# M1 候选 05 复测双轴代码审查报告（Deepseek）

> 依据 [.agents/skills/code-review/SKILL.md](../../../../.agents/skills/code-review/SKILL.md)。Standards 与 Spec 两轴分别报告，未合并或重排。
>
> **执行角色**：Deepseek（GLM 限额期间经用户授权接手独立验收）。**实际模型**：`workbuddy/deepseek-v4.1-flash`。
> **审查对象**：**增量** candidate-04 → candidate-05（12 文件 +259/−71，其中实现/测试 5 文件）。不重审已由前轮处理且未变更的内容；此前 S1–S7、X2–X6 已由 GPT 逐条裁定（见 CODEX_RETEST_04_AUDIT.md），除新引入问题外不重提。

## 范围与前置核验

- HEAD `522624d`；被测为未提交工作区，冻结 candidate-05（62 文件，清单 62/62 一致，测前/测后各核对一次）。
- 增量 diff：`git diff --no-index -- <candidate-04> <candidate-05>`，退出码 1（预期）；证据 `evidence\deepseek-retest-05\review-diff-c04-to-c05.patch`（59,040 字节）。
- 实现变更：`quality.py` 新增 `_jpeg_has_trailing_data`（JPEG 段边界遍历，首个外层 EOI 须在文件末尾）；`contracts/catalog.py` → `m1-basic-4`；三个测试文件 +95 行。
- 两轴由两个并行独立子代理执行，主审查对每条 finding 复核（含独立构造样本与 HTTP 实测）。

## Standards

状态：完成。**本轮未引入新的 Standards 硬性违规；11 条（合并同类后 8 条）全部判断项，最严重 P3。**

| # | 严重性 | 类型 | 位置 | smell／出处 | 发现与判断 |
|---|---|---|---|---|---|
| 1 | P3 | 判断项 | quality.py `_jpeg_has_trailing_data` | Mysterious Name | 名为"是否有尾随数据"，实兼容器边界遍历+结构校验（5 处 raise）。与 `_png_has_animation` 同构，属 S1 已裁定类（部分采纳、延后）。 |
| 2 | P3 | 判断项 | quality.py | Duplicated Code（双扫描器） | 子代理**判断不宜统一**：PNG 是长度+CRC，JPEG 是标记+FF00+RST+扫描态，抽公共结构只能得到双回调的伪通用器，违反 AGENTS.md 第 5 条最小实现。主审查同意，记录为设计判断而非缺陷。 |
| 3 | P3 | 判断项 | quality.py `in_scan = marker == 0xDA or (in_scan and marker == 0xDC)` | Repeated Switches／隐秘状态转移 | 自引用赋值，读者须推演"进入/维持/退出"。上方注释已部分补偿；改显式 if/elif 可选。 |
| 4 | P3 | 判断项 | quality.py `if marker == 0xD8 ... raise("JPEG 数据段损坏。")` | 诊断精度 | D8 分支语义是"第二个外层 SOI"，却与长度截断共用消息且无注释，排障信息不精确；对外仍统一为 `image.decode`，与 S2 裁定一致。 |
| 5 | P3 | 判断项 | quality.py 标记常量 | Primitive Obsession | `0x00/0x01/0xD0–0xD7/0xD8/0xD9/0xDA/0xDC` 与 `position = 2` 无命名常量；属 S4 同类，GPT 已驳回引入类型，仅建议补注释。 |
| 6 | P3 | 判断项（**已驳回，不重提**） | quality.py 早退分支 | 报告形状 | JPEG 早退仅 `file.nonempty`+`image.frames`，与 PNG 路径同形，属 S3 同一事项（checks 可变列表、提前结束合理），本轮未新引入。 |
| 7 | P3 | 判断项 | test_quality.py:154/166/176/195、test_catalog.py | Duplicated Code | `mpo_bytes` 已入 conftest，但仍有 4 处内联"新建 JPEG 字节"，test_catalog 另有本地 `image_bytes`；属 S5 延后项范围扩大，非新问题。 |
| 8 | P3 | 判断项 | conftest `mpo_bytes(damaged: bool)` | Mysterious（参数名） | 参数名含糊（实际只损坏 MPF 签名）；helper 内硬 `assert b"MPF\0" in content` 而非 skip。并入第 7 条。 |
| 9 | — | 正向确认 | 新增用例 | — | 只断言公开 `report.passed` 与 `QualityCheck.code`，未触私有实现；坏段长度用例未强制断言具体原因（符合 S7）。 |
| 10 | — | 正向确认 | contracts + 全量文档 | — | `rule_version → m1-basic-4` 单点定义；README/SPEC/CURRENT_STATE/HANDOFF 全部同步；源码与迁移无残留 `m1-basic-3`。 |
| 11 | P3 | 判断项 | CURRENT_STATE | 可追溯性 | 删去"更新时间"、正文以"DS"缩写替代 Deepseek。无明文排版规范，非硬违规，供 GPT 取舍。 |

## Spec

状态：完成。**6 条全部 P3；0 项 P0/P1/P2。X1 确已修复；本轮满足 Spec 增量验收，可判 M1 增量通过。**

| # | 严重性 | 类型 | Spec 原句 | 位置 | 发现与影响 |
|---|---|---|---|---|---|
| **1** | **P3（主审查独立复现确认）** | **实现错误（原因不实）** | SPEC.md:27「支持可由 Pillow 完整解码的基线、渐进式及带重启标记的静态 JPEG」；SPEC.md:29「无效文件…提供检查原因」 | quality.py:201-202（非 FF 字节即 raise）、:210-211（扫描外 FF00 即 raise） | **主审查实测**：段间插 `0x00`、扫描外插 `FF00` 的两份基线 JPEG，Pillow `load()` **均成功**（Pillow `_open` 明确把 `i in {0,0xFFFF}` 视为 "padded marker or junk"、`FF00` 视为 "Skip extraneous data"），但产品判 `quarantined` 且归因 `image.decode: 图片无法安全完整解码`；HTTP 实测 201 → quarantined（证据 `ds5-padding-finding.json`、`spec-probe-padding.py`）。SPEC:27 只追认**尾部**严格性，段间/扫描外严格性无任何 spec 行追认。属"原因不实"而非"隔离错误"——隔离本身保守无害，但对外解释与事实不符。**建议二选一**：①按 Pillow 语义放宽段间/扫描外填充；②在 SPEC 正式追认该严格性，并改用独立 check code（如 `jpeg.padding`）而非 `image.decode`。 |
| 2 | P3 | 需注意（正确） | — | `in_scan` 状态机 | 子代理实测 526B 渐进样本 SOS↔DHT 交替 5 轮、重启样本 3 个 RST、基线 4 处 FF00，均 `trailing=False`；扫描内真实 `FF C4` 仅可能出自非法流，**主审查独立复现**：实现 raise「数据段不完整」、Pillow 同时报 `broken data stream`，同向拒收，无放行风险。DNL(FFDC) 分支无自动化样本，但 SPEC 未列为交付项。 |
| 3 | P3 | 需注意 | — | D8／缩略图边界 | 拼接双图在首个 EOI 先 return True，走不到 D8；段内 SOI/EOI 按段长跳过正是 Exif 缩略图语义。子代理另构造"APP1/APP2 吞掉两图"样本：扫描器返回 False，但 Pillow 因找不到 SOS 拒收——**第二道门禁兜住**，不变量成立，但依赖 Pillow 兜底而非扫描器自身保证。 |
| 4 | P3 | 部分实现（覆盖差集） | HANDOFF:33 七拒四放 | test_quality.py、test_catalog.py | 七拒均有自动化或 HTTP 证据；四放中普通/渐进/重启有 4 组参数化单测，Exif IFD1 有单测+真实 1338B 两 SOI 样本，注释标记有 COM 单测；**ICC(APP2) 段内同名标记仅 HTTP 级**（单测用 COM+APP1 代理）；缺尾部 `\xff\xff` 单元用例。不构成缺陷。 |
| 5 | P3 | 需注意（正确） | SPEC.md:27「旧版本保留原检查报告和规则编号」 | modules/catalog.py:159/184-217/193-196；contracts/catalog.py:88 | 唯一注入点是默认值；读路径 `model_validate` 读回存储 JSON，新建时才计算，同键直接返回 existing。**主审查实测**：旧规则 1/2/3 原 key 重试返回**原 ID、原 rule_version、原状态**（撤回的仍 withdrawn）。残留：历史 JSON 若缺字段会套用默认 4，现存 92 条均含字段（X4 已裁定）。 |
| 6 | P3 | 范围蔓延（可接受） | SPEC.md:27 | SPEC.md | SPEC:27 为开发者本轮新增条款，属"实现驱动 spec"，内容与 HANDOFF:20/33 一致、方向可接受；问题只是**追认范围小于代码实际严格范围**（见第 1 项）。另 SPEC:26「能完整解码」与 :27 并列，建议加「另需满足下述容器边界」，避免被读成充分条件。 |

**X1 独立复核（主审查）**：样本 1395B、sha `de560700…9411`、首外层 EOI@749、第二 SOI@751；c05 下 `_jpeg_has_trailing_data=True`、`inspect_content` → `quarantined`/`m1-basic-4`/`image.frames` 失败、发布/下载 409。同文件在 c04 视角为 `format=JPEG, n_frames=1`——正是逃逸点。**X1 确已修复。**

**正向确认**：完整 MPO/拼接双图/第二 EOI/尾部空白/尾部零字节/缺 EOI/坏段长度 7 类坏样本全部拒收；普通/Exif/ICC-注释/渐进式/重启/灰度/CMYK 7 类合法样本全部 ready→published→下载字节哈希一致；**含真实 IFD1 缩略图的 JPEG（文件内 2 个 SOI）正确放行**，证明按段长跳过元数据而非按 SOI 计数；PNG 侧全部回归通过；坏批次 6 次不替换旧发布；131073 字符中英 CSV 通过；旧规则零改写。

## 分轴结论与交接

- **Standards**：11 条（合并同类 8 条），**0 硬性违规、0 P0/P1/P2，最严重 P3**。本轮未引入新 Standards 问题。最值得记录的是"不宜统一 PNG/JPEG 双扫描器"——这是**正确的设计判断**，避免为消除 smell 而制造伪通用抽象。
- **Spec**：6 条**全部 P3**，**0 P0/P1/P2**。**X1 确已修复；本轮满足 Spec 增量验收，可判 M1 增量通过。** 最严重为第 1 项（段间/扫描外填充被误拒且归因为 `image.decode`，实测确认）。
- **需 GPT 决策项**：
  1. **第 1 项**（唯一需决断）：放宽段间/扫描外填充，或正式追认严格性 + 改用独立 check code。**不阻断 M1**，但建议在关闭 M1 前处理或明确延后。
  2. 第 6 项：SPEC:26 补"另需满足容器边界"一句，避免"能完整解码"被读成充分条件。
  3. Standards 1/3/5/7/8：P3 建议，按"不为消除审查条数而过度封装"裁量。
- **测试证据**：[DEEPSEEK_RETEST_05_TEST_REPORT.md](deepseek-retest-05-test-report.md)；36/36 行通过（X1 与全部 JPEG 边界有效）。
- **门禁状态**：**技术结论为"增量可判通过"**（0 P0/P1/P2，X1 已修复）。仅有 1 项 P3 需决策（段间填充的严格性与原因归因）。本会话未 commit/push/merge，未改实现，未进入 M2。
- **下一角色**：GPT 复核本报告与复测报告，对第 1 项作出裁定后完成 M1。

## 并发产物说明

Spec 轴子代理在 `evidence\deepseek-retest-05\` 新增 6 个 `spec-probe-*.py`（**不在候选清单**，属验收证据，已单列）；其跑单测刷新了 `backend\.pytest_cache\`（gitignore，非候选文件），未产生 `.pyc`。主审查另行生成 `ds5-padding-finding.json`、`spec-probe-padding.py`、`probe_ffc4_in_scan.py` 等，同属证据目录。
