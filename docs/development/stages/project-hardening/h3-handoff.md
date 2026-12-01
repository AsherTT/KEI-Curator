# H3：PDF/XLSX 运行身份修复

2026-11-18，GPT / Codex / gpt-6.1-sol，源会话 `01a1e943-5979-7343-a2c6-cadb29056855`。**H3/candidate-03，awaiting_glm；独立验收与报告复核均 not run。** candidate-01/02 保留，不再领取。启动依据：[H2 最终技术复核](h2-codex-review-03.md)；范围沿用 [Spec H3](spec.md#h3补齐-pdfxlsx-运行身份)，另纳入本轮全量回归复现的 HF 看门狗误分类修复，归属仅为隔离维护增量；详见 [开发自检](h3-self-check.md)。

开发位置固定为 `E:/Codex存储/KEICurator/.tmp/project-hardening-h3/workspace`，从主工作区当前源文件建立独立基线；主工作区 `codex/m3-processing` 与 M4.2b/candidate-03 冻结实现保留。原尝试的 E 盘独立 worktree 无法写入，已在确认干净后移除，改用项目内隔离副本，不修改目录 ACL。H3 增量不自动并回主工作区，不进入 M4.2c，不提交或推送。

本步补齐转换入口、实际加载的辅助实现、锁及模型摘要；schema 升至 2，旧清单保留，旧结果仍可读；旧环境无法重跑时明确拒绝。先复现旧探针，再验证漂移拒绝、队列/重试隔离与真实 PDF/XLSX 输出回归。所有运行、证据与临时文件在 E 盘。

## 固定对象

- 主分支/HEAD：`codex/m3-processing` / `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`，dirty/untracked 和暂存区保留。
- 隔离前像：`.tmp/project-hardening-h3/baseline/source` 与 `source-manifest.json`，含本轮开始时的实际源文件。
- 冻结候选：`.tmp/project-hardening-h3/candidate-03`，93 个 backend 源 / 13 个变更成员 / 205 个开发证据；源包不含依赖、凭据、缓存或模型权重。
- [实现清单](h3-implementation-03.json) SHA：`3f027d9199b0ca75b47c4db9d1179360fb43ebd70094ccd06e3fb72309180419`。
- `candidate-03/source-manifest.json` SHA：`e0b74c79c31329e8f8e8b80990f4d1386f24337e8a4e93ac68c963e3b338cc6d`。
- `candidate-03/developer-evidence-manifest.json` SHA：`7e158bb1b2fe111a234e41aa36813719ed784b2b5bb37d0d007c625bfab13d5b`。
- 可审阅并整合的 `candidate-03/h3-candidate-03.patch` SHA：`194727d71f98d2e31ce1a5f6debbac2c04b3ef7497a455dce2a11e6beb6c7c5f`；主工作区 `git apply --check` 通过，**尚未应用**。精确补丁包含原 CRLF 文件的换行迁移；旧 candidate-01/02 包仅供追溯，旧清单的 root 是当时开发位置，重验旧实现用其 frozen_source，不把当前 workspace 当旧候选。

领取前逐项核对当前 workspace、冻结 source 和实现清单。`base_sha256` 用于之后整合时检查主工作区前像；不得覆盖并发变化。M4.2b 主工作区 179 实现仍匹配原候选，不借 H3 改其验收结果。

先在**主工作区**执行 collaboration context/check，再按本页进入隔离副本。不要运行副本里的旧协作投影或通用 backend.ps1 check；前者不是本维护步状态源，后者仍待 H4 修复。

## 需要独立执行的矩阵

| 面向 | 判据 |
|---|---|
| 实现绑定 | 只改 convert、实际加载的 documents/tables、身份辅助模块、配置、锁或模型时拒绝旧清单；新进程重做清单也不能让旧进程冒领新辅助代码；不能用同名假源码替代实际加载源码 |
| 清单协议 | schema 1/未知版本、缺实现键/文件、额外实现路径、路径越界、摘要错误均拒绝；有效新清单产生新身份，不能替代旧排队/重试身份 |
| 准备与历史 | 两种准备入口重复执行保持字节；旧清单不变；旧模型复用必须先完成校验；历史成功结果可读，旧环境缺失时有明确不可重跑错误 |
| 功能回归 | 后端服务中的排队/失败/重试/历史读取，加上真实 PDF/OCR 与 XLSX 样本、失败和预算路径；保持输出语义及人工核对标记 |
| HF 回归增量 | 三公开入口在看门狗已主动中断时报告 request_timeout；验证原慢 CONNECT/握手/正文及 HTTP 错误路径；不声称复现了 Windows 计时器的具体自然调度原因 |
| 保全 | 全部产物 E 盘，只用核实的 55433/kei_curator_test；保留 55432、主实现、demo 和冻结候选；不自动应用补丁或提交 |

开发者当前结果：全量后端 **507 passed、1 skipped**；HF HTTP 模块 59 项通过，包含受控看门狗提前中断的三入口用例（修复前全部失败）。H3 的 11 个核心成员与 candidate-02 逐字节一致，复用其受影响回归 134 passed/1 skipped、数字/扫描 PDF 两例与 XLSX 29 项实测；candidate-01 的 PDF 12 项另作已验证的解析语义历史覆盖，不冒充当前候选新跑 12 项。唯一 skip 为 Windows 符号链接权限不足。首次失败、原源 478 项通过、包装器/锁恢复记录均保留。

## 可直接复用的执行入口

所有命令从主工作区运行；每轮使用**未使用过的新标签**，不要覆盖开发证据。下列命令是 GLM 待执行入口，不是 GLM 已执行结果。

```powershell
$h3Root = 'E:/Codex存储/KEICurator/.tmp/project-hardening-h3'
$backendPython = 'E:/Codex存储/KEICurator/backend/.venv/Scripts/python.exe'

# 先核对主工作区状态和上述清单/成员。
./scripts/collaboration.ps1 context
./scripts/collaboration.ps1 check

# 全量服务/监督/身份回归：内部先做只读数据库身份断言，再执行 pytest。
& $backendPython -X utf8 -B "$h3Root/run.py" glm-h3-backend-001 $backendPython -X utf8 -B "$h3Root/database_regression.py" glm-001 'GLM independent tester'

# 真实解析：复用已锁定的 E 盘独立依赖环境，实际执行隔离副本里的转换代码。
& $backendPython -X utf8 -B "$h3Root/run.py" glm-h3-pdf-001 $backendPython -X utf8 -B "$h3Root/real_samples.py" pdf glm-001
& $backendPython -X utf8 -B "$h3Root/run.py" glm-h3-xlsx-001 $backendPython -X utf8 -B "$h3Root/real_samples.py" xlsx glm-001

# 仍需独立核对准备幂等性、Ruff/格式/mypy；从 run.py 可统一设置 E 盘目录并留证。
& $backendPython -X utf8 -B "$h3Root/run.py" glm-h3-lint-001 $backendPython -X utf8 -B -m ruff check .
& $backendPython -X utf8 -B "$h3Root/run.py" glm-h3-format-001 $backendPython -X utf8 -B -m ruff format --check .
& $backendPython -X utf8 -B "$h3Root/run.py" glm-h3-mypy-001 $backendPython -X utf8 -B -m mypy --cache-dir "$h3Root/glm-mypy-cache"
```

`run.py` 的 cwd 固定为隔离副本的 backend，PYTHONPATH 指向该副本。`prepare_offline.py pdf|xlsx` 由相应的**现有 document-runtime/table-runtime 解释器**执行，会核对旧清单保全和重复准备；包装脚本及锁定清单保存在 `candidate-03/developer-evidence/harness/` 与 `runtime-manifests/`，复用前核对当前版本。模型是私有副本，仍只做只读回归；损坏/越界测试使用独立 fixture，不改固定模型或冻结 source。

数据库、真实解析和工程结果分别记录；未执行整套真实 API→数据库→CLI→解析链路时，不能把分开的通过拼成该链路通过。身份按实际宿主路由记录模型版本/会话，`--role` 或文本署名不构成身份认证。H2 报告曾误认 DSH 为 DeepSeek，应以原生模型记录核对，不能再次按宿主品牌猜家族。

## 下一合法动作与恢复

GLM 实测前后核对候选、保存自己的新日志、命令、退出码和未测项，提交 `h3-glm-test-report.md` 供 GPT 复核；失败留在 H3 修复并另立 candidate-04，旧候选不回写。不需要重复双轴 code-review，除非用户另行要求。

验收通过前不进入 H4。M4.2b 独立门禁未解除时继续保留隔离副本；**产品 M4.2b/candidate-03 未包含本轮 HF 修复，不能继承 H3 的通过记录；若需该修复，另固定产品增量候选再交独立验收**。之后整合先核对 13 成员的主工作区前像，再同步运行环境，不凭本补丁自动授权提交/推送。回退仅处理本轮明确范围；不 reset/clean，不抢活锁，也不删除已有测试数据或原始证据。
