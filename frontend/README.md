# KEI-Curator 前端

React + TypeScript + Vite。视觉沿用[M3视觉还原](../docs/development/stages/m3-visual-fidelity/spec.md)指定的8898首页与Portal、固定银墨灰；保留真实来源/许可、导入、版本、质量、预览、下载、发布与撤回。旧M3-UI candidate-02的DS复测与GPT报告复核只覆盖历史版本，最新阶段状态以[当前状态](../docs/collaboration/current-state.md)为准。

shadcn组件由官方CLI 4.23.0按`new-york-v4` / Radix安装，来源和安装后摘要见[COMPONENTS_PROVENANCE.json](COMPONENTS_PROVENANCE.json)。保留其交互行为，外观按[Apple玻璃v3](../design-demos/apple-glass-refinement-20261114/README.md)的真实CSS与DOM还原。首页采用CSS资料切片和SVG内容示例，以原生滚动联动三个章节；旧Three/GSAP模块和不再使用的依赖已移除。系统字体与玻璃材质在首页、Portal一致，减少动效/透明度偏好共享。总览事实来自真实API，趋势仅统计当前读取的最多六份资料，明确范围，不冒充全量加工或历史发布统计。页面不依赖CDN。许可与版权见[第三方声明](THIRD_PARTY_NOTICES.md)。

目录分工：`features/home`负责首页与固定示例，`features/portal`负责工作台布局和页面，`features/catalog`保留来源/导入/版本业务，`components/ui`放CLI组件，`api/client.ts`负责请求与文件校验，`api/generated/schema.ts`从OpenAPI生成。首页示例明确标注为固定演示，不调用模型或业务API、不持久化；真实业务从Portal进入。

