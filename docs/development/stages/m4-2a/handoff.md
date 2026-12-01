# M4.2a 交给 GLM：官方固定快照与获取

2026-11-16，**`awaiting_glm`**。GPT开发及[自检](self-check.md)完成；本步GLM独立测试 **not run**。本步[Spec](spec.md)与已批准M4流程为依据；[M4.1通过](../m4-1/codex-final-audit.md)只是前置，不替代本轮。**代码未提交，停止进入HF小阶段，不自动提交或推送。**

> **2026-11-16 后续状态（Deepseek 追加，不改写上文 GPT/GLM 记录）**：本交接单的可复验入口已由 **Deepseek** 实际执行完毕，见[Deepseek独立测试报告](deepseek-test-report.md)；当前状态为 `awaiting_gpt_review`。**GLM 本步仍为 `not run`**，上文 `awaiting_glm` 保留为交接当时的状态。四轮命令与上文完全一致（`deepseek-*` 轮次名），证据固定于 `E:/Codex存储/KEICurator-audits/M4.2a/deepseek-evidence-20261116T062838Z`。

## 固定对象

工作区`E:/Codex存储/KEICurator` / `codex/m3-processing`，base=head=`9a3dd7f9f08a322c6bd2f081483fe492d214b70d`，暂存为空。待测`E:/Codex存储/KEICurator-audits/M4.2a/candidate-01`的`files/`为完整源树；`manifest.json`固定所有成员，`implementation-manifest.json`固定实际实现/测试/API文件，`delta-from-baseline.json`标明本步增量，确切摘要见`metadata.json`。包含既有M3/M4.1未提交产物，不能把HEAD全部diff当作本步新开发。

开工基线为1050成员的哈希清单，SHA `8043a8f4771049a3314cbf44de2e65086b6669655ef6cbc6985fd08ab2ab65b7`。测试前逐文件核对候选/当前实现，测试后再核对；日志和新报告单列。原候选不回写，代码变化须固定新对象。原GLM报告保留署名，禁止同模型子代理冒充GLM。

## 可复验入口

只使用 **127.0.0.1:55433 / kei_curator_test**；55432有保留数据，严禁以原配置`backend.ps1 check`替代。本步脚本每轮先查询并断言实际端口与库名；迁移和pytest会改变/清理测试数据，勿与同库其它测试并行。私密连接沿用`E:/Codex存储/KEICurator-audits/M3/independent-runtime/secrets/pw.txt`，不回显或归档其内容。

复验脚本在`.tmp/m42a-20261116/`，候选`developer-evidence/work/`保存冻结副本：`run_checks.py`、`check_migration.py`、`check_schema.py`、`real_chain.py`。原位置缺失时核对冻结SHA后仅恢复这些脚本。以下从仓库根执行，输出轮次名必须此前不存在；每条退出非0先停下记录。

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONUTF8 = '1'
$env:PYTHONIOENCODING = 'utf-8'
$env:TEMP = 'E:/Codex存储/KEICurator/.tmp'
$env:TMP = $env:TEMP
& .\backend\.venv\Scripts\python.exe -B .tmp/m42a-20261116/run_checks.py glm-targeted-001 targeted
& .\backend\.venv\Scripts\python.exe -B .tmp/m42a-20261116/run_checks.py glm-full-001 full
& .\backend\.venv\Scripts\python.exe -B .tmp/m42a-20261116/run_checks.py glm-frontend-001 frontend
& .\backend\.venv\Scripts\python.exe -B .tmp/m42a-20261116/run_checks.py glm-real-001 real
```

如55433未监听，先核实隔离集群目录与PID，只启动该集群并显式带`-h 127.0.0.1 -p 55433`；不删目录、不初始化或碰主库。开发时遇过集群原停机及默认5432参数问题，原日志保留。工具缓存/TEMP/存储一律E盘。

`targeted`实际迁移head→降0004→重升并跑31项新增用例；`full`后端355项及工程/ORM对照；`frontend`重生成契约并跑15单元/类型/构建，生成文件应与冻结版本一致；`real`真实官方JSON/XLSX各检查两次并生产CLI获取，保存具名ledger、原响应及SHA。真实上游可能更新，此时第二次changed应如实分析新的快照依据，不能改测试或上游以凑unchanged，也不能覆写旧任务。执行结果以本轮实际收集为准。

## 重点链路及实际边界

- 官方只允许`bpe-2025-summary`（Content API原始JSON）与`bpe-2025-table`（XLSX），origin必须等于官方发布页，资产种类匹配。`connector_status=ready`只表示静态配置匹配，不代表联网健康。HF/RF/其它目标仍诚实`connector_unavailable`。
- `POST /subscriptions/{id}/checks`只排队，CLI `python -m kei.acquisition.worker run CHECK_ID`真实检查；HTTP不能注入响应/快照。完整有界GET，ETag不当SHA，同URL同验证器改字节也须新revision。不存在真实官方历史修订对，本轮fixture明确为原创，不冒称已发生上游修订。
- `GET /acquisition-tasks/{id}`读取获取尝试；`POST /acquisition-tasks/{id}/acquire`只排队/复用，CLI `fetch TASK_ID`只导入已固定CAS；`recover CHECK_ID`恢复检查，`recover-fetch TASK_ID`恢复获取。API全部有`/api/v1`前缀。
- 逐项核对许可在检查期间及Catalog事务重验、429 Retry-After前不能retry、无部分任务/checkpoint；超量/截断/压缩/206/越界跳转/错误JSON拒绝；错误固定脱敏。HTML随机nonce已通过改选官方API规避，不是删除响应字段规避变化。
- 真实子进程中断及Catalog提交后的中断重试，始终同一task和原件版本，历史保留、活锁不能被recover抢走。CAS损坏阻断导入；没有新发布事件，坏新表格不替换旧可交付版。
- HTTP Last-Modified/API updated_at只是上游修改依据，**原件`source_published_at`仍null**。正文JSONready只说明现有基础UTF8检查，不能当正文语义已验证；XLSX继续quarantined，可再走M3显式加工/核对。没有自动发布/自动解析。

本步不新增生产UI，DSH新增页面测试不适用，不把原型合成点击算业务测试。旧API8022/Vite5183及demo服务未加载新代码；需要常驻测试服务时用E盘独立配置/新端口记录PID身份，不重启它们。独立解析语义环境、HF/RF、Dagster与M4.4正式页面均不在本步通过范围。系统DNS卡死无硬45秒保证，其他预算以Spec准确边界为准。

## 交回

本目录新增`glm-test-report.md`，另保存E盘原始命令/退出码/时间、JUnit、前后实现哈希、真实ledger/字节/快照证据与SHA清单。证据清单**排除自身**，避免M4.1的自引用错误。前端补跑也保存结构化执行记录；每个结论明确真实执行、继承、not run或已证实blocked。按Spec矩阵逐项报告；小阶段不重复整个M3双轴，M4最终仍须独立全量与双轴审查。

报告交回GPT逐项复核；失败项在本步修复并复测。通过且GPT复核通过才进入M4.2b，提交/推送另外按用户授权。
