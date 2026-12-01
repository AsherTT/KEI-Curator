# M4.2a 官方来源窄调研

2026-11-16，北京时间。GPT 研究子代理；按 research 技能读取一手材料。研究原始副本及HTTP body位于E盘证据区；本文由主任务归入研究目录，不代表业务验收。研究未改生产代码、数据库或服务，不运行code-review。读过 M4 Spec、2026-11-15 持续取数调研及当前平台设计。结果是实现输入，不是 M4.2a 业务验收。

## 本步最终选型：官方Content API正文JSON与XLSX

主任务生产实现前继续真实取数，发现统计HTML的csrf-token/csp-nonce等随机渲染信息会变化，原始HTML摘要差异不能直接解释为统计修订。因此将正文资源改为官方Content API原始JSON；该接口由GOV.UK官方提供正文及元数据，明确适合保持内容更新，数据仍按OGL及声明例外处理。[官方API说明](https://content-api.publishing.service.gov.uk/)

最终[正文JSON端点](https://www.gov.uk/api/content/government/statistics/business-population-estimates-2025/business-population-estimates-for-the-uk-and-regions-2025-statistical-release)于2026-11-16T05:14:53Z真实连续GET两次，均HTTP200/93502字节/SHA `6fb3e7bb21fa8c90f18786aeedb5eacdeabf91ccebbadf067149f127091af0e6`。原字节完整保存，没有抽取正文或剔除字段；实际响应含`details.body`、`document_type=html_publication`及带时区`updated_at`。修改时间不是发布日期。JSON/XLSX本轮总计728124字节；不保证未来永不变化或无元数据变化，正式链路以实际快照为准。

以下HTML初选与304探针按原始研究事实保留；生产策略为无条件完整GET及SHA，未采用304缓存捷径。新增原始证据为E盘研究目录中的`content-api-probe.json`和`content-api-1.json`、`content-api-2.json`，随候选另行冻结。

## 初选方案及调整前事实

建议固定 **英国 DBT Business population estimates 2025 的官方统计正文 HTML + 同页 XLSX** 两个资源。下载原始 HTTP body，保留 URL、实际响应时间、响应验证器、字节与 SHA-256；正文不在连接器内抽取或改写。两资源总计 897252 字节，采用完整小文件重取即可，不必首轮实现断点续传。发布页是发现和许可上下文证据，不当作统计正文资源。上游 URL 不能证明不可变，故本地 SHA 固定已获取快照；不存在上游不可变 revision 时明确留缺。[官方发布页](https://www.gov.uk/government/statistics/business-population-estimates-2025)

采用 stdlib `urllib.request`/`http.client` 可满足这个窄范围。现有 `backend/pyproject.toml` 只有 dev 组的 `httpx2>=2.0,<3.0`，不能由开发环境有包推导生产已有依赖。不要为两份小文件临时引入完整爬虫或切换 HTTP 栈。明确 TLS、逐跳出站白名单、禁环境代理、请求/读取预算；urllib 的 socket timeout 不是整个任务截止，须另记总预算。[Python 3.12 官方文档](https://docs.python.org/3.12/library/urllib.request.html)

## 先查 GitHub 成熟方案

2026-11-16T05:05Z 直读 GitHub 官方 API；原始 JSON 为 `github-*.json`。`pushed_at` 只表示仓库推送，不代表稳定发布，Star 只表示热度。GitHub 插件调用因参数绑定失败，改用公开 API 只读取得同一官方元数据。

| 项目 | Star / pushed_at / 归档 | 取舍 |
|---|---|---|
| [psf/requests](https://github.com/psf/requests) | 54716 / 2026-11-02T16:55:12Z / false | 活跃、成熟，Apache-2.0；[官方支持分块流读取](https://requests.readthedocs.io/en/latest/user/advanced/#body-content-workflow)，但本轮无新增依赖必要。 |
| [encode/httpx](https://github.com/encode/httpx) | 15798 / 2026-10-02T12:53:43Z / false | BSD-3-Clause；[官方 stream/iter_raw](https://www.python-httpx.org/quickstart/#streaming-responses)可复用，但本机并未声明该包。不能只据二手评论称整个项目已弃用。 |
| [pydantic/httpx2](https://github.com/pydantic/httpx2) | 1655 / 2026-11-14T06:29:51Z / false | BSD-3-Clause；近期活跃，热度低于前两者，已经是本机 dev 工具。若将来需要 runtime 接入，由 root 明确修改依赖，不隐式引用 dev 包。 |

一手元数据：[Requests API](https://api.github.com/repos/psf/requests)、[HTTPX API](https://api.github.com/repos/encode/httpx)、[HTTPX2 API](https://api.github.com/repos/pydantic/httpx2)。以上软件许可与 BPE 数据许可完全分开。

## 真实资源与获取证据

下载使用 E 盘既有 Python 3.12 虚拟环境与 stdlib，`ProxyHandler({})`，`Accept-Encoding: identity`，拒绝自动重定向；单请求 20 秒 socket timeout、循环 40 秒检查预算、2 MiB 最大 body。探针是调研脚本，不应原样认作生产安全实现；慢速读取的严格总截止、故障恢复与 SSRF 负例未在此实现验收。

| 资源 | URL | UTC获取时间 | HTTP / 实际字节 / SHA-256 |
|---|---|---|---|
| 统计正文 | [固定HTML](https://www.gov.uk/government/statistics/business-population-estimates-2025/business-population-estimates-for-the-uk-and-regions-2025-statistical-release) | 2026-11-16T05:05:05.700233Z | 200 / 262630 / `0bff0fc94fb8be9004ce6d5738e06d84f0ea9980509038d37b66f12ed596098b` |
| 详细表格 | [固定XLSX](https://assets.publishing.service.gov.uk/media/68dbccc9c487360cc70c9f4e/BPE_2025_detailed_tables.xlsx) | 2026-11-16T05:05:06.719379Z | 200 / 634622 / `223790dfd61d41d5866b747f2ea24535cef0db754ee261ae9a2d88bba9f478d7` |

正文域名为 `www.gov.uk`；附件域名为 `assets.publishing.service.gov.uk`。本次两者均未重定向，没有 Location；不是说未来永不重定向。应固定适配器资源路径/标识，不让用户任意 URL 进入允许域名。许可证据另涉及 `www.data.gov.uk`、`www.nationalarchives.gov.uk`，不需因此允许生产连接器任意访问这两域名。

正文 `ETag=W/"0bff0fc94fb8be9004ce6d5738e06d84"`，未给 Last-Modified；XLSX `ETag="68dbccc9-9aefe"`，`Last-Modified=Tue, 30 Sep 2025 12:27:53 GMT`。两者带各自 If-None-Match 再取都真实返回 304、0 body。304 只更新检查事实并引用已验证完整快照；`probe-results.json` 中空 body 的 SHA 不是资源 hash。ETag 是 opaque validator，不当 SHA；弱验证器不保证字节完全相等，若产品承诺每次字节级一致，需定期/显式完整 GET 比较。[RFC 9110 §8.8.3](https://www.rfc-editor.org/rfc/rfc9110.html#name-etag)

## 数据许可证据

正文自带 © Crown copyright 2025 和 OGL v3.0 的明确许可说明，标明第三方版权例外；不是仅靠通用页脚推断。官方目录将 BPE 数据标 OGL 并直接列 2025 XLSX；下载 XLSX 的 sharedStrings 内也有其信息可按 OGL 复用、logo 除外的声明。[正文](https://www.gov.uk/government/statistics/business-population-estimates-2025/business-population-estimates-for-the-uk-and-regions-2025-statistical-release)、[官方数据目录](https://www.data.gov.uk/dataset/3f1ddf7f-3f21-4547-8b3b-d74f7c468bee/business_population_estimates_for_the_uk_and_regions)

本轮 **直接 HTTP 已成功获取 OGL v3.0 条款 HTTP200、10450字节**（`ogl-v3.html`，SHA `f5b2b9f2af63647cde889fa6c3508f5705925295b74912c68caa28dd37e64aa5`）；web 工具同 URL 403 不代表本机不能获取。条款允许商业/非商业复用及改编，并要求来源署名和许可链接，排除未授权第三方权利、个人数据、logo 等，并禁止暗示官方背书。未见这两资源另行声明的限制，不扩大到整站图片、商标或任意链接内容。建议保存发布方、标题、年度、原URL、许可URL，并附许可给定默认署名：`Contains public sector information licensed under the Open Government Licence v3.0.` [官方 OGL v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/)

## 更新和质量边界

- 这是2025年度发布，发布页给出 2025-10-02；本次下载时刻不是上游发布时间。未取得同 URL 真实历史修订对，故不宣称实测了真实历史改值；两次GET/304只证明本次无变化协议。现有2026-11-13 XLSX研究摘要与本次相同，仍不证明发布后从未改动。
- 两份资源可以各自完整固定，再以清单 SHA 固定同次检查的组合。若检查与后续获取分离，恢复应消费已保存快照；若需要重新请求而 hash 不同，要拒绝把新内容装入旧任务，另记发现。不要把 URL 年份或 ETag 伪装成不可变上游 revision。
- 表格内仍有 `xl/externalLinks/externalLink1.xml`；不访问其外链。已有 M3.3 记录说明它适合验证外链人工项，不是“质量全通过”基线。下载完仍走 M3 隔离/加工/核对，保留旧可交付版，不删外链使其通过。
- 限流、校验失败、同标识内容修订、进程中断、许可撤销、M3导入等仍需要生产实现与标清原创 fixture 的受控测试；本轮未执行，记 not run，不记 blocked。未访问55432/55433、没有安装包、没有接触demo。

完整原始证据为 `probe-results.json` 和相应 body；给 root 的小清单为 `manifest.json`。生产白名单、预算与持久任务契约仍由 M4.2a Spec 固定。

生产契约以[M4.2a Spec](../development/stages/m4-2a/spec.md)为准；本轮每次无条件完整GET，不实现304缓存捷径。原始证据保存在`E:/Codex存储/KEICurator/.tmp/m42a-20261116/research/`，交接时另随候选冻结；小清单见[证据索引](evidence/2026-11-16/official-http-research.json)。
