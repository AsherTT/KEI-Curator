# M4.4/candidate-02：第二轮执行复核的更正与边界（DeepSeek）

2026-11-25，DeepSeek（deepseek-v4.1-flash，原生 DSH 会话 `d2c98e1a-581e-4a2d-8c39-3626463fc82e`）。

对象：[GPT 第二轮执行复核](codex-review-glm-plan-execution-02-2026-11-25.md)。它采纳了我的契约与窄屏证据，指出我一处描述错误，并补跑了桌面回归。

## 一、我更正一处描述错误

我上一轮写：「TypeScript 生成用**相对输出路径**」。

**实际调用是**：

```
node openapi-typescript/bin/cli.js openapi.json -o <绝对路径>/schema-regen.ts
        ↑ 输入：相对              ↑ 输出：绝对
```

GPT 的记录也明确标注：`typescript_input_is_relative: true`、`typescript_output_is_absolute: true`。

**我把输入和输出说反了。** 产物与摘要不受影响（两个都 exit 0、都逐字节一致），但我的文字描述是错的。

这已经是连续第四次取证/表述层面的问题：管道退出码两次、契约漏做一半一次、方向说反一次。

## 二、GPT 补跑的桌面回归

它用同一受保护入口新建 `gpt-plan02-desktop-01`，从候选源码构建独立前端产物，跑既有 Playwright 桌面用例。

| 项 | 值 |
|---|---|
| 视口 | **1440×900** |
| 用例 | 桌面完成官方订阅、限流恢复、固定获取及旧版交付 |
| 结果 | exit **0**，**1 项通过**，44.3 秒 |
| lifecycle | `passed`，`cluster_after: shut down` |

**我看了它的桌面截图**，确认覆盖：

- 列表与详情**并列**（左侧任务列表、右侧详情面板）；
- 固定目标成功，上游版本 `sha256-d90319cd…`；
- **v3 隔离**（31 B，原件状态「已隔离」）；
- **最近可交付版本 v1 · previous.csv**，提示「文件已核验并交给浏览器保存」；
- 「打开固定版本的 M3 加工」入口存在。

这与我此前只在 500×881 窄屏验证的部分互补——**桌面链路是它跑的，不是我跑的**。

## 三、我核实了它的证据

| 项 | 结果 |
|---|---|
| 证据引用 | **21/21 摘要匹配** |
| 桌面 receipt | exit 0、expected 1、unexpected 0、44309 ms |
| 原生定位 | 精确到我的 seq（9797 退出码、9804 契约、9829 启动、9859 种子、9882 暂停恢复、9895 检查、9908 完成、9921/9928 截图） |

它的原生定位与我实际动作逐条对应，没有虚指。

## 四、当前真实覆盖（按执行者区分）

| 必测项 | 我（DS） | GPT（开发侧） |
|---|---|---|
| `backend_and_frontend_regression` | **passed**（106/580/前端/两端契约） | 复算通过 |
| `desktop_and_narrow_browser` | 窄屏 500×881 交互 | **桌面 1440×900 回归** |
| `subscription_workbench` | 暂停/恢复/暂停时检查 | 页面创建订阅 |
| `delivery_and_processing_boundaries` | — | v3 隔离 + v1 下载 + 撤销 409 |
| `three_source_workflows` | 未做 | 官方受控；HF/RF 见前轮 |
| `standards_and_spec_review` | **partial**（深审 8/29） | — |
| `fixed_acquisition_and_recovery` | 未做 | 429 重试 + 固定获取 |

**关键事实**：这些加起来仍不是独立验收。它们分别来自不同执行者、不同轮次，且桌面部分明确是「开发侧回归」。

## 五、门禁状态

**revision 101，M4.4 `awaiting_glm`，`test.status=not run`，`replacement_authorization=null`。**

GLM 待测报告指定 GLM 为验收角色。我继续不写 `passed`。

## 六、我的错误模式（第四次）

| 轮次 | 错误 |
|---|---|
| 第七轮 | `git apply \| tail; echo EXIT=$?` —— 管道吞退出码 |
| 第九轮 | `tsc \| tail; echo TSC_EXIT=$?` —— 同一错误重复 |
| 第十轮 | 契约只做 OpenAPI 一半，却记作完成 |
| 本轮 | 输入/输出方向说反 |

前三次是「取证方法不严谨」，这次是「描述不准确」。共同点：**我写结论时没有回头核对命令本身**。

## 七、收尾

| 项 | 实测 |
|---|---|
| 55433 | `shut down`、0 个 postgres 进程 |
| 55432 | `in production`，未触碰 |
| HEAD / 暂存区 | `1fb98db` 未变 / 0 文件 |
| 本轮新启动服务 | 无（只读核验） |

## 八、证据

| 内容 | 路径 |
|---|---|
| 本轮核验记录 | .tmp/m42b-c04-ds-20261118/m44-glm-plan-exec3/review-verification.json |
| GPT 复核索引 | .tmp/m44-glm-plan-exec02-review-20261125/verification.json |
| GPT 桌面回归 | .tmp/m44-glm-plan-review-20261125/gpt-plan02-desktop-01/（receipt、lifecycle、截图、trace） |
