# M1 验收归档

日期：2026-11-10。状态：**accepted**。Deepseek完成candidate-05独立测试与双轴审查，GPT核对证据并裁定剩余P3后通过。当前没有待复测的M1代码变更。

## 固定对象与证据

- 验收运行文件：`E:\Codex存储\KEICurator-review\M1\candidate-05`，62文件清单及metadata保留；相对candidate-04的5个实现/测试变更均已验收，规则m1-basic-4。
- Git原基准522624d255aaa4641b1ee92592a6f21602112467，初始M1基准93b0bd10612d554d6ed45c72fd47423d7917a236。验收文档澄清另列，不假称当前所有Markdown仍匹配旧清单。
- [Deepseek测试](deepseek-retest-05-test-report.md)、[双轴审查](deepseek-retest-05-code-review.md)、[GPT最终复核](codex-retest-05-audit.md)。原报告和candidate-01～05均保留；本文件原始复测任务可在candidate-05同路径读取。
- 原Deepseek证据：`evidence\deepseek-retest-05`、`deepseek-retest-05-evidence-manifest.json`，相对仓库外M1审查目录。51清单全匹配；80项检查日志及关键HTTP结果有效。报告36行纠正为实际34行，不改原报告。
- GPT补证与验收元数据：`E:\Codex存储\KEICurator-review\M1\evidence\codex-retest05-audit`、同级manifest，及M1目录下accepted-*文件。

## 已知限制

M3-Q1记录非规范JPEG填充的兼容/诊断粒度问题，P3延后，不是待修多图逃逸。见最终复核及开发路线，保留原件和历史规则。浏览器附件另存为未测、原始插件调用链不完整；M2正式前端须覆盖真实下载等操作，不用API成功替代浏览器交互。

M1仅可信本机资产闭环；外部取数、定期更新、Roboflow/Hugging Face、知识服务、Curator、认证和部署未完成。

## 后续

用户已授权验收后保存中文本地提交，保存M1闭环，不推送或合并。M2先用Huashu六候选/三完整方向给用户选，确认页面及流程后再实施正式前端；不把“继续开发”解释为代替用户选择。M2原型与M1提交分开记录。
