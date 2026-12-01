# M5 整阶段独立验收交接

2026-11-28。工作区 `E:/Codex存储/KEICurator`，分支 `codex/m3-processing`，HEAD `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`。候选 `M5/candidate-01` 合并三个已验收小阶段的最终文件版本。冻结共 33 项，相对 M5 开工前的工作树快照修改 13 项、新增 20 项。其余 155 项基线文件复算一致。清单 SHA-256 `679e7f2e14379108c69748754a418e4f1ea1e2d00075b11c9d9023d1eca8b69f`。 [整阶段 Spec](spec.md) · [清单](../../../../.tmp/m5-major-20261128/candidate-01/implementation-manifest.json) · [前后差异](../../../../.tmp/m5-major-20261128/candidate-01/m5-before-after.patch) · [基线及小阶段回执](../../../../.tmp/m5-major-20261128/candidate-01/baseline-scope.json)

小阶段验收资料可用于定位样本和边界。整阶段报告要记录本次实测及独立审查结果。 [M5.1 复核](../m5-1/codex-review-candidate-02-2026-11-27.md) · [M5.2 复核](../m5-2/codex-review-candidate-02-2026-11-28.md) · [M5.3 复核](../m5-3/codex-review-candidate-01-2026-11-28.md)

## 本轮执行

1. 在获派的 DSH 工作区会话核对实际模型及阶段清单，测试前后复算 33 个文件。全量后端使用 `.tmp/m5-3-20261128/guarded-run.py full` 并设置 `KEI_M53_DETACHED=1`。每次单独使用核实过的 55433 测试实例，结束后核对临时 schema、public 指纹、进程和监听。保留 55432、demo 及用户现有改动。运行前端 lint、单测和构建，导出并比对实际 OpenAPI 与生成文件。
2. 在真实 API 和 DSH 浏览器中串联三个页面标签。通用测试入口为 `.tmp/m5-3-pager-review-20261128/guarded-run.py browser`。设置 `KEI_M53_DETACHED=1` 和 `KEI_M53_BROWSER_HOLD=1`，从新运行目录的 `browser-endpoints.json` 读取样本、本机地址和停止标记。该样本包含已发布文本、CSV、真实加工发布的 XLSX 和 14 张真实生成的 COCO 样本图。仅选 `valid` 共 13 张，页面每页 12 张。核对实际跨页、固定全量，及原图和落盘清单。实际固定引用、切到表格或图片后重开，再固定新的结果，分别核对版本和范围。
3. PDF 与检索补验使用 `.tmp/m5-major-pdf-20261128/guarded-run.py browser` 和同样的两个环境变量。端点中 `fixture` 给出当前真实发布和样本信息。使用 M5.1 的已知位置样例复测 Recall@5、无匹配、PDF 跨页与旧版固定。每个浏览器实例完成后写入本次运行的停止标记，检查生命周期再开启下一实例。开发者已经在当前组合上复验三条链路，测试身份见证据汇总。 [开发验证](../../../../.tmp/m5-major-20261128/candidate-01/developer-evidence.json)
4. 两条审查分别按 Standards 和 Spec 使用项目的审查指引，由 DSH 安排并行审查，记录实际执行身份、范围、逐项发现与未覆盖。对照冻结前后的子集目录 `before` 和 `files` 运行 `git diff --no-index`。当前组合包含未提交代码，审查范围是这两个已哈希的快照。可直接查看生成的完整差异。审查发现按实际风险和证据登记；未完成的轴线保留实际状态。 [审查规则](../../../collaboration/roles-and-workflow.md) · [报告模板](../../../collaboration/templates/code-review.md)
5. 写整阶段测试及双轴审查报告，包含原始命令、截图、字节／摘要、模型、请求和候选。关闭测试服务并登记报告后，标记本请求的检查点完成，最后执行原生回传。若 DSH 容量接棒，先使用原生接棒验证并回传新会话 ID。Codex 复核原生测试轮终态和所有证据后进入用户审核。
