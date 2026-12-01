# M4.2b candidate-04：看门狗超时归因修复交接

2026-11-18。GPT开发自检完成，**candidate-04固定后awaiting_glm，独立验收not run**。原candidate-03、DS实际四轮及失败记录保留，不改署新候选验收。

## 领取对象

1. 读[M4.2b Spec](spec.md)、[四轮报告复核](codex-four-round-review-2026-11-18.md)和[本轮自检](self-check-04.md)，运行scripts/collaboration.ps1 context/check。
2. 主工作区保持codex/m3-processing，base=head为1fb98dba2812771faf459e42c50c5f1fb55cf6c4，暂存为空，含既有未提交和未跟踪实现。
3. 候选`E:/Codex存储/KEICurator/.tmp/m42b-four-round-review-20261118/candidate-04`；核对metadata、implementation-manifest和delta-from-candidate-03，再逐项对照工作区/frozen files。范围承接旧候选179个产品成员，仅2项修改，不是全仓库快照。
4. DS旧四轮对应candidate-03，原生实际模型deepseek-v4.1-flash；用户指定DS执行测试的原始授权已核实，开发历史与独立角色条件分别保留，不凭role标签通过身份检查。

## 修复与验收重点

candidate-03的代理看门狗已中断而随后时钟未到截止时，三公开入口误报upstream_unavailable；本轮Event保存中断事实并映射request_timeout，不放宽地址、跳转、字节、编码或时间预算。只迁入H3已验收的两个HF文件变化，未整合PDF/XLSX身份代码。

开发方实测修复前3 failed、修复后3 passed、HTTP59 passed、全量481 passed、工程及真实三样本链路通过。这些是GPT自检，集合相互包含。未参与开发的验收者实际执行修复增量，并按[原九组矩阵](incremental-handoff-03.md#必测矩阵)核对整步未完成项；实现未变的有效覆盖按角色规则复用，不将新自检等同整步通过。

最小定向入口（从backend目录；该模块不用数据库；执行前换未用过的输出路径）：

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONUTF8='1'
$env:PYTHONPATH='E:/Codex存储/KEICurator/backend/src'
$env:TEMP='E:/Codex存储/KEICurator/.tmp'
$env:TMP=$env:TEMP
& ./.venv/Scripts/python.exe -X utf8 -B -m pytest tests/test_huggingface_http.py -q -o cache_dir=../.tmp/m42b-c04-independent-cache --basetemp ../.tmp/m42b-c04-independent-temp --junitxml ../.tmp/m42b-c04-independent-http.xml
```

记录实际模型/会话、模块加载路径、命令/退出码、原始日志和前后摘要。API/CLI/PG/CAS、恢复、许可等沿用原受保护runner，使用新ROUND和实际角色。runner完整SHA仍为`fb41fde6ad5c5fe0dcc6145b5ab352f93f0ae57b36e2243ed55acdad0ea946c5`。

数据库只用55433/kei_curator_test，先核实身份和占用，避免与H4/H3或其他全量并发清表。开发方另加共用advisory lock，但所有旧runner未必守锁，不能只看端口在线。保留55432、demo、H3和旧候选，不运行通用backend.ps1 check。

## 结果与下一步

新候选developer-evidence保存本次自检；DS旧四轮单列prior-candidate-03，不能当新候选独立执行。DNS/TCP截止边界、跨host拒绝、historical-b正确隔离和真实/合成覆盖继续保留；两次real失败的归因限定见GPT复核。

按passed/failed/not run/blocked分别记录；失败先修本阶段，通过后交GPT核对报告。无需再进行只读文书接力，下一角色直接领取可执行验收项。本轮不修改角色/状态校验脚本绕过独立性，不自动提交或推送，不进入M4.2c。
