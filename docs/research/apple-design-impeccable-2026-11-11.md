# Impeccable：整体设计流程、成品与安装边界复核

核查日期：2026-11-11，北京时间约 17:40–18:00。范围：只读官方仓库、官网和源码，不安装、不运行候选脚本，不修改生产代码或设计批准记录。此文补充 [11-10 调研](frontend-design-skills-2026-11-10.md)，重点回答“能否逐步参与整体样式与布局决策，以及有没有可见成品”。本轮推荐属于判断，尚未在 KEICurator 做候选技能的实际设计对照实验。

## 结论

**Impeccable 具备替代 Huashu 担任主要设计流程的能力，并非只能修布局。** 它覆盖产品背景、需求访谈、整体视觉与结构选择、实现、真实浏览器检查、评审和设计系统记录。`shape` 有明确的问答与停止节点；`layout` 只是后续局部调整工具。它尤其值得作为“先了解我要什么、让我逐步选择”的首选候选，而不是与 Huashu 同时争当主流程。[主文件][skill]、[shape][shape]、[new-work][new-work]

**它不自带“Apple 渐变必然更好看”的保证。** 主文件要求服从用户明确指定的审美；用户可把 Apple 感的空间、柔和渐变、简约和交互质感设为约束。KEICurator 的实际工作界面属于 `Operate`：任务、信息层级、密度和状态优先，默认直接编码，而不是先用生成图片决定整个工作屏。渐变可以承担层次或品牌角色，但不应使质量、许可和版本状态难以判断。这是对本项目的适配判断。[主文件的 Modes 与 brief 优先规则][skill]、[new-work 的构建路径][new-work]

它仍有自己的审美限制：`craft-floor` 将渐变文字列为禁项，并限制纯装饰用途的玻璃与模糊；这不等于禁止渐变背景或有实际层级作用的效果。选用时应明确保留用户真正想要的参考特征，避免把“Apple 感”未经询问改成技能自己的默认审美。[craft-floor][craft-floor]

需要修正上一轮的一个潜在印象：**有问答流程，不等于在所有回退路径都永远等用户。** `shape` 最终明确停止；`new-work` 的决策页若关闭未答，再通过结构化工具重问仍无答，可按无人值守规则继续。因此采用时应明确本项目要求：“未得到本人选定方向，不按超时或无人值守默认继续”。这与技能的正常用户选择路径相容，但比其无人值守回退严格。[shape][shape]、[new-work][new-work]

## 活跃性、许可与固定版本

| 项目 | 当次核实结果 | 一手依据 |
|---|---|---|
| 仓库 | `pbakaus/impeccable`，公开、未归档 | [GitHub REST 元数据][repo-api] |
| Star | **107,867**，瞬时值，不是质量评分 | [GitHub REST 元数据][repo-api] |
| 许可 | Apache-2.0 | [LICENSE][license]、[仓库元数据][repo-api] |
| 本轮源码固定点 | `c1e0e5492fbb524f5df84d635ecfae7dc438ec45` | [固定提交][head] |
| 技能版本 / 引擎版本 | 主文件 `4.8.2` / `ENGINE_VERSION` 为 `0.1.22` | [SKILL.md][skill]、[ENGINE_VERSION][engine-version] |
| 最近实际源码维护证据 | `fead7938331bb92129e3c5ce14f600611067bd06`，2026-11-11 02:14:52 UTC（北京时间 10:14:52）；修正更新器对旧 `.codex/skills` 副本的提示，并新增测试 | [实际提交][source-commit] |

固定点的最上层提交是 CI 缓存相关合并；本报告用其之前的更新器实现与测试变化证明近期维护，没有把 `pushed_at`、空提交或同步机器人活动等同于产品源码维护。[提交列表][commits]、[实际提交][source-commit]

## 用户实际会经历什么

