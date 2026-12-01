# M5 知识库与统一数据服务原型

2026-11-27 · **关键流程已确认**。直接用浏览器打开 [index.html](index.html)。数据、许可及状态均为合成样例，刷新即重置。外框沿用已批准的银墨灰 Portal，真实入口沿用 `/portal/knowledge`。 [设计批准记录](../../docs/design/direction-approved.md#m5-知识库与统一数据服务) · [开发路线](../../docs/development/roadmap.md)

## 原型怎么试

1. 在「文档检索」搜索「巡检」，选中第二条查看手册 v3 第 12 页第 1 段。点「固定此引用」，查看来源、许可、质量和定位，下载示例清单。
2. 在「表格查询」选择松湾园区和 2026 年 8 月。查询结果为 v2「月度汇总」第 6 行，发电量缺失。固定后可下载示例 CSV 和清单。修改查询条件再打开顶部「交付清单」，仍可获取当时固定的那一行。
3. 在「图片与数据集」选择「组件热斑」和「验证集」。固定 COCO v5 的结果后，清单列出成员 `roof-037`。缩略图是合成的标注示意。
4. 先固定手册 v3，再从「演示场景」选择「固定版本撤回」。检索可发现仍已发布的 v2，原 v3 清单显示撤回。也可试来源许可撤销、新版质量失败、读取失败后重试，以及重建演示索引。

桌面可并排阅读列表和引用，窄屏点开引用进入单面板。交付清单保留最近一次主动固定的结果。

## 已确认的最小范围

M4 已验收的资产目录、发布、加工产物和受控下载提供基础。M5 让使用者从这些已发布资产查找证据、按字段查询数据、筛选标注集，并按固定版本获取结果。产品现在的知识服务入口处于建设态。 [M4 收口记录](../../docs/development/stages/m4-4/m4-final-review-2026-11-27.md) · [现有入口](../../frontend/src/features/portal/PlannedModulePage.tsx)

| 建议顺序 | 首批交付与范围 | 正式验收 |
|---|---|---|
| M5.1 文档检索与引用 | 复用 PostgreSQL 和 M3 的文档派生结果，首批支持已发布的文本与 PDF。返回原件版本、适用的派生发布 ID、页段或文本段落、节选、来源、许可与质量说明。先交付带引用的关键词检索和其 API。 | 用经人工标注的中文查询集核对专有名词、编号、中英混合、多页同词、无匹配与无权访问。记录 Recall@5 与无结果误命中，逐条核对返回引用的版本、位置和证据内容。实测发布、坏批次、撤销、撤回、重建及中断恢复。 |
| M5.2 结构化表格查询 | 对固定发布版的 CSV 与 XLSX 使用有限字段筛选和分页，保留单位、期间、缺失值及工作表或源行坐标。由同一受控接口返回查询结果和 CSV。 | 核对字段类型、单位、期间、重复及空值。在浏览器与 API 执行相同条件，比较行号、数据和下载内容。查询后撤销许可或撤回版本时复验旧结果获取。 |
| M5.3 图片筛选与固定交付 | 首批用一个已发布 COCO 标注集，按类别和数据划分筛选。交付清单固定发布 ID、筛选条件、成员和质量说明，成员下载复用受控路径。 | 按原发布清单比对成员、标注和划分。测试同资产新版本上架、权限变更、空筛选及两种访问入口。三类结果都能按原固定版取得质量与来源说明。 |

- 发现结果使用每资产当前仍可用的已发布版本。引用、查询与下载链接一经固定，始终绑定当时的版本和选中范围。旧发布能否取得由它本身的状态和当前来源授权决定。已有原件与派生发布各有对应的准入和完整性检查。 [原件目录](../../backend/src/kei/modules/catalog.py) · [派生交付](../../backend/src/kei/modules/releases.py)
- 每次查询、打开引用和下载都以当前的来源授权及发布状态为准。先过滤受限内容，再生成节选、结果数或媒体预览。重点复验撤回时已有清单和旧索引、并发读取与重试。撤销约束后续服务请求，先前已下载的数据由使用方保管。
- 索引从固定发布对象和可定位的派生产物重建，记录输入摘要与索引版本。整批构建并校验后切换，失败保留上一可用构建。读时仍复查授权。缺页段或质量证据时显示缺口。
- 第一轮先解决可核查的证据定位、字段查询和固定清单。中文语义检索的增量由真实样本评测决定。Curator、多人账号及部署沿用 M6、M7 的安排。

## GitHub 参考与取舍

2026-11-27 查询 GitHub 仓库元数据。下表记录当时的 Star、最近推送日期（UTC）及许可证。当前原型复用仓库已有的视觉与文档组织，搜索和查询均用内存样例。

| 方案 | 维护和许可 | M5 建议 |
|---|---|---|
| PostgreSQL 全文检索、pgvector | pgvector 约 23.8k Star，11-27 推送，PostgreSQL License。 [仓库](https://github.com/pgvector/pgvector) · [许可证](https://github.com/pgvector/pgvector/blob/master/LICENSE) | 先在已用 PostgreSQL 上量测中文关键词和引用定位。pgvector 用于后续混合检索对照，需额外验证扩展、嵌入模型和召回。 [全文检索文档](https://www.postgresql.org/docs/current/textsearch-controls.html) |
| jieba-rs、ParadeDB | jieba-rs 996 Star，10-15 推送，MIT。ParadeDB 约 9.6k Star，11-27 推送，社区版 AGPL-3.0。 [jieba-rs](https://github.com/messense/jieba-rs) · [ParadeDB](https://github.com/paradedb/paradedb) | 用人工样例验证分词、领域词和词组。优先评估可单独替换的分词器。ParadeDB 作 BM25 对照，其许可证和运行环境带来额外集成工作。 |
| DuckDB | 约 43.4k Star，11-26 推送，MIT。 [仓库](https://github.com/duckdb/duckdb) | 支持 CSV、Parquet 等文件分析。首批表格先复用已批准的固定产物和受限字段查询。数据量或查询需要达到现有路径瓶颈后再量测 DuckDB。外部文件访问是独立的运行边界。 [运行限制](https://www.duckdb.org/docs/2.0/operations_manual/securing_duckdb/overview) |
| TanStack Table | 约 28.6k Star，11-24 推送，MIT。 [仓库](https://github.com/TanStack/table) | 参考受控字段过滤和分页交互。简单查询沿用现有界面组件，服务端执行过滤和授权。 [过滤文档](https://tanstack.com/table/v8/docs/guide/column-filtering) |
| OpenFGA | 约 6.2k Star，11-25 推送，Apache-2.0。 [仓库](https://github.com/openfga/openfga) | 本机单用户沿用来源准入与发布规则。未来有跨用户对象授权需求时再评估关系授权和缓存一致性。 [一致性文档](https://openfga.dev/docs/interacting/consistency) |

## 验证记录

本轮由本机 Codex `gpt-6.2-sol / max` 开发及自检，工作区为 `codex/m3-processing`，HEAD `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`。现有协作账本 revision 116 通过原入口核对，正式的小阶段候选及独立验收待流程确认及实现后登记，当前为 `not run`。

Chrome 158.0.8127.38 离线打开，16 组操作通过，6 次样例文件实际落盘并核对内容。检查了桌面结果与引用并排、390 像素单面板和焦点恢复、320 像素无整页横向溢出。390 像素视口中表格的 445 像素内容在 360 像素容器中独立滚动。读取失败由原型模拟，页面实测没有 HTTP 请求和控制台错误。 [运行记录](../../.tmp/m5-prototype-20261127/evidence/verification.json) · [桌面](../../.tmp/m5-prototype-20261127/evidence/desktop-documents.png) · [窄屏引用](../../.tmp/m5-prototype-20261127/evidence/mobile-citation.png) · [撤回](../../.tmp/m5-prototype-20261127/evidence/desktop-withdrawn-delivery.png)

核对原型 SHA-256 `10c00d1fb95c2cce13790793e003d525c5350e951751a3bf20b0955e4188e54b`，自检回执 SHA-256 `a8db710969d64da69c3dbbe51c9cfa591490b9adfe047f988f6e9e6099b83568`。
