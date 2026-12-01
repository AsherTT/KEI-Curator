# M4.2b：Hugging Face 固定提交快照接入

2026-11-17。**candidate-03修复经DS实际复测及GPT技术核验通过，整步独立验收仍awaiting_glm。** DS为本步原开发者，GPT修复新候选不抹去其参与历史；GLM仍not run，见[裁定及证据边界](codex-report-audit-03.md)。[修复自检](self-check-03.md)、[固定交接](incremental-handoff-03.md)及DS原报告保留其历史对象；不因478项通过直接解除独立门禁。

## 范围与策略

接入 Hugging Face dataset 仓库的**指定单个文件**，先把可变分支解析为完整 40 位 commit SHA，再按该 SHA 获取。沿用 M4.2a 的固定快照契约：内容下载使用完整、有界、无条件GET，响应字节SHA-256作为revision；元数据按官方API精确查询，不把元数据POST说成内容GET。

**技术路线（用户已定）：复用现有 stdlib 有界 HTTPS，不引入 `huggingface_hub` SDK。** 理由与实测依据见[方案对比记录](#技术路线决定)。因此本步只能称“按 HF 官方 API/resolve 协议接入”，**不得称 SDK 实测**。

不做：SDK 安装、`datasets`/`transformers`/`torch`、整库 snapshot、gated/私有仓库凭据、下游加工、Dagster、正式 UI。

## 为什么不用 SDK

1. **预算边界**：SDK 下载 API 没有业务级文件数、硬字节上限与总任务截止参数，关键安全边界须在外层另包一层。
2. **缓存回退**：`hf_hub_download` 默认对已有 SHA 缓存提前返回，HEAD 失败时也可能回退缓存；需 `force_download=True` 才能保证在线确认。stdlib 方案无此层。
3. **依赖成本**：`backend/.venv` 现无 `huggingface_hub`/`hf-xet`；引入将新增约 8 个直接依赖与 `hf-xet` 4MB wheel，并需重锁 967 行 `uv.lock`，而 `uv` 不在 PATH。
4. **控制权**：现有 `official.py` 的 `_read`/`_header`/`_raise_status` 已实现强制 identity、Content-Length 校验、流式上限、多值头拒绝与 429/401/403 分类，可直接复用。

协议行为以 `huggingface_hub` v2.4.0 固定提交 `3739729b86489e4ae28b5a62e622be320b141493` 为**只读参照**，源码副本保存于 `.tmp/m42b-research-20261116/`。

## 上游协议事实（实测）

```
GET https://huggingface.co/api/datasets/{repo}/revision/{URL编码后的branch}
  → 200 JSON: sha(40 hex) / private / gated / tags(license)

POST https://huggingface.co/api/datasets/{repo}/paths-info/{sha}
  form: paths=<指定文件路径>&expand=false
  → 200 JSON: 目标文件的 path / type / size（不遍历根目录或分页目录）

GET https://huggingface.co/datasets/{repo}/resolve/{sha}/{path}
  → 307 Location: /api/resolve-cache/datasets/{repo}/{sha}/{path}?etag=%22...%22
  → 200  Content-Length / X-Repo-Commit / ETag
```

**关键约束**：本轮小文件实测resolve返回307、跳到**带query string**的`resolve-cache`；实现也接受合法直接200，不把样本行为宣称为所有文件必然行为。现有 `official._validate_url` 禁 query、禁重定向，故 HF 必须有自己的受控跳转规则，**不能放宽官方源规则**。

## 检查（发现）语义

1. 用固定 `repo_id` + `revision`（分支名）请求仓库 API，限长、限时；仅使用显式HF回环代理（未设置则直连），不继承环境代理，不跟随任意重定向。
2. 校验：canonical `id` 与请求一致；`sha` 为 40 位小写十六进制；`private`/`gated` 为 false，否则明确 `access_denied`（**不自动重试**）。
3. 按固定SHA向官方paths-info POST提交唯一目标路径，只确认该文件及其size；支持目录内文件，不枚举整库、根目录或分页目录。分支名整体URL编码，支持feature/data这类斜杠分支，仍拒绝空分量与路径逃逸。
4. 用固定 SHA 请求 resolve；**仅允许 1 次**跳到同一仓库同 SHA 的 `resolve-cache`，其它任何重定向、跨 host、改 SHA 一律 `unsafe_redirect`。
5. 响应须带 `X-Repo-Commit` 且等于目标 SHA；不等则 `invalid_response`。
6. 强制 `Content-Encoding: identity`；仅接受单值chunked TE；拒绝异常/多值TE、TE与CL共存，以及非法/多值/矛盾Content-Length、非200。
7. 字节流式读取，超过max_bytes立即中止并invalid_response；元数据已证明文件超过1 MiB时提前file_too_large，业务层保留错误码，不落CAS、不推进检查点。
8. 以响应字节 SHA-256 作为 revision `sha256-<digest>`；**ETag 仅作证据，不当内容 SHA**。
9. 上游修改时间优先用 API `lastModified`；resolve 响应无 Last-Modified 时保留空，**不用检查时间补造**。
10. 429 保存脱敏 `rate_limited` 及 `Retry-After` 推导的最早重试时间；401/403 与 gated 不自动重试。 Retry-After同时支持秒数与HTTP-date；过去日期钳到当前时刻，无效值回退60秒。

## 预算

| 项 | 值 |
|---|---|
| 单文件硬上限 | 1 MiB（HF 专用，严于官方源的 10 MiB） |
| 单任务总内容 | 2 MiB |
| 文件数 | 1（每次检查仅目标文件） |
| socket timeout | 10 秒 |
| 总截止 | resolve_commit→check_file→fetch_file与受控跳转共用45秒单调时钟截止 |
| 并发 | 1 |
| 元数据响应限长 | 1 MiB |

**截止边界**：HTTP响应头/分块读取、显式代理CONNECT及TLS握手有截止监视，阶段之间扣减同一预算，结束时取消计时器。DNS解析及TCP系统建连仍受系统调用边界限制，不宣称整个进程可在精确45秒强制中断；回归使用缩短预算和真实本地慢网络验证，未等待完整45秒。内容预算以唯一文件为单位（1 MiB硬上限自然不超过2 MiB总内容）；两个元数据响应各自限1 MiB。

**不为迁就样本放宽预算。** 前期实测fka/prompts.chat的main prompts.csv为10,994,391字节、超1 MiB；本轮真实main超限检查也明确失败。默认main本身受支持，本轮README.md真实获取成功；两个历史CSV为74,565/84,053字节、内容不同且CC0，原始下载体均保留。

## 获取语义

沿用M4.2a：发现任务只记录discovered事实；获取阶段**只导入已固定的CAS字节，不再请求可变上游URL**。固定SHA从既有snapshot.requested_url的canonical resolve路径读取并校验repo/path/final_url；显式完整SHA必须同时匹配订阅值，默认main及分支保留原目标、不在恢复时重新解析。兼容旧固定SHA快照，无需新增字段或迁移。

- 重复申请复用活动/成功尝试；失败/中断后再申请新增尝试。
- 取得 PG 执行锁后才能 recover，不抢活执行者。
- 使用 Catalog 既有幂等导入；CSV 走现有 table 原件链路，**状态由既有质量规则判定**（结构合法则可为 `ready`，不合法则 `quarantined`）。`ready` 仅表示基础完整性检查通过，不代表语义正确；无论哪种状态都**不自动解析、不自动发布**。
- 许可在检查期间与 Catalog 导入事务中重新核验。
- 中断恢复后仍返回同一版本，不重复导入。

## 验收条件

| 面向 | 必须实际验证 |
|---|---|
| 真实来源 | 真实 HF 仓库 API + resolve 下载成功，记录许可/SHA/字节；两个固定历史 SHA 内容确实不同 |
| 固定性 | 默认main检查→获取闭环；分支移动后旧/新任务各取自身固定字节；目录内文件/斜杠分支；中断恢复不重解析main，显式SHA与旧快照兼容 |
| 网络边界 | 越界重定向、跨 host、改 SHA、超量、截断、压缩、206、错误 JSON、gated/私有均拒绝 |
| 预算 | 超1 MiB明确file_too_large、不落CAS/不推进检查点；累计阶段截止、慢body/header/chunk/CONNECT/TLS及计时器取消；记录DNS/TCP系统边界 |
| HTTP归因 | 429支持秒数/HTTP-date Retry-After；拒绝多值TE/CL、TE+CL及异常TE；业务层错误码不被改写为checker_failed |
| 幂等/恢复 | 重复/并发申请；真实子进程中断→recover→重试；导入已提交后中断不新增版本 |
| 许可/隔离 | 许可撤销阻断；CSV 按既有质量规则判定状态（合法可为 `ready`），不自动发布 |
| 回归 | 隔离 55433 迁移往返、ORM 对照、后端全量、OpenAPI/生成类型、前端单元/类型/构建 |

## 技术路线决定

2026-11-17，用户明确选择"复用现有 stdlib 有界 HTTPS"而非官方 SDK。评估依据为上述四项成本与对现有传输层复用价值的实测取舍；SDK 源码作为协议参照保留。本决定不宣称 SDK 在本机不可用或有问题，仅是适配选择。

### 决策二：HF 允许显式回环代理（用户 2026-11-17 选择 A）

实测：本机 `huggingface.co` **直连不可达**（全部超时），必须经本地代理 `127.0.0.1:7897`；而 `www.gov.uk` 可直连。这与 M4.2a "禁环境代理"规则冲突。

用户选择 A，收窄实施：

1. 代理**必须显式传入**（`KEI_HF_PROXY`），**不读** `HTTP(S)_PROXY` 等环境变量。
2. 只允许 `127.0.0.1` / `localhost` / `::1` 回环地址，端口 1–65535。
3. 拒绝带认证信息、非 http scheme、带路径/查询的代理值，错误码 `invalid_target`。
4. 该例外**只作用于 HF 连接器**，官方源仍 `ProxyHandler({})`。

这是本机网络环境的适配，不是安全规则的普遍放宽。

### 决策三：允许 `final_url` 带受控 query（用户 2026-11-17 选择 A）

本轮实测HF小文件的resolve以307跳到 `/api/resolve-cache/...?etag=...`，而 `HttpSnapshot` 契约原禁止任何 query。用户选择 A。

实施：契约层去掉对 query 的绝对拒绝，改为**只拒绝超长查询串（>2000）**；是否允许该 query 由连接器在**实现层**严格校验——官方源仍禁止 query 且不跟随重定向，HF 只允许与预期 resolve-cache 前缀完全一致的那一次跳转。`final_url` 如实记录实际到达地址，不篡改为无 query 的逻辑地址。

### 决策四：跨 host CDN 跳转一律拒绝（开发方判断，已记录）

实测 HF 对 Xet 存储的新文件会 **302 跳到外部 CDN** `us.aws.cdn.hf.co`，且该响应**不返回 `X-Repo-Commit`**。

本步选择**拒绝跨 host**：`_is_allowed_jump` 只允许 `huggingface.co`。理由：跳到第三方 CDN 等于把内容源交给不受控域名，且丢失 commit 绑定头。代价：**只支持经 HF 自身 resolve-cache 提供的小文件**（本步 1 MiB 预算本也只面向小文件）；超预算文件在 `check_file` 发现阶段即以 `file_too_large` 拒绝，不再等到下载。

## 边界

- 不引入任何新运行依赖，不修改主backend依赖与uv.lock；candidate-03相对candidate-02无API字段或数据库迁移变化。
- 仅支持公开、非 gated 的 dataset 仓库单文件；不支持 model 仓库、不支持整库下载。
- 不承诺上游永久可用；限流与配额以实际响应为准。
- 本步自检后固定候选、设 `awaiting_glm` 并停下，交未参与开发的角色独立复测。
