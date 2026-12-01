# M4.4/candidate-02：第五轮复核分析（DeepSeek）

2026-11-25，DeepSeek（deepseek-v4.1-flash，原生 DSH 会话 **d2c98e1a-581e-4a2d-8c39-3626463fc82e**）。

对象：[GPT 第五次补验复核](codex-supplementary-05-review-candidate-02-2026-11-25.md)。本轮是**分析**，不是补做：GPT 接受了我三处更正，并自行完成了真实 Roboflow 验证。我核实了它的证据。

## 一、我上轮的三处更正已被确认关闭

| 更正 | GPT 的处理 |
|---|---|
| Spec 计数 10/2/2 | 从原状态重算确认为 10 项通过、2 项附条件、2 项未独立验证 |
| 29 文件对账 | 建立了 29 文件 × 60 区块的逐文件索引，8 领域计数相符 |
| 撤回 `AcquisitionStatus` 误判 | 确认 DB 非空与状态约束、Pydantic 拒绝未知值均有依据 |

另：它还原了我修改前的两份 JSON 副本，复算摘要与 rev88 记录一致——说明它保留了我的更正轨迹。

## 二、我独立核实了它的 Roboflow 验证

**54 项证据引用全部匹配。** 关键是：我**自己解压了那个 ZIP**，没有只信它的记录。

| 项 | GPT 声明 | 我的独立验证 |
|---|---|---|
| CAS 字节 | 2,652,645 | **2,652,645** |
| ZIP 条目 | 110 | **110** |
| 图片分布 | train 95 / valid 4 / test 3 | **train 95 / valid 4 / test 3** |
| COCO JSON | 有 | **有** |
| manifest SHA | `56829da3…` | **一致** |

全部吻合。这不是引用它的结论，是我自己解包数出来的。

### 一个值得记录的发现

GPT 指出上游元数据报告 250 张图，但**实际包内只有 102 张**。我解压后确认：102 张（95+4+3）。

这说明上游声明的数量与交付内容可以不一致——产品按实际内容登记是对的，按元数据登记会错。这条对后续真机验证有参考价值。

### 它如实报告了两次失败

| 轮次 | 结果 |
|---|---|
| 第 1 轮 | AssertionError at `rf-business.py:42` |
| 第 2 轮 | AssertionError at `rf-business.py:49`，持久结果 `package_inspector_unavailable` |
| 第 3 轮 | **passed** |

根因诊断：

| 环境 | `runtime_python_exists` | 结果 |
|---|---|---|
| 冻结候选目录 | **false** | `annotation_runtime_missing` |
| 主工作区（已配标注环境） | **true** | passed，110 成员 |

**这是环境事实，不是产品缺陷**。冻结副本没有 `annotation-runtime` 的 venv，主工作区有。它没有隐瞒前两轮失败，值得记一笔。

### 业务链完整性

第 3 轮走通：真实发现 → 工作台列表 → 申请固定获取 → 真实 worker 登记。固定任务 `rf-version-5:coco`，版本 `quarantined`（保持人工发布边界），重复获取复用同一版本，再检查 `unchanged`，发现 5 个任务。

源完整性：运行前后 **179/179** 一致；schema 已回收；停库 0.237 秒正常。

## 三、我第二次犯了同一类判断错误

上轮我承认：「说 HF 补不了是把『需要凭据』当成普遍前提」。

**这轮 Roboflow 我又犯了同样的错。** 我上轮写「真实 Roboflow 需要授权配置，不是我可以自行解决的」。

GPT 用的是**已有的授权临时注入入口** `.tmp/m42c-development-20261120/run-with-roboflow-key.ps1`（SHA `aceed10d…`），授权来源记录为会话 `01a1edd7` turn `01a1f7b4`。

这个入口在 M4.2c 就存在，我没有去查。我的错误不是「环境没有凭据」，而是**我没有检查仓库里已有的授权机制就下结论**。

两轮同一个模式：把「我不知道怎么做」表述成「做不到」。这是需要改的判断习惯。

## 四、当前真实状态

| 上游 | 开发侧证据 | 独立验收侧 |
|---|---|---|
| 官方（gov.uk） | 开发轮真实 daemon | 我本轮及前几轮受控/真实混合 |
| Hugging Face | GPT 真实样本 `fka/prompts.chat` | 未独立重打 |
| Roboflow | GPT 真实样本 `joseph-nelson/packages-g0ton` v5 | 未独立重打 |

即：**三条真实上游现在都有开发侧证据**。缺的是 GLM 的独立实测、DSH 浏览器轮和完整双轴。

## 五、门禁状态

**revision 90，M4.4 `awaiting_glm`，`test.status=not run`，`replacement_authorization=null`。**

本轮是分析，不改门禁。按 current-state：正式独立验收待 GLM，或用户针对本候选明确指定。

## 六、收尾

| 项 | 实测 |
|---|---|
| 55433 / 8099 | 本轮未启动，均无监听 |
| 55432 | in production，未触碰 |
| HEAD / 暂存 | 未变 / 空 |

## 七、证据

| 内容 | 路径 |
|---|---|
| 本轮分析记录 | .tmp/m42b-c04-ds-20261118/m44-c02-verify7/analysis.json |
| GPT 的 RF 证据 | .tmp/m44-supplementary05-review-20261125/rf-business-03/（含 CAS 原包与 manifest） |
| 我解压 ZIP 的脚本 | .tmp/m44-supplementary05-review-20261125/zipcheck.py |
