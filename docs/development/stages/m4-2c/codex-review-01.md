# M4.2c candidate-01 复核

2026-11-21。**candidate-01 未通过后端全量回归。** GLM 的 Roboflow 实测证据有效，三轮全量均有一个 Hugging Face 超时归因失败。该失败在旧快照上复现，作为本阶段的回归门禁处理。[GLM 原报告](glm-test-report-01.md) · [M4.2c Spec](spec.md)

| 核对项 | 实际结果 |
|---|---|
| 身份与候选 | 原生 DSH 会话 `df79ad5e-f131-4b7c-aa6d-c37a3142fb74`，相关调用实际模型为 GLM-5.3-Flash。核对 19 个实现、161 个源码和 60 个开发证据成员，全部与 candidate-01 冻结清单一致。 |
| 采纳的 GLM 结果 | Roboflow 定向 84 项、0005/0006 迁移往返、OpenAPI 与前端生成契约、前端 15 项及构建均通过。真实 v5 COCO、v6 COCO、v6 YOLOv5 获取与交付证据共 11 条，三份原包及清单 SHA 一致。坏包后旧交付摘要不变，撤销许可后下载返回 409。 |
| 全量与隔离 | 3 轮各 564 passed、1 failed，pytest 均退出 1。两种参数失败集中在慢响应头或慢分块头的 HF 检查入口。Ruff、格式、mypy、ORM 每轮通过。测试使用 `55433/kei_curator_test`，实例 ID、用途标记和租约一致。 |
| 浏览器 | 本次无浏览器验收触发。已有前端未消费 Roboflow 任务接口，YOLO 显式适配通过 M3 API 实测。 |

## 超时归因

继承自 M4.2b/candidate-04 的 HF 源码和原测试与 candidate-01 逐字节相同。旧快照上的 60 次本机 TCP 验证捕获一次原始症状。当时真实等待约 104 毫秒，看门狗已中断 socket，CPython 3.12 在 Windows 使用的单调时钟仍报告距截止 6 毫秒，最终返回 `invalid_response`。原代码记录了看门狗触发事件，响应头和响应体路径仍只根据稍后的时钟读数归因。隔离重跑通过可以说明症状有时序条件，无法推翻三次全量失败。[Python 3.12 Timer](https://docs.python.org/3.12/library/threading.html#timer-objects) · [CPython 时钟说明](https://docs.python.org/3/whatsnew/3.13.html#time)

用固定时钟和真实 loopback 响应复现。慢响应头、慢分块头分别经过 resolve、check、fetch，修复前六项均返回 `invalid_response`。修复以看门狗事件记录为依据，六项均返回 `request_timeout`。HF HTTP 与传输合集 72 项通过，原始时间条件复跑 60 次均为 `request_timeout`。真实坏响应仍由原错误处理路径分类。

## 回执与证据

原报告和回执草稿保留。草稿使用会话占位符，必测项键名也与状态账本不匹配。复核回执绑定原生会话并保留后端回归退出码 1。可核对的 native 摘要、三个原始 JUnit 引用、复现和红绿日志位于 `E:/Codex存储/KEICurator/.tmp/m42c-review-20261121/`。独立复验需使用包含修复的固定候选。
