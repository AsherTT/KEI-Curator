# M1 修复增量双轴代码审查报告（Deepseek）

> 依据 [.agents/skills/code-review/SKILL.md](../../../../.agents/skills/code-review/SKILL.md) 与 [审查模板](../../../collaboration/templates/code-review.md)。Standards 与 Spec 两轴分别报告，未合并或重排 findings。
>
> **执行角色**：Deepseek（用户已授权在 GLM 限额期间接手独立验收）。**实际模型**：`workbuddy/deepseek-v4.1-flash`。原 GLM 对 candidate-01 的审查报告原文保留，不因本报告改名或改写。
>
> **审查对象**：**增量** candidate-02 → candidate-03（不是重审整个 M1）。全阶段结论仍以原 [GLM_CODE_REVIEW.md](glm-code-review.md) 与 [CODEX_REPORT_AUDIT.md](codex-report-audit.md) 为准。

## 范围与前置核验

- 分支 main；实现提交 `522624d255aaa4641b1ee92592a6f21602112467`；工作区实现零变更（`git diff --name-only` 无 `backend/src|backend/tests|backend/migrations|scripts|pyproject|uv.lock`）。
- candidate-03 清单 60 文件与工作区逐文件 SHA-256 一致；candidate-03 与 HEAD `522624d` 逐 blob 一致（子代理独立核对 0 差异）。
- 角色规则文档增量：`reviewer-policy-update-manifest.json` 62/62 一致（15 个 Markdown，内容为「GLM」→「GLM 或 Deepseek」措辞与流程，**未削弱 SPEC 契约条文**，已逐行比对）。
- 增量 diff 命令与结果：`git diff --no-index -- <candidate-02> <candidate-03>`，退出码 1（有差异，预期）；14 文件 +221/−36，其中实现/测试 5 文件、Markdown 9 文件。证据：`E:\Codex存储\KEICurator-review\M1\evidence\glm-incremental-run\review-diff-candidate-02-to-03.patch`（53,808 字节）。
- 实际实现变更：`quality.py`（模块级 `csv.field_size_limit`；新增 `image.frames` 单帧门禁）、`contracts/catalog.py`（`rule_version` → `m1-basic-2`）、三个测试文件。
- 两轴由两个并行独立子代理执行；主审查对每条 finding 对照源码与实测复核后收录。
- 工具强制项（Ruff/format/mypy/pytest 50 项）不重复报告；原 GLM 7 条 Standards 与 7 条 Spec 判断项已由 GPT 逐条处理（驳回/延后/采纳补契约），除本轮新引入问题外不再重提。

## Standards

状态：完成。**本轮增量未引入新的 Standards 硬性违规；7 条全部为判断项 P2。**

| # | 严重性 | 类型 | 文件与行号 | 标准出处／smell | 发现与影响 |
|---|---|---|---|---|---|
| 1 | P2 | 判断项 | backend/src/kei/processing/quality.py:10 | Mysterious（误导注释） | `csv.field_size_limit(10*1024*1024)` 在模块级执行一次、影响整个进程，但注释「单次配置解析器字段上限」易被读成按请求设置。行为本身符合 AGENTS.md 第 5 条最小实现；建议仅改注释措辞。 |
| 2 | P2 | 判断项（Duplicated Code／魔数） | quality.py:10 与 settings.py:12 | smell baseline | `10 * 1024 * 1024` 两处独立字面量，仅靠 Settings 的 `<= 10 MiB` 校验才不漂移。建议共享常量或由 Settings 派生。 |
| 3 | P2 | 判断项 | quality.py:120-124 | smell（误导 detail） | `image.frames` 的 detail 在**通过**时也写「不支持 APNG」；GIF 等不支持格式也得到 `image.frames=False` + 同一文案。**实测确认**：GIF 检查结果为 `image.format: 仅允许 PNG/JPEG`（正确）+ `image.frames: 本阶段仅支持单帧 PNG/JPEG，不支持 APNG`（与文件实际格式不符），与 SPEC「提供检查原因」的准确性要求有落差。隔离结论不受影响。 |
| 4 | P2 | 判断项 | quality.py:104-108 | smell（fail-open 默认值） | `single_frame` 内含 `supported`，其后 guard 又重复 `not supported`；`getattr(image, "n_frames", 1)` 在属性缺失时按单帧处理（Pillow 13 `Image.Image` 基类无 `n_frames`），属 fail-open 默认。与 Spec 轴 P0 同源，是门禁可靠性的结构性弱点。 |
| 5 | P2 | 判断项（位置耦合） | contracts/catalog.py:88 与 processing/quality.py | Shotgun Surgery 迹象 | 规则版本默认值在 contracts、规则实现在 processing，本次修复被迫同改两处；`"m1-basic-2"` 无单一定义点。未重提原「改 Enum」建议，仅记录耦合。 |
| 6 | P2 | 判断项（Duplicated Code） | backend/tests/conftest.py:115-148 | smell baseline | `damaged` 与 `misdeclared` 两分支重复「定位 chunk → `zlib.crc32` → 写回 4 字节」的形状，可抽 `_rechecksum()`。 |
| 7 | P2 | 判断项（Mysterious） | backend/tests/test_quality.py:79-86、test_catalog.py | smell baseline | 魔数 `131_073`（=131072+1）在两处测试出现且无来源注释。另确认 `animated_png_bytes` 的两个参数都被真实使用（3 种调用），**不构成** Speculative Generality；helper 置于 conftest 沿用既有 `migration_config` 模式，非本轮引入。 |

