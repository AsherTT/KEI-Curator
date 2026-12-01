> 历史归档：2026-11-17 H1 整理前记录，仅供追溯。正文中的“当前”、权限、角色切换及服务地址均属当时语境，不能作为现行指令。现行事实见[当前状态](../../collaboration/current-state.md)，规则见[角色与交接](../../collaboration/roles-and-workflow.md)。除相对导航重定位外保留原文；逐字前像与哈希见 H1 交接。

# KEI-Curator 前端

React + TypeScript + Vite。当前按[M3视觉还原](../../development/stages/m3-visual-fidelity/spec.md)将8898的首页与Portal实际样式迁入正式前端，固定银墨灰；保留真实来源/许可、导入、版本、质量、预览、下载、发布与撤回。旧M3-UI candidate-02的DS复测与GPT报告复核只覆盖历史版本，最新阶段状态以[当前状态](../../collaboration/current-state.md)为准。

shadcn组件由官方CLI 4.23.0按`new-york-v4` / Radix安装，来源和安装后摘要见[COMPONENTS_PROVENANCE.json](../../../frontend/COMPONENTS_PROVENANCE.json)。保留其交互行为，外观按[Apple玻璃v3](../../../design-demos/apple-glass-refinement-20261114/README.md)的真实CSS与DOM还原。首页采用CSS资料切片和SVG内容示例，以原生滚动联动三个章节；旧Three/GSAP模块和不再使用的依赖已移除。系统字体与玻璃材质在首页、Portal一致，减少动效/透明度偏好共享。总览事实来自真实API，趋势仅统计当前读取的最多六份资料，明确范围，不冒充全量加工或历史发布统计。页面不依赖CDN。许可与版权见[第三方声明](../../../frontend/THIRD_PARTY_NOTICES.md)。

目录分工：`features/home`负责首页与固定示例，`features/portal`负责工作台布局和页面，`features/catalog`保留来源/导入/版本业务，`components/ui`放CLI组件，`api/client.ts`负责请求与文件校验，`api/generated/schema.ts`从OpenAPI生成。首页示例明确标注为固定演示，不调用模型或业务API、不持久化；真实业务从Portal进入。

React Router 8.5.1组织浏览器路由：`/`为首页，`/portal`为总览，`/portal/assets`、`sources`、`acquisition`、`quality`、`knowledge`、`curator`、`operations`为七模块。资产、来源与质量接真实接口；尚未实现的订阅、持续获取、知识、Curator和运行保障显示建设态。`/portal/quality`保留原件最新状态计数与隔离列表，并接入M3.5加工记录、问题定位、血缘、人工核对及派生发布。M3.5开发自检已完成，候选交接为`awaiting_glm`，代码未提交；整个M3仍待独立全量测试与Standards/Spec审查，M4未启动，具体证据见[自检](../../development/stages/m3-5/self-check.md)与[交接](../../development/stages/m3-5/handoff.md)。本轮不引入SSG或Next，也不增加账号/token系统。

## 加工、核对与派生获取

用户已批准[M3.5流程原型](../../../design-demos/m3-review-flow/README.md)。在加工与质量页搜索资产，选择固定输入版本，新建PDF/XLSX/COCO/YOLO任务；请求仅加入队列，实际解析仍由现有后端CLI执行。界面明确显示排队/执行/失败与固定配置重试，不冒充后台调度已经存在。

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

页面为`http://127.0.0.1:5173`，同源代理`/api`默认到本机8000端口，可用`-BackendPort`调整。本轮开发自检暂用5173代理8012的隔离测试API，常用业务API仍为8000；接手现有服务时先核对目标，不能把测试数据当业务数据。代理保留原Host，开发服务关闭跨源访问并只绑定回环地址；后端检查本机连接与同源浏览器请求。本机CLI继续可用，当前不新增账号系统。`preview`仅用于本机构建预览，不能当作已接通API的部署方案；后续Docker再K8s归M7，见[访问决策](../../decisions/0002-local-access-and-deployment.md)。

## 接口更新

