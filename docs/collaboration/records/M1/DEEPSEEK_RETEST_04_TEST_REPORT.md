# M1 候选 04 复测报告（Deepseek）

> 只报告真实执行结果。未运行、受阻和跳过分别列明。
>
> **执行角色**：Deepseek（用户已授权在 GLM 限额期间接手独立验收，见 HANDOFF.md 与 AGENTS.md）。**实际模型**：`workbuddy/deepseek-v4.1-flash`（DSH Web GUI `http://127.0.0.1:62499`）。
> 本报告针对 **candidate-04**（上一轮 P0 的修复）。原 GLM 报告、上一轮 Deepseek `DEEPSEEK_INCREMENTAL_*` 报告与 GPT 的 `CODEX_DEEPSEEK_AUDIT` 全部保留，不改写、不改名。

## 测试对象与计划

- 任务／Spec：M1 修复候选 04 的独立复测，见 [SPEC.md](SPEC.md) 与本轮 [HANDOFF.md](HANDOFF.md)「独立验收执行顺序」1–9 条。
- 被测对象：**未提交工作区修复**，冻结为 `E:\Codex存储\KEICurator-review\M1\candidate-04`（61 文件）。基线 HEAD `522624d`（candidate-03）。
- 哈希核对：
  - `candidate-04-manifest.json` **61/61** 与工作区逐文件 SHA-256 一致（测前）。
  - 清单外 Git 可见文件 4 个，全部为验收报告（`GLM_TEST_REPORT.md`、`GLM_CODE_REVIEW.md`、`DEEPSEEK_INCREMENTAL_TEST_REPORT.md`、`DEEPSEEK_INCREMENTAL_CODE_REVIEW.md`），按交接单「报告单列」约定追踪，不掩盖实现变化。
  - 四份原报告 SHA-256 与 `candidate-04-metadata.json` 记录一致。
- 环境：Windows；PowerShell 7.6.9；Python 3.12.10；PostgreSQL 18.6（`127.0.0.1:55432`，PID 5496 运行中）；API **`http://127.0.0.1:8880`**（本轮新进程 PID 2652，启动 23:13:01，只监听 127.0.0.1）。**未使用**仍在运行的旧 8878 进程（其加载 c03 代码）。
- 进程版本确认（不只看磁盘或旧 OpenAPI）：实际导入单帧 PNG 后读回 `rule_version=m1-basic-3`（HTTP 201，quality=ready）。
- 覆盖映射：HANDOFF 第 2–7 条 → 下列 A–G 组。

## 执行记录