| 工具或阶段 | 实际流程 | 用户参与与暂停点 | 是否写实现 |
|---|---|---|---|
| `init` | 先读已有产品资料、工作流、配置和资产，仅追问影响后续判断的缺口；确认产品事实后写 `PRODUCT.md` | 新建产品记录前至少一轮真实回答或批准；每轮最多三问。已有事实不无故重问 | 不写界面；可能记录项目配置和 live 配置 |
| `shape` | 先访谈目标、使用者、主要任务，再经 `new-work` 处理未定的视觉世界与结构，形成简报 | 默认一轮，每轮两三项相关问题，等回答；必要时再问一轮。简报须明确确认或修正，随后停止 | **不写代码，不写方向 contract** |
| `new-work` | 判断是沿用、扩展还是替换视觉世界；选择方向与首屏体验，再记录方向合同、实现和检查 | 方向卡可选择、重抽、往更稳或更大胆调整；用户明确钉住的约束优先。不是永远固定三套平等候选 | 是；用户选择后进入实现流程 |
| `layout` | 先分别评估布局与机械问题，再明确任务路径、分组、密度、节奏和响应式结构，修改并验证 | 不是从零选品牌或整体审美的主访谈工具；既有世界应保留 | 是，按范围修改 |
| `critique` | 独立的设计评审与检测/浏览器证据两路汇总；报告层级、认知负担、可用性等问题并存档 | 报告后依据实际问题问优先级、意图或范围，等回答再给行动顺序；少于三项主要问题才允许说明理由跳过问题 | 评审本身不代替用户选择修复范围 |

依据：[init][init]、[shape][shape]、[new-work][new-work]、[layout][layout]、[critique][critique]。

`init` 不让用户填写 CSS 数值，也不在此阶段逼选配色或字体；产品事实与视觉决定分开记录。用户已表达的绑定风格可作为品牌约束保留。`shape` 也不要求先填一份大问卷，而是优先问会真正改变结果的少量问题。[init][init]、[shape][shape]

`new-work` 比一个轻量问答技能更重：新视觉世界通常要先形成七个有依据的候选，再运行 `concept-seed`，展示主方向、具有竞争力的挑战方向、必要时的自荐方向，以及一直保留的常规路线出口。完整卡数由比较结论决定；不能把它描述成 Huashu 式“固定三套完整版”。用户若把**视觉世界和首屏体验两者都完整钉定**，有官方的跳过抽选例外；仅说“Apple 感、渐变、科技、简约”通常还留有结构与体验空白。[new-work][new-work]

`critique` 的源码另写有 Codex 子代理确认门，这是该技能自身的流程规定，不能据此断言 Codex 平台一律要求额外询问；实际使用仍服从当前会话的高层指令与已有授权。其内部评审也不能冒充本项目规定的 GLM/Deepseek 独立阶段验收。[critique][critique]

## 官方可见成品与证据强度

以下页面和图片来自官方站点或 README，可用于看风格与完成度。**官方展示、作者制作说明和独立可重复效果验证是不同证据。** 本轮证实了展示与来源说明，未重跑其提示、模型或生成过程。

