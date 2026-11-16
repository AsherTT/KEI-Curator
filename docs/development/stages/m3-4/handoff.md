# M3.4：交独立测试

日期2026-11-13。状态`awaiting_glm`，开发者GPT（Codex，含同模型开发子代理）；**独立测试尚未执行**。默认下一角色GLM；用户明确指定时由未参与开发的DS接替，报告写实际模型/版本（不明则注明），开发助手不能冒称跨模型验收。

## 固定范围

先读[当前状态](../../../collaboration/current-state.md)、[Spec](spec.md)、[开发者自检](self-check.md)和[角色门禁](../../../collaboration/roles-and-workflow.md#大阶段与小阶段)。M3.3已通过[最终复核](../m3-3/codex-final-audit.md)，本轮只验M3.4及受影响回归，整个M3大阶段门禁保留。

分支`codex/m3-processing`，base=head=`9a3dd7f9f08a322c6bd2f081483fe492d214b70d`、暂存为空。候选`E:/Codex存储/KEICurator-audits/M3.4/candidate-01/`为累计未提交覆盖层，含M3.1～M3.3已通过实现；数量/时间/字节/manifest摘要见metadata，delta-from-m33区分增量。复现先恢复确切Git基线再覆盖files，含未跟踪文件，不能只看tracked diff。旧候选/报告不改写，产品修复另建候选。

候选developer-evidence/manifest固定自检日志、输入/产物和身份副本；原始工作区证据`E:/Codex存储/KEICurator-audits/M3.4/evidence/`。独立角色另建evidence/glm或deepseek，不覆盖冻结副本，不把自检结果复制署名为独立执行。

## 环境与执行

- 独立`backend/annotation-runtime/.venv`，Python3.12.10/Pillow13.0.0/PyYAML6.0.3。运行清单在E盘runtimes/annotations/runtime.json，SHA `791a43b7184125e5b66c662160e017aa8b8107cff376a787cafd6b9e27f7281f`，锁SHA `15e782f2f325a9dba1d612d7f7db535745716bde5a5a034bf5dc652fe2c3eb73`；表格/Docling环境及模型身份不变。
- 样本`E:/Codex存储/KEICurator-data/samples/m3-4/`，truth SHA `b13a0fcd51dbdc57da1d56c4550e96f3f942fb67c6fe5ce3fdf2808aa579ccd9`，外部子目录source-manifest固定官方row、预览JPEG、许可/映射依据。外部是本地bbox-only派生，不是上游原导出；保留真实越界和原segmentation反例。
- 所有缓存/TEMP/TMP和输出必须E盘。用项目脚本避免裸跑pytest遗忘TEMP；测试库仅可丢弃kei_curator_test，脚本可能清理/迁移测试表。数据库步骤串行，不连业务库。

根目录依次执行并留原始命令/退出码/日志：

```powershell
./scripts/postgres.ps1 start
./scripts/backend.ps1 check
./scripts/frontend.ps1 check
./scripts/annotations.ps1 check
```

annotations check核对64真实场景+2身份检查、真实HTTP/测试库/新CLI/解析/CAS三场景与一次重试；verify_samples自动新增run-N目录保留每轮，不覆盖旧轮。完成后复制本轮结果/产物到独立角色目录并建manifest，不能只登记脚本而遗漏关键产物。pipeline默认仍写工作证据，先保存本次输出以免后轮覆盖。已有环境/样本可离线复用；确实缺失才显式annotations sync/prepare（可联网安装锁依赖），不要更换已固定清单。无需重新下载Docling模型。

## 必须核对

1. 原始COCO全部字段/类别ID/原split/JSON pointer，YOLO原行与names/行号，raw_sources UTF8原文/原字节sha、有效xyxy，声明图片尺寸与真实解码；COCO7/42不变，YOLO样本0/1与外部id-1映射均为明确样本事实，不能让产品自动重编号。
2. 明确负样本与缺txt区分。缺txt按KEI更严证据策略negative_unconfirmed，不称官方格式非法；未知/重复类别或引用、NaN/Infinity/越界/负宽高、不支持语义和坏图片均定位，normalized不得为无效项制造框。
3. **检查成功与质量失败分开**：可读坏标注运行succeeded但validation failed，两产物保留；损坏/不安全/超预算运行failed无部分登记。semantic始终needs_review、release_eligible=false；不访问外链/download脚本、不裁框/转图/改变split/训练/发布。
4. RGBA含alpha精确摘要、跨split字节/像素重复与dHash人工候选区分。阈值4不是同图证明；误碰撞和截断诚实提示，问题/候选超预算质量failed。EXIF方向不偷偷旋转。
5. 原始ZIP大小写/路径/符号链接/加密/重复/展开预算，严格JSON与YAML构造前alias/anchor/merge拒绝、重复key/非有限/深度/节点预算，图片20MP/累计100MP、标注/图片数量、流式64MiB输出；真实超时及进程清理/身份不符。失败报告/旧成功/原件/CAS血缘与发布事件不变，重试保留旧尝试，产物缺失可见。
6. JPEG M3-Q1结构与decode诊断、两类容错变体仍隔离；正常/Exif/渐进/重启及PNG/APNG/MPO回归，新图片m3-image-1、文本CSV规则4、历史报告/同键重试不变。全量后端、前端契约/类型/构建；无新页面，未执行浏览器/DSH就写not run。

开发者记录为后端229、前端15、66样本/身份条件、CLI三场景及一次重试，单位不同不混加；只供选择复验范围，不直接改署为独立结果。小阶段不强制重复整套双轴审查，可针对疑点核查；大阶段仍需独立全量测试及双轴审查。

## 报告和门禁

报告用实际角色对应文件名，包含真实身份/版本、base/head/dirty、候选与证据摘要、步骤/预期/实际、passed/failed/blocked/not run、原始失败及修正日志、未覆盖范围。没尝试/没核实不能写blocked，文档检查不等于真实解析。完成后交GPT核对；失败先修本步并复测，**复核通过前不开发M3.5，不自动提交、推送、合并或部署。**
