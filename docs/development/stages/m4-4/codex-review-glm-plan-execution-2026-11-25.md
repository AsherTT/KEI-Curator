# M4.4 候选 02 待测计划执行复核

2026-11-25，GPT Codex。核对 DeepSeek 实际执行范围，补齐前端契约与命令退出码，并完成 DSH 测试入口的开发侧启停验证。当前候选仍等待 GLM 正式独立验收。[DeepSeek 原报告](deepseek-execution-of-glm-plan-2026-11-25.md) · [GLM 待测报告](glm-test-report-candidate-02-2026-11-25.md)

## 原报告裁定

- 实际执行者为原生 DSH 会话 `d2c98e1a-581e-4a2d-8c39-3626463fc82e` 第 30 轮的 `deepseek-v4.1-flash`。序号 9622 发起受保护的回归，9664 核对结果，9671 执行前端，9683 写技术矩阵。本轮用户指向 GLM 待测报告，当前任务仍由 GLM 承担正式验收。
- 采纳已核实的后端回归。迁移往返退出 0，定向 106 项、全量 580 项均无失败、错误或跳过。Ruff、格式、mypy、ORM 与 pytest 的实际命令退出均为 0，各轮记录的源码摘要前后一致。55433 正常停回离线，历时 29.969 秒。
- 前端输出包含 lint、15 项单测和 OpenAPI 一致记录。部分命令经 `tail` 输出，原报告的 `TSC_EXIT` 取自管道末端。原生轮次中未见 TypeScript 契约重新生成。GPT 补跑 lint、单测及包含 `tsc --noEmit` 的构建并直接记录退出码，均为 0。重新生成的 OpenAPI 和 TypeScript 与固定版本逐字节一致。在 E 盘中文路径的输出目录以相对文件名执行 TypeScript 生成，避开首次绝对路径输入遇到的解析失败。
- 双轴记录仍是部分覆盖。输入差异为 29 文件、60 区块，报告实质判断覆盖 8 个文件，其余 21 个为模式扫描。两次审查来自同一会话。订阅、真实三来源、固定获取与恢复、交付与加工、桌面与窄屏这五项在本轮均为 `not run`。本轮没有 DSH 浏览器调用记录。[角色与验收规则](../../../collaboration/roles-and-workflow.md)

## 直接启动 DSH 待测入口

工作目录为项目根。用新轮名执行 E 盘的待测夹具入口。已复用原有测试实例归属、租约、Windows 进程组与正常停库逻辑。

```powershell
& ./.tmp/m44-glm-plan-review-20261125/run-browser.ps1 -Round glm-c02-dsh-01
```

1. 启动命令保持运行。读取该轮目录的 `dsh-ready.json`，核对回环服务地址、实例 ID、运行标记、服务 PID 和租约。用 DSH 打开其中 `base_url` 的 `/portal/sources` 和 `/portal/acquisition`，按待测报告执行并保存截图、网络和下载证据。夹具使用受控上游，三类真实上游另按待测报告单独执行。
2. 完成或需结束本轮时，把同一 `dsh-ready.json` 的 `marker` 写入其 `finish_file`。等待运行器释放夹具及租约并写出 `lifecycle.json`，核查 55433 停库。运行器接受本轮标记，使用同一轮的证据路径。

开发侧验证已从候选构建 E 盘独立 Portal 产物，两个路由和实际提供的 JS 文件与构建物逐字节相符。首次启动检查发现 Windows 虚拟环境的启动进程与服务进程 PID 不同。入口改为分别记录两个 PID，实际复核时用服务 PID 匹配回环监听。完成信号、释放和停库通过，179 项运行源码前后匹配。证据在 `.tmp/m44-glm-plan-review-20261125/dsh-entry-smoke-02/`，记录对象为启动入口。

全部复核证据在 E 盘 `.tmp/m44-glm-plan-review-20261125/`。正式结果继续由 GLM 按待测报告填写，再交 GPT 最终复核。[当前任务](../../../collaboration/current-state.md#当前产品任务)
