# M4.4 候选 02 真实上游实测复核

2026-11-26，GPT Codex。采纳 DeepSeek 实际执行的 Hugging Face 与 Roboflow 两条真实链路。修正后续测试用入口的执行者标记及预检源码定位。正式验收仍待 GLM。[DeepSeek 原报告](deepseek-real-upstreams-2026-11-26.md) · [GLM 待测报告](glm-test-report-candidate-02-2026-11-25.md)

## 原始证据裁定

- 原生 DSH 会话 `d2c98e1a-581e-4a2d-8c39-3626463fc82e` 第 33 轮由 `deepseek-v4.1-flash` 执行。序号 10189 发起 HF 真实业务轮。10253 首次 RF 预检因载入源码路径不符而退出 1，10265 指向冻结源码后预检成功，10275 发起 RF 真实业务轮。两轮生命周期均记录探针退出 0、schema 回收及 55433 正常停库。
- HF 的实际任务固定到 `fka/prompts.chat` 提交 `d9b3250682f5047c6fe4f1afc1ed7ba9373aa003`。原件 74,565 字节，与开发轮 CAS 逐字节一致。重复获取复用版本，再查返回 `unchanged`，原件为 `ready`。
- RF 的实际任务为 `rf-version-5:coco`。原包 2,652,645 字节与开发轮 CAS 逐字节一致，摘要为 `5187da50a5baeee6e1cb5c10f8e9280d8d68f08aee6874b9584a0ba346bb4223`。原包与成员清单复算一致，110 个成员，实际图片 train 95、valid 4、test 3，共 102 张。上游元数据的 250 张单独记载。实取版为 `quarantined`，重复获取复用版本，再查为 `unchanged`。
- 两份原始业务回执的 `actor` 均来自复用脚本的 `GPT developer` 字面值。根据原生调用、产物、退出码和时间线，实际执行者为 DeepSeek。原始回执保留，复核证据附上实际角色对应关系。

## 后续真实来源入口

新版放在 E 盘 `.tmp/m44-live-source-tools-20261126/`。保留既有保护脚本和业务验证逻辑。业务回执使用探针名称，执行者由本轮报告和原生工具记录核实。HF 运行前后核对实际载入的冻结源，各 179 项。RF 沿用工作区源码核对。RF 只读预检自行选用冻结源码，在未设置 `PYTHONPATH` 的情况下实跑成功，项目与版本均返回 200，缓存和许可核验通过。两份业务探针的核心调用逻辑与原版一致。[新版使用方式](glm-test-report-candidate-02-2026-11-25.md#执行入口和样本)

本轮新增的真实技术证据来自 HF 与 RF。真实官方 Dagster 的开发记录仍可追溯，正式独立轮按北京时间 09:00 起的窗口执行。完整 DSH 矩阵与 Standards／Spec 审查继续按待测报告收口。正式测试和最终复核均为 `not run`。证据在 E 盘 `.tmp/m44-real-upstreams-review-20261126/`。[当前任务](../../../collaboration/current-state.md#当前产品任务)
