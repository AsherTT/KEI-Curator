# H3 开发者自检

2026-11-18；GPT / Codex / gpt-6.1-sol；会话 `01a1e943-5979-7343-a2c6-cadb29056855`。**H3/candidate-03，awaiting_glm；独立测试及其报告复核均 not run。** candidate-01/02 保留，仅作开发历史，不再领取。

## 问题与改动

按 [H3 Spec](spec.md#h3补齐-pdfxlsx-运行身份)先重跑原探针。PDF 与 XLSX 均复现“只把 convert.py 的 RESULT=1 改成 RESULT=2，identity 不变”；此探针只测身份，不执行解析。原输出保存在开发证据 `original-probe.log`，其中 openapi 段是旧脚本保留的历史说明，本轮没有重新运行该探测。

修复在 `E:/Codex存储/KEICurator/.tmp/project-hardening-h3/workspace` 实施，未覆盖主工作区的产品实现。

- 新增纯标准库 `runtime_identity.py`，只摘要真实转换入口、本包实际位置的身份辅助模块、documents、配置定义，以及 XLSX 的 tables。转换入口越出 runtime 目录时拒绝；不按清单任意路径读取目录树、缓存或凭据。
- candidate-02 另固定进程加载时的辅助源摘要；即使另一个新进程重新准备了磁盘清单，仍加载旧代码的进程也拒绝冒领新身份，更新代码后须重启。新旧源的真实进程对照中，candidate-01 的 PDF/XLSX 两种情况均冒领，candidate-02 两种情况均拒绝；不是只测哈希函数。
- PDF/XLSX 准备、父进程身份及真实转换子进程均使用 schema 2，实现摘要必须完整匹配；保留锁、依赖和模型校验。PDF 使用 `bundle-v2.json`，XLSX 使用 `runtime-v2.json`。
- PDF 只有在旧模型清单版本、库存、文件字节和锁等校验通过后，才复用模型字节写出新清单；不覆盖旧清单。XLSX 也保留旧清单，新清单冲突时拒绝覆盖。
- 旧结果的存储和读取协议未改。旧任务身份无法匹配环境时明确拒绝，重新准备的新身份不能替代队列/重试的历史身份；使用新幂等键建立新运行。
- 转换器、辅助模块、配置、锁、模型的真实文件变更在隔离进程中验证；测试没有篡改本轮实际开发源文件来制造通过。
- candidate-03 把全量回归暴露的 HF 看门狗误分类作为本轮隔离维护增量归属：仅增加“连接由自身看门狗中断”的 Event 标志，连接异常优先映射为 TimeoutError，随后沿用既有 request_timeout 映射；不改传输许可、大小、重试或截止预算。受控提前触发看门狗的三公开入口先在原实现全部失败，修复后 HTTP 模块 59 项通过。它不改写产品 M4.2b/candidate-03；该产品候选仍是旧实现，不能继承本修复的测试结论。

开工时核对成熟方案：[Docling](https://github.com/docling-project/docling) 为 MIT，官方组织页显示约 70k Star、2026-11-10 仍更新；继续复用现有锁定 Docling/openpyxl 环境，沿用仓库标注运行身份思路，仅补本项目代码摘要，不引入框架或新依赖。模型原有许可记录保留，不把项目 MIT 许可套给模型权重。

## 固定对象

主工作区保持 `codex/m3-processing`，HEAD `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`，既有 dirty/untracked 和暂存区保留。隔离副本基线来自实际工作区，不仅是 HEAD。

当前候选：`E:/Codex存储/KEICurator/.tmp/project-hardening-h3/candidate-03`，**93 个 backend 源文件、13 个变更成员、205 个开发证据**。精确 SHA 见 [H3 交接](h3-handoff.md)和 [candidate-03 实现清单](h3-implementation-03.json)。原 [candidate-01 清单](h3-implementation-01.json)及 106 证据、[candidate-02 清单](h3-implementation-02.json)及 187 证据保留。当前候选只比 02 增加 HF 源码和测试两个成员，11 个运行身份核心成员逐字节一致，所以其有效实样证据可复用。冻结前像和失败日志不回写；205 证据中包含明确按轮次区分的历史，不宣称全部来自当前代码。模型均为私有副本，13 个原模型也通过原清单检查，无共享可写硬链接。

审计目录写入受到系统权限限制；尝试的 E 盘 worktree 也无法覆盖文件，因此确认干净后移除，使用项目内 `.tmp` 副本。没有改 ACL、写入 C 盘、切主分支或修改 demo。

## 已执行的检查

全部为 **GPT 开发者自检**。原始命令、退出码和原始输出保存在候选 `developer-evidence/`；`harness/` 固定本轮最终验证脚本。

| 检查 | 结果 | 证据 |
|---|---|---|
| candidate-03 当前全量 | **507 passed，1 skipped**，exit 0；非重跑同版本碰运气，已新增 HF 修复及受控回归 | developer-c03/backend-tests.log、backend-tests.xml |
| candidate-03 HF 受控回归 | 原实现三入口全部失败；修复后完整 HTTP 模块 **59 passed** | hf-interrupt-red.log、hf-interrupt-green.log |
| candidate-03 工程检查 | Ruff、84 文件格式、38 源文件 mypy 全部 exit 0 | lint-c03.log、format-check-c03.log、mypy-c03.log |
| 原身份探针 | exit 0，PDF/XLSX 均复现漏检 | original-probe.log |
| candidate-02 监督/新身份行为测试 | 48 passed，1 skipped；含旧进程/新清单拒绝 | tests-c02.log |
| candidate-02 新清单准备与重复准备 | 两种环境均 exit 0；旧清单不变、新清单重复字节一致 | prepare-pdf-c02.log、prepare-xlsx-c02.log |
| candidate-02 Ruff / 格式 / mypy | exit 0；84 文件格式通过；38 源文件类型通过 | lint-c02.log、format-check-c02.log、mypy-c02.log |
| candidate-02 XLSX 真实样本、错误/预算边界 | 29 项通过；代表 workbook.json 再次执行字节一致 | real-xlsx-c02.log、real-xlsx-developer-c02/results.json、repeat-check.json |
| candidate-02 PDF/OCR 实样增量 | 数字、扫描两例通过；正文逐字节匹配 candidate-01，来源框和 OCR 标记通过 | real-pdf-c02.log、real-pdf-c02/results.json |
| candidate-02 新旧进程对照 | 旧候选两例冒领，新候选两例拒绝 | stale-process-control.log、stale-process-control.json |
| candidate-02 受影响后端回归 | **134 passed，1 skipped**，exit 0；加工、PDF/XLSX/标注及身份/监督 | developer-c02-affected/backend-tests.log、backend-tests.xml |
| candidate-02 全量后端 | **503 passed、1 failed、1 skipped**，exit 1；失败为未改动的 HF CONNECT 超时断言 | developer-c02/backend-tests.log、backend-tests.xml |
| HF 定向复验/原源对照 | 本候选此前定向 3 项通过；原主工作区的相同三分支 10 轮均通过，未复现全量失败 | hf-deadline-recheck.log、hf-main-baseline-*.log、hf-baseline-reproduction.json |
| 保全 | 主工作区 M4.2b 的 179 个实现匹配冻结清单；主 backend 与前像一致；模型原件完整 | preservation.json、model-isolation.json |
| 补丁 | `git apply --check` exit 0；未实际应用到主工作区 | `.tmp/project-hardening-h3/patch-check-03.json` |

数据库回归只使用固定交接的 `127.0.0.1:55433/kei_curator_test`。本轮一次性 runner 先核对既有 runner SHA，再以只读 SQL 断言数据库、端口、用户，持有本轮锁后才启动 pytest。未运行 `backend.ps1 check`，未连接 55432；H4 公共测试入口仍未开发。第一次 runner 锁清理写法在 Windows 打开句柄时失败，确认进程已结束后归档遗留锁，修正本轮脚本并在第二轮正常释放；没有按锁年龄抢占。

candidate-01 曾有一轮 **501 passed、1 failed、1 skipped**，后续定向及一轮 **502 passed、1 skipped**。candidate-02 全量再次出现同一 HF 代理 CONNECT 超时 fetch 分支失败：返回 upstream_unavailable，预期 request_timeout。原源 10 轮定向及主工作区全量 **478 passed** 未复现，因此未把偶然通过作为解决证明。随后受控用例在未改动的 HF 原实现上稳定得到三入口全部错误分类，确认了“已由自身看门狗中断、时钟尚未被判定到期”的机制缺陷。candidate-03 修这个因果标志，不断言已证明操作系统计时器为何触发该窗口。原失败与主工作区成功记录均保留，产品冻结对象不回写；H4 不启动。

candidate-01 已执行 PDF/OCR 全 12 项、XLSX 全 29 项及代表产物重复检查。candidate-02 的两个转换入口逐字节未变，只增加辅助身份检查及错误提示，因此复用既有解析错误/预算语义覆盖，实际再跑数字/扫描 PDF 两例及 XLSX 全 29 项；不写成 candidate-02 新跑了全部 12 项 PDF。GLM 仍可用固定入口在当前候选跑全 12 项。

第一次真实 XLSX 包装脚本未接收特殊 runtime_root 参数，已有样本完成后在缺环境检查处退出；修正本轮包装器并完整复跑 29 项。原 `real-xlsx.log` 及中间结果保留，不计为成功轮次。

唯一跳过项为真实文件符号链接越界用例：Windows 返回 1314（无创建符号链接权限）。清单路径注入、旧/未知 schema、缺实现键、额外实现、实际代码/锁/模型漂移、固定旧身份的排队/重试、历史成功结果读取均有通过的行为覆盖。不能把这个 skip 写成符号链接实测通过。

## 限制与交接

PDF 的旋转表格转置/双栏顺序等既有语义限制仍需人工核对；真实样本通过不表示任意文件语义正确。没有新增 UI、迁移数据库或更改产品阶段。

没有执行新的整套真实 API→数据库→CLI→解析端到端链路：数据库服务回归与真实解析回归分别记录，不能合并冒称一条已跑通链路。新身份的父/子适配边界、旧队列和重试拒绝已有真实隔离进程及服务契约测试。GLM 可按固定交接补充重要集成疑点。

H3 独立验收尚未执行，停止进入 H4。主工作区暂未应用 H3，以保留 M4.2b 独立验收对象。产品 M4.2b/candidate-03 没有本轮 HF 修复，不能继承 H3/candidate-03 的通过记录；如需纳入，应另固定产品增量并独立验收。整合必须重新核对前像和门禁；不自动提交、推送、合并或部署。
