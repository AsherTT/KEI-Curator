# 原型自检证据

- [最终摘要](summary.json)：固定 HTML 摘要、实际检查数和生产文件未变证明。
- [渲染与操作](render-round-1.json)：三色 × 三尺寸 × 四视图 36 组，15 项操作与滚动；测试源摘要前后一致。
- [最终文字抽样](contrast-round-2.json)：已支持计算样式 `color(srgb)` 归一化；不是完整 WCAG 认证。
- [首次测量](contrast-round-1.json)：保留解析器误差证据，不代表已确认的界面缺陷。
- [运行日志](qa.log)、[脚本](scripts/)：复跑时把脚本复制到本项目 `.tmp/`，相对依赖为 `../frontend/node_modules`，静态服务为 8897；TEMP/TMP 和 Playwright 浏览器目录指向本项目 E 盘缓存。

不连接业务 API、数据库或模型服务，不运行真实发布/下载。所有结果为 GPT 原型自检，M3.5 及 M3 的独立验收状态保持。
