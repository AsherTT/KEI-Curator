# H4 固定对象与独立验收交接

日期：2026-11-18。状态：`awaiting_glm`；候选 `H4/candidate-01`。开发 GPT / Codex（包含原同模型 h4_entry_map 子代理和接续开发历史），独立GLM测试及独立报告复核均 `not run`。H3已采纳，不重跑文书核验；本交接不推进H5或M4.2c。

## 对象与校验

先读 [Spec H4](spec.md#h4统一测试入口并保护实例)、[开发自检](h4-self-check.md)和[角色规则](../../../collaboration/roles-and-workflow.md)。主分支codex/m3-processing，HEAD 1fb98dba2812771faf459e42c50c5f1fb55cf6c4。

- 唯一执行副本：`E:/Codex存储/KEICurator/.tmp/project-hardening-h4/workspace`；冻结对象：同级 `candidate-01/source`。仅在隔离副本运行check，不在主工作区执行旧入口。
- [实现清单](h4-implementation-01.json)：SHA-256 `ad3d3f32af30699d323fad871a09f38e5ef910359e04286d093c70155da1f258`，16变更；完整源190成员及开发证据见 candidate-01 的 source-manifest.json / developer-evidence-manifest.json；各清单摘要在 metadata.json。
- H4基线有意使用产品旧candidate-03前像，不叠加H3或并行产品candidate-04的HF2变更。全部冻结对象不可回写，修复须另建候选。
- 执行前核对清单内各成员SHA、私有E盘测试配置和真实实例身份；不打印配置。既有依赖可读复用，不递归复制junction、模型、env或依赖。正常目标仅127.0.0.1:55433/kei_curator_test、kei_m3_audit，实例ID7708048035022225280，用途注释见README。55432保留且不连接。

## 实际独立验收矩阵

1. 按隔离候选 backend/README.md 配置专用E盘测试env，运行该候选 scripts/backend.ps1 check，确认Ruff、mypy、497全量及新增真实数据库保护用例通过。前端按 frontend/README.md检查lint、15单测、类型与构建；父.tmp忽略行为可参考frontend_checks.py的显式文件lint。
2. 实际入口复测错库/保护端口/错端口/同名错实例ID/缺用途注释/API与pytest锁冲突；记录每轮在迁移/TRUNCATE前拒绝、SQL类别和表指纹。负例只在已核实55433上操作；不得为测试连保留实例或给错误实例补标记。参考 guard_regression.py，使用新的输出标签，保留原证据。
3. 实际owner异常结束与member存续/结束、陈旧context、第二owner互斥及重新取得锁，验证不删文件抢占。只结束本轮自有进程。
4. 实际Playwright globalSetup在有效DB租约下，UI/API404、错runID先拒绝且业务POST为0；参考preflight_negative.py另建标签。正常UI代理与直连API须对应同一runID。
5. 按指定GLM/DSH工具执行真实浏览器链路，包含XLSX UI入队→真实worker转换→人工核对记录→发布→ZIP长度/摘要，COCO硬失败及旧固定发布可用、端口隔离、许可撤回与窄屏键盘。默认配置Edge未改，现有GPT Chromium21通过只能作为开发证据。若指定环境仍204，单列实际工具/版本/响应/trace，不伪称成功、不关闭第三方程序、不削弱完整性断言；是否接受替代工具由用户明确指定。
6. 数据库和浏览器检查串行；前端静态检查可独立运行。结束核验租约真实释放、自有8014/5184无listener，保留他人5173与demo。核对preservation.json所列产品/H3清单和M4.2b门禁无漂移。

开发运行器为同级run.py（设置E盘TEMP/TMP、cache并脱敏），browser_run.py负责正式API/Vite服务树和finally释放；开发Chromium诊断配置为chromium-diagnostic.config.ts，候选默认playwright.config.ts仍msedge。证据须使用新标签，不覆盖原失败或冻结包。README提供稳定手动命令；原harness仅用于理解和复现，不代替独立执行。

## 报告与门禁

报告记录实际原生会话、模型版本、指定工具、候选摘要、命令/退出码、完整矩阵和证据。`not run`保持未执行，确认阻塞后才记blocked；参与开发者与同模型子代理不能占独立栏。GLM实测后交GPT核对原始证据；未完成前不进入H5，不改变M4.2b candidate-04状态，不应用本补丁到主产品，不提交或推送。
