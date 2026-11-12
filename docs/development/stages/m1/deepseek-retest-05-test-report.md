# M1 候选 05 复测报告（Deepseek）

> 只报告真实执行结果。未运行、受阻和跳过分别列明。
>
> **执行角色**：Deepseek（GLM 限额期间经用户授权接手独立验收）。**实际模型**：`workbuddy/deepseek-v4.1-flash`（DSH Web GUI `http://127.0.0.1:62499`）。
> 对象：**candidate-05**（修复上一轮 X1 的 JPEG 多图逃逸）。原 GLM、两轮 Deepseek、两轮 GPT 报告全部保留原文，不改写、不改名。

## 测试对象与计划

- 任务／Spec：[SPEC.md](spec.md) 与 [HANDOFF.md](handoff.md)「独立增量验收」1–9 条。
- 被测对象：未提交工作区，冻结 candidate-05（62 文件）。基准 candidate-04；HEAD 仍 `522624d`。
- 哈希核对：`candidate-05-manifest.json` **62/62** 与工作区一致（测前）；清单外 Git 可见文件 6 个，全部为历史验收报告（GLM×2、Deepseek×4），按约定单列；四份以上旧报告原文未改。
- 环境：Windows；PowerShell 7.6.9；Python 3.12.10；PostgreSQL 18.6（`127.0.0.1:55432`）；API **`http://127.0.0.1:8881`**（本轮新进程 PID 22436，启动 01:08:08，仅监听 127.0.0.1）。未使用 8878/8880 旧服务。
- 版本确认：**实际导入**单帧 PNG 后读回 `rule_version=m1-basic-4`（非只看磁盘/旧 OpenAPI）。
- 统计口径：按本表**实际行数**核对（不重复上一轮的计数错误）。

## 执行记录

