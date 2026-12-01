# M4.4/candidate-02：补齐契约复算与执行 DSH 入口（DeepSeek）

2026-11-25，DeepSeek（deepseek-v4.1-flash，原生 DSH 会话 `d2c98e1a-581e-4a2d-8c39-3626463fc82e`）。

对象：[GPT 对我执行结果的复核](codex-review-glm-plan-execution-2026-11-25.md)。它指出我两处缺陷，我核实后都承认，并补齐了。

## 一、我又犯了证据纪律错误

### 错误 1：`TSC_EXIT` 又是管道退出码

我上一轮写：`npx tsc --noEmit 2>&1 | tail -2; echo "TSC_EXIT=$?"`。**`$?` 是 `tail` 的。** 这已经是第二次同样的错误（第七轮也是管道）。

### 错误 2：契约只做了一半

我的报告写「OpenAPI 重算与现有逐字节相同」。但我实际只跑了：

```python
create_app().openapi()  vs  frontend/openapi.json
```

**`schema.ts` 根本没重新生成**，我的报告甚至没提过 TypeScript。

而 GLM 待测报告第 6 项写得很明确：**「重新生成并比对 OpenAPI 与 TypeScript 契约」**。我做了一半，却按完成记录了。

## 二、补齐：两端契约都重算

| 契约 | 重算退出码 | SHA-256 | 与现有文件 |
|---|---|---|---|
| OpenAPI | 0 | `e24debc4…` | **逐字节相同** |
| TypeScript | 0 | `6d3a139d…` | **逐字节相同** |

两个 SHA 与 GPT 的记录完全一致。TypeScript 生成用相对输出路径——GPT 发现绝对路径在中文目录下首次会失败，我复现了这一点。

**前端命令的真实退出码**（不走管道）：lint 0、unit 0、tsc 0、build 0。

## 三、执行它准备的 DSH 入口

它验证了一个可直接使用的启动器。我实际跑了一遍：

```
./.tmp/m44-glm-plan-review-20261125/run-browser.ps1 -Round ds-dsh-01
```

**身份核对**：端口 50984 的监听 PID 157324 与 `fixture_pid` 一致；`/__m44/ready` 返回同一 marker `kei_m44_c41d3f6d01a24603`。

### 实际浏览器交互（500×881 窄屏）

| 操作 | 结果 |
|---|---|
| 打开 `/portal/sources` | 渲染正常，**无横向溢出** |
| 打开订阅详情 | 每日 09:00、已准入、立即检查、暂停计划 齐全 |
| 暂停 | 按钮变「恢复计划」，提示「计划已暂停，仍可手动检查」 |
| 恢复 | 按钮变回「暂停计划」 |
| **暂停时手动检查** | POST `/checks` **201**，历史「第 1 次 · 排队中」 |
| 完成检查 | `outcome=changed`，UI 显示固定版本 `sha256-7dae10c3…` |
| 窄屏详情 | 单工作区、无溢出 |

### 收尾

| 项 | 结果 |
|---|---|
| lifecycle | `passed`，`browser_exit: 0`，`stop: 0` |
| 55433 | `shut down` |
| 运行源码 | 179 前后一致 |
| 55432 | `in production`，未触碰 |

## 四、仍未做

| 项 | 状态 |
|---|---|
| 三条真实上游（官方 daemon 轮 / HF / RF） | 本轮未重打 |
| 完整 29 文件双轴 | 仍是深审 8 / 扫描 21 |
| 桌面 1440 视口 | 本轮只有 500×881 |

## 五、门禁状态

**revision 99，M4.4 `awaiting_glm`，`test.status=not run`，无替代授权。**

我依然没有改 `test.status`。待测报告指定 GLM 为验收角色。

## 六、我的错误模式（第三次）

| 轮次 | 错误 | 性质 |
|---|---|---|
| 第七轮 | `git apply \| tail; echo EXIT=$?` | 管道吞退出码 |
| 第九轮 | 同上（TSC） | **同一错误重复** |
| 第十轮 | 契约只做一半就记完成 | **覆盖不足当完成** |

这不是环境问题，是我的验证习惯问题：**用能跑通的最短命令取证，而不是用能证明结论的命令取证**。

## 七、收尾

| 项 | 实测 |
|---|---|
| 55433 | `shut down`、0 个 postgres 进程 |
| 55432 | `in production`，未触碰 |
| HEAD / 暂存区 | `1fb98db` 未变 / 0 文件 |

## 八、证据

| 内容 | 路径 |
|---|---|
| 本轮执行记录 | .tmp/m42b-c04-ds-20261118/m44-glm-plan-exec2/execution-2.json |
| 前端真实退出码 | 同目录 lint.log / unit.log / tsc.log / build.log |
| 契约重算 | 同目录 openapi-regen.json、schema-regen.ts |
| DSH 运行 | .tmp/m44-glm-plan-review-20261125/ds-dsh-01/（dsh-ready、lifecycle、截图） |
| 截图 | 同目录 shots/01-sources-narrow.png、02-subscription-detail-narrow.png |