| 样例 | 可直接查看的成品 | 官方原图 | 能证明什么与不能证明什么 |
|---|---|---|---|
| **Neo Mirai**：未来感会议网站 | [工作网站](https://impeccable.style/neo-mirai/)、[制作案例](https://impeccable.style/cases/neo-mirai/) | [成品首屏](https://impeccable.style/assets/cases/neo-mirai/live-fold.webp)、[成品整页](https://impeccable.style/assets/cases/neo-mirai/live-page.png)、[页面稿](https://impeccable.style/assets/openai_image_2_hifi.jpg)、[品牌稿](https://impeccable.style/assets/openai_image_2_brand.jpg) | 官方明确为虚构会议；先用 GPT Image 2 生成页面稿和品牌图，再用 Impeccable 做响应式页面及浏览器调整。证明存在可用网页及完整制作案例，**不证明一条提示无人干预自动完成** |
| **Stratum**：科技基础设施页面 | [Gallery 展示页](https://impeccable.style/gallery/view/3bf3409d33dab1b1/)、[真实页面](https://impeccable.style/gallery/examples/3bf3409d33dab1b1/index.html) | [原截图](https://impeccable.style/gallery/assets/3bf3409d33dab1b1.webp) | 官方 Gallery 元数据标为 skill-on、Opus 5.5、允许图像生成；是官方过程归属声明，并非独立因果实验 |
| **Stratum**：浅色简约科技候选 | [Gallery 展示页](https://impeccable.style/gallery/view/12383c9fd1f15e94/) | [原截图](https://impeccable.style/gallery/assets/12383c9fd1f15e94.webp) | 官方元数据为 skill-on、GPT-6 Astra；源码使用浅灰白、蓝色、系统 sans，无 CSS 渐变。更值得先看，但不能仅据配色断言为 Apple 风 |
| **Slipstream**：交易界面 | [Gallery 展示页](https://impeccable.style/gallery/view/b5850eeea1c2e703/)、[真实页面](https://impeccable.style/gallery/examples/b5850eeea1c2e703/index.html) | [原截图](https://impeccable.style/gallery/assets/b5850eeea1c2e703.webp) | 与 Stratum 相同，存在实际页面；不能据单张截图证明所有功能和业务语义成立 |
| **旅馆 before / after** | [固定版本 README][readme]、[Gallery](https://impeccable.style/gallery/) | [without](https://raw.githubusercontent.com/pbakaus/impeccable/c1e0e5492fbb524f5df84d635ecfae7dc438ec45/docs/images/readme-without.webp)、[with](https://raw.githubusercontent.com/pbakaus/impeccable/c1e0e5492fbb524f5df84d635ecfae7dc438ec45/docs/images/readme-with.webp) | README 声明相同模型、相同 brief，差别为是否使用 Impeccable；这是作者的受控对照声明，不是本轮独立复现 |

Neo Mirai 的官方说明还列出了响应式布局、导航、轮播、hover 状态和素材处理。它最有助于判断“从方向到真实页面能不能做完”。深色 Stratum 的源码更偏黑底荧光绿、洋红与等宽字体，Slipstream 更偏深色交易界面，不能把科技题材直接标作 Apple 柔和渐变风。它们都不能证明“KEICurator 的 Apple 感后台已验证”。[官方案例](https://impeccable.style/cases/neo-mirai/)、[官方 Gallery](https://impeccable.style/gallery/)

Gallery 将作品称为 first-pass results；其直接编码样例仍可能经历方向选择、技术修复与恢复运行，设计稿优先样例也含筛选、审阅和反馈。将“first-pass”转述为“零人工、一键生成”会夸大证据。上述图库事实由同任务只读代理核查官方 HTML、样例源码和 HTTP 可达性；本报告未亲自截图做视觉判断，最终外观应以打开原图/页面为准。[官方 Gallery](https://impeccable.style/gallery/)、[官方流程说明](https://impeccable.style/designing/)

没有把第三方索引的 `apple-design` 条目认作当前官方独立技能。对上述固定 SHA 的完整递归树检索，`.agents/skills/` 下只有 `impeccable/SKILL.md`，无 `apple-design` 路径。若索引仍显示 `pbakaus/impeccable/apple-design`，需查其历史或映射，当前不能给出该路径的可安装保证。[固定版本目录树][tree]

## Codex 项目级安装到底覆盖哪些文件

准确的**仓库内可安装路径**是：

```text
仓库：pbakaus/impeccable
ref：c1e0e5492fbb524f5df84d635ecfae7dc438ec45
path：.agents/skills/impeccable
项目目标：E:\Codex存储\KEICurator\.agents\skills\impeccable
```

这是一个聚合技能。`shape`、`layout`、`critique` 等是其 `reference/` 下的流程文件，不是分别安装名为 shape 或 layout 的技能。[固定目录][skill-dir]、[主文件路由][skill]

整目录包含 `SKILL.md`、`reference/`、`scripts/`，以及 `agents/openai.yaml` 和四个 `impeccable_*.toml` 代理定义。单独复制一个 `SKILL.md` 会丢失实际流程和运行资源。本轮未测试当前 Codex 对内嵌代理定义的加载结果，不把“文件存在”当作“本机代理已经可调用”。[固定版本目录树][tree]

官方安装器可指定 `--providers=codex --scope=project`。其 Codex provider 映射到 `.agents`；复制技能，并尝试把对应平台引擎下载到技能内部 `scripts/bin/windows-x64/impeccable.exe`。若选择安装设计 hook，还会写入/合并项目 `.codex/hooks.json`，并按实际安装位置重写调用路径。源码没有为 Codex 额外复制 `.codex/agents` 或在此流程写 `.codex/config.toml`；Codex 的代理定义已经位于技能目录内。[provider 映射][providers]、[安装主流程][install-flow]、[代理复制规则][bundle]、[hook 映射][hooks]、[引擎安装][engine-install]

因此，GitHub 定点复制 `.agents/skills/impeccable` 与运行官方安装器不是完全相同的操作：前者能带上内嵌参考、代理文件和 launcher，但不会自动合并项目 hook，也不会预装 Git 忽略的引擎二进制；第一次调用 launcher 仍可能下载引擎。不要直接照抄仓库原始 `.codex/hooks.json`，它是安装器会重写的模板。[安装主流程][install-flow]、[hook 映射][hooks]、[Windows launcher][launcher]

安装、引擎、后续运行数据是三层不同写入范围。README 推荐的 `npx` 还有 npm 自身的缓存范围，不应为了方便默认写到 C 盘。本轮不执行这些操作，也不把安装步骤等同于用户已批准方向。[README 安装说明][readme]

## E 盘约束：HOME 并不是一个开关全覆盖

| 配置或位置 | 源码确认的范围 | 对本项目的含义 |
|---|---|---|
| `IMPECCABLE_BIN` | launcher 优先调用指定的既有引擎；该覆盖值被信任 | 可明确指向 E 盘二进制；不能由此推断引擎内部运行数据也全在 E 盘 |
| `IMPECCABLE_HOME` | launcher 的版本化下载缓存，默认 `%USERPROFILE%\.impeccable\bin\<version>\impeccable.exe` | 可移到 E 盘，**但不是全部运行时的统一 home** |
| `TEMP` / `TMP` | Windows launcher 的探测/哈希临时文件使用 `%TEMP%`；安装器临时目录也取 Windows TEMP/TMP | 需在执行该工具的进程中指向 E 盘 |
| Windows `USERPROFILE` | Rust `homedir` 直接以它为 home；遥测用户配置使用 `<home>/.impeccable/config.json` | 单设 IMPECCABLE_HOME 不会重定向此配置 |
| seed salt | 默认先在 `<home>/.impeccable/seed-salt`，失败才尝试项目 `.impeccable/questions/seed-salt`；可用 `IMPECCABLE_SEED_SALT` 覆盖 | 默认可能写 C 盘，不能靠“技能装在 E 盘”消除 |
| 项目工作数据 | `PRODUCT.md`、`DESIGN.md`、项目 `.impeccable/` 下的配置、surface briefs、mocks、questions、review 等 | 工作目录保持本项目时位于 E 盘；官方区分可提交上下文和会自动忽略的运行目录 |

依据：[Windows launcher][launcher]、[临时目录][temp-util]、[Windows homedir][home-util]、[遥测配置][telemetry]、[seed salt][seed]、[init 记录规则][init]。

**判断：可以规划成 E 盘运行，但目前不能宣称只设 IMPECCABLE_HOME 就完全合规。** 如果后续安装，需先固定二进制与 SHA，再对工具子进程的 home、临时目录、npm 缓存、浏览器数据目录和实际写入做一次验证。进程级 `USERPROFILE` 重定向是可研究的方案，不要修改整个 Windows 用户资料目录；它还可能影响子进程的认证发现，因此不应盲目与 live 的外部 CLI 回退合用。本轮没有做这种运行验证。

## 隐私、远程请求与 live 回退

1. **检测器在本地运行。** 官方隐私说明称项目文件和检查结果不上传到 Impeccable；当前编码代理仍可能把所需代码、截图和提示发送给其模型提供方。这两个处理方不能混为一谈。[官方隐私政策](https://impeccable.style/privacy/)
2. **方向抽选默认会请求官方 API。** `concept-seed` 优先使用可配置的本地目录 `IMPECCABLE_CATALOG_DIR`；无可用本地目录时请求 `https://impeccable.style/api/roll`。参数为随机 key、轮次、scope 与可选 mode/grain/platform，不包含项目名、路径、提示或简报。预览图可能另从官方图片地址加载；请求失败时源码有降级手牌，而非要求联网才可继续。[concept-seed][concept-seed]
3. **选择遥测默认开启，可关闭。** `IMPECCABLE_NO_TELEMETRY=1`、`DO_NOT_TRACK=1` 或项目 `.impeccable/config.json` 的 `"telemetry": false` 可关闭；`telemetry off` 命令本身写的是用户 home 配置。开启时上报选择类型、位置、catalog ID、轮次、模式、池版本与客户端版本等，不发送本项目自拟方向的名称/描述。关闭后不发选择报告；roll 仍发送，但加 `X-Impeccable-Telemetry: off` 请求服务器不记录。**关闭遥测不等于关闭所有网络请求。** 客户端行为由源码核实，服务器保留承诺来自官方政策，未做独立审计。[telemetry 源码][telemetry]、[concept-seed][concept-seed]、[官方隐私政策](https://impeccable.style/privacy/)
4. **版本检查可另行关闭。** 官方说明版本检查通常至多每天一次，访问 `/api/version`；`IMPECCABLE_NO_UPDATE_CHECK=1` 可禁用。软件安装和更新另有 GitHub/npm 下载请求。[官方隐私政策](https://impeccable.style/privacy/)
5. **生成图片不是无条件本地能力。** 原生图片工具按所属提供方处理；命令行 `generate-image` 使用 `OPENAI_API_KEY`，将提示和引用图片发往 OpenAI，默认基础地址为 `https://api.openai.com/v1`，可受 `OPENAI_BASE_URL` 影响，可能产生该 key 的费用。不应为完成后台设计自动寻找或读取用户密钥。[图片生成源码][image-gen]、[官方隐私政策](https://impeccable.style/privacy/)
6. **live 的 Apply 默认有外部 CLI 回退。** 最近一分钟内有聊天代理轮询时走聊天；否则自动模式可运行 PATH 中可用且已认证的 Codex/Claude。源码中的 Codex 参数含 `--dangerously-bypass-approvals-and-sandbox`，Claude 含 `--permission-mode bypassPermissions`；提示带有待改文案、元素 HTML/邻近文本、页面 URL 和候选源码路径，并继承环境。此行为会真实改源文件，还可能运行项目自带的 `impeccable:manual-edit-validate`。应在启动 live 的环境设 `IMPECCABLE_LIVE_COPY_AGENT=chat` 仅走当前聊天，或 `off` 关闭 Apply；服务器启动后才设置不能替代启动环境。[README][readme]、[live 路由][live-server]、[外部代理参数][copy-agent]

对本项目的建议是先使用 `init → shape → 用户选方向`，不为了逐步参与设计而开启 live。方向决策页和逐步问答已经能提供参与入口；live 是对运行页面做局部迭代的附加能力。[shape][shape]、[new-work][new-work]、[README][readme]

## 建议的 KEICurator 使用顺序（尚未执行）

1. 从现有项目资料复用已确认的业务事实，只补齐影响设计的缺口；不要让用户重新回答已经记录的产品问题。
2. 用 `shape` 先确认最主要的操作场景、信息密度与需要看清的状态；每轮两三问，等用户答复。
3. 将“Apple 感渐变、先锋科技、简约”转为可比较的页面决策：明暗使用环境、品牌色覆盖范围、资料队列与详情的结构、渐变出现的位置、核心交互的反馈；不让用户填写 CSS 参数。
4. 在同一份真实样例内容上展示视觉与首屏结构，让用户明确选择。若使用官方 `new-work` 的抽选卡，先解释其重抽和常规路线出口；未选定便停止。
5. 选定后按 `Operate` 直接构建可操作页面，用真实浏览器核对桌面、手机、键盘、长内容与异常状态，再用 `critique` 的具体发现决定后续微调。

这是建议的项目调用方法，不是技能保证的最终画面。替换主流程还需让项目约定与当前使用方式一致；本轮没有改动 Huashu 约定、生产代码、阶段验收规则或设计批准记录。

## 固定来源索引

源码链接全部固定到本轮审计 SHA；官网实例和瞬时 GitHub 元数据会继续变化。

[repo-api]: https://api.github.com/repos/pbakaus/impeccable
[commits]: https://api.github.com/repos/pbakaus/impeccable/commits?per_page=8
[head]: https://github.com/pbakaus/impeccable/commit/c1e0e5492fbb524f5df84d635ecfae7dc438ec45
[source-commit]: https://github.com/pbakaus/impeccable/commit/fead7938331bb92129e3c5ce14f600611067bd06
[tree]: https://api.github.com/repos/pbakaus/impeccable/git/trees/c1e0e5492fbb524f5df84d635ecfae7dc438ec45?recursive=1
[license]: https://github.com/pbakaus/impeccable/blob/c1e0e5492fbb524f5df84d635ecfae7dc438ec45/LICENSE
[engine-version]: https://github.com/pbakaus/impeccable/blob/c1e0e5492fbb524f5df84d635ecfae7dc438ec45/ENGINE_VERSION
[skill-dir]: https://github.com/pbakaus/impeccable/tree/c1e0e5492fbb524f5df84d635ecfae7dc438ec45/.agents/skills/impeccable
[skill]: https://github.com/pbakaus/impeccable/blob/c1e0e5492fbb524f5df84d635ecfae7dc438ec45/.agents/skills/impeccable/SKILL.md
[shape]: https://github.com/pbakaus/impeccable/blob/c1e0e5492fbb524f5df84d635ecfae7dc438ec45/.agents/skills/impeccable/reference/shape.md
[init]: https://github.com/pbakaus/impeccable/blob/c1e0e5492fbb524f5df84d635ecfae7dc438ec45/.agents/skills/impeccable/reference/init.md
[new-work]: https://github.com/pbakaus/impeccable/blob/c1e0e5492fbb524f5df84d635ecfae7dc438ec45/.agents/skills/impeccable/reference/new-work.md
[layout]: https://github.com/pbakaus/impeccable/blob/c1e0e5492fbb524f5df84d635ecfae7dc438ec45/.agents/skills/impeccable/reference/layout.md
[critique]: https://github.com/pbakaus/impeccable/blob/c1e0e5492fbb524f5df84d635ecfae7dc438ec45/.agents/skills/impeccable/reference/critique.md
[craft-floor]: https://github.com/pbakaus/impeccable/blob/c1e0e5492fbb524f5df84d635ecfae7dc438ec45/skill/reference/craft-floor.md
[readme]: https://github.com/pbakaus/impeccable/blob/c1e0e5492fbb524f5df84d635ecfae7dc438ec45/README.md
[providers]: https://github.com/pbakaus/impeccable/blob/c1e0e5492fbb524f5df84d635ecfae7dc438ec45/crates/skills/src/providers.rs
[install-flow]: https://github.com/pbakaus/impeccable/blob/c1e0e5492fbb524f5df84d635ecfae7dc438ec45/crates/skills/src/commands.rs
[bundle]: https://github.com/pbakaus/impeccable/blob/c1e0e5492fbb524f5df84d635ecfae7dc438ec45/crates/skills/src/bundle.rs
[hooks]: https://github.com/pbakaus/impeccable/blob/c1e0e5492fbb524f5df84d635ecfae7dc438ec45/crates/skills/src/hook_manifest.rs
[engine-install]: https://github.com/pbakaus/impeccable/blob/c1e0e5492fbb524f5df84d635ecfae7dc438ec45/crates/skills/src/engine_binary.rs
[launcher]: https://github.com/pbakaus/impeccable/blob/c1e0e5492fbb524f5df84d635ecfae7dc438ec45/.agents/skills/impeccable/scripts/impeccable.cmd
[temp-util]: https://github.com/pbakaus/impeccable/blob/c1e0e5492fbb524f5df84d635ecfae7dc438ec45/crates/skills/src/util.rs
[home-util]: https://github.com/pbakaus/impeccable/blob/c1e0e5492fbb524f5df84d635ecfae7dc438ec45/crates/context/src/util.rs
[seed]: https://github.com/pbakaus/impeccable/blob/c1e0e5492fbb524f5df84d635ecfae7dc438ec45/crates/common/src/seed.rs
[telemetry]: https://github.com/pbakaus/impeccable/blob/c1e0e5492fbb524f5df84d635ecfae7dc438ec45/crates/context/src/telemetry.rs
[concept-seed]: https://github.com/pbakaus/impeccable/blob/c1e0e5492fbb524f5df84d635ecfae7dc438ec45/crates/context/src/concept_seed.rs
[image-gen]: https://github.com/pbakaus/impeccable/blob/c1e0e5492fbb524f5df84d635ecfae7dc438ec45/crates/context/src/generate_image.rs
[live-server]: https://github.com/pbakaus/impeccable/blob/c1e0e5492fbb524f5df84d635ecfae7dc438ec45/crates/live/src/live_server.rs
[copy-agent]: https://github.com/pbakaus/impeccable/blob/c1e0e5492fbb524f5df84d635ecfae7dc438ec45/crates/live/src/copy_edit_agent.rs
