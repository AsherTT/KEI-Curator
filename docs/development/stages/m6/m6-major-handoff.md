# M6 大阶段全量验收与双轴代码审查交接（`M6/candidate-01`）

2026-12-02。M6 下属两个小阶段已先后通过独立验收、GPT 代码级技术复核与视觉终审：
- **M6.1 多轮对话与已有数据检索**：`M6.1/candidate-01` 已验收（[M6.1 最终复核](m6-1-final-review.md)）；
- **M6.2 缺口调查、来源准入与受控获取**：`M6.2/candidate-05` 已验收（[M6.2 最终复核](m6-2-final-review.md)）。

现按大阶段规则冻结 **`M6/candidate-01`**（覆盖 M6.1 + M6.2 全部 38 个核心源码、迁移、测试、OpenAPI 与规格文件），交由 **DeepSeek (`dsh`, READ-ONLY)** 执行 **Wave 3 M6 大阶段全量回归、统一 M6.1+M6.2 `bcdp_*` 浏览器实测与 Standards/Spec 双轴代码审查**，随后由 **GPT (`codex`, READ-ONLY)** 执行大阶段技术复核，最终生成 `m6-human-review.md` 停下交由用户大阶段人工审查。

## 1. 冻结对象

- 分支：`codex/m3-processing`，基线 HEAD `b59ebaacc7edb1d1a50897369dc2d2510a6e77e0`（M6.1 已提交至历史基线，M6.2 为工作区未提交改动）
- 候选清单：`E:\Codex存储\KEICurator-m6-major\candidate-01\SHA256SUMS`（38 文件，SHA-256 `172d2dd70489dc3367e251dd1067d5a873393204f6da54080dbc434bfef368f6`）
- 候选 JSON：`E:\Codex存储\KEICurator-m6-major\candidate-01\manifest.json`
- 规格依据：[M6 总规格](spec.md)、[M6.1 规格](m6-1-spec.md)、[M6.2 规格](m6-2-spec.md)、[Harness 与平台边界](../../../decisions/0001-harness-and-platform-boundaries.md)

## 2. DeepSeek (`dsh`, READ-ONLY) 大阶段验收范围

所有临时脚本、日志、证据与截图统一落盘 `E:\Codex存储\KEICurator-m6-major\deepseek-major-01\`（严禁写 C 盘），仅写入两份仓库报告：
- 全量验收报告：`docs/development/stages/m6/m6-major-acceptance-report.md`
- 双轴代码审查报告：`docs/development/stages/m6/m6-dual-axis-code-review.md`

验收内容：
1. 入场/收尾核对 `M6/candidate-01` 全部 38 文件零漂移。
2. 隔离 `55433/kei_curator_test` 全量后端回归（`ruff check`、`ruff format --check`、`mypy`、Alembic `0009→0010→0009→head`、全量 `pytest` 638+ passed / 0 skipped）。
3. 前端工程全检（`scripts/frontend.ps1 -Action check`：`oxlint` 87 文件 0/0、`node --test` 27/27、`tsc + vite build`）。
4. 使用指定 **`dsh-browser-cdp` 插件工具（`bcdp_*`，严禁直连 WebSocket 绕过插件）** 连接隔离真实 `55433` API + Vite preview，完成 M6.1（已发布数据检索 + `EvidenceCard` + 固定证据下载）与 M6.2（缺口调查 + 两步确认 + 刷新恢复 + 质量门禁）的整合端到端冒烟，核对 1440×900 与 390×844 零横向溢出并逐张 `read_image` 目视确认。
5. 按 `.agents/skills/code-review/SKILL.md` 完成 M6 完整代码面（`git diff b59ebaa` + M6.1 Curator 模块）的 **Standards / Spec 双轴代码审查**（两轴严格分离，不合并、不跨轴重排）。
6. 完整清理临时服务、销毁临时 schema、`55433` 停回 `shut down`、确认全部端口释放与 `55432` 未触碰。