在现有后端环境调用`create_app().openapi()`写入`frontend/openapi.json`，不需要连接数据库；再执行`npm run generate:api`。不要手改生成类型。保留已有API，M2增加`GET /api/v1/catalog/assets`用于全库名称搜索、类型/最新状态筛选及最新/可交付版本摘要。目录状态不能代替实际下载时的许可与原件校验。

TypeScript固定5.9.3，因为当前`openapi-typescript`的peer约束为5.x；未强制绕过兼容检查。其余版本见锁文件。开源选型核实见[前端底座记录](../../research/m2-frontend-foundation-2026-11-10.md)。

## 浏览器回归

默认使用本机现有Edge；M3.5另在E盘准备隔离浏览器核查本机附件获取环境，实际使用版本、结果及限制见[M3.5自检](../../development/stages/m3-5/self-check.md)。测试专用API明确拒绝连接业务库；`-ResetTestDatabase`会清空独立`kei_curator_test`，不能与后端pytest或其它测试并行使用。同一轮测试从空测试库开始：

```powershell
./scripts/browser-api.ps1 -ResetTestDatabase
# 第二个终端
./scripts/frontend.ps1 dev -BackendPort 8012
# 第三个终端
$env:KEI_E2E_ISOLATED='1'
./scripts/frontend.ps1 browser
```

若5173已有开发服务，先确认其后端目标正确；不自动结束其它进程。保留原有9组浏览器业务链路，覆盖CSV/文本/PNG/JPEG实际附件保存、字节/SHA核对、来源/资产/上传响应丢失恢复、CSV多行预览、许可和版本门禁、分页、窄屏/键盘/503恢复、跨源表单与读取拒绝，以及外部状态刷新、来源重试和UTF-8边界。M3-UI另增6组首页与Portal测试，覆盖七模块导航、前进/后退/刷新、三维模型三阶段、1440/768/390、暂停/减少动态/WebGL回退及示例隔离。**新增的质量页测试会写入测试库，因此排在`lifecycle.spec.ts`末位**，重置测试库的顺序不能打乱。Deepseek接续执行的candidate-01为**16组浏览器回归与15个单元测试**。GPT复核后新增故障回退用例并修复质量筛选，当前结果见[GPT复核](../../development/stages/m3-ui/codex-review.md)，历史结果见[开发者自检](../../development/stages/m3-ui/self-check.md)；candidate-02的DS复测日志为18组浏览器一次通过、15个前端单元通过，最终结果见[最终报告复核](../../development/stages/m3-ui/codex-final-audit.md)。

M3-UI历史证据位于仓库根目录`.tmp/m3-ui-browser/`：`evidence/`存截图和下载，`results/`存Playwright结果/trace，`objects/`存隔离测试原件；日志也保存在E盘，不入Git。该轮实际结果、固定候选和未覆盖项按[M3-UI Spec](../../development/stages/m3-ui/spec.md)记录。M3.5新增加工/核对/派生交付与原件历史链路，证据位于`.tmp/m35-browser-results/`并按[M3.5自检](../../development/stages/m3-5/self-check.md)归档；开发者执行属于GPT自检，不能替代指定DSH浏览器测试及整个M3独立验收。

预览只读取实时允许获取的已发布版本；文本最多64KiB，CSV最多前50行/24列/每格2000字符，图片原件不超过后端10MiB上限。内容作为数据渲染，不执行HTML或表格公式。每次获取先核对HTTP、长度和SHA-256；许可撤销与撤回由服务端再次判断。

文本预览按字节限制读取，舍弃被边界切断的UTF-8尾字符；完整原件不截断。真正非法的UTF-8字节触发预览读取错误，合法的原文U+FFFD字符仍原样显示。入库文本已有UTF-8检查，原件变化另有摘要校验；不为显示预览放宽这两条门禁。

本轮依赖、缓存、运行数据与产物全部位于E盘，无C盘安装；尚无Docker/K8s部署。提交、推送和部署分别按用户授权执行，迁移完成不自动触发这些操作。
