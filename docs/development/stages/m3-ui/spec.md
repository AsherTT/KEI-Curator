# M3-UI：首页与 Portal 正式迁移

2026-11-12。状态：**awaiting_glm，等待独立验收**。candidate-01历史冻结信息以metadata的18:13:05为准；GPT复核后的candidate-02见[增量交接](incremental-handoff-02.md)。M1、M2已验收。M3-UI是M3.0前端迁移的独立交接节点，不表示[M3多模态加工](../m3/spec.md)已经实现或验收。

用户价值：从首页了解平台并进入已定Portal，在新布局中继续完成已有来源、资产和版本闭环；七模块入口清楚区分真实能力与建设中的业务。

## 批准依据与实现边界

- 用户已批准正式开发首页与Portal，完成后按原流程交GLM或Deepseek独立测试、审查，再由GPT复核。最新批准见[前端简报](../../../design/frontend-brief.md#最新决定2026-11-12)。
- 首页以[home-motion-proposal第二轮](../../../../design-demos/home-motion-proposal/PROPOSAL.md)为依据：资料三维分层、滚动文字渐变、四步骤联动、七模块浏览、工作台预览与收尾动效；Portal以[shadcn-official的KeiDashboard](../../../../design-demos/shadcn-official/src/KeiDashboard.tsx)的结构、比例和控件为依据，不重新选风格或模块。
- 严格使用已批准的shadcn/ui、Three.js、GSAP / ScrollTrigger；按本地shadcn skill复用已安装的new-york-v4 / Radix控件。保留React + TypeScript + Vite与既有API，不引入SSG、Next迁移、另一套动效库或账号系统。
- 首页演示数据固定且明确标为示例，不调用业务写入API或模型，不持久化演示结果；真实操作从Portal进入。统计与图表使用可核实的真实口径，无数据时展示空态，不将官方曲线或当前页样本伪装成全库统计。
- 本轮不实现PDF/OCR、XLSX、图片标注加工、持续取数、知识检索、Curator模型调用或Docker/K8s。这些仍按M3～M7推进。

## 页面与路由

| 路由 | 本轮职责 |
|---|---|
| `/` | 已批准首页与固定示例、清楚的Portal入口；文字和主操作不等待WebGL首帧 |
| `/portal` | 总览，保持已定shadcn布局；真实摘要与建设状态分清 |
| `/portal/assets` | 资产库、查询筛选分页、详情、导入、版本、预览与发布/撤回/下载 |
| `/portal/sources` | 来源、许可和批准/撤销使用；订阅业务明确建设中 |
| `/portal/acquisition` | 获取与更新入口；自动取数尚未接入，显示建设态 |
| `/portal/quality` | 真实基础质量页：按`quarantined`/`ready`/`published`统计最新版本、列出被隔离版本并可打开详情；PDF/OCR、XLSX、标注集与人工抽检等M3新增业务明确列为未接入 |
| `/portal/knowledge` | 知识与数据服务入口，显示建设态 |
| `/portal/curator` | Curator入口，显示建设态，不将预置答复当真实Agent结果 |
| `/portal/operations` | 运行保障入口；未接入的调度、监控、设置显示建设态 |

`/portal`是总览，其余七项为既定业务模块。导航、浏览器前进/后退和直接刷新须保持正确页面；未实现功能的入口不能触发假成功或隐性写入。

## 必须保留的M1/M2业务

1. **目录与版本**：名称搜索、类型/最新状态筛选、服务端分页及有效页恢复；最新版本与可交付版本分开，坏新版保留旧可用版。
2. **来源与许可**：真实登记、许可/用途及批准/撤销；来源修改刷新相关目录和版本。响应不确定时先核对结果，避免重复登记。
3. **导入**：文本、CSV、静态PNG/JPEG及现有10MiB限制、元数据与质量结果；保留已有资产和同次上传幂等键的重试逻辑，不自动发布。
4. **质量、发布与撤回**：真实基础检查逐项说明，基础完整性不冒充语义高质量；显式发布，撤回须原因且旧版不可再次发布；最终门禁以服务端实时许可和状态为准。
5. **预览与下载**：按需读取固定版本；共用实时下载门禁、字节长度、响应摘要及实际SHA-256核验，保持原文件名。保留文本64KiB与UTF-8边界、CSV展示上限、静态图片、URL释放和安全数据渲染。
6. **恢复与访问**：外部状态更新后的主动刷新、来源/版本读取重试、操作忙状态、错误/空态、键盘焦点与对话框关闭规则。沿用回环及同源保护、相对`/api`和既有代理规则；当前没有访问token、登录或公网认证，本轮不虚构这些能力。

## 验收矩阵

| 范围 | 完成条件与证据 |
|---|---|
| 设计与响应 | 1440、768、390宽度核对首页及Portal；保留批准布局，无横向溢出，七模块与示例/建设态可辨，键盘操作和焦点可用 |
| 动效与回退 | 实际检查滚动渐变及往返、阶段/流程切换、暂停、减少动态、手机交互和WebGL不可用回退；文字及入口不被模型加载阻塞 |
| 路由与隔离 | 首页↔Portal、七模块导航、前进/后退、直接访问及刷新正确；固定示例交互无业务API/模型调用或持久化副作用 |
| 真实业务回归 | 实际执行现有`frontend/tests/browser/lifecycle.spec.ts`原有9组（现为10组，末组为新增质量页）；适配新布局定位，保留来源→导入→质量→发布→真实附件下载→坏新版→撤回，以及许可、幂等恢复、分页、窄屏/键盘、错误恢复、同源保护、状态刷新和UTF-8断言 |
| 工程检查 | 前端unit、lint、类型和生产构建通过；新增路由/动效按影响补必要检查。后端未改时不盲目扩大后端测试，若契约或服务发生变动则记录并验证其影响 |
| 独立验收 | 冻结完整候选后，由未参与开发的GLM或Deepseek执行全量链路、DSH `dsh-browser-cdp`浏览器测试及本地code-review的Standards / Spec双轴审查，GPT核对原始证据后裁定 |

GPT初期实现、Deepseek接续开发侧的完成情况（2026-11-12 18:05）：前端15单元、lint、tsc与生产构建通过；浏览器**16组全部通过**（10组lifecycle（含质量页）+6组home）；12次三尺寸截图无页面横向溢出。以上为Deepseek接续开发者自检，不替代独立验收。

运行入口沿用[frontend说明](../../../../frontend/README.md)：`scripts/frontend.ps1 check`及隔离测试API/浏览器链路。测试只使用独立测试库，与后端pytest串行；不得用业务库验收。未执行记`not run`，确认环境阻塞后才记`blocked`。

## 基线、候选与交接

- 开发前基线：`E:/Codex存储/KEICurator-audits/M3-UI/baseline-20261112/manifest.json`，登记201份文件，类型为`pre-development baseline`；这是比较基线，不是本轮验收候选。
- **验收候选已冻结**：`E:/Codex存储/KEICurator-audits/M3-UI/candidate-01`，2026-11-12T18:13:05+08:00重新冻结（取代18:05首冻；后续改动仅文档与`frontend/README.md`，实现代码未变），**486文件/33,451,154字节**；manifest SHA-256 记录在 `candidate-01/metadata.json` 的 `manifest_sha256` 字段。含`git-status.txt`（46条）、`git-status-all.txt`（478条）、`diff.patch`与`diff-stat.txt`（309文件变化，+22059/−794）及`metadata.json`。486份文件与工作区逐文件SHA-256比对drift=0。上一版`candidate-01-preFrozen1805`保留备查。
- Deepseek接续自检证据（历史目录名codex-final）：`E:/Codex存储/KEICurator-audits/M3-UI/evidence/codex-final/`，47内容文件/3,260,366字节（含manifest自身共48文件），manifest SHA-256 记录在该目录 `manifest.json` 旁的同级记录中）；证据摘要以 `codex-final/manifest.json` 自身核算。
- GPT开发自检及同模型子代理核对不算跨模型独立验收；Deepseek已按用户例外完成开发者全量测试与两轴审查；GPT正在复核，新增补丁仍按角色规则交接复测。独立验收和GPT复核通过后，才继续M3.1加工与血缘；不据此标记整个M3完成。
- 所有产物、依赖、缓存与证据保存在E盘。提交、推送和合并分别等待相应授权，不因本节点完成自动执行。
