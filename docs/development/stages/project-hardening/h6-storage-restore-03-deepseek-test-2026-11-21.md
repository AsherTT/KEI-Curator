# H6 storage-restore-03：独立实测报告（DeepSeek）

2026-11-21，DeepSeek（`workbuddy/deepseek-v4.1-flash`，原生 DSH 会话 `e5ac10a2-b7a1-4108-95c7-37bfb7d1b89a`，本会话 root lead）。对象：[h6-storage-restore-handoff-03.md](h6-storage-restore-handoff-03.md)，候选 `H6/storage-restore-03`。开发自检由 GPT-6.2-Sol 完成，本会话未参与该修复，可占独立实测栏。浏览器验收**不适用**：`changed_product_files` 为空，本轮只改恢复演练的 CLI 入口。

## 结论

**复跑通过，全部指定核对项吻合。**

| 项目 | 结果 |
|---|---|
| 候选清单 | **passed** — `candidate-03/manifest.json` 33/33 成员 SHA-256 匹配；4 项前序引用（candidate-02、H4 源、H4 验收、H5 验收）匹配；两轮演练后候选仍零漂移 |
| 缺 output 参数 | **passed** — exit 2，`the following arguments are required: output`，输出目录保持为空 |
| 缺测试配置 | **passed** — exit 1，`Point KEI_TEST_ENV_FILE at the verified test fixture configuration.`，输出目录保持为空 |
| 其余六项命令检查 | **passed** — `--help` exit 0；多余参数 exit 2；candidate-01/02/03 与 H6 根目录四条均 exit 1 |
| 旧缺陷复现 | **passed** — 同一「无参数」调用在 candidate-02 上 exit 1 且抛 `IndexError: list index out of range`，candidate-03 已变成 exit 2 的用法提示，修复可归因 |
| 完整演练（两轮） | **passed** — 两轮均 exit 0，run 目录 `ds-b1d24f494a84`、`ds-794cb73f1cda` |
| 三次迁移版本 | **passed** — 备份前 / 恢复后 / 再升级后均为 `0005_official_acquisition` |
| 16 表指纹 | **passed** — 16 表（含 `alembic_version`）三方一致；`public` 16 表由我独立重算，两轮后零漂移 |
| `pg_restore --list` | **passed** — TABLE DATA 项 16 个，含 `alembic_version` |
| dump 内容 | **passed** — `--data-only` 导出 24,216 B / 16 个 COPY 块，直接检出 v1/v2 发布 ID、v1 ZIP 摘要、撤回理由与资产 ID |
| CAS 指纹 | **passed** — 6 对象 / 9,134 B，两轮均 6/6 独立复算「内容 SHA == 路径摘要」且大小匹配；dump SHA 与备份 manifest 一致 |
| 下载状态 | **passed** — 仅元数据 409 → 补齐 CAS 后 v1 200（4,220 B）→ 损坏副本 409 → 已撤回 v2 409 且理由保留 |
| 清理与保护 | **passed** — 无 schema 残留、scratch 已清、其它会话 0、advisory 锁 0、各轮取得新租约；55433 停回离线，55432 未触碰 |
| 静态检查 | **passed** — `ruff check` 与 `ruff format --check` 均 exit 0 |
| 冻结源完整性 | **passed** — H4 冻结源 192/192，运行副本 192/192 |

## 一、固定对象与前置

| 项 | 值 |
|---|---|
| 分支 / HEAD | `codex/m3-processing` / `1fb98dba2812771faf459e42c50c5f1fb55cf6c4` |
| 候选清单 | `.tmp/project-hardening-h6/candidate-03/manifest.json` |
| 演练脚本 | `candidate-03/restore-drill.py`，SHA-256 `3f35a6c698b02c9e44a3127aee4a7adfca5047d1a67bcfacc1363263b6f3b12c` |
| 被测实例 | `127.0.0.1:55433/kei_curator_test`，角色 `kei_m3_audit` |
| 实例身份 | 离线 `pg_controldata` 与在线 `pg_control_system()` 双向核实 `7708048035022225280`；数据库注释 `KEICurator disposable test database v1` |
| 配置 | `KEI_TEST_ENV_FILE` 指向 `.tmp/project-hardening-h4/workspace-03/.tmp/test-database.env` |
| 起始状态 | 实例离线；`public` 16 表、`alembic_version=0006_roboflow_export_state`、1 资产 / 0 发布；无 `h5_*/h6_*` schema、0 其它会话、0 advisory 锁 |

## 二、命令行入口（离线执行，八项）

全部在实例离线、清除 `KEI_TEST_ENV_FILE` 与继承测试配置的条件下执行，明细保存在 `ds-review-2026-11-21/entry-checks.json`。

| 用例 | 参数 | 退出码 | 末行诊断 |
|---|---|---:|---|
| 帮助 | `--help` | 0 | `output  New H6 rehearsal run directory` |
| 缺 output | 无 | **2** | `error: the following arguments are required: output` |
| 多余参数 | `<run> unexpected` | 2 | `error: unrecognized arguments: unexpected` |
| 缺测试配置 | `<run>` | **1** | `Point KEI_TEST_ENV_FILE at the verified test fixture configuration.` |
| 候选目录 | `candidate-01` | 1 | `Use a new run directory directly under project-hardening-h6.` |
| 候选目录 | `candidate-02` | 1 | 同上 |
| 候选目录 | `candidate-03` | 1 | 同上 |
| H6 根目录 | `project-hardening-h6` | 1 | 同上 |

八项执行后输出目录仍为空（`run_dir_empty_after_checks: true`），未生成备份、未连库。

