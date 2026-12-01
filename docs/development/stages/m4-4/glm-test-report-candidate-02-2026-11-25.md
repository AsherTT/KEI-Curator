# M4.4 候选 02 GLM 独立验收待测报告

2026-11-25 待测版。指定执行角色为 GLM，须为未参与 M4.4 开发的实际验收者。状态记录 revision 97 的正式实测和最终复核均为 `not run`。完成本轮实测后在报告副本中回填结果，并附原始证据，交 GPT 最终复核。[M4.4 Spec](spec.md) · [当前任务](../../../collaboration/current-state.md#当前产品任务) · [角色与验收规则](../../../collaboration/roles-and-workflow.md)

## 领用候选和环境

1. 在 `E:/Codex存储/KEICurator` 运行 `scripts/collaboration.ps1 context` 与 `check`。此候选为 `M4.4/candidate-02`，分支 `codex/m3-processing`，冻结时 base 和 HEAD 均为 `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`。确认当前任务仍指向本候选，记录实际分支、HEAD、未跟踪改动及执行者的模型和原生 DSH 会话 ID。[候选固定交接](codex-recheck-candidate-02-2026-11-24.md)
2. 冻结目录为 `.tmp/m44-focus-fix-20261124/candidate-02/`。测试前后复算清单和成员。源、实现成员分别核对冻结副本与实际运行源码，证据成员按清单原路径核对。Roboflow 运行使用源码摘要相符且装有标注运行环境的工作区。冻结目录未携带该运行依赖。[标注环境与真实样本复核](codex-supplementary-05-review-candidate-02-2026-11-25.md)

| 清单 | 成员数 | SHA-256 |
|---|---:|---|
| `source-manifest.json` | 179 | `b44ccc286eebba0dea860473dd3a06f2449b937f3a48f388f6260ff71bb9a023` |
| `implementation-manifest.json` | 29 | `7106562f0a2158ecf53e260b9712376a08b844671e9408da2e8beae30c7e3f5c` |
| `evidence-manifest.json` | 17 | `5b4e4e99c18e4974e45f57ecb4cb9f431eb03ba5f6fc05148e9356d6d7ae130a` |

3. 按固定交接核实 `127.0.0.1:55433/kei_curator_test`、角色 `kei_m3_audit`、实例 ID `7708048035022225280`、测试用途标记和租约。仅启动、清理和停止本轮拥有的服务及数据。保留 55432 和 demo，使用受保护入口替代通用 `scripts/backend.ps1 check`。本轮文件、临时目录、截图和下载保存到 E 盘新建的独立证据目录。

## 必测清单

| 任务卡检查项 | 执行与完成条件 | 结果 | 证据路径 |
|---|---|---|---|
| `subscription_workbench` | 在 DSH 工作台从已准入来源和同源资产创建订阅，核对日计划、暂停与恢复、暂停时手动检查、历史和另一条无变化检查。缺 Roboflow 凭据时显示原因，页面与接口只展示配置状态。 | `not run` | 待填写 |
| `three_source_workflows` | 独立执行官方来源、Hugging Face 和 Roboflow 的真实检查与固定获取。记录实际固定版本或快照、任务 ID、字节和摘要。官方源留存真实日检查、重启后显式获取与两次运行关联。受控夹具的成功和异常分别记录。 | `not run` | 待填写 |
| `fixed_acquisition_and_recovery` | 页面发起获取并读取尝试历史。复验 429 后按提示重试同一检查，按既有调度用例验证中断恢复和来源冷却。重复申请复用任务和原件版本，保留原失败与重试记录，无变化时无新增获取任务。 | `not run` | 待填写 |
| `delivery_and_processing_boundaries` | 保留已发布 v1 后从订阅页检查坏上游，在获取工作台申请固定获取并确认 v2 被隔离。点击获取 v1 后保存实际文件并核对摘要。撤销许可后分别验证新检查拒绝和旧版下载拒绝。通过获取详情打开 M3，核对实际加载本次固定版本及发布边界。回归现有来源、资产发布和撤回。 | `not run` | 待填写 |
| `desktop_and_narrow_browser` | 实际调用 `dsh-browser-cdp`，在桌面和窄屏操作并查看截图，可参考 1440×900 和 500×881。桌面核对列表与详情并列，窄屏核对单工作区和无页面横溢。直达详情后用返回和 Escape 验证焦点恢复到对应行。当前页无对应项时，验证回退聚焦列表。 | `not run` | 待填写 |
| `backend_and_frontend_regression` | 独立执行后端定向、全量、Ruff、格式、mypy、ORM 和迁移 `0007 → 0006 → 0007`，以及前端 lint、单测、类型和构建。重新生成并比对 OpenAPI 与 TypeScript 契约。保留各命令实际退出码、计数、JUnit 和范围。 | `not run` | 待填写 |
| `standards_and_spec_review` | 以 M4.3/candidate-01 和 M4.4/candidate-02 两份快照为固定点，完整审查 29 文件、60 个区块。分别产出 Standards 和 Spec 的行为判断、文件行号、证据及遗漏项。按角色规则安排两条审查；执行能力受限时记录实际方式。 | `not run` | 待填写 |

## 执行入口和样本

DSH 测试可直接使用后续验证过的启动入口。工程与上游检查完成并释放数据库后，按入口说明启动夹具，再按本报告必测清单执行。[DSH 启动与收尾步骤](codex-review-glm-plan-execution-2026-11-25.md#直接启动-dsh-待测入口)

- **工程回归**复用 `.tmp/m43-ordered-review-20261124/run-checks.ps1` 的保护与停库流程，使用新轮名执行 `-Steps migration,targeted,full`。前端使用现有依赖运行 lint、test、build，把契约生成物写入本轮证据目录，再比对 `frontend/openapi.json` 与 `frontend/src/api/generated/schema.ts`。用本轮候选构建实际 DSH 服务加载的 Portal 产物。[工程自检入口](handoff.md)
- **官方调度**在工程回归释放测试库后，按北京时间 09:00 起的窗口运行 `.tmp/m44-official-daemon-tools-20261126/run-official-daemon.ps1 -Round glm-official-01`，为每轮使用新的名称。入口在受保护的 55433 上创建私有 schema，核对两次 Dagster 运行与固定快照关联，保留 `daemon-sql.json`、`public-tables.json` 和 `lifecycle.json`。[官方源调度复核与隔离实测](codex-review-official-daemon-2026-11-26.md)
- **Hugging Face**使用公开 CC0 样本 `fka/prompts.chat`，提交 `d9b3250682f5047c6fe4f1afc1ed7ba9373aa003` 的 `prompts.csv`。验收对照为 74,565 字节，SHA-256 `7d4318038b2e4594886fcd525c42fba0b87f2909a872483743d112a3c76831d3`。从 `.tmp/m44-live-source-tools-20261126/` 复制 `run-hf-business.ps1`、`hf-business.py` 和 `candidate_source.py` 到新的 `.tmp` 一级目录，以 `-Round hf-business-01` 重跑。核对实际载入源、快照 URL 的提交 SHA、任务内容摘要、CAS、重复获取和 `unchanged`。在本轮报告注明实际执行者。[真实实测及入口复核](codex-review-real-upstreams-2026-11-26.md)
- **Roboflow**使用已核实的公开 `joseph-nelson/packages-g0ton` v5 COCO 导出。从 `.tmp/m44-live-source-tools-20261126/` 复制 `rf-preflight.py`、`run-rf-business.ps1`、`rf-business.py`、`candidate_source.py` 到新的 `.tmp` 一级目录。用已有获授权的 `run-with-roboflow-key.ps1` 及运行器记录的源会话执行 `rf-preflight.py`。该副本自行校验并载入冻结源码。预检通过后运行 `run-rf-business.ps1 -Round rf-business-01`。历史原包对照为 2,652,645 字节、110 个成员、102 张图片。分别记录上游声明和实际包成员，核对 CAS、隔离后下载拒绝、重复获取复用和再检查无变化。报告只保存脱敏证据。[开发实测及凭据入口](codex-supplementary-05-review-candidate-02-2026-11-25.md#本候选真实-roboflow-开发验证)
- **DSH 浏览器**在工程和真实上游轮释放数据库后单独执行。工作台夹具为 `.tmp/m44-development-20261124/browser-fixture.py`。在本轮副本复用 `run-browser.ps1` 的实例归属控制和 `run-browser.py` 的租约、进程启动及清理流程，将 Playwright 子步骤换成本轮 DSH 操作窗口，期间保持夹具及租约。核验实际回环端口、`/__m44/ready` 的运行标记和 PID 后打开 `/portal/sources` 与 `/portal/acquisition`。受控订阅名使用 `M44 ` 前缀，先从 UI 排队或申请，再执行对应 `check` 或 `acquire` 夹具步骤。下载场景可用 `.tmp/m44-c02-verification-20261124/seed-deliverable.py --port <端口> --marker <本轮标记>` 建立旧版种子。保存 DSH 实际调用、视口、网络记录、看过的截图及磁盘文件摘要。[既有坏批次和旧版落盘证据](codex-supplementary-03-review-candidate-02-2026-11-25.md)
- **双轴审查**从 `.tmp/m44-c02-supplement-review-20261125/frozen-m4.4-candidate-02.diff` 领取完整固定差异，SHA-256 `0810f458b96ccff611dfb84c3fde5e36d0d4eeb0c410748898227a64946c5b15`。按照角色规则审查 Standards 和 Spec，填写逐文件或逐需求的证据。前几轮结论可定位范围，本轮记录实际独立执行的内容。[未提交代码验收](../../../collaboration/roles-and-workflow.md#未提交代码验收)

## 结果回填

- **实际执行者和环境**填写 GLM 模型版本、原生会话、执行时间、浏览器和插件版本、测试实例身份、运行标记及租约。对于复用的开发脚本，以实际验收者与本轮原生记录核实执行来源。
- **结果和复现**为上表各项附日志、命令退出码、截图、下载路径和摘要。按检查项汇总 7 项的通过、失败、受阻或尚未执行。存在重试时保留首轮错误和最终结果。对未执行项写 `not run`，对现场证实的阻塞写 `blocked` 及原因。
- **收尾和交接**核对本轮对象与服务清理、租约释放及 55433 的入场和收尾状态，再复算候选范围。附两轴审查产物和全量套件明细，记录是否满足 Spec，交 GPT 复核。[测试报告模板](../../../collaboration/templates/test-report.md) · [验收回执格式](../../../collaboration/state-workflow.md#状态推进)
