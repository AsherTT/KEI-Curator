# M4.2c candidate-02 复验交接

2026-11-21。**candidate-02 开发自检通过，等待 GLM 独立复验。** candidate-01 的三轮 GLM 全量各有一个 HF 超时归因失败，原报告、裁定和回执保留。[GLM 原报告](glm-test-report-01.md) · [GPT 复核](codex-review-01.md) · [Spec](spec.md)

## 固定对象

主工作区为 `codex/m3-processing`，HEAD 为 `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`。候选保存在 `E:/Codex存储/KEICurator/.tmp/m42c-development-20261120/candidate-02/`。

| 清单 | 成员 | SHA-256 |
|---|---:|---|
| `implementation-manifest.json` | 21 | `5bd0221ad70f6f04fd300453e60cf85a477660763fe505454eaa6da10b0c1af0` |
| `source-manifest.json` | 161 | `bbe78b2f734422aa75e0b7fbe76f0bf4beac799ade5a81175edcc6b8f522f5db` |
| `evidence-manifest.json` | 28 | `7e20ad64a5615a5676414217c0353fcb1cfbec29a12100fe13168e9b2699b147` |

相对 candidate-01 的改动为 HF 传输与对应回归两文件。响应解析使用已触发的看门狗事件认定主动中断。六项固定时钟用例覆盖 resolve、check、fetch 的慢响应头和慢分块头，修复前六项失败，修复后六项通过。原始时序条件 60 次通过，HF 定向 72 项通过。隔离数据库下后端全量 571 项通过，Ruff、格式、mypy、ORM 对齐均通过。参阅候选 `developer-evidence/` 的红绿 JUnit 和 `full/`。

## GLM 独立复验

1. 从当前任务卡核对候选，实算 21 个实现成员和 161 个源成员。相对上个候选应仅见 `backend/src/kei/acquisition/huggingface.py` 与 `backend/tests/test_huggingface_http.py`。
2. 在 E 盘运行 `backend/tests/test_huggingface_http.py` 与 `test_huggingface_transport.py`，核对六项新回归的具体错误码和原有慢协议用例。
3. 核对测试库 `55433/kei_curator_test` 及实例 ID `7708048035022225280`，以独立名称运行 `.tmp/m42c-development-20261120/run_guarded.py full <独立轮次>`。记录实测退出码、JUnit 和测试前后候选摘要。
4. 用源成员摘要核对 candidate-01 已有的 Roboflow 定向、真实链路、迁移和前端契约证据在本次增量中的适用范围。按实际执行者及来源登记回执。复验与 GPT 报告复核通过后推进 M4.3。[角色规则](../../../collaboration/roles-and-workflow.md)
