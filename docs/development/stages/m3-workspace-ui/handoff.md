# 工作区重构独立验收交接

2026-11-14；状态`awaiting_glm`；开发者GPT（含同模型助手），下一角色默认GLM，或用户明确指定且未参与开发的Deepseek。不得将开发自检改称独立测试。

## 先固定对象

- 原Git基线/当前HEAD：`9a3dd7f9f08a322c6bd2f081483fe492d214b70d`，分支`codex/m3-processing`，暂存为空，既有M3代码仍未提交。
- 旧业务候选：`E:/Codex存储/KEICurator-audits/M3.5/candidate-01`，原manifest SHA `b998e2328c0f69d99676497ab2201e3f724156532c29802e65d34842c1efa86f`，保持不可变；其中页面不是最新工作区。
- 本轮完整候选：`E:/Codex存储/KEICurator-audits/M3-workspace-ui/candidate-01`。`files/`为完整当前源树，`manifest.json`固定全部文件，`delta-from-m35.json`区分业务前端及设计/文档增量；不是只含17个前端文件的覆盖包。具体数字/摘要/冻结时间以metadata.json为准。
- 本轮独立证据：候选内`developer-evidence/manifest.json`。历史M3.5开发证据继续从旧候选读取；本轮冻结失败、修复、日志、trace、真实下载和只读截图，不能把失败删除后只留通过截图。

接手先核对metadata、完整manifest和当前工作区；不接受只按HEAD判断未提交树相同。候选只允许之后追加新的独立报告/验收元数据，不能改写已冻结副本。已有确切Git基线归档见旧M3.5同级`base-9a3dd7f.zip`。

## 必读

1. [本轮Spec](spec.md)、[开发自检](self-check.md)、[批准原话](../../../design/direction-approved.md#右侧工作区重构与原型先行2026-11-14)、[长期原型流程](../../../design/prototype-first-workflow.md)。
2. [M3.5 Spec](../m3-5/spec.md)及[M3完整验收交接](../m3-5/handoff.md)；本轮UI修订没有验收M3.5或整个M3。
3. 用户确认的[8899原型](../../../../design-demos/reference-workspace-20261114/README.md)用于布局关系；业务实际能力和状态以API为准，禁止把示意PDF当真实结果。

## 实际执行

- 沿用后端/前端项目入口，先确认所有运行进程、隔离库和存储身份。浏览器测试只用`kei_curator_test`并串行；新fixture可在保留已有测试数据时执行，不要求清空业务库。开发阶段安全启动脚本在`.tmp/start-workspace-services.ps1`，固定证据亦保存其副本。
- npm lint、test、build，完整21个浏览器回归及本轮详情/焦点/导航/窄屏/真实证据定位；最终候选的完整矩阵不能只引用分轮开发结论。开发使用隔离Chromium，独立浏览器按角色文档在DSH用指定`dsh-browser-cdp`，不以本地Playwright替代指定验收。
- 真实PDF/XLSX/COCO/YOLO加工、逐项范围依据、固定清单发布、按SHA获取、实时许可/完整性门禁、503恢复、永久撤回历史和坏新版保留旧发布；原件隔离与合法派生分别检查。PDF原页及训练数据整包等未实现能力不得假定通过。
- 对整个M3最终候选执行全量测试和本地code-review技能双轴审查；base为上述固定Git基线，未提交/未跟踪范围以manifest为准，Standards/Spec分开记录。UI17文件只是本次相对旧候选的增量，不代替整个M3待验范围。
- 报告记录实际模型、环境、树摘要、执行命令、原始证据和未覆盖项；未尝试为not run，确认环境阻塞才是blocked。完成交回GPT逐项复核，再决定是否有提交授权及下一模块原型；不自动提交、推送或切M4。

## 已知界限

没有新业务后端/依赖/模型。资料详情支持非模态旁栏，原件预览/发布撤回仍走旧API；复杂确认操作继续用真正的Dialog。加工主区展示受控真实产物和定位节点，不是PDF.js原件查看器。原型中的示例32/6份及HTML纸页没有进入业务页面。
