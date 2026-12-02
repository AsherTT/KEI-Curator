# M6.2 最终技术复核与小阶段收口（`M6.2/candidate-05`）

2026-12-02。`M6.2/candidate-05` 已完成 DeepSeek（`dsh`，READ-ONLY）五轮独立复验（含指定 `dsh-browser-cdp` 插件 `bcdp_*` 实测）、GPT（`codex`，READ-ONLY）代码级技术复核与 Gemini 视觉/体验终审，**M6.2 小阶段全部验收门禁通过（`passed`）**。

按用户明确的阶段规则（“大阶段才停”），本小阶段保留未提交改动，不做未经授权的 `git commit` / `git push`，直接连续进入 **Wave 3（M6 大阶段全量验收与 Standards/Spec 双轴代码审查）**。

## 1. 最终候选身份

- 分支：`codex/m3-processing`，基线 HEAD `b59ebaacc7edb1d1a50897369dc2d2510a6e77e0`
- 冻结候选：`M6.2/candidate-05`（32 个产品与规格文件）
  - 清单：`E:\Codex存储\KEICurator-m6-2\candidate-05\SHA256SUMS`（SHA-256 `2c56b58f7c5b5aef107e9690519e8bddffa795a4fbe0fb41abeb1b3dc33c2869`）
  - 后端与 OpenAPI 21 文件快照：`E:\Codex存储\KEICurator-m6-2\backend-candidate\SHA256SUMS`（SHA-256 `c54f62e27f16f81dd177ff3dd1bf2fa39d034b1df50eb9b7496d8f35cac38533`），自 `candidate-01` 至 `candidate-05` 全程零字节漂移。

## 2. 完整五轮验收与复核链路

| 轮次 | 交接 | DeepSeek 独立验收 | GPT 只读技术复核 | 关键进展 |
| --- | --- | --- | --- | --- |
| candidate-01 | [m6-2-handoff.md](m6-2-handoff.md) | [m6-2-independent-test-report.md](m6-2-independent-test-report.md) | `E:\Codex存储\KEICurator-m6-2\m6-2-gpt-tech-review.md`（`failed`） | 后端 638 pytest、Alembic 0009⇄0010、真实 GOV.UK 634,622 B XLSX 链路与 25 张浏览器截图通过；检出前端 P1 慢读竞态、5 项 P2 与双入口计量重复计数 |
| candidate-02 | [m6-2-handoff-02.md](m6-2-handoff-02.md) | [m6-2-independent-test-report-02.md](m6-2-independent-test-report-02.md) | `E:\Codex存储\KEICurator-m6-2\m6-2-gpt-tech-review-02.md`（`failed`） | 补齐精确双入口计量（父 Agent 10 次 + Portal 1 次，CNY 0）与直接 M5 5 次计时（中位数 `384.648 ms`、`equal=true`），P2-1~P2-5 与 1440/390/320 零溢出获采纳；GPT 探针复现轮询停住、旧下载覆盖新轮次、刷新按钮卡死 3 项竞态 |
| candidate-03 | [m6-2-handoff-03.md](m6-2-handoff-03.md) | [m6-2-independent-test-report-03.md](m6-2-independent-test-report-03.md) | `E:\Codex存储\KEICurator-m6-2\m6-2-gpt-tech-review-03.md`（`failed`） | 3 项正向竞态与原 P1-A/P1-B 5/5 通过；GPT 探针复现反向时序（先提交再下载、先刷新后轮询）2 项 P1 |
| candidate-04 | [m6-2-handoff-04.md](m6-2-handoff-04.md) | [m6-2-independent-test-report-04.md](m6-2-independent-test-report-04.md) | `E:\Codex存储\KEICurator-m6-2\m6-2-gpt-tech-review-04.md`（`failed`） | 升级全序单调读序列与同步写互斥闭合两项反向 P1；GPT 探针检出旧轮询 401/404 先到且较新刷新随后成功时丢失 `task_id`，并指出四轮未直调 `bcdp_*` 插件 |
| candidate-05 | [m6-2-handoff-05.md](m6-2-handoff-05.md) | [m6-2-independent-test-report-05.md](m6-2-independent-test-report-05.md) | `E:\Codex存储\KEICurator-m6-2\m6-2-gpt-tech-review-05.md`（**`passed`**） | 新增 `canApplyError` 与 `syncTaskId` 闭合 401/404 恢复；前端 87 文件 `oxlint` 0/0、**27/27** 单测通过；DeepSeek 全程经 `bcdp_*` 插件完成 4 项浏览器实测；GPT 内存探针与证据复核全部通过 |