| 组 | 用例／套件 | 实际操作 | 结果 | 证据（`evidence\deepseek-retest-04\`） |
|---|---|---|---|---|
| A | 迁移与全量检查 | `postgres.ps1 status`；`backend.ps1 migrate`；`backend.ps1 check` | pass（`61 passed in 8.28s`，exit 0；Ruff `All checks passed`、22 文件已格式化、mypy `no issues in 15 source files`） | `ds4-check.log` |
| B | 新进程识别 | 8880 端口核对空闲→`serve -Port 8880`→health→**实际导入**读 `rule_version` | pass（PID 2652，health 200；实际导入返回 `m1-basic-3`） | `ds4-uvicorn-8880.log`、`ds4-fixtures.json` |
| C1 | **G1 原样本 acTL=0**（205 字节） | 上传→publish→download | pass（201 `quarantined`、`image.frames` failed「检测到 PNG 动画控制或帧数据块…」、publish **409**、download **409**） | `ds4-part2-boundaries.json` |
| C2 | **G1 原样本 acTL=0x80000001**（205 字节） | 同上 | pass（同上，publish 409、download 409） | 同上 |
| C3 | 正常两帧 APNG | 同上 | pass（quarantined、409/409） | 同上 |
| C4 | 第二帧损坏 APNG | 同上 | pass（quarantined、409/409） | 同上 |
| C5 | 帧数声明 1（实际两帧） | 同上 | pass（quarantined、409/409） | 同上 |
| C6 | 孤立 `acTL`（无 fcTL/fdAT） | 同上 | pass（quarantined、409/409） | 同上 |
| C7 | 孤立 `fcTL` | 同上 | pass（quarantined、409/409） | 同上 |
| C8 | 孤立 `fdAT` | 同上 | pass（quarantined、409/409） | 同上 |
| C9 | 截断/越界块 | 同上 | pass（quarantined、`image.decode` failed、409/409） | 同上 |
| C10 | 重复 IEND + 尾部数据 | 同上 | pass（quarantined、409/409） | 同上 |
| C11 | IEND 坏 CRC | 同上 | pass（quarantined、409/409） | 同上 |
| C12 | 合法 `tEXt` 含 "acTL fcTL fdAT" 字符串 | 上传→publish | pass（`ready`、`passed=true`、publish **200**，未误拒） | 同上 |
| D1 | 先发布好版本→再导入坏批次（严格顺序） | 独立新资产：发布 `first-good.png`→逐个导入 4 个坏样本 | pass（4 次 `latest_after.unchanged=true`，旧发布版始终 `first-good.png`） | `ds4-part3-badbatch-order.json` |
| D2 | 旧发布版下载仍可用 | 下载 `first-good.png` | pass（200，哈希一致） | 同上 |
| E1 | 正常 PNG 交付 | 发布→下载 | pass（`ready`→`published`→200；字节相等、哈希 `336be41a…` 一致、`X-Content-SHA256` 匹配） | `ds4-part1-baseline.json` |
| E2 | 正常 JPEG 交付 | 同上 | pass（`ready`→`published`→200；字节相等、哈希一致） | 同上 |
| F1 | **131073 字符** ASCII CSV（131084 字节） | 导入→发布→下载 | pass（`ready`、`m1-basic-3`、published、200；字节相等、哈希一致） | `ds4-part4-csv-limits.json` |
| F2 | **131073 字符** 中文 CSV（393230 字节） | 同上 | pass（同上，五类检查全过、`csv.records` 有数据行） | 同上 |
| F3 | 同键重试 | 重复 F1 请求 | pass（返回同一版本、number=1、`m1-basic-3`） | 同上 |
| F4 | 总上传限制 10 MiB+1 | 上传 10485761 字节 | pass（**413**「文件超过上传大小限制。」） | 同上 |
| G1 | 历史规则分布 | 直接查库统计 | pass（`m1-basic-1`: 28 条；`m1-basic-2`: 24 条；`m1-basic-3`: 36 条；总计 88 版本，聚合质量 JSON SHA-256 `526cda2a…`） | `ds4-part5-db-rules.txt` |
| G2 | **旧版本同键重试不改写报告** | 对 `m1-basic-1`（key `glm-browser-bad-png-001`）与 `m1-basic-2`（key `dse2-apng-acTL-huge-211420`）用原 key+原内容重试 | pass（分别返回**原版本** `aab1347d…` 与 `23dbabd2…`，`rule_version` 仍为 `m1-basic-1` / `m1-basic-2`，后者状态仍 `withdrawn`） | `ds4-part6-old-rule-retry.json` |
| H1 | DSH 插件可用性与版本 | `bcdp_status` + 读插件 `package.json` | pass（`available=true`、`exitCode=0`、plugin `dsh-browser-cdp` **v1.7.5**、facades 三项 object） | `ds4-bcdp-status.json` |
| H2 | 浏览器：G1 样本被拒收并给出原因 | Swagger 上传 `g1-actl-0.png` | pass（201；响应体完整可见 `m1-basic-3`、`passed=false`、`image.frames:false`「检测到 PNG 动画控制或帧数据块…」、`status=quarantined`、`download_allowed=false`；sha `3147d26e…` 与 GPT 记录的坏版本一致） | `ds4-browser-g1-rejected.png` |
| H3 | 浏览器：拒收版本发布 409 | Swagger publish | pass（409 "质量检查失败的版本不能发布。"） | `ds4-browser-g1-publish-409.png` |
| H4 | 浏览器：正常 PNG 导入 | Swagger 上传 `static-single.png` | pass（201、`passed=true`、`image.frames:passed=true`、sha `336be41a…`） | 会话记录（同 E1 哈希） |
| H5 | 浏览器：131073 字符中文 CSV 导入 | Swagger 上传 `browser-zh-131073.csv` | pass（201、393230 字节、`m1-basic-3`、全部检查通过、`csv.records` 有数据行） | `ds4-browser-longcsv-201.png` |

- 计划总数：**27 组**。
- pass：**27**。
- fail：**0**。
- blocked：**0**。
- skipped：**0**。
- not run：**0**（本表范围内）。
- 核对：27 = 27 + 0 + 0 + 0 + 0。
- 重试记录：无失败重试。构建边界样本按交接单要求逐一构造（G1 样本恰为 205 字节，与交接单描述一致）。

## 补充边界实测（超出交接单明示项，主动核查）

| 项 | 行为 | 判定 |
|---|---|---|
| MPO（多图 JPEG，`n_frames=2`） | `image.format=false`「仅允许 PNG/JPEG」+ `image.frames=false`，`passed=false` | 隔离正确；JPEG 动画变体不会绕过 |
| 动画块 + 坏 IDAT CRC | 早退路径只报 `image.frames` failed，**不报** `image.decode` failed | 仍隔离（符合 spec「隔离」要求），但失败原因少报 decode 问题；详见审查报告 P2 |
| IEND 后尾部数据（1 字节/4 零字节/文本） | 全部 `image.decode` 失败、隔离 | 符合 SPEC「没有尾部附加数据」 |

## DSH 浏览器测试

- 插件：`dsh-browser-cdp` **v1.7.5**（版本取自插件 `package.json`），`bcdp_status` 返回 `available=true`、`exitCode=0`、runtime `.../runtime/ego-linux/bin/ego-browser.mjs`、facades `taskSpaces/browser/page` 均 object。**限制说明**：该输出是可用性与版本记录，不构成原始调用链封装，无法据此证明插件内部实现；本轮未伪造任何字段。
- 调用工具：`bcdp_status`、`bcdp_navigate`、`bcdp_snapshot`、`bcdp_click`、`bcdp_fill`、`bcdp_upload`、`bcdp_js`、`bcdp_screenshot`、`bcdp_scroll`、`bcdp_wait`。
- 浏览器／入口：ego-browser（DSH 内置）；`http://127.0.0.1:8880/docs`；无认证（M1 边界：仅可信本机）；视口 1264×805。
- 未测：**浏览器附件「另存为」下载仍为 `not run`**——本轮未操作该交互；API 下载成功（E1/E2/F1/F2）不等于浏览器附件下载通过。响应体较长处采用滚动后分段截图，已避免把滚动截断谎称为"完整响应"。

