# KEI-Curator · shadcn Portal 原型

2026-11-12。用户已明确偏好shadcn/ui的排版布局与控件，本原型将其落实为KEI自己的Portal。**用于确认页面，不是正式业务版本，不连接API，全部内容为合成示例。** 没有替换已有`frontend`或启动M3加工服务。

最新反馈：用户指出本版与官方参考差异大；本版未获批准，保留作历史。核实仅通过CLI加入控件，整体App与多数布局CSS由GPT手写，不是Dashboard-01完整区块的还原。当前转为完整官方区块原样对照，不再以本版作为下一轮视觉基准。

## 看哪里、确认什么

当前本机[打开工作台](http://127.0.0.1:8893/shadcn-preview/dist/)。复用既有8893设计服务，服务根目录仅为`design-demos`；静态产物不依赖选择完成后退出的问答服务。服务不在时，可按下节运行本原型。

先看侧栏与模块分组、工作区留白和信息密度，再操作搜索/筛选、详情抽屉及导入表单。用户无需重选技能或技术栈；这里等待的是对具体KEI页面的反馈，而非对GitHub项目的三选一。

目前首页仍保留图片优先设置；是否改为真实控件的可点击预览已询问，尚待回答。此原型只实现Portal，不冒称首页已完成。

## 原型范围

- 工作台、资产库、来源与订阅入口；资产搜索、类型筛选和“需要核对”范围。
- 详情抽屉的概览、版本及质量依据，Esc关闭与焦点归还。
- 导入表单与来源Select的交互预览；不读取文件、不上传或保存资料。
- 获取与更新、加工质量、知识服务、Curator及运行保障的规划说明。完整职责可发现，未实现项标明规划中，不提供假的业务执行。
- 桌面与窄屏侧栏、导航及空态恢复。

生产已有的来源/导入/许可/版本业务继续保留；本原型的合成记录不来自真实业务。M1/M2能力不等于所有未来模块都可用，页面验收也不替代M3独立业务验收。

## 来源与接入

- 官方skill：`shadcn-ui/ui@dd41d19e2f80ff6891951f7ced74c2c9a650b065`，项目级本地安装，21个原始blob已核对；见[技能记录](../../docs/collaboration/skill-sources.md)。
- 通过官方CLI`shadcn@4.23.0`初始化本目录的Base UI/Nova控件，仅添加需要的组件及依赖，没有整套导入Dashboard、图表或拖拽。`components.json`与`package-lock.json`记录本次配置和依赖解析。
- 本地共21个UI组件（包含初始化的Button），加hook和utils为23个文件，经过GPT静态核对。实际CLI/registry与固定skill SHA分别记录，不宣称远程registry被同一SHA固定。
- 官方组件遵循MIT，原始许可保留在[LICENSE-shadcn.md](LICENSE-shadcn.md)。本地少量修改为中文辅助名称，后续更新需保留差异。
- 原型使用自己的React/Vite、Tailwind配置、依赖和构建目录，不改正式产品的CSS及依赖。字体包本地打包，没有运行时CDN依赖。

## 运行与验证

使用项目现有Node/npm，在本目录执行以下PowerShell步骤；缓存与临时路径显式放E盘：

```powershell
$env:NPM_CONFIG_CACHE='E:/Codex存储/工具缓存/KEICurator/npm'
$env:TEMP='E:/Codex存储/工具缓存/KEICurator/tmp'
$env:TMP=$env:TEMP
npm ci --ignore-scripts --no-audit --no-fund
npm run dev -- --port 8894
```

开发入口为`http://127.0.0.1:8894/`。`npm run build`生成`dist/`，现有8893服务可直接提供静态预览；根`index.html`是Vite源码入口，不能绕过构建当作静态成品。

已通过类型检查与构建；1440/390浏览器验证搜索、筛选、空态恢复、详情页签、Esc/焦点归还、导入Select、来源与规划入口、手机导航、跳转链接保持当前模块和单一main地标。无pageerror或业务API请求；页面无横向溢出。证据见[verification.json](previews/verification.json)和本目录截图，属于GPT原型自检，不是GLM/Deepseek独立验收。

GPT子代理静态核对发现的跳转链接误改hash与嵌套main已修复，并补实际浏览器检查。没有提交、推送、部署或正式M3验收记录。
