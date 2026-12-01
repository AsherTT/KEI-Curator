# M4.2c Roboflow 候选交接

2026-11-20，GPT Codex 开发自检完成。候选 `M4.2c/candidate-01` 等待 GLM 独立实测。主工作区为 `codex/m3-processing`，HEAD 为 `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`，保留未提交改动。开发会话 `01a1f7b8-cef5-76d1-8a08-050c25167f2a`，宿主记录为 `gpt-6.2-sol / max`。[阶段 Spec](spec.md) · [当前任务](../../../collaboration/current-state.md#当前产品任务)

## 固定对象

候选保存在 `E:/Codex存储/KEICurator/.tmp/m42c-development-20261120/candidate-01/`。开工前的工作区、Git 状态和 revision 35 状态页保存在同级 `baseline/`。M4.2b/candidate-04 的 179 个冻结成员逐项复核一致，独立验收仍以原候选为依据。[前一阶段最终复核](../m4-2b/codex-final-audit-04.md)

| 候选清单 | 成员 | SHA-256 |
|---|---:|---|
| `implementation-manifest.json` | 19 个本阶段改动 | `cb8cf08aa30f53708fc991537fd32da32e06891b0245f90967494073d9b6d077` |
| `source-manifest.json` | 161 个源码及工程文件 | `a1418edfe80c48d52bf65ae8b33f2cf61fbed8edb0e90599a00b8a46a967d4db` |
| `evidence-manifest.json` | 60 个开发证据成员 | `a602dda4f5189a6f25edf1b6ab036e4e581d1bcdc67521323d137d7fe0ce5fe6` |

## 开发自检

| 范围 | 已实跑结果 | 候选下的证据 |
|---|---|---|
| 定向故障与事务 | 84 项通过。覆盖新旧版本枚举、202/429、固定目标刷新、ZIP、竞争、真实 worker 退出、CAS 及导入重试、撤销许可 | `developer-evidence/checks/targeted-final-01/` |
| 后端与迁移 | 565 项通过。Ruff、格式、mypy、ORM 对齐通过。0006 可退回 0005 后再升级，保留旧获取尝试行数 | `developer-evidence/checks/full-final-01/`、`migration-final-01/` |
| 前端契约 | OpenAPI、TypeScript 生成、lint、15 项单测和构建均通过 | `developer-evidence/checks/frontend-final-01/` |
| 真实包与交付 | v5 COCO、v6 COCO、v6 YOLOv5 均通过实际 worker、CAS、M3、核对 API 和派生下载。对照原包核对每个成员摘要、图像、类别、框坐标、split 和标签原文 | `developer-evidence/checks/real-final-01/`、`developer-evidence/originals/` |
| 落库与隔离 | 核对 2 个订阅、10 个任务、10 个历史观察和 4 个尝试。观察的 package 均为空，3 个任务固定 ZIP。落库、日志、证据及 ZIP 成员的实际凭据扫描通过。55433 按实例 ID 核实，持测试租约实跑，结束后停回离线 | `developer-evidence/db-credential-audit.json`、各轮 `database.json`、`postgres-stop.json` |

真实包图数与框数分别为 v5 COCO 102/166、v6 COCO 26/42、v6 YOLOv5 26/42。v5 版本元数据报告 250 图。另留存的 v2 COCO 包只有 train 的 220 图，元数据报告 234 图。实测内容范围来自包成员和标注，版本元数据独立留存。三个交付样本无明确负图，负样本和异常标签由合成及既有 M3 回归覆盖。[开工与数据许可](preparation.md#2026-11-20-真实导出核查)

v6 原 YOLO 配置在标准 M3 路径明确报 `annotation_invalid`。显式选择 `roboflow_yolo_layout: true` 后，产物保留原 YAML 及临时映射，test 的来源记录为包成员。实测原包保持隔离，开发者在隔离实例上填写核对记录并验证派生输出。合成坏包发生后旧交付摘要一致，撤销许可后下载返回 HTTP 409。

本阶段的浏览器验收不适用。Portal 获取模块仍是建设页，新增快照和导出状态没有 UI 消费者，YOLO 适配由已存在的 M3 API 显式选择。实际线上返回为已缓存导出的 HTTP 200/302/200，202、限流和进程退出由受控用例覆盖。真实网络使用测试进程内的公网 DNS 结果，产品仍要求主机 DNS 返回可用的公网地址。

## GLM 独立复验

1. 从当前产品任务读取 Spec 和候选，先复算实现清单 SHA-256，再核对 19 个成员与工作区。前置产品发行仍引用上一阶段的冻结对象。
2. 核对 `55433/kei_curator_test`、实例 ID `7708048035022225280` 和用途标记。使用证据中 `run_guarded.py` 的 `targeted`、`migration`、`frontend`、`full` 模式，以独立名称保留命令、退出码、日志和 JUnit。生成契约后确认其摘要与候选一致。
3. 以获准的受保护环境注入管理凭据，运行 `real` 模式。核对真实包与冻结 SHA。独立复验需要时重新核实三个允许主机的 DNS；预检和核验脚本位于 `.tmp/m42c-development-20261120/`。记录真实执行者、会话和任何实际环境阻塞。
4. 复算实现成员并逐项登记 Spec 矩阵，保留独立回执，随后由 GPT 复核。两项通过后才推进产品小阶段。[角色与门禁](../../../collaboration/roles-and-workflow.md)
