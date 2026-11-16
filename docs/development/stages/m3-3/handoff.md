# M3.3：交独立测试

日期：2026-11-13。状态 `awaiting_glm`。开发者GPT（Codex，含同模型开发子代理）；**独立测试尚未执行**。默认下一角色GLM；替换者须遵循[角色门禁](../../../collaboration/roles-and-workflow.md#大阶段与小阶段)，不能把开发助手当跨模型验收。

## 固定对象

先读[当前状态](../../../collaboration/current-state.md)、[Spec](spec.md)、[开发者自检](self-check.md)。M3.2已通过[最终报告复核](../m3-2/codex-final-audit.md)，本轮验M3.3增量及受影响回归；整个M3仍须完整闭环与大阶段独立全量测试/双轴审查。

工作区 `E:/Codex存储/KEICurator`，分支 `codex/m3-processing`，baseSHA=headSHA=`9a3dd7f9f08a322c6bd2f081483fe492d214b70d`，暂存为空。本步及已通过的M3.1/M3.2实现均未提交、未推送。

冻结 `E:/Codex存储/KEICurator-audits/M3.3/candidate-01/`：`manifest.json`含相对Git基线的累计未提交覆盖层，包括新文件；`delta-from-m32.json`区分相对已通过候选的新增/修改/不变/移除。冻结时间、数量、字节与清单摘要以 `metadata.json` 为准。异地复现先恢复上述确切基线，再覆盖`files/`，不能只看tracked diff。不要改写旧候选，代码修复另建候选。

候选 `developer-evidence/manifest.json`固定自检日志、样本、真值和运行身份副本；原件样本/依赖不加入Git。开发证据副本不可改署名或覆盖；独立测试另放 `E:/Codex存储/KEICurator-audits/M3.3/evidence/glm/`，报告记录本次实际产物及哈希。测试前后核对候选、实现、样本、运行清单与Docling身份；当前状态、阶段索引和新报告的验收元数据变化单独列明。

## 环境与执行

依赖、缓存、临时文件、证据全部在E盘。**不要裸跑pytest后才设置TEMP/TMP**；开发者曾漏设并触发C盘空临时目录，已在自检如实记录。使用项目脚本自动设置E盘环境，所有数据库步骤串行，仅用可丢弃`kei_curator_test`，不改业务库。

- 表格环境 `backend/table-runtime/.venv`，Python3.12.10；openpyxl3.1.5、defusedxml0.7.1、et-xmlfile2.0.0。运行清单 `E:/Codex存储/KEICurator-data/runtimes/xlsx/runtime.json`，SHA `be402f714050d0e0ced89384e3f26c4bf38dbcedc26e9585377cf1be054f6ab8`。
- 样本 `E:/Codex存储/KEICurator-data/samples/m3-3/`，真值SHA `d5f501639602699273893cbe66436e24b6072b3fb4dbdeeab3d9889eba457afb`；外部附件来源、许可、固定哈希和有限真值范围在`truth.json`的external字段及自检。22个XLSX含21个原创和1个官方附件。
- Docling锁/模型不变：锁SHA `f876d36b5d2bd4a9436cedf85a480aea15bf3991226539bff0aacda32d5abce6`，bundle SHA `5fe8ecba83b8414aafd965cc5480d0dd981e53735fbd84f53b58a19754967e60`。

根目录依次执行并把控制台保存到独立角色证据目录：

```powershell
./scripts/postgres.ps1 start
./scripts/backend.ps1 check
./scripts/frontend.ps1 check
./scripts/tables.ps1 check
./scripts/documents.ps1 check
```

`tables.ps1 check`执行真实29场景和HTTP→生产CLI→表格解析→CAS两场景/一次重试。脚本默认写工作证据，执行后把本次结果/产物复制到独立目录，禁止覆盖候选自检副本。`documents.ps1 check`复验原12场景及CLI两场景，它仍默认写M3.2工作证据区；同样将**本次**产物复制到M3.3独立角色目录，保留旧候选与GLM原证据。GPT本轮仅做了受影响PDF的3场景回归，不能直接改写为12场景通过。

现有环境/样本已准备，可离线复用；缺失先查证，确认需安装才执行 `tables.ps1 sync`、`tables.ps1 prepare`，它们会显式准备依赖/样本。Docling已有模型无需重新下载或更换身份。浏览器/DSH本步无新增流程，未执行就写not run。

## 必须实际核对

1. 原始存储、库解释与缓存区别：逐格真值、数字词法/大整数/前导零、类型/格式、1900/1904及serial60、普通/共享/数组公式/已有字符串和数字缓存/缺失与空节点、合并/显式空/缺格、sheet顺序与隐藏。
2. 单位/期间声明和明确候选均带位置，冲突/缺失和重复短文本只提示人工项；声明不是事实验收。未知sheet拒绝，特殊公式、外链、未解析图表等有依据，绝不执行公式、访问本机/网络外链或自动发布。
3. 官方BPE附件33sheet/82,932格，核对所选Table1三格/单位及外链；不把有限真值扩大为全表正确。原创无效外链样本已按Ecma XSD纠正，留存原失败；不得只为过测删外链。
4. 真实HTTP/测试库/新CLI/CAS血缘与哈希、配置/运行身份/幂等冲突，成功两产物；失败/重试不改旧尝试与旧成功、无部分登记，产物缺失可见；原件不变、隔离下载和许可回归、发布事件不增。
5. ZIP项/路径/重复/加密、DTD实体、宏/ActiveX、XML节点/显式格/工作表/合并与超链接展开/压缩成员及总量/真实64MiB输出超限/真实超时；错误分类和新工作目录清理。对子进程环境/暂停入Job/整树退出等共享机制及PDF路径做实测，区分替身、真实短子进程和真实解析。

开发者结果为后端197、前端15、真实表格29、CLI两场景及一次重试、PDF回归3，单位不同不混计，不复制为独立结果。小阶段无需重复整套双轴审查，遇疑点可定向核查；大阶段门禁保留。

## 报告与停止点

实际执行者保存 `glm-test-report.md` 或相应署名文件，记录真实模型/版本（不明则注明）、base/head/dirty、候选摘要、命令、预期/实际、证据哈希、passed/failed/blocked/not run与未覆盖项。环境未核实或没尝试不能写blocked，文档检查不算解析通过。

完成后交GPT逐项核对，失败先修本步并交复测。**复核通过前不开发M3.4，不自动提交、推送、合并或部署。**