| 行 | 用例／套件 | 实际操作 | 结果 | 证据（`evidence\deepseek-retest-05\`） |
|---|---|---|---|---|
| A1 | 迁移与全量检查 | `backend.ps1 check` | pass（**80 passed in 9.39s**，exit 0；Ruff `All checks passed`、22 文件已格式化、mypy `no issues in 15 source files`） | `ds5-check.log` |
| A2 | 新进程识别 | 8881 端口核对→`serve -Port 8881`→**实际导入**读规则 | pass（PID 22436，启动 01:08:08；实际导入返回 `m1-basic-4`） | `ds5-uvicorn-8881.log`、`ds5-fixtures.json` |
| B1 | **X1 原样本**（1395B，sha `de560700194a444f76851c38d17dc2b3f7626aac027232c760b7c33cb99b9411`） | 核对 SHA 一致→新 key 重导入→发布→下载 | pass（SHA 匹配；201 `quarantined`、`image.frames`「JPEG 主图后有附加数据…」、发布 **409**、下载 **409**） | `ds5-X1-reject.json` |
| C1 | 完整 MPO（MPF 完好） | 导入→发布→下载 | pass（quarantined、409/409；解析显示 EOI 在 751、尾部 644B） | `ds5-jpeg-matrix.json` |
| C2 | 直接拼接两张 JPEG | 同上 | pass（quarantined、409/409） | 同上 |
| C3 | 第二 EOI（尾部再加 FFD9） | 同上 | pass（quarantined、409/409） | 同上 |
| C4 | JPEG 尾部空白（3 个 0x20 空格） | 同上 | pass（quarantined、409/409） | 同上 |
| C5 | JPEG 尾部零字节（3 个 0x00） | 同上 | pass（quarantined、409/409） | 同上 |
| C6 | 缺 EOI（截掉最后 2 字节） | 同上 | pass（quarantined、`image.decode`、409/409） | 同上 |
| C7 | 坏段长度（APP0 长度 +9999） | 同上 | pass（quarantined、`image.decode`、409/409） | 同上 |
| D1 | 普通基线 JPEG | 导入→发布→下载 | pass（`ready`→`published`→200；字节相等、哈希一致） | 同上 |
| D2 | **含真实 IFD1 缩略图 JPEG**（1338B，文件内 **2 个 SOI**） | 同上 | pass（`ready`、5 项检查全过→`published`→200；字节相等、哈希一致）。**证明实现按段长跳过元数据，未按 SOI 计数误拒** | `ds5-exif-thumbnail.json`、`probe_exif_soi.py` |
| D3 | 注释/ICC 段内同名标记（含 `FFD8/FFD9` 字节） | 同上 | pass（ready→published→200、字节哈希一致） | `ds5-jpeg-matrix.json` |
| D4 | 渐进式 JPEG | 同上 | pass（ready→published→200）；另静态解析显示 4 个 SOS 与扫描间 DHT 段均被正确处理 | 同上、`probe_jpeg_parse.py` |
| D5 | 重启标记 JPEG（DRI+RST） | 同上 | pass（ready→published→200） | 同上 |
| D6 | 灰度 JPEG | 同上 | pass（ready→published→200） | 同上 |
| D7 | CMYK JPEG | 同上 | pass（ready→published→200） | 同上 |
| E1 | 坏批次不替换旧发布（严格顺序） | 新资产：先发布好 JPEG→逐个导入 6 个坏样本（含 X1） | pass（6 次 `unchanged=true`，`latest` 始终 `first-good.jpg`） | `ds5-badbatch-order.json` |
| E2 | 旧好版本仍可下载 | GET download | pass（200、哈希一致） | 同上 |
| F1 | PNG 回归：G1 两形态 | 导入→发布 | pass（均 quarantined、`image.frames`、publish 409） | `ds5-png-regression.json` |
| F2 | PNG 回归：声明 1 / 损坏第二帧 / 双帧 | 同上 | pass（3 项均 quarantined、409） | 同上 |
| F3 | PNG 回归：IEND 尾部数据 | 同上 | pass（quarantined、`image.decode`、409） | 同上 |
| F4 | PNG 回归：合法 tEXt 同名标记 | 导入→发布 | pass（`ready`、publish **200**，不误拒） | 同上 |
| G1 | 长 ASCII CSV 131073 字符 | 导入→发布→下载 | pass（`ready`、`m1-basic-4`、published、200；字节相等、哈希一致） | `ds5-png-csv-regression.json` |
| G2 | 长中文 CSV 131073 字符（393230B） | 同上 | pass（同上） | 同上 |
| G3 | 同键重试 | 重复 G1 请求 | pass（同一版本、number=1、`m1-basic-4`） | 同上 |
| G4 | 总上传限制 10MiB+1 | 上传 10485761 字节 | pass（**413**） | 同上 |
| H1 | 规则分布 | 查库统计 | pass（`m1-basic-1`:28、`-2`:24、`-3`:40、`-4`:54；总 146） | `ds5-rule-distribution.txt` |
| H2 | 旧规则 1/2/3 原 key 重试 | 各取一可追溯版本，用原 key+原内容重试 | pass（三者均返回**原 ID**、原 `rule_version`、原状态；规则3 的 X1 样本仍 `withdrawn`） | `ds5-old-rule-retry.json`、`ds5-old-versions.jsonl` |
| I1 | DSH 插件可用性与版本 | `bcdp_status` + 插件 `package.json` | pass（`available=true`、`exitCode=0`、`dsh-browser-cdp` **v1.7.5**、facades 三项 object；**限制**：非原始调用链封装） | `ds5-bcdp-status.json` |
| I2 | 浏览器：X1 拒收 | Swagger 上传 X1 原样本 | pass（201；响应体可见 `m1-basic-4`、`passed=false`、`image.frames`「JPEG 主图后有附加数据…」、`quarantined`、`download_allowed=false`；sha 与 X1 样本一致） | `ds5-browser-x1-rejected.png` |
| I3 | 浏览器：Exif 缩略图 JPEG 放行 | Swagger 上传 `jpeg-exif-thumbnail.jpg` | pass（201、`passed=true`、5 项检查全过、`media_type=image/jpeg`、sha `6746420a…`） | `ds5-browser-exif-accepted.png` |
| J1 | 补充：扫描数据内注入 `FF C4` | 直接调用内部函数 + Pillow 解码 | pass（实现 raise「JPEG 数据段不完整」，Pillow 亦报 `broken data stream`——两者一致判损坏，不误放行；该文件本身非法） | `probe_ffc4_in_scan.py` |
| J2 | 测试后实现哈希复核 | 62 文件 SHA-256 + `git rev-parse HEAD` | pass（62/62 零漂移；HEAD 仍 `522624d`） | 本轮命令输出 |

- 计划总数：**36 行**。
- pass：**36**。
- fail：**0**。
- blocked：**0**。
- skipped：**0**。
- not run：**0**（本表范围内；表外未测项见下）。
- 核对：36 = 36 + 0 + 0 + 0 + 0。
- 重试记录：C 组首次运行时 PNG 样本路径指向本轮目录（实际在 retest-04），6 项报「文件缺失」；修正路径后 F 组 7/7 全部通过。属**测试脚本路径错误**，非被测实现失败，已保留原始 JSON（`ds5-png-csv-regression.json` 中该段为 missing 记录）并重跑留证。

## 未测项（单列，不代表通过）

1. **浏览器附件「另存为」下载**：`not run`。本轮浏览器只做了导入与响应体取证；API 下载成功（D1–D7、G1–G2）不等于附件交互通过。
2. 浏览器侧未逐一操作 C1–C7 的 7 个坏样本（已由 API 全覆盖），仅取 X1 作代表；交接单要求"JPEG 拒收及正常 Exif/静态 JPEG 交付的关键浏览器操作"，本轮已覆盖 X1 拒收 + Exif 放行两项。
3. 未穷举所有 JPEG 变体（如算术编码 JPEG、12-bit、大尺寸多扫描）；已覆盖交接单明示的普通/渐进式/重启/Exif/ICC-注释/灰度/CMYK。
4. 旧规则历史 JSON 的逐记录快照对照：本轮仅做规则分布统计 + 三个旧版本原 key 重试返回原 ID/原报告；**未**取得 92/146 条全量前后逐记录快照（上一轮 GPT 已保存快照，本轮不重复）。

## DSH 浏览器测试

- 插件：`dsh-browser-cdp` **v1.7.5**（版本取自插件 `package.json`）；`bcdp_status` → `available=true`、`exitCode=0`、runtime `.../runtime/ego-linux/bin/ego-browser.mjs`、facades `taskSpaces/browser/page` 均 object。
- **限制说明**：该记录是可用性与版本，不是原始调用链封装；本轮未伪造字段，也未用自填对象冒充调用链。
- 调用工具：`bcdp_status`、`bcdp_navigate`、`bcdp_snapshot`、`bcdp_click`、`bcdp_js`、`bcdp_upload`、`bcdp_screenshot`、`bcdp_scroll`、`bcdp_wait`。
- 入口 `http://127.0.0.1:8881/docs`；视口 1264×805；无认证（M1 边界）。

