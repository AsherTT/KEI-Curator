# KEI-Curator 前端

React + TypeScript + Vite。本轮[M3-UI](../docs/development/stages/m3-ui/spec.md)将用户批准的首页与Portal迁入正式前端：浅色shadcn/ui、Three.js资料场景、GSAP滚动交互，继续保留真实来源/许可、导入、版本、质量、预览、下载、发布与撤回。candidate-02已完成DS对GPT补丁的复测与GPT最终报告复核，见[当前状态](../docs/collaboration/current-state.md)；这不表示M3加工能力完成。

shadcn组件由官方CLI 4.23.0按`new-york-v4` / Radix安装，来源和安装后摘要见[COMPONENTS_PROVENANCE.json](COMPONENTS_PROVENANCE.json)。Portal按已批准的`dashboard-01`结构适配真实业务，保留原样base CSS主题与布局依据；这不是把原样演示整页当成产品。统计使用可核实口径，不使用官方2024年示例曲线冒充业务数据。首页从`design-demos/home-motion-proposal`第二轮迁移，Three.js 0.186.1、GSAP 3.15.0和Geist字体由本地包加载，页面不依赖CDN。许可与版权见[第三方声明](THIRD_PARTY_NOTICES.md)。

目录分工：`features/home`负责首页与固定示例，`features/portal`负责工作台布局和页面，`features/catalog`保留来源/导入/版本业务，`components/ui`放CLI组件，`api/client.ts`负责请求与文件校验，`api/generated/schema.ts`从OpenAPI生成。首页示例明确标注为固定演示，不调用模型或业务API、不持久化；真实业务从Portal进入。

React Router 8.5.1组织浏览器路由：`/`为首页，`/portal`为总览，`/portal/assets`、`sources`、`acquisition`、`quality`、`knowledge`、`curator`、`operations`为七模块。资产、来源与基础质量接现有真实接口；尚未实现的订阅、持续获取、加工、知识、Curator和运行能力显示建设态。`/portal/quality`按`quarantined`/`ready`/`published`展示真实最新版本状态计数与被隔离列表，并明确列出尚未接入的PDF/OCR、XLSX与标注集检查；完整质量报告仍可从资产详情查看。本轮不引入SSG或Next，也不增加账号/token系统。

## 本机开发

需要Node.js **22.22.0及以上**（React Router 8.5.1的`engines.node`要求；本机当前24.21.0）、npm，以及已按后端说明启动的PostgreSQL / API。依赖、缓存、临时文件、测试证据都在E盘。使用仓库根目录脚本：

```powershell
./scripts/frontend.ps1 sync
./scripts/backend.ps1 serve
# 另开终端
./scripts/frontend.ps1 dev
./scripts/frontend.ps1 check
```

页面为`http://127.0.0.1:5173`，同源代理`/api`默认到本机8000端口，可用`-BackendPort`调整。本轮开发自检暂用5173代理8012的隔离测试API，常用业务API仍为8000；接手现有服务时先核对目标，不能把测试数据当业务数据。代理保留原Host，开发服务关闭跨源访问并只绑定回环地址；后端检查本机连接与同源浏览器请求。本机CLI继续可用，当前不新增账号系统。`preview`仅用于本机构建预览，不能当作已接通API的部署方案；后续Docker再K8s归M7，见[访问决策](../docs/decisions/0002-local-access-and-deployment.md)。

## 接口更新

在现有后端环境调用`create_app().openapi()`写入`frontend/openapi.json`，不需要连接数据库；再执行`npm run generate:api`。不要手改生成类型。保留已有API，M2增加`GET /api/v1/catalog/assets`用于全库名称搜索、类型/最新状态筛选及最新/可交付版本摘要。目录状态不能代替实际下载时的许可与原件校验。

TypeScript固定5.9.3，因为当前`openapi-typescript`的peer约束为5.x；未强制绕过兼容检查。其余版本见锁文件。开源选型核实见[前端底座记录](../docs/research/m2-frontend-foundation-2026-11-10.md)。

## 浏览器回归

使用本机现有Edge，不安装浏览器。测试专用API明确拒绝连接业务库；`-ResetTestDatabase`会清空独立`kei_curator_test`，不能与后端pytest或其它测试并行使用。同一轮测试从空测试库开始：

```powershell
./scripts/browser-api.ps1 -ResetTestDatabase
# 第二个终端
./scripts/frontend.ps1 dev -BackendPort 8012
# 第三个终端
$env:KEI_E2E_ISOLATED='1'
./scripts/frontend.ps1 browser
```

若5173已有开发服务，先确认其后端目标正确；不自动结束其它进程。保留原有9组浏览器业务链路，覆盖CSV/文本/PNG/JPEG实际附件保存、字节/SHA核对、来源/资产/上传响应丢失恢复、CSV多行预览、许可和版本门禁、分页、窄屏/键盘/503恢复、跨源表单与读取拒绝，以及外部状态刷新、来源重试和UTF-8边界。M3-UI另增6组首页与Portal测试，覆盖七模块导航、前进/后退/刷新、三维模型三阶段、1440/768/390、暂停/减少动态/WebGL回退及示例隔离。**新增的质量页测试会写入测试库，因此排在`lifecycle.spec.ts`末位**，重置测试库的顺序不能打乱。Deepseek接续执行的candidate-01为**16组浏览器回归与15个单元测试**。GPT复核后新增故障回退用例并修复质量筛选，当前结果见[GPT复核](../docs/development/stages/m3-ui/codex-review.md)，历史结果见[开发者自检](../docs/development/stages/m3-ui/self-check.md)；candidate-02的DS复测日志为18组浏览器一次通过、15个前端单元通过，最终结果见[最终报告复核](../docs/development/stages/m3-ui/codex-final-audit.md)。

本轮证据统一位于仓库根目录`.tmp/m3-ui-browser/`：`evidence/`存截图和下载，`results/`存Playwright结果/trace，`objects/`存隔离测试原件；日志也保存在E盘，不入Git。实际结果、固定候选和未覆盖项按[M3-UI Spec](../docs/development/stages/m3-ui/spec.md)记录。开发者执行属于GPT自检；完整候选冻结后，由GLM或Deepseek独立测试/审查并经GPT复核，不能复用M2旧通过结论替代本轮验收。后端未改时按影响验证，不盲目扩大测试。

预览只读取实时允许获取的已发布版本；文本最多64KiB，CSV最多前50行/24列/每格2000字符，图片原件不超过后端10MiB上限。内容作为数据渲染，不执行HTML或表格公式。每次获取先核对HTTP、长度和SHA-256；许可撤销与撤回由服务端再次判断。

文本预览按字节限制读取，舍弃被边界切断的UTF-8尾字符；完整原件不截断。真正非法的UTF-8字节触发预览读取错误，合法的原文U+FFFD字符仍原样显示。入库文本已有UTF-8检查，原件变化另有摘要校验；不为显示预览放宽这两条门禁。

本轮依赖、缓存、运行数据与产物全部位于E盘，无C盘安装；尚无Docker/K8s部署。提交、推送和部署分别按用户授权执行，迁移完成不自动触发这些操作。
