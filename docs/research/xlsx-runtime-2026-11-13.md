# M3.3 XLSX 运行底座与语义保全核查

2026-11-13，北京时间。GPT 研究子代理；按项目 research 技能核查一手来源。本记录保存初始只读调研及其适配建议，不代表 M3.3 加工或验收通过。初始调研时 M3.2 尚待 GPT 复核；现已完成[最终报告复核](../development/stages/m3-2/codex-final-audit.md)，M3.3 已完成[开发者自检](../development/stages/m3-3/self-check.md)，停下等待独立测试；初始调研事实仍按当时范围理解。

以下“未安装/未运行”均限定初始只读调研：该轮未安装依赖、未执行加工服务或数据库、未做代码审查。后续安装、真实解析、兼容性与资源验证的结果须由 M3.3 阶段记录补充，不能用本记录代替。

已读协作入口、当前状态、角色约定、M3 Spec 和 2026-11-11 底座核查。除本记录外，仅在本项目 `.tmp/` 保存一个官方 wheel 供静态源码核查、一个官方 XLSX 供样本核查；未写入项目实现。

## 结论与不成立的前提

建议继续选 `openpyxl==3.1.5` 做 XLSX 解码；保留少量 ZIP/XML 元数据补录以满足“原值/原类型/公式及已有缓存”的严格语义。**`cell.internal_value` 并不是 XML 原值，`data_only=True` 也不计算公式或证明缓存新鲜。** 不能仅用这两个接口实现原值保全。该建议是对下列官方 API、发布包源码和现有 Spec 的适配判断，不是吞吐/安全或全部 XLSX 兼容性的实测结论。

