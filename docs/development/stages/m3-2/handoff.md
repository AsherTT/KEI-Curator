# M3.2：交独立测试

日期：2026-11-13。开发者：GPT（Codex）。状态：`awaiting_glm`，**独立测试尚未执行**；默认下一角色 GLM，用户明确指定时可由未参与本步开发的 Deepseek 接替。不能以同模型子代理的开发测试替代。

## 开始前

先读[当前状态](../../../collaboration/current-state.md)、[Spec](spec.md)、[开发者自检](self-check.md)和[角色门禁](../../../collaboration/roles-and-workflow.md#大阶段与小阶段)。M3.1 已通过[最终复核](../m3-1/codex-final-audit.md)，本轮只验 M3.2 增量及受影响回归；整个 M3 后续仍须完整验收和双轴审查。

工作区 `E:/Codex存储/KEICurator`，分支 `codex/m3-processing`，baseSHA=headSHA=`9a3dd7f9f08a322c6bd2f081483fe492d214b70d`，暂存区为空。本步和已通过的 M3.1 实现均未提交、未推送、未合并。

固定候选为 `E:/Codex存储/KEICurator-audits/M3.2/candidate-01/`；`manifest.json` 包含相对基线的累计变更覆盖层，`delta-from-m31.json` 区分新增/修改/不变文件，`metadata.json` 记录冻结时间、文件数、字节数和清单摘要。它不是完整源码仓：异地复现先恢复确切 Git 基线再覆盖 `files/`；新建未跟踪文件已在清单内，不能只看 tracked diff。

测试前后核对候选、当前实现、模型及样本摘要。代码变化须另建候选，不能改写旧快照；独立报告、当前状态和阶段索引的验收元数据更新单独记录。

## 环境与运行

全部文件、依赖、模型和缓存保存在 E 盘；已有工具可读取，C 盘不安装、不写缓存。模型与原创样本已准备，无须重新下载：

- 独立解析环境 `backend/document-runtime/.venv`，依赖锁为同目录 `uv.lock`；API 环境仍是 `backend/.venv`。
- 模型 `E:/Codex存储/KEICurator-data/models/docling/bundle.json`，SHA-256 `5fe8ecba83b8414aafd965cc5480d0dd981e53735fbd84f53b58a19754967e60`；包含 13 文件、416,198,114 字节及实际包版本。对应锁摘要 `f876d36b5d2bd4a9436cedf85a480aea15bf3991226539bff0aacda32d5abce6`。
- 原创样本及真值 `E:/Codex存储/KEICurator-data/samples/m3-2/`；外部子目录 `external/manifest.json` 固定 DocLayNet 附件/许可/原始响应。冻结证据另有样本、模型清单副本，先核对后使用。
- 工作证据 `E:/Codex存储/KEICurator-audits/M3.2/evidence/`；不可变自检副本在候选 `developer-evidence/`，其中 `manifest.json` 固定开发者日志/产物/引用清单。属于开发自检，不可改署名为独立测试。新测试另建 `evidence/glm/` 或 `evidence/deepseek/`。

在仓库根目录执行，下列检查须顺序运行，避免同时占用 `kei_curator_test`：

```powershell
./scripts/postgres.ps1 start
./scripts/backend.ps1 check
./scripts/frontend.ps1 check
./scripts/documents.ps1 check
```

`documents.ps1 check` 执行 12 组真实样本和实际生产 CLI 成功/超时链路；仅在测试库建样本，不触碰业务库。原自检以候选 `developer-evidence/` 冻结副本为准，不得改写。脚本默认写工作证据目录；独立执行者将本次命令输出保存到自己的角色目录，并在执行后复制本次生成的结果/产物，与冻结自检分开保存。报告记录实际执行命令及目录。现有模型及环境可离线复用；环境缺失先核实，再决定是否需显式运行 `documents.ps1 sync` / `prepare`，这两个动作可联网。

不要求本小阶段重复整套双轴审查；测试中可针对可疑位置核查并给出证据。无需浏览器/DSH新增流程，本步没有新页面，不能写为浏览器已通过。

## 本步必须实际覆盖

1. **纵向与冻结**：HTTP只入队→新CLI→真实Docling→四种产物；输入摘要/配置/模型身份固定，JSON表格/Markdown/页块来源位置可核对，同键/冲突和不同配置行为正确；原 `input-manifest` 保持可用。
2. **内容而非只看打开**：原创中英、关键数字单位、3×3表格逐单元真值与顺序；off/auto/force实际OCR调用区分，混合页只在扫描页产生OCR单元；外部三个选定片段及坐标/页码核对。
3. **已知旋转限制**：保留表格转置/双栏顺序偏差并给 `orientation_review`；所有解析语义仍 `needs_review`，无自动发布。本场景通过只能表述为已正确提示待核对，不能声称旋转表格准确。
4. **拒绝与历史**：坏/加密/空白、扫描off、页数超限、真实一秒超时、模型缺失/身份或依赖不符、部分结果、存储错误；无部分成功登记，错误保留，旧成功与原件不变；原件仍隔离/受许可门禁保护，发布事件不增。
5. **监督与回归**：真实进程树结束和临时目录清理、E盘及无DB环境、较小Job内存限制真实生效；后端全量及前端契约/类型/构建。检查整体Spec矩阵未覆盖项，如实记录，不把替身测试当真实Docling。

开发者已执行结果为后端171、前端15、真实文档12场景及真实CLI2场景分别通过；这些只供选择复验范围，不能直接复制成独立验收结果。资源实测和原始失败过程见自检；不宣称泛化准确率、8GiB压力、多实例、跨平台或完整派生交付能力。

## 报告与下一步

报告使用 `glm-test-report.md` 或实际执行者对应文件名，记录真实身份/版本（不明则注明）、base/head/dirty与候选摘要、步骤/预期/实际、证据、passed/failed/blocked/not run及限制。报告完成后交 GPT 核对；失败先修复并复测当前小阶段。通过前停止 M3.3，不自动提交、push、合并或部署。