**正向确认**：无新增抽象层/hook/未使用参数；测试只经 `inspect_content` 公共入口、不直测私有辅助；文档数字自洽（41+9=50，与新增参数化用例数一致）；README/SPEC/ROADMAP/HANDOFF 与代码同步。

## Spec

状态：完成。**6 findings（P0×1、P2×5）。结论：本轮修复不满足 Spec 增量验收要求。**

| # | 严重性 | 类型 | Spec 原句与位置 | 文件与行号 | 发现与影响 |
|---|---|---|---|---|---|
| 1 | **P0** | **实现错误** | SPEC.md:26「识别为 APNG 的文件即使帧数声明为 1 也隔离」；矩阵「有效/第二帧损坏/**帧数声明失真**的 APNG 均隔离并禁止发布」 | backend/src/kei/processing/quality.py:104-108 | 门禁用 `get_format_mimetype() != "image/apng"` 作 APNG 判据。Pillow 13.0.0 `chunk_acTL` 对 `num_frames==0` 或 `>0x80000000` **只 warn、不设 `im_custom_mimetype`** → mime 报 `image/png`、`n_frames=1` → `single_frame=True`。**实测坐实**：含 IHDR+acTL+fcTL+IDAT+fcTL+fdAT+IEND（第二帧 fdAT 解压可得 20B 有效数据）的样本，把 acTL 改为 0 或 `0x80000001` 后导入 **201 `ready`、`passed=true`、无失败检查**，随后 **publish 200 → published**，成为可交付数据。性质为 (a) 实现错误而非 spec 空白：spec 已写「帧数声明失真…均隔离」；亦非可接受风险：Pillow 只 load 默认帧、从不校验 fdAT，「第一帧可解码」不代表无动画内容。建议不依赖 mime/n_frames，改为扫描 chunk 是否含 `acTL`/`fcTL`/`fdAT`（含 CRC 与截断处理），或将 `Invalid APNG` 告警提升为错误；并补 0/越界两形态回归。 |
| 2 | P2 | 部分实现 | SPEC.md:37「有效/第二帧损坏/帧数声明失真的 APNG 均隔离」 | conftest.py:115-148、test_quality.py:79-86 | 回归仅覆盖「acTL 声明=1」的失真，`misdeclared` helper 只能写 1，缺 0/越界用例，故 P0 在 50 项测试中不可见。另无自动化断言「旧 `m1-basic-1` 报告/同键重试不被改写」（仅有本轮手工查库与 HTTP 证据）。 |
| 3 | P2 | 需注意（实现正确） | SPEC.md:27「旧版本保留原检查报告和规则编号；同幂等键重试仍返回原版本」 | contracts/catalog.py:88；modules/catalog.py:159/217/193-196 | 实现正确：旧 JSON 原样读出、显式落盘、同键重试返回 existing。本轮独立查库确认 `m1-basic-1` 28 条历史记录（14 failed + 14 passed）完整保留，旧 key 重试返回同版本且仍为 `m1-basic-1`。残留：规则号寄宿于 Pydantic 默认值，任何新建路径都会默认写新版本，而非质检器显式赋值；旧报告无 `image.frames` 检查项，下游按 code 取项须容忍缺项并以 `rule_version` 分流。 |
| 4 | P2 | 需注意 | SPEC.md:26「文件大小范围内的长字段允许使用」 | quality.py:10 与 settings.py:12 | 自洽、无误拒：UTF-8 字符数 ≤ 字节数，总字节 ≤10 MiB ⇒ 字段不可能超 10MiB 字符。**实测**：140000 字符 ASCII 与 70000 汉字（210011 字节）均 ready、发布 200、下载字节与哈希一致。残留为硬耦合（10MiB 两处独立字面量、无断言绑定），全局副作用限于进程内。 |
| 5 | P2 | 需注意 | SPEC.md:26 仅约束「识别为 APNG 的文件」 | quality.py | **实测**：无 acTL 但有 fcTL/fdAT 的畸形 PNG 被判 `image.decode` 失败并隔离——字面不违规，且不构成逃逸。若按 #1 改为 chunk 判定，此形态会被一并隔离；建议 spec 补一句「含动画控制块即隔离」以固化预期。 |
| 6 | P2 | 需注意 | SPEC.md:28「无效文件…提供检查原因」 | quality.py:120-124 | **实测**：GIF 返回 `image.format: 仅允许 PNG/JPEG`（正确）与 `image.frames: 本阶段仅支持单帧 PNG/JPEG，不支持 APNG`（文案与实际格式不符）。隔离正确，原因准确性下降。 |

**范围蔓延检查**：无。`image.frames` 检查项属 spec「无效文件提供检查原因」；本轮 README/SPEC 补充的 IEND、`published` 404、`m1-basic-2` 均对应已被采纳的契约条目。

## 分轴结论与交接

- **Standards**：7 条 findings，全部判断项 P2，**无硬性违规、无 P0/P1**。最严重：进程级全局 `csv.field_size_limit` 与 Settings 上传限额魔数重复（P2，非阻断）。本轮增量未引入新 Standards 问题。
- **Spec**：6 条 findings，**1 条 P0（帧数声明失真逃逸隔离并可发布）**、5 条 P2。P0 与本轮实测一致，是本轮唯一阻断项。长 CSV 交付、单帧放行、新旧规则编号三项满足 spec。
- **测试证据引用**：见 [DEEPSEEK_INCREMENTAL_TEST_REPORT.md](deepseek-incremental-test-report.md)；P0 的复现证据 `FINDING-apng-actl-bypass.json`、`glm2-apng-actl-edge.json`、`probe_chunks.py`、`probe_fdat_payload.py`、`gen_edge_samples.py`；证据哈希清单 `E:\Codex存储\KEICurator-review\M1\deepseek-incremental-evidence-manifest.json`。
- **需修复项（交回开发者 GPT）**：
  1. **必修（P0）**：APNG 判定不依赖 Pillow mime/n_frames，改为 PNG chunk 扫描（`acTL`/`fcTL`/`fdAT` 任一存在即隔离），补 acTL=0 与越界两形态回归。
  2. 建议（P2）：`image.frames` detail 区分「多帧/APNG」与「格式不支持」；`131_073` 与 10 MiB 魔数梳理；`single_frame` 去掉重复的 `supported`、为 `n_frames` 默认值补注释；conftest 抽 `_rechecksum()`。
- **复审范围**：修复后需重测 G1（两形态）+ APNG 全回归 + 单帧/长 CSV 交付不回归；本报告其余 21 组结论可复用。Standards 7 条 P2 不阻断。
- **门禁状态**：M1 增量**不通过（changes_requested）**；不设 accepted、不进入 M2、不 commit/push/merge。本会话未修改实现、未删除他人文件（含并发出现的 `backend/.tmp_probe.py`，已如实记录未处置）。
- **下一角色**：GPT 修复 P0 并独立复核本报告与测试报告。
