# M4.2b candidate-04 独立验收测试报告（GLM）

日期：2026-11-18。执行者：GLM（原生 DSH 会话，模型 zcode-start-plan/GLM-5.3-Flash；root agent "lead"；未参与 M4.2b 任何开发轮，同模型子代理未参与本验收）。
对象：M4.2b/candidate-04（179 实现成员，2 项修改：backend/src/kei/acquisition/huggingface.py、backend/tests/test_huggingface_http.py）。
基线：分支 codex/m3-processing，HEAD 1fb98dba2812771faf459e42c50c5f1fb55cf6c4，暂存为空（会话内两次复核一致）。实现清单 SHA-256 926e696b…e309 复核一致；runner SHA fb41fde6…46c5 未变。

## 执行前核对

- 工作区 vs candidate-04 清单：179/179 SHA 一致，0 缺失 0 漂移。
- delta-from-candidate-03 两个修改文件：工作区与候选副本 SHA 均与 delta 记录一致。
- 输出路径（m42b-c04-independent-cache/temp/http.xml）均为未占用新路径。
- 55433 实地核验：kei_curator_test@55433、kei_m3_audit、system_identifier 7708048035022225280、用途注释正确、执行前 other_sessions=0；全程未触碰 55432。

## 实际执行与结果

| 检查 | 结果 | 证据 |
|---|---|---|
| 定向 HTTP59（交接最小入口，含 3 项看门狗归因回归） | **passed** | exit 0，JUnit 59/0/0/0，含 test_proxy_watchdog_interruption_is_timeout_before_clock_deadline[resolve/check/fetch]；.tmp/m42b-c04-independent-glm/http59.{json,log} 与 m42b-c04-independent-http.xml |
| 受保护 runner full（Ruff/format/mypy/ORM/pytest 全量） | **passed** | glm-c04-full-001：五步均 exit 0，**481 passed** 162.03s，与开发自检一致；checks/glm-c04-full-001/ |
| 受保护 runner real（真实 HF 三样本链路） | **passed** | glm-c04-real-001：{"samples":3,"steps":24,"default_main":"succeeded","two_historical_payloads_retained":true,"oversize":"file_too_large"}，外层 exit 0；checks/glm-c04-real-001/ |
| 受保护 runner migration | **passed** | glm-c04-migration-001：upgrade/downgrade to 0004/upgrade 通过，既有 M3/M4.1 表保留 |
| 受保护 runner frontend | **passed** | glm-c04-frontend-001：OpenAPI 导出、15 单测、lint、构建全 exit 0 |
| 测试后漂移 | **passed** | 179/179 SHA 复验一致，零实现漂移 |

命令与执行方式：受保护 runner 以绝对路径数组调用（workdir .tmp/m42b-fix-20261117），--role 记实际执行者；环境变量与交接一致（PYTHONPATH 指向工作区 backend/src、E 盘 TEMP/TMP）。定向 HTTP59 入口按交接参数执行，唯一偏差：cache_dir/basetemp/junitxml 以绝对路径给出（交接的 ../ 相对写法被 pytest 缓存逃逸校验拒绝），输出位置与交接要求相同，偏差已在 runner JSON 中注明。

## 范围说明

- 本轮只迁入看门狗归因最小修复（2 文件），前端实现/迁移/OpenAPI 未变：15 前端与迁移证据按交接沿用 DS candidate-03 四轮有效覆盖，本次前端轮为 GLM 独立复跑复核。
- 九组矩阵中 F-1~F-5 及真实链路的合成覆盖由全量 481 项承载（互含 HTTP59 与 3 项新回归）；真实链路由 real 轮承载。DS 四轮对应旧 candidate-03，不并入本候选结论。
- 本会话无 DSH 浏览器插件工具；M4.2b 本步无前端页面行为变化，未执行浏览器链路，按交接范围不需要。

## 结论

candidate-04 修复增量独立复测通过：HTTP59（含三入口看门狗归因回归）、后端全量 481、真实 HF 三样本、迁移往返、前端/契约工程检查全部通过，前后实现零漂移。按交接交 GPT 核对报告及原始证据；不进入 M4.2c，不提交/推送。