## 3. M6.2 必测矩阵终审结论

| 矩阵项 | 裁定 | 采纳证据 |
| --- | --- | --- |
| `investigation` | **passed** | 调查与待授权阶段 12 张业务表零写入；结构化多候选字段齐全；条件/用途变更后旧提案返回 `409` |
| `authorization` | **passed** | 无权限调用方 `403` 零写入；`external` 用途拦截；两步确认与准入后撤权 `409` 及 UI 红色阻断禁用 |
| `acquisition_lifecycle` | **passed** | 真实 GOV.UK XLSX（634,622 B，33 可见页签）发现→准入→获取→隔离→解析→人工核对→派生发布→固定下载（URL/头/字节三值 SHA 一致）→撤回 `409` 全通，绝不提前交付 |
| `idempotency_recovery` | **passed** | 重复 `admit`/`acquire` 唯一建单、重启 API 完整恢复 `turns` 与关联、取消留痕；前端正向/反向并发与 401/404 恢复经 27 项单测、GPT 探针及 `bcdp_*` 浏览器实测全部通过 |
| `entrypoints` | **passed** | 真实本地 `Qwen3-4B` 父 Agent（9 次父模型 + 1 次规划器，`33,618.38 ms`）与 Portal（1 次规划器，`3,796 ms`）合计 11 次调用、`37,414.38 ms`、`CNY 0`；直接 M5 5 次计时中位数 `384.648 ms` 且 `equal=true` |
| `regression_ui` | **passed** | 隔离 `55433` 后端 638 pytest / Ruff / format / mypy / Alembic 全过；前端 `oxlint` 87 文件 0/0、27/27 单测、`tsc + vite build` 通过；`bcdp_*` 插件实测与 1440/390/320 零横向溢出截图经 Gemini 视觉终审通过 |

## 4. Gemini 审美与体验终审

已逐批目视查验 `deepseek-acceptance-01/02/03/04/05` 全部关键 1440×900 桌面与 390×844 / 320×640 窄屏截图：
- 严格延续 8898 银墨灰（`graphite`）与 shadcn 语义令牌，桌面双栏（对话区 + 右侧「当前需求 / 获取任务」摘要栏）和窄屏顶部 `<details>` 折叠条层级克制清晰，无横向溢出（`overflow_x = 0`）。
- 候选对比卡、准入确认表单、提交获取确认卡、四阶段进度卡、四条精确参数深链、`RouteErrorBoundary` 与红色授权/质量阻断态视觉反馈明确，**审美与交互终审通过**。

## 5. 保留边界与后续动作

- **可接受残余边界**：Roboflow 带现场凭据实测（本机未配置 `KEI_ROBOFLOW_API_KEY`）与 Hugging Face 真实远端为 `not run`，分别由后端固定版本/许可阻断单测与本地 HTTP fixture 覆盖，规格要求的“至少一条真实受控外部来源全链路”已由 GOV.UK 满足；4B 本地小模型对第 3 条快捷示例存在 `table/dataset` 分类抖动观察项，不阻断规格。
- **环境隔离**：全部 13 个跟踪端口释放，`55433` 为 `shut down`，`55432` 未被触碰且控制文件/PID 摘要一致，`KEICurator-demo` 未动。
- **下一步**：解除 Orca 门禁 `gate_0eb9e3679049`，立即冻结 `M6/candidate-01` 并进入 **Wave 3（M6 大阶段全量验收 + DeepSeek Standards/Spec 双轴代码审查 + GPT 技术复核 + 产出 `m6-human-review.md` 交由用户大阶段人工审查）**。
