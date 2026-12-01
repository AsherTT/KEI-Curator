# H5 measurement-02：独立复验报告（GLM）

2026-11-20，GLM（`zcode-start-plan/GLM-5.3-Flash`，本 DSH 原生会话）。对象：[H5 measurement-02](h5-measurement-02.md) 发布量测复跑，开发自检由 GPT-6.2-Sol 完成，本会话未参与量测脚本开发，占独立复验栏。浏览器验收**不适用**（本轮仅修改量测工具，无产品代码与 UI 变化；`changed_product_files` 为空）。

## 结论

**复跑通过，量测口径与开发自检逐项吻合。**

| 项 | 结果 |
|---|---|
| 固定清单核对 | **passed** — `measurement-manifest.json` 10/10 成员 SHA-256 匹配（含两个量测脚本、baseline、failure-cleanup、复核报告等） |
| 量测脚本复跑 | **passed** — exit 0，新 run 目录 `glm-a3f8c2d1b4e6`，脚本摘要与固定原件逐字节一致 |
| 清理探针复跑 | **passed** — exit 0，受控异常后 schema 与对象目录均清理 |
| 结果一致性 | **passed** — 计数（SQL/请求/字节）与开发自检完全一致；耗时中位数同量级（差异 <5%），见下表 |

## 一、固定对象与前置

| 项 | 值 |
|---|---|
| 分支 / HEAD | `codex/m3-processing` / `1fb98dba2812771faf459e42c50c5f1fb55cf6c4` |
| 量测源 | H4/candidate-03 固定源码（脚本从 `project-hardening-h4/candidate-03/source` 加载实现） |
| 实例 | `127.0.0.1:55433/kei_curator_test`：启动前 `pg_controldata` 核实磁盘 system identifier `7708048035022225280`；55432 未触碰 |
| 配置 | `KEI_TEST_ENV_FILE` 指向 `.tmp/m42b-c04-ds-20261118/h4-c03-independent/test-database.env`（按交接），`TEMP/TMP` 指向本轮 run 目录 |
| 前置数据 | public：2 资产、1 发布（COCO v1，9,574 B）——与交接一致 |

环境事件：首次启动 pg_ctl 遇瞬时端口竞争失败一次（日志 `glm-pg-start.log`），确认无占用后重试成功（`glm-pg-start2.log`）；量测由 WMI 独立进程运行。

## 二、复跑结果与开发自检对照

| 负载 | 复跑中位 | 自检中位 | SQL（复跑=自检） | 单次读字节（复跑=自检） | 请求 |
|---|---:|---:|---:|---:|---:|
| COCO v1，1 条 | 8.57 ms | 8.71 ms | 10 | 27,964 B | 1 |
| 合成 2 条 | 13.58 ms | 13.53 ms | 18 | 20,366 B | 1 |
| 合成 20 条 | 108.10 ms | 108.60 ms | 162 | 14,353,820 B | 1 |
| 合成 105 条 | 532.47 ms | 547.18 ms | 844 | 82,039,575 B | 2 |
| 105 条只取最新 20 | 107.05 ms | 111.35 ms | 162 | 15,926,060 B | 1 |
| 单条大包（ZIP 8,392,726 B） | 26.73 ms | 29.00 ms | 10 | 25,175,707 B | 1 |

发布事务与锁：大包发布 begin→commit 60.06 ms（自检 59.77），端点 62.32 ms（63.20）；人为持有来源行锁 75 ms 后首条 `FOR UPDATE` 76.39 ms（自检 77.07）。全部计数不变量（sql/requests/zip_bytes/bytes 七次采样一致）由脚本内断言保证。

## 三、清理复验

- 正常结束：`schema_removed=true`、`objects_removed=true`，`public` 前后均为 2 资产 / 1 发布 / 9,574 B。
- 受控异常（`probe-cleanup.py`）：失败 schema `h5_measure_failure_*` 与对象目录均清理，`public` 计数不变，随后取得新租约 `45d8e40b…`。
- 本轮停库前独立复查：其它会话 0、advisory 锁 0、**遗留 `h5_measure_` schema 0**、public 计数不变（`postflight-check.json`）。
- 实例已停回离线（netstat 无 55433）；首轮留下的两个历史对象目录未触碰。

## 四、量测结论的独立判读

数据支持交接的判断：列表读取字节随历史条数线性增长（105 条发布读 82 MB），只取最新 20 条时降到 15.9 MB；单条大包使单次列表读取达 25 MB。发布事务本身在 60 ms 量级，来源行锁竞争时发布者等待约 76 ms。**在当前单用户规模下成本可承受，不构成性能事故；优化（列表元数据化、真实分页、短事务打包）随规模增长再做，与交接"暂缓改造"一致。**

## 五、证据位置

`.tmp/project-hardening-h5/glm-a3f8c2d1b4e6/`：`baseline.json`（`a0694075…`）、`failure-cleanup.json`、`measurement.log`、`cleanup.log`、`glm-run.ps1`、`glm-runner-output.log`（退出码记录）、`postflight-check.json`、`glm-run-record.json`（执行者、脚本与结果摘要、实例启动方式）。

## 六、门禁与下一步

H5 量测独立复验完成；交 GPT 复核本报告后按结论推进（当前证据支持 H5 以"记录数据、暂缓改造"收尾，进入 H6 或产品下一步按现行门禁决定）。未提交、未推送、未合并；生产实现零变更（`changed_product_files` 空）。
