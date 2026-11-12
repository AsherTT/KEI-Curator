# 本轮设计事实与假设

2026-11-11。

- M2已验收，固定candidate-03；[最终复核](../../docs/development/stages/m2/codex-final-audit.md)包含DS证据和D-10误报归因更正。
- M3是加工与质量阶段，当前只有范围草案和本原型，没有真实PDF/OCR/XLSX/标签加工服务。[完整功能地图](../../docs/development/feature-map.md)仍有效。
- 本原型不宣称已实现持续取数、知识查询或Agent；相关导航只解释规划。Roboflow的固定导出处理在M3准备，持续获取在M4，当前未接入。
- 首批行业未定，页面内容为原创合成样例，不代表真实数据、行业状态、质量评估或许可审批。
- 沿用用户选定A；导航、关键页面及新流程待本轮用户确认。没有借“继续”预填批准。
- 浏览器为现有Edge，字体来自现有系统，无新安装。Python Playwright缺失，采用项目已有Node Playwright完成截图/交互自检；不安装重复工具。

技术候选与时效性核查见[一手来源调研](../../docs/research/m3-processing-foundation-2026-11-11.md)，不把GitHub关注度或README能力写成已经本机实测通过。