已先查 GitHub 活跃候选，但不能把 openpyxl 称为“活跃高 Star GitHub 项目”：官方源在 Heptapod，本轮访问遭 Anubis 拒绝，无法核实其最新源码提交；应如实保留维护活跃度不确定性。[官方源入口](https://openpyxl.readthedocs.io/en/stable/)、[源站](https://foss.heptapod.net/openpyxl/openpyxl)

## 已核实依赖事实

- PyPI 当前最新稳定版为 **3.1.5**，wheel 发布时间 **2024-06-28 14:03:41 UTC**；MIT，`Requires-Python >=3.8`，必需依赖仅 `et-xmlfile`。3.2.0b1 是已撤回的预发布，不能当新版采用。[PyPI 项目](https://pypi.org/project/openpyxl/)、[版本 JSON](https://pypi.org/pypi/openpyxl/3.1.5/json)
- Python 3.12 在 `>=3.8` 的声明范围内，但 classifier 仅列到 3.11，本轮没有找到该版单独的 3.12 认证声明，且没有安装/运行兼容测试。应写“元数据允许，待本机 Python 3.12 链路实测”，不能写“已验证支持”。[元数据](https://pypi.org/pypi/openpyxl/3.1.5/json)
- 官方 `stable` 文档当前页面头仍是 **3.1.3**，不能由页面头反推 PyPI 最新版本；3.1.3 发布说明确实修复了 Python ≥3.11.8 / Windows 文件关闭问题，文件句柄释放仍应纳入本机验收。[发布说明](https://openpyxl.readthedocs.io/en/stable/changes.html)
- 官方明确默认不防 XML quadratic blowup / billion laughs，建议 `defusedxml`。本轮 PyPI 最新稳定 `defusedxml` 为 **0.7.1**，PSFL；它不能代替 ZIP 解压预算、单元格/范围预算和进程资源约束。[openpyxl 安全说明](https://openpyxl.readthedocs.io/en/stable/)、[defusedxml](https://pypi.org/project/defusedxml/)

3.1.5 官方 wheel 已下载至 `.tmp/openpyxl-3.1.5.whl`，未安装，SHA-256：`5282c12b107bffeef825f4617dc029afaf41d0ea60823bbb665ef3079dc79de2`，与 PyPI 一致。以下源码结论来自该固定发布物，避免仅依据旧 stable 文档。直接来源：[官方 wheel](https://files.pythonhosted.org/packages/c0/da/977ded879c29cbd04de313843e76868e6e13408a94ed6b987245dc7c8506/openpyxl-3.1.5-py2.py3-none-any.whl)。这不是漏洞全量审计，也未声称没有已知漏洞。

## GitHub 候选与取舍

2026-11-13 直接读取 GitHub REST API，Star 为当次精确值；关注数不替代适配性。

| 候选 | 本次可核实维护信息 | 与本阶段的关系 |
|---|---|---|
| [tafia/calamine](https://github.com/tafia/calamine) | **2,470 Star**，未归档；HEAD `57011cf6b1430785d0c47e5ad6eb76081d7c0e22`，2026-11-05 01:14:36 UTC；该提交实际修复 XLS 公式引用相对标志，不只是模板改动；MIT | 成熟且活跃的 Rust 多格式读库。其 Rust Reader 提供 `worksheet_formula`，当前还提供 style 接口，不能笼统说 Calamine 不支持公式/样式。[提交](https://github.com/tafia/calamine/commit/57011cf6b1430785d0c47e5ad6eb76081d7c0e22)、[Reader API](https://docs.rs/calamine/latest/calamine/trait.Reader.html) |
| [dimastbk/python-calamine](https://github.com/dimastbk/python-calamine) | **512 Star**，未归档；HEAD `6b9a8671e36531a36fe18bc6801ae7f29defa9cf`，2026-11-09 05:10:05 UTC，为 GitHub Actions 依赖合并；API `pushed_at` 为 2026-11-12，不能把它称作核心解析刚更新；MIT | 官方 Python 类型接口有 sheet 元数据、坐标、行读取及 `merged_cell_ranges`，但本次固定接口未暴露公式文本/缓存双视图、完整 `number_format` / 样式。为本 Spec 仍需另写 Rust 绑定或 XML 适配，没有必要先引入这项成本。[固定接口](https://github.com/dimastbk/python-calamine/blob/6b9a8671e36531a36fe18bc6801ae7f29defa9cf/python/python_calamine/_python_calamine.pyi) |

统计和 HEAD 来源：[Calamine API](https://api.github.com/repos/tafia/calamine)、[其 HEAD](https://api.github.com/repos/tafia/calamine/commits?per_page=1)、[Python 绑定 API](https://api.github.com/repos/dimastbk/python-calamine)、[其 HEAD](https://api.github.com/repos/dimastbk/python-calamine/commits?per_page=1)。目前以精确保留为目标，未测出性能瓶颈前不同时引入两个 XLSX 引擎。若以后转为大表纯值读取，可重新评估 Calamine；本轮不作性能对比。

## 精确保留接口与限制

| 需求 | 最小读取方式 | 必须保留的限制 |
|---|---|---|
| sheet / 定位 | `wb.sheetnames`、`ws.title` / `sheet_state`；`cell.coordinate` / `row` / `column`；迭代不用 `values_only=True` | sheet 顺序、隐藏状态与地址保留，不能只转成 DataFrame 丢定位。[Cell API](https://openpyxl.readthedocs.io/en/stable/api/openpyxl.cell.cell.html)、[Worksheet API](https://openpyxl.readthedocs.io/en/stable/api/openpyxl.worksheet.worksheet.html) |
| 公式与已有缓存 | `load_workbook(..., data_only=False)` 得公式；同文件 `data_only=True` 得已存缓存。二者按 sheet+地址对应 | 库从不计算公式。无缓存常见为 `None`；缓存可能过时，不能标为正确值。数组/数据表公式会返回专门对象，不能仅对 `str` 做 `startswith('=')`。[公式说明](https://openpyxl.readthedocs.io/en/stable/simple_formulae.html)、[load_workbook](https://openpyxl.readthedocs.io/en/stable/api/openpyxl.reader.excel.html) |
| XML 原值/类型 | 有界读取 XLSX ZIP 的 worksheet `<c r t s>`、`<f>` 文本和全部属性、`<v>` 存在性与文本、必要的 inline/shared string 引用；保留对应 ZIP part | 固定 wheel `worksheet/_reader.py:189–244` 会把数字转 int/float、共享字符串索引解码、日期转 datetime；`cell/cell.py:221–223` 的 `internal_value` 只是 `_value`。不能复原浮点词法、日期 serial、`<v/>` 与缺 `<v>` 的区别。公式共享定义还会展开，原 `<f>` 属性应另存。 |
| 格式/前导零 | `cell.number_format`、`style_id`，按当前需用的 font/fill/border/alignment/protection 记录或保留 style 对应关系 | 文本 `00123` 与数值 `123`+格式 `00000` 是两种事实；保留值和格式，不把展示零补到原始数字。格式代码不是通用 Excel 显示渲染器。[格式说明](https://openpyxl.readthedocs.io/en/stable/styles.html) |
| 日期/时长 | 解码值与 Python 类型、`is_date`、`number_format`、`wb.epoch`，同时保留 XML 原词法/原类型 | 1900/1904 两套 epoch；Excel 不含时区。不能只写 ISO 字符串丢原 serial；1900-02-29 无合法 Python datetime，需保留原值并出问题项。[日期说明](https://openpyxl.readthedocs.io/en/stable/datetime.html) |
| 合并表头/空值 | 常规 `read_only=False` 的 `ws.merged_cells.ranges`，记录左上锚点；XML `<mergeCells>` 可补录 | 合并非锚点会成为值为 None 的 `MergedCell`，不可把它当真实业务缺失，也不可用填充结果覆盖原件；固定 wheel `worksheet/_reader.py:394+` 与 `cell/cell.py:300+` 可核实。 |
| 外部工作簿链接 | `keep_links=True` 保留外部缓存；独立读取 workbook `externalReferences`、相关 `.rels` / `externalLinkPath` 并报告 | `keep_links=False` 不能用来隐藏存在过的外链。不要访问或刷新关系目标；普通网页 hyperlink 与外部工作簿依赖应区分。[加载说明](https://openpyxl.readthedocs.io/en/3.1/tutorial.html) |

`read_only=True` 节省内存，但返回 ReadOnlyCell，工作表维度还可能由生成方写错，必须显式关闭，不能默认它与完整工作表提供相同元数据。本阶段已有小输入/进程预算，可优先常规模式保证合并语义；若选流模式，合并范围和 raw XML 补录不能省略。[优化模式](https://openpyxl.readthedocs.io/en/stable/optimized.html)

## 建议的最小实现边界

仅新增 **openpyxl 3.1.5**，复用/显式锁定 **defusedxml 0.7.1**；`et-xmlfile` 随解析器锁定。不要为此加入 pandas、第二 XLSX 引擎、Excel/LibreOffice 服务、公式求值器或通用格式渲染器。

在现有独立加工边界新增 XLSX 适配器：同一不可变输入 → 有界 ZIP 检查/XML 原始单元格元数据 → openpyxl 公式视图 → 既有结果/问题产物。缓存若用 `data_only` 第二视图，应顺序处理以控制内存，仍以 XML 存在性为准；也可直接从原 `<v>` 保留缓存词法而省去第二视图。禁止保存回原 XLSX。该接口设计是初始调研建议，实际实现范围以 M3.3 Spec 为准。

输出至少能表达 raw 值/原类型、解码值/类型、格式、公式原文/属性、缓存是否存在/原文/解码值、日期 epoch、合并范围和外部依赖位置。缺缓存、外链、异常日期等独立列问题；不生成 0、不重算、不确认缓存新鲜。

字段、单位、期间由显式配置或人工项及证据单元格表达，不能把某个格式/标题识别规则当成行业事实。未配置、无法确认或冲突时标 `needs_review`，不猜测“元/万元”“2024/2025”。不引入当前 Spec 之外的自动领域映射系统。ZIP 大小/展开总量/条目/最大实际单元格与范围/超时继续受既有处理边界约束，不能只检查压缩文件大小。

## 外部小样本：英国官方 BPE 2025

发布方 **Department for Business and Trade**，发布页时间 **2025-10-02**，附件名 `BPE_2025_detailed_tables.xlsx`；发布页标 620 KB。[固定发布页](https://www.gov.uk/government/statistics/business-population-estimates-2025)、[固定附件](https://assets.publishing.service.gov.uk/media/68dbccc9c487360cc70c9f4e/BPE_2025_detailed_tables.xlsx)。未下载整个年度系列或 ODS。

data.gov.uk 条目标 OGL，发布页页脚指定 **OGL v3.0**，本轮未看到附件例外说明；复用时应保留提供方/标题/版本/来源和许可链接，且不得暗示官方认可。[机构目录许可](https://www.data.gov.uk/dataset/3f1ddf7f-3f21-4547-8b3b-d74f7c468bee/business_population_estimates_for_the_uk_and_regions)、[OGL v3 条款](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/?adhoc_referrer=4194000833560)。未指定单独署名时可采用许可要求的 `Contains public sector information licensed under the Open Government Licence v3.0.` 并补数据来源。

本次 HEAD 200：`Content-Length=634622`，MIME 为标准 XLSX，`Last-Modified=Tue, 30 Sep 2025 12:27:53 GMT`；单文件已保存 `.tmp/BPE_2025_detailed_tables.xlsx`，**SHA-256 `223790dfd61d41d5866b747f2ea24535cef0db754ee261ae9a2d88bba9f478d7`**。这是下载附件的静态核查，未当作加工器业务测试。

ZIP 静态计数：146 项、展开 4,041,363 字节、33 worksheet（Contents、notes、Table 1–30 与 Table 31 SIC 2007）、82,932 个 `<c>`；选定 worksheet XML 中 **0 个 `<f>`、0 个 mergeCell**。存在 1 个外部工作簿引用及其 `.rels`，目标为旧 2022 工作文件的 file/UNC 路径，未访问目标。此事实来自已固定附件，不由公开发布页推测。

**样本不能当“无外链全通过”基线。** 适合验证真实多 sheet、数字/单位/注释、原值定位与外链人工项；公式缓存、合并、日期、前导零等仍需项目原创已知真值样本分别覆盖。不得为让样本通过而删外链或重存官方附件。后续实现若要收为正式验收样本，应移入既有 E 盘 samples 约定位置并登记 hash/许可/真值范围；本记录不修改样本清单或宣称这些场景已经通过。

## 后续采用与实测补充

以下补记不改写初始只读研究：本轮已在E盘独立环境安装Python3.12.10/openpyxl3.1.5/defusedxml0.7.1/et-xmlfile2.0.0并跑通29真实场景及生产CLI链路。运行清单和锁摘要、样本及有限真值、失败/修复与未覆盖项见[M3.3自检](../development/stages/m3-3/self-check.md)，独立验收尚未执行。保留单位/期间声明、明确标签线索及待人工项，不把研究建议当自动领域映射。

原创外链XML修正依据来自实际下载的[Ecma Part4官方包](https://ecma-international.org/wp-content/uploads/ECMA-376-4_5th_edition_december_2016.zip)内Transitional `sml.xsd`：ExternalBook可以省略sheetDataSet，但该节点出现时至少有1个sheetData；原空容器不合法。XSD来源/摘要和类型定义保存在M3.3证据`ecma-external-schema.json`，未为通过测试删除外链。[Ecma标准入口](https://ecma-international.org/publications-and-standards/standards/ecma-376/)