**缺陷复现归因**：同一「无参数」调用在 `candidate-02/restore-drill.py` 上 exit 1 并抛 `IndexError: list index out of range`（`sys.argv[1]` 越界），在 `candidate-03` 上为 exit 2 的标准用法提示。修复点确为 `argparse` 声明必需 `output`，与交接描述一致。

## 三、两轮完整演练

两轮使用互不相同的新运行目录与合成数据；每轮产物 schema、dump 摘要与资产 ID 均不同，说明是真正的新一轮演练。

| 项 | 第 1 轮 `ds-b1d24f494a84` | 第 2 轮 `ds-794cb73f1cda` | 开发自检 `dev-run-03` |
|---|---|---|---|
| 退出码 | 0 | 0 | 0（`run-exits.json`） |
| 临时 schema | `h6_restore_19d890868a93` | `h6_restore_24a30588df72` | `h6_restore_31a5455d78d9` |
| dump SHA-256 | `9ecf89c0…` | `e2b52cfa…` | `c863ca49…` |
| CAS 对象 / 字节 | 6 / 9,134 | 6 / 9,134 | 6 / 9,134 |
| 资产 ID | `26656091…` | `e159682c…` | `3eeb8cd0…` |
| v1 ZIP | 4,220 B | 4,220 B | 4,220 B |
| 迁移（前 / 恢复后 / 升级后） | 0005 / 0005 / 0005 | 同 | 同 |
| 仅元数据下载 | 409 | 409 | 409 |
| CAS 补齐后 v1 | 200 | 200 | 200 |
| 损坏 ZIP | 409 | 409 | 409 |
| 已撤回 v2 | 409 | 409 | 409 |
| schema / scratch 清理 | 是 / 是 | 是 / 是 | 是 / 是 |
| `public` 指纹不变 | 是（16 表） | 是（16 表） | 是（16 表） |
| 新租约 | `5e079dcf…` | `d48e47bd…` | `978e3782…` |

## 四、我不依赖脚本自身断言的独立核验

1. **dump 真含业务行**：`pg_restore --data-only` 导出 24,216 B、16 个 COPY 块，在其中直接检出本轮 v1 发布 ID、v2 发布 ID、v1 ZIP 摘要、撤回理由与资产 ID，并检出 `0005_official_acquisition`。备份不是空壳。
2. **dump 摘要**：`metadata.dump` 实测 SHA-256 等于同轮 `backup/manifest.json` 的 `metadata_sha256`。
3. **CAS 自洽**：按备份 manifest 逐对象复算「内容 SHA-256 == 路径摘要」且「字节数 == 记录」，两轮均 6/6。
4. **TOC 表覆盖**：`pg_restore --list` 读出 16 条 TABLE DATA，表名与 `public` 的 16 张表逐一对应，`alembic_version` 在内。
5. **`public` 指纹独立重算**：我在第二轮演练前用 `pg_tables` 自行枚举 16 张表并落盘 `public-before-drill-02.json`，两轮跑完后重算比对，**16 表行数与行内容摘要零漂移**（不只采信脚本的 `public_fingerprints_unchanged`）。
6. **迁移链核实**：`backend/migrations/versions` 的 `0001→0005` 线性链，`0005_official_acquisition` 为 H4 冻结源的 head，与脚本三次取到的版本一致；`public` 的 `0006_roboflow_export_state` 属主工作区新增迁移，演练 schema 按冻结源升到 0005，未被污染。
7. **零痕迹**：两轮后无 `h5_*/h6_*` schema、0 其它会话、0 advisory 锁；`public` 仍为 16 表、`0006_roboflow_export_state`、1 资产 / 0 发布（与演练前一致）。
8. **产品零变更**：`git status` 无 H6 相关产品文件改动；候选 33/33、H4 源 192/192、运行副本 192/192 复核后仍零漂移。

## 五、边界与未覆盖

- 演练范围为「测试库空 schema 内合成发布与加工的成对恢复」；在线写入期间的跨系统快照协调、生产角色与权限恢复、异机恢复、真实 Roboflow 快照、规模与恢复时限仍按交接留待 M7/后续。
- 演练 schema 由 Alembic 升到冻结源 head `0005`，与 `public` 的 `0006` 不同步；这是冻结源只含 0005 的必然结果，不是缺陷，但真实整库恢复到主工作区版本时需另测 0006 的升级路径。
- `--help` 输出中的 `output  New H6 rehearsal run directory` 行宽未对齐（`argparse` 单参数默认排版），属显示细节，不影响行为。

## 六、角色与门禁

- 开发者为 GPT（`gpt-6.2-sol`，会话 `01a1ef29-1b07-7630-be27-74f61da1aa81`）；本会话为 DeepSeek，非同一模型家族，独立性成立。
- 但 `state.json` 的 `tester_family` 仍为 `glm`、`replacement_authorization` 为 `null`。本次是你口头要求「继续测试」下的 DeepSeek 执行，**尚无书面替代授权**。因此本报告只记录实际执行者，不改写 GLM 栏位、不自行提升状态。
- 需 GPT 或你明确其一：①按替代授权把 `tester_family` 改为 deepseek 并绑定本报告与回执；②本轮只作技术证据，仍由 GLM 实跑占独立验收栏。
- 另注：H6 在 `state.json` 中没有独立 task，验收记录挂在 H2 的 notes 下，H6 的 `passed` 因此不受 `check` 的机械校验。

## 七、收尾

测试实例已 `pg_ctl -m fast stop` 停回离线（`pg_controldata` 状态「已关闭」、55433 无监听、55432 未触碰）。未提交、未推送、未合并；产品实现零变更。

证据与回执：`.tmp/project-hardening-h6/ds-review-2026-11-21/`。
