# 原型自检

最终范围见 `summary.json`。`render-round-1.json` 保留首次完整36组和操作，`render-round-2.json`/`render-round-3.json` 保存响应式修复后的针对性复验；不把未重跑项计作同轮实测。均为 GPT 原型开发自检，不是 GLM/Deepseek 验收，报告绑定实际 HTML 哈希。

`render-round-4.json` 记录最终源的抽屉跨尺寸清理与 Escape 回焦；合并继承说明见 `render-summary.json`。交付图由最终源重新渲染。ECharts 内联代码以 LF 归一核对官方源码摘要；整体 HTML 绑定原始字节摘要，不混淆两种计量。

- `contrast-round-1.json`：保留首页辅助灰过浅的首次结果；不删除失败证据。
- `contrast-round-2.json`：修正辅助灰后的实际实底文字抽样。渐变/透明及伪元素上下文不声称完整验证，更不等于整站 WCAG 认证。
- `contrast-final.json`：最终配色的桌面实底抽样。
- `layout-detect-before.json`：旧独立 CSS 无 DOM 的扫描结果，空数组不证明旧布局合理。
- `layout-detect-after.json` 与 `layout-resolution.md`：机械提醒、实际构图与处理理由分别记录，机械扫描不能替代看图。
- `scripts/`：复跑脚本复制到本项目 `.tmp/` 使用，Playwright 相对依赖为现有 `frontend/node_modules`；静态端口为 8898，TEMP/TMP/浏览器缓存均指向 E 盘。

没有真实接口、数据库、文件上传、发布或下载；数字为固定合成例。原型交互与浏览器自检不能外推正式业务通过。