## 结论与交接

- **candidate-05 的 HANDOFF 第 2–6 条增量复测项 36/36 通过**。
- **X1 已确认修复**：原样本（SHA 核对一致）现为 `quarantined` + `image.frames` 失败 + 发布/下载 409；完整 MPO、拼接双图、第二 EOI、尾部空白/零字节、缺 EOI、坏段长度 7 类坏样本全部拒收；同时**含真实 IFD1 缩略图的 JPEG 正确放行**，证明未用 SOI/EOI 计数粗暴拦截。
- 上两轮的修复未回归：PNG G1 两形态与全部相关边界仍隔离、合法 tEXt 仍放行；坏批次 6 次均不替换旧发布；131073 字符中英 CSV 交付正常；旧规则 1/2/3 报告零改写。
- 剩余风险：JPEG 尾部"零字节也不允许"是**明确严格策略**（HANDOFF:33 已声明），现实中部分相机文件可能带尾部填充而在此被隔离——建议在 SPEC 正式追认，避免后续被当作缺陷。详见审查报告。
- 证据：`E:\Codex存储\KEICurator-review\M1\evidence\deepseek-retest-05\`（41 文件）；增量 diff `review-diff-c04-to-c05.patch`（59,040 字节）；逐文件哈希见 `E:\Codex存储\KEICurator-review\M1\deepseek-retest-05-evidence-manifest.json`。
- 下一角色：GPT 独立复核本报告与 `DEEPSEEK_RETEST_05_CODE_REVIEW.md`。**本会话未 commit/push/merge，未改实现，未进入 M2。**
