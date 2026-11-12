# M1 候选 04 复测双轴代码审查报告（Deepseek）

> 依据 [.agents/skills/code-review/SKILL.md](../../../../.agents/skills/code-review/SKILL.md)。Standards 与 Spec 两轴分别报告，未合并或重排。
>
> **执行角色**：Deepseek（GLM 限额期间经用户授权接手独立验收）。**实际模型**：`workbuddy/deepseek-v4.1-flash`。原 GLM、上一轮 Deepseek 与 GPT 复核报告全部保留原文，不改写、不改名。
>
> **审查对象**：**增量** candidate-03 → candidate-04（21 文件 +282/−122，其中实现/测试 5 文件）。不重审已由前轮处理且未变更的内容。

## 范围与前置核验

- 分支 main；基线 HEAD `522624d`（c03）；被测为**未提交工作区修复**，冻结 candidate-04（61 文件）。
- 哈希：candidate-04 清单 61/61 与工作区一致（测前与测后各一次，实现零漂移）；清单外 4 文件均为验收报告，按约定单列。
- 增量 diff：`git diff --no-index -- <candidate-03> <candidate-04>`，退出码 1（预期）；证据 `evidence\deepseek-retest-04\review-diff-c03-to-c04.patch`（85,404 字节）。
- 实现变更：`quality.py` 新增 `_png_has_animation`（PNG chunk 边界扫描，动画块即隔离；IEND 零长度/末尾/CRC 校验）；`contracts/catalog.py` `rule_version` → `m1-basic-3`；三个测试文件新增样本与参数化回归。
- 两轴由两个并行独立子代理执行，主审查对每条 finding 用源码/实测复核后收录。

## Standards

状态：完成。**本轮修复未引入新的 Standards 硬性违规；7 条均为判断项（P2×4、P3×3）。**

| # | 严重性 | 类型 | 位置 | 出处/smell | 发现 |
|---|---|---|---|---|---|
| S1 | P2 | 判断项 | quality.py:161-179 | Mysterious Name / Divergent Change | `_png_has_animation` 实际承担「动画检测 + 结构校验」两职（越界、截断、IEND 长度/位置/CRC、缺 IEND），名称仅表达前者，且以返回值/异常混合表达三态。建议拆分或改名。 |
| S2 | P2 | 判断项 | quality.py:178 → 146-153 | 控制流异常 / 隐式耦合 | 块结构错误用 `ValueError` 被外层宽泛捕获，与真正解码失败同码同文案（`image.decode`），缺陷定位被抹平；函数内后续任何 `ValueError` 也会被静默吞掉。仓库已有同类惯例（`modules/catalog.py`、`settings.py`），故非硬性违规。 |
| S3 | P2 | 判断项 | quality.py:100-106 vs 117-133 | Duplicated Code / 报告形状不一致 | 早退分支自建 media_type 与 `image.frames` detail，同 code 两套文案；且动画 PNG 报告仅 `file.nonempty`+`image.frames` 两项，**实测确认**其余路径为 4–5 项（GIF：`file.nonempty/image.format/image.pixels/image.frames`），报告形状不一致。 |
| S4 | P3 | 判断项 | quality.py | Primitive Obsession | 块结构常量内联（`8`、`12`、`4`、PNG 签名）无命名。 |
| S5 | P2 | 判断项（本轮新增） | test_quality.py:103-134 | Duplicated Code | 新增 4 处相同夹具前缀 `Image.new("RGB",(3,2),"red").save(...)`，相邻已有 `png_chunk_bytes`。上轮 CRC 重复被延后，本轮又增同类重复。 |
| S6 | P3 | 判断项 | test_quality.py:136, 84 | 测试耦合实现细节 | 断言 `image.decode`（即 S2 的映射选择本身）与 `get_format_mimetype()=="image/apng"`（实现已不依赖该属性，随 Pillow 版本漂移）。 |
| S7 | P3 | 判断项 | test_quality.py:126 | 断言强度不一致 | 仅断言 `not report.passed`，同文件兄弟用例均断言具体 code。 |

**已验证（非 finding）**：移除旧 IEND 后缀检查后覆盖等价且更强——子代理实测重复 IEND 旧规则 `passed=True`、新规则拒收；尾部垃圾、坏 IEND CRC 均拒收；非 IEND 块 CRC 仍由 Pillow `verify()` 拦截；该函数注释未宣称全块 CRC，不存在误导性 docstring。

## Spec

状态：完成。**本轮修复满足 Spec 增量验收要求（PNG 侧）；但现 1 项 P2 真实绕过（JPEG 容器多图），结构上与已修复的 G1 同源。**

