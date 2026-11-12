# 事实与设计假设

2026-11-11。M1/M2已验收，M3生产加工服务尚未实现；所有新界面为合成设计候选。当前React/Vite主栈不变，没有安装新设计引擎、Tailwind或新组件库。

- Huashu本机SKILL版本3.3.0，执行learn/ledger/capabilities；Python Playwright仍缺失，使用现有Node Playwright与Edge，不把CLI跳过说成成功。
- [Impeccable layout](https://impeccable.style/docs/layout/)明确处理阅读顺序、分组、密度和响应式；本轮只参考官方已核实方法，未安装或执行该技能。完整维护/Star/许可核查见[研究](../../docs/research/frontend-layout-options-2026-11-11.md)。
- [shadcn官方Sidebar Blocks](https://ui.shadcn.com/blocks/sidebar)与其实际[示例](https://ui.shadcn.com/view/new-york-v4/sidebar-07)已通过浏览器打开、截图、亲眼查看。refs/shadcn-app.png为示例真实截图；示例主区本身是占位方块，仅参考导航折叠和内容边界，不复制占位。
- [Label Studio标签指南](https://labelstud.io/guide/labeling)及其[实际界面图片](https://labelstud.io/images/details-panel-expanded-view.png)已通过浏览器打开、截图、亲眼查看。refs/label-studio-app.png为浏览器显示该官方图片的截图；借鉴大证据画布和可收起上下文，不暗示整合或安装该工具。
- 开工秒数32：网页13、东亚9样张已查看，备选方向的取舍与降级在directions.md。截图源为本机Huashu素材，样张数字不搬入产品。

当前布局“四个竞争阅读区”的分析来自实际CSS与截图；用户具体不喜欢拥挤、卡片还是层级，尚未收到明确回答，因此都是待验证解释。三种完整版和备选由用户选择，不把推荐当批准。
