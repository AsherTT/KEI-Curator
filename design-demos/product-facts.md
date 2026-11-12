# 事实、样例与设计参考

截至2026-11-10，本仓库M1支持本地资产、固定版本、基础检查、发布/撤回和许可门禁。候选05后端实现保持不变；最终复核及M1状态以docs/collaboration/CURRENT_STATE.md为准。原型不把M3～M6未实现的采集、知识检索或Agent功能显示成正在运行。

官方参考已查看：[Huashu Design](https://github.com/alchaincyf/huashu-design)、[FastAPI官方全栈模板](https://github.com/fastapi/full-stack-fastapi-template)。只复用原型方法和已定工程方向，不导入新的平台底座。

同媒介UI参考：[Linear Build](https://linear.app/build)、[OpenMetadata资料发现界面](https://docs.open-metadata.org/v2.0.x/how-to-guides/data-discovery/discover)。已用浏览器从官方页面截取真实UI并查看，参考板为本机`.tmp/design/refs/board.png`。借用信息层级与导航结构，不复制第三方Logo、数据或宣称集成。Python版ref_board无法运行（缺Python Playwright），采用现有Node Playwright与Edge完成同等截图；没有安装软件，截图及临时浏览器目录均在E盘。

所有样例、版本、时间与界面统计均为离线设计内容，不是当前数据库统计。SVG纹理是自制图形，不是真实行业数据集。没有客户、规模或质量评分声明。Roboflow/Hugging Face等正式来源仍在M4规划，此轮不伪造订阅入口。