## 结论与交接

- 对验收条件的结论：**candidate-04 的 HANDOFF 第 2–7 条增量复测项全部通过（27/27）**。上一轮 P0（帧数声明失真逃逸）已确认修复：G1 两形态及全部相关边界样本均 `quarantined`、发布与下载 409；正常 PNG/JPEG 与 131073 字符中文/ASCII CSV 交付不受影响；旧规则报告与版本零改写；坏批次不替换旧发布版。
- 未覆盖／限制：浏览器附件另存为（not run）；未穷举所有畸形 PNG chunk 组合（已覆盖 spec 明示项 + 主动补充 MPO/坏 CRC/尾部数据）；candidate-01 轮已覆盖且实现未变的功能按交接单复用，前提（实现范围变化已由 c04 清单核对）成立。
- 剩余风险：见同轮 [DEEPSEEK_RETEST_04_CODE_REVIEW.md](DEEPSEEK_RETEST_04_CODE_REVIEW.md)，均为 P2 非阻断。
- 证据：`E:\Codex存储\KEICurator-review\M1\evidence\deepseek-retest-04\`（含增量 diff `review-diff-c03-to-c04.patch` 85,404 字节）；逐文件哈希见 `E:\Codex存储\KEICurator-review\M1\deepseek-retest-04-evidence-manifest.json`。
- 下一角色：GPT 独立复核本报告与审查报告。**本会话未 commit/push/merge，未改实现，未进入 M2。**