React Router 8.5.1组织浏览器路由。`/`为首页，`/portal`为总览，`/portal/assets`、`sources`、`acquisition`、`quality`、`knowledge`、`curator`、`operations`为七模块。资产、来源、获取、质量及知识服务接真实接口。`/portal/curator`接入 M6.1 多轮取数及固定证据交付，使用本机 Curator 授权和模型配置。运行保障显示建设态。`/portal/quality`保留原件最新状态计数与隔离列表，并接入M3.5加工记录、问题定位、血缘、人工核对及派生发布。M3 实际验收与限制见[最终验收](../docs/development/stages/m3/codex-final-audit.md)。当前候选、角色及下一步统一读[当前状态](../docs/collaboration/current-state.md)。当前按本机个人工作台使用。[Curator 本机配置](../backend/README.md#curator-本机入口)

`/portal/knowledge` 提供已发布文档的检索和固定引用。导入并发布文档后点「更新索引」，再搜索关键词并选择引用。来源版本和下载清单保持绑定，打开与下载时复查许可和发布状态。 [M5.1 Spec](../docs/development/stages/m5-1/spec.md)

## 加工、核对与派生获取

用户已批准[M3.5流程原型](../design-demos/m3-review-flow/README.md)。在加工与质量页搜索资产，选择固定输入版本，新建PDF/XLSX/COCO/YOLO任务；请求仅加入队列，实际解析仍由现有后端CLI执行。界面明确显示排队/执行/失败与固定配置重试，不冒充后台调度已经存在。

任务详情分别展示自动问题与位置、输入/配置、尝试、产物/血缘及核对/发布。内部证据完整核验大小和SHA后只显示前64KiB纯文本，JSON/Markdown不会执行HTML。人工填写具体范围与依据并确认全部必需项；一次最新决定完整通过才可核对发布清单，硬失败不能覆盖。填写核对者是本机记录，不是身份认证；抽检范围不代表全量正确。

派生历史独立保留旧可用版本，获取的是固定结构结果、检查/定位及manifest组成的ZIP，不含输入原件或原始图片；下载验证响应、长度和SHA。撤回需填写原因且永久生效。原件发布/隔离/下载仍在资产详情，版本页可读取原件发布和撤回依据。实时许可、输入/产物完整性与发布状态最终以服务器为准。

## 本机开发

需要Node.js **22.22.0及以上**（React Router 8.5.1的`engines.node`要求；本机当前24.21.0）、npm，以及已按后端说明启动的PostgreSQL / API。依赖、缓存、临时文件、测试证据都在E盘。使用仓库根目录脚本：

```powershell
./scripts/frontend.ps1 sync
./scripts/backend.ps1 serve
# 另开终端
./scripts/frontend.ps1 dev
./scripts/frontend.ps1 check
```

页面为`http://127.0.0.1:5173`，同源代理`/api`默认到本机8000端口，可用`-BackendPort`调整。测试与验收服务的端口、代码版本和数据库以当前固定交接及现场进程为准；5173→8012 仅是历史测试组合，接手先核对目标。代理保留原Host，开发服务关闭跨源访问并只绑定回环地址；后端检查本机连接与同源浏览器请求。本机CLI继续可用，当前不新增账号系统。`preview`仅用于本机构建预览，不能当作已接通API的部署方案；后续Docker再K8s归M7，见[访问决策](../docs/decisions/0002-local-access-and-deployment.md)。

## 接口更新

在现有后端环境调用`create_app().openapi()`写入`frontend/openapi.json`，不需要连接数据库；再执行`npm run generate:api`。不要手改生成类型。保留已有API，M2增加`GET /api/v1/catalog/assets`用于全库名称搜索、类型/最新状态筛选及最新/可交付版本摘要。目录状态不能代替实际下载时的许可与原件校验。

TypeScript固定5.9.3，因为当前`openapi-typescript`的peer约束为5.x；未强制绕过兼容检查。其余版本见锁文件。开源选型核实见[前端底座记录](../docs/research/m2-frontend-foundation-2026-11-10.md)。

## 浏览器回归

浏览器用例位于 `tests/browser/`：资产生命周期、首页/Portal、故障回退、加工/核对/派生交付及原件历史。当前首页为 CSS/SVG；三维模型、WebGL 回退等旧 M3-UI 用例描述仅是[历史记录](../docs/archive/project-hardening-2026-11-17/frontend-readme-before-h1.md)，不代表现有实现。

数据库与服务准备先读[当前固定交接](../docs/development/stages/m4-2b/incremental-handoff-03.md#环境与执行)，核对隔离实例、进程身份及占用。`scripts/browser-api.ps1 -ResetTestDatabase` 会清库，通用入口的保护统一留 H4；这里不提供可直接清理保留实例的启动配方。H1 不执行数据库或浏览器产品测试。

默认 Playwright 配置使用 Edge；下载相关验收曾遇到 IDM/DSH 204，M3 仅获用户接受该次 Chromium 替代验证，见[M3 最终验收](../docs/development/stages/m3/codex-final-audit.md)。后续验收按对应阶段和指定工具执行，环境阻塞与产品失败分别记录，不削弱附件长度/SHA 校验。

历史日志和截图见[M3-UI 自检](../docs/development/stages/m3-ui/self-check.md)、[M3.5 自检](../docs/development/stages/m3-5/self-check.md)及各自冻结清单；原始结果不因 README 精简而更名或重算通过数。

预览只读取实时允许获取的已发布版本；文本最多64KiB，CSV最多前50行/24列/每格2000字符，图片原件不超过后端10MiB上限。内容作为数据渲染，不执行HTML或表格公式。每次获取先核对HTTP、长度和SHA-256；许可撤销与撤回由服务端再次判断。

文本预览按字节限制读取，舍弃被边界切断的UTF-8尾字符；完整原件不截断。真正非法的UTF-8字节触发预览读取错误，合法的原文U+FFFD字符仍原样显示。入库文本已有UTF-8检查，原件变化另有摘要校验；不为显示预览放宽这两条门禁。

本轮依赖、缓存、运行数据与产物全部位于E盘，无C盘安装；尚无Docker/K8s部署。提交、推送和部署分别按用户授权执行，迁移完成不自动触发这些操作。
