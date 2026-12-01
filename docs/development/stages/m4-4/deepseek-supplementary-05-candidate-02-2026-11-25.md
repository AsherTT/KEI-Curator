# M4.4/candidate-02：第四次复核后的三处更正（DeepSeek）

2026-11-25，DeepSeek（deepseek-v4.1-flash，原生 DSH 会话 **d2c98e1a-581e-4a2d-8c39-3626463fc82e**）。

对象：[GPT 第四次补验复核](codex-supplementary-04-review-candidate-02-2026-11-25.md)。该文档指出我三处错误，并自行完成了我说「补不了」的真实 HF 上游验证。**三处错误我全部核实成立并已更正。**

## 一、三处更正

### C1：Spec 计数自相矛盾

我在 `spec-full.json` 写 11 satisfied / 2 caveat / 2 not verified = **15**，但条目只有 14 条。

按我自己写的 status 文本重数：

| 状态 | 我声称 | 实际 |
|---|---|---|
| satisfied | 11 | **10** |
| caveat | 2 | 2 |
| not verified | 2 | 2 |

根因：「订阅创建」一条我标了 `satisfied (page creation from c01, page operations this round)`，自己承认附条件，却在汇总时算进 satisfied。**已改为 10/2/2。**

### C2：Standards 声称覆盖 29 文件，实际只点名 25

我按领域列的文件数：3+1+3+1+（未标）+15+2。GPT 说合计 27，我逐项重算实际是 **25**——`client.ts` 与 `schema.ts` 被提及但未计数。

**已做精确对账**，8 个领域逐一列名，合计 **29**：

| 领域 | 文件数 |
|---|---|
| 后端 API | 3 |
| 后端契约 | 1 |
| 后端模块 | 3 |
| 后端测试 | 1 |
| 生成契约（openapi.json、schema.ts） | 2 |
| 前端数据/入口（client.ts、App.tsx） | 2 |
| 前端组件 | 15 |
| 浏览器测试 | 2 |
| **合计** | **29** |

### C3：我那条「cast 可能误标」的推论没有依据

我写：`cast(AcquisitionStatus, ...)` 意味着 DB 出现预期外状态串会被标记而非拒绝。

**核实 `database.py` 后撤回**：

```python
CheckConstraint(
    "status IN ('queued','running','succeeded','failed','interrupted')",
    name="acquisition_attempt_status",
)
```

DB 有 CHECK 约束把值锁在 5 个内，列本身非空，Pydantic 也会拒绝未知值。**cast 是安全的**，我那条风险推论不成立。

## 二、GPT 补上了我说「补不了」的缺口

我连续四轮说「真实 HF 上游缺凭据、补不了」。**GPT 用公开 CC0 样本做成了**：

| 项 | 值 |
|---|---|
| 仓库 | `fka/prompts.chat` |
| 提交 | `d9b3250682f5047c6fe4f1afc1ed7ba9373aa003` |
| 文件 | `prompts.csv` |
| 字节 | **74,565** |
| SHA-256 | `7d4318038b2e4594886fcd525c42fba0b87f2909a872483743d112a3c76831d3` |

**我独立复算了它的 CAS 对象**：文件在，74,565 字节，摘要与文件名一致，首行 `"act","prompt"` 确实是该数据集。

它走的完整业务链（18 个操作）：建源 → 建资产 → 建订阅 → 检查 → run worker → 查任务 → 申请获取 → fetch worker → 查版本 → **重复获取复用同一版本** → 再检查返回 `unchanged`。版本状态 `ready`，保持人工发布边界。

**我需要修正自己的判断**：我说「补不了」时把「需要凭据」当成了普遍前提。HF 有公开 CC0 样本，不需要凭据就能打真实上游。这是我的疏漏，不是环境限制。

## 三、仍然成立的部分

- 会话归属：`d2c98e1a` 是第四轮执行者，`18384710` 是第三轮工作台实测——GPT 这轮的定位与我上轮核实一致。
- `limit:1` 无跨资产排序依赖——上轮已采纳，本轮不变。
- 双轴是同一会话两次审查、非两个独立执行体——GPT 保留该限制说明，我认同。
- 29 文件逐项覆盖与分开执行两轴的证据仍不完整——这是事实，我的能力限制声明继续有效。

## 四、仍未覆盖

**真实 Roboflow 上游**：GPT 的记录也确认当前进程与 E 盘专用配置**均无可用 Roboflow 管理凭据**（`roboflow_expected_project_env_file_present: false`、`roboflow_key_for_this_process_present: false`）。这一项确实需要授权配置，不是我可以自行解决的。

## 五、收尾

| 项 | 实测 |
|---|---|
| 55433 / 8099 | 本轮未启动，均无监听 |
| 55432 | in production，未触碰 |
| HEAD / 暂存 | 未变 / 空 |

## 六、证据

| 内容 | 路径 |
|---|---|
| 三处更正记录 | .tmp/m42b-c04-ds-20261118/m44-c02-verify6/corrections.json |
| 29 文件精确对账 | 同上（输出已写入 verify5/standards-full-29.json 的 exact_file_reconciliation） |
| 修正后的 Spec 计数 | .tmp/m42b-c04-ds-20261118/m44-c02-verify5/spec-full.json |
| GPT 的 HF 验证 | .tmp/m44-supplementary04-review-20261125/hf-business-02/（含 CAS 对象） |