| # | 严重性 | 类型 | Spec 原句 | 位置 | 发现 |
|---|---|---|---|---|---|
| **X1** | **P2（建议 GPT 复核定级）** | **部分实现／实现错误（结构同 G1）** | SPEC.md:9「只支持…**单帧静态 PNG/JPEG**；APNG 和其它多帧图片不在 M1 支持范围内」 | quality.py:99（仅 PNG 走 `_png_has_animation`）、110-116 | **主审查独立实测确认**：两图 MPO 破坏 `MPF\0` 标记后，Pillow 报 `fmt=JPEG mime=image/jpeg n_frames=1`，`inspect_content` → `passed=True, media=image/jpeg`；HTTP 实测 **导入 201 ready → 发布 200 published → 下载 200**（证据 `ds4-FINDING-mpo-bypass.json`，版本 `6b2311c1-…`）。文件仍含 **2 个 JPEG SOI 标记**（第二张图数据完整保留，`probe_mpo_payload.py`）。这与 G1 是同一模式——信任解码器降级——只是发生在 JPEG 侧；JPEG 分支仍依赖 `n_frames`，而该值可被容器元数据破坏绕过。spec 明言「其它多帧图片不在 M1 支持范围」，故属实现未覆盖，非 spec 空白。建议：对 JPEG 检测 MPF/MPO 标记（`MPF\0`、APP2 MPF 段）或把 Pillow 的 malformed-MPO 告警升级为错误；同步补回归。 |
| X2 | P2 | 需注意（文档措辞） | HANDOFF.md:23「保留…Pillow CRC 验证及完整解码」 | quality.py:99-106 | 动画早退路径**跳过** Pillow `verify()` 与完整解码（实测：动画块 + 坏 IDAT CRC 只报 `image.frames` 失败，不报 decode）。隔离结果**符合** spec「任一动画块即隔离」，非偏差；但 HANDOFF 该句在早退路径不成立，建议改为「按块边界拒收，不进入 Pillow 解码」。 |
| X3 | P2 | 需注意 | SPEC.md:26「PNG 要求完整 IEND 结束块且**没有尾部附加数据**」 | quality.py:172-179 | 实现与 spec 逐字一致，非范围蔓延；但会拒收 IEND 后带少量填充的现实 PNG（实测 1 字节、4 零字节、文本均隔离）。建议 spec 追认该严格性；且失败原因统一报「无法安全完整解码」，未指明 IEND/尾部数据。 |
| X4 | P2 | 需注意（静态确认正确） | SPEC.md:27「旧版本保留原检查报告和规则编号」 | contracts/catalog.py:88；modules/catalog.py:159 | 仅一处默认值；读路径 `model_validate` 直接读回存储 JSON，migrations 无 UPDATE，无隐式重算。历史 52 条（28+24）JSON 全含 rule_version，缺失 0。理论偏差：缺该字段的旧 JSON 会被默认成 `m1-basic-3`（子代理实测），当前数据不触发。 |
| X5 | P2 | 部分实现（测试差集） | SPEC.md:37 修复增量覆盖清单 | test_quality.py、test_catalog.py | 已覆盖 acTL=0/0x80000001、越界、孤立三块、tEXt（iTXt 另验通过）、截断/越界块、重复 IEND、IDAT 坏 CRC；**未覆盖**：「声明 1 且帧完好」（仅 damaged+misdeclared 组合）、IEND CRC 破坏的自动化用例、旧版本读回 rule_version 不变的自动化断言、坏样本 `download 409`（test_catalog.py:173 只断言 publish 409）。 |
| X6 | P3 | 范围蔓延（已声明） | HANDOFF.md:12 | 15 个 AGENTS/ROLES/templates/ROADMAP 等 | candidate-04 夹带与 APNG 修复无关的角色/模板文档改写。HANDOFF 已声明，无契约冲突，但稀释增量归因。 |

**正向确认**：PNG 块扫描忠实实现 spec 增量——G1 两形态及全部动画/畸形样本均被隔离；合法 `tEXt` 内含 `acTL fcTL fdAT` 字符串**不误拒**（实测发布 200）；正常 PNG/JPEG 与 131073 字符中英文 CSV 交付正常；`m1-basic-3` 单点定义；历史规则记录零改写。

## 分轴结论与交接

- **Standards**：7 条（P2×4、P3×3），**0 硬性违规、0 P0/P1**。最严重：`_png_has_animation` 的职责与命名不匹配（S1）、异常映射抹平定位信息（S2）。均不阻断 M1。
- **Spec**：6 条（P2×5、P3×1），**0 P0/P1**。上一轮 P0（PNG acTL 帧数失真）**已确认修复**；但主审查独立发现 **JPEG 侧同构绕过（X1）**，可致多图文件被发布。子代理独立审查亦指出同一方向（其判 P2，理由是"本增量 spec 文字只要求 PNG 块边界"），主审查倾向认为 SPEC.md:9「其它多帧图片不在 M1 支持范围」已覆盖，**建议 P1**，最终定级交 GPT 复核。
- **需修复项（交回 GPT）**：
  1. **优先（X1）**：JPEG 容器多图检测（MPF/MPO/Ultra HDR），或升级 malformed-MPO 告警为错误；补回归。
  2. X2：修正 HANDOFF:23 关于"完整解码"的措辞。
  3. X5：补测试差集（声明 1 且帧完好、IEND CRC、旧规则读回断言、坏样本 download 409）。
  4. Standards S1/S2/S3/S5：建议性，按"不为消除审查条数而过度封装"原则由 GPT 裁量。
- **测试证据**：[DEEPSEEK_RETEST_04_TEST_REPORT.md](deepseek-retest-04-test-report.md)；27/27 组通过（PNG 边界修复有效）；X1 证据 `ds4-FINDING-mpo-bypass.json`、`probe_mpo_bypass.py`、`probe_mpo_payload.py`。
- **门禁状态**：**不建议直接判 M1 accepted**——PNG 侧修复已验证有效，但 JPEG 侧存在同类绕过（X1），建议 GPT 复核定级后决定"修复 X1 再验收"或"接受为 P2、遗留到 M2 前修复"。本会话未 commit/push/merge，未改实现，未进入 M2。
- **下一角色**：GPT 独立复核本报告与复测报告，裁定 X1 定级与 M1 状态。
