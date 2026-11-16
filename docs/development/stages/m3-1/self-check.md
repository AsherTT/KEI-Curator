# M3.1 开发者自检

日期：2026-11-13（北京时间）。执行者：GPT（Codex，宿主未提供可核对的具体模型版本）。本报告属于开发自检，**不是GLM或其他未参与开发者的独立验收**。范围见[Spec](spec.md)，下一角色见[交接单](handoff.md)。

## 对象与环境

- 基线/HEAD：`9a3dd7f9f08a322c6bd2f081483fe492d214b70d`，分支`codex/m3-processing`；被测为基线后的未提交工作区，含新建文件。
- Windows、PowerShell 7；实际运行Python 3.12.10、SQLAlchemy 2.1.8、FastAPI 0.162.2、Alembic 1.20.1、pytest 9.2.0，未改变依赖锁文件。
- 数据库仅`kei_curator_test`，端口55432；开发者是本轮唯一数据库测试执行者。测试原件、worker门控标记及临时目录均由E盘缓存/临时根管理。
- 证据位于`E:/Codex存储/KEICurator-audits/M3.1/evidence/`；文件摘要见同目录`manifest.json`，不是凭据或真实业务数据备份。

## 执行与结果

| 检查 | 实际执行 | 结果与证据 |
|---|---|---|
| 后端首轮 | `./scripts/backend.ps1 check` | Ruff、format、mypy通过；pytest 142通过/1失败，见`backend-check-01.log` |
| 后端修复后 | 同一入口完整重跑 | Ruff、format、mypy全部通过；pytest **143/143**，17.73秒，见`backend-check-02.log` |
| 前端 | `./scripts/frontend.ps1 check` | lint通过、**15/15**单元、类型检查与构建通过，见`frontend-check.log` |
| 命令入口 | 缺少RunId调用process | 正确拒绝且在访问数据库前返回明确提示，见`entry-check.txt` |
| 文档与交接 | 索引、链接/锚点、命名及差异格式检查 | 结果见`documentation-check.json`；文档检查不等于业务测试 |

首轮失败原因：新建任务的ORM时间为UTC，从PostgreSQL读取后为本地时区，实际时刻相同但幂等响应文本不同。修复为加工读取契约统一输出UTC，保留原测试的严格重复响应断言；未降低验证要求。首轮失败日志保留，第二轮完整通过不抹去首轮事实。

## 新增覆盖与边界

`backend/tests/test_processing.py`参数化后15例，使用真实PostgreSQL、HTTP接口、内容寻址文件及独立CLI进程，覆盖：

- HTTP只排队；固定输入→两份真实JSON产物，核对字节/SHA-256、输入/运行/尝试/文件位置及语义`not_evaluated`。
- 同键重复与冲突、配置变更新运行、并发建任务；成功重复执行/重试不产生新尝试或替换产物。
- 输入缺失/损坏、加工预算、产物写失败；修复后新尝试保留原失败，成功产物缺失/损坏另标不可用。
- 新坏输入/运行不影响旧成功结果、已发布原件或其下载；未发布/隔离且无许可的原件可内部核验，但发布/下载门禁不解除，processing不新增publication_events。
- CLI使用新进程执行成功/失败任务并读取持久化状态。中断用例仅在测试子进程的BlobStore读取边界等待：确认真实worker持锁后，execute/recover/retry均拒绝抢占，再真正终止该进程，恢复→重试→新CLI执行成功，旧interrupted尝试不变。没有新增生产测试开关。
- 既有后端128项回归（包含Alembic升降级和模型一致性）随本轮143项执行；测试库清理及浏览器专用测试入口均已纳入新表。

本轮无新增前端业务页面，未运行浏览器/DSH测试，也未重新宣称M3-UI整轮通过；前端只更新OpenAPI快照、生成类型和测试库清理。构建保留既有Three场景分块大小警告，无构建错误，不扩展为动效重构。

未执行PDF/OCR/XLSX/COCO解析、实际采集、业务库迁移、性能容量验收或部署。基线处理器只核对字节与追溯关系；解析质量、人工核对和派生发布仍未实现。数据库记录提交前崩溃可能留下未引用对象，不作为已登记成功产物，当前不做垃圾回收。

## 下一门禁

当前`awaiting_glm`。GLM尚未执行，本步独立测试为`not run`，不标blocked或accepted。固定候选后交GLM按Spec矩阵实际测试，GPT只复核报告与必要证据；通过前不开发M3.2、不提交本步代码、不推送。
