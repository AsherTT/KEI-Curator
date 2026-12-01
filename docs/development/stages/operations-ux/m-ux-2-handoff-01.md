# M-UX.2 检索与续办候选 01

候选 M-UX.2/candidate-01。仓库根目录运行协作检查。清单在 .tmp/ops-ux-02/candidate-01/manifest.json，候选原字节在同级 files。相对第一批通过前像的变更见清单 changed。

## 开发自检

177 个后端用例通过，Ruff、mypy、前端 oxlint、tsc、15 项单测及构建通过。服务生成的 OpenAPI 和前端类型均一致。真实 Chrome 用隔离数据通过 10 项检查，覆盖 98.76 原词转正文、重开文档、表格第二页、完整 13 张图片筛选组、撤权拒绝、长版本标识换行、待办去重、发布或重试退出、失败分类，以及返回的对象定位。表格第二页核对原行 27–32，图片再次翻页时范围摘要保持一致。环境回收按实际 lifecycle.json。

[后端原始 JUnit](../../../../.tmp/ops-ux-02/suite-56ed0e65a488/pytest.xml) · [浏览器结果](../../../../.tmp/ops-ux-02/browser-19627d95cc4d/browser-check.json) · [桌面](../../../../.tmp/ops-ux-02/browser-19627d95cc4d/workbench.png) · [390 像素](../../../../.tmp/ops-ux-02/browser-19627d95cc4d/recovery-390.png)

## GLM 独立验收

先用 ./scripts/collaboration.ps1 check 核对候选。将 TEMP、TMP、TMPDIR、NODE_COMPILE_CACHE 指向本轮 E 盘证据目录，设置 PYTHONDONTWRITEBYTECODE=1。两个受保护数据库运行串行，只用 55433/kei_curator_test。

~~~powershell
$env:KEI_M53_DETACHED='1'
backend/.venv/Scripts/python.exe -X utf8 -B .tmp/ops-ux-02/guarded-run.py suite tests/test_subscriptions.py tests/test_official_acquisition.py tests/test_releases.py tests/test_catalog.py tests/test_knowledge.py tests/test_table_query.py tests/test_dataset_query.py
Push-Location backend
.venv/Scripts/ruff.exe check --no-cache src tests
.venv/Scripts/mypy.exe --cache-dir ../.tmp/ops-ux-02/glm-mypy src
Pop-Location
Push-Location frontend
node_modules/.bin/oxlint.cmd src tests
node_modules/.bin/tsc.cmd --noEmit
node --experimental-strip-types --test tests/unit/*.test.ts
node node_modules/vite/bin/vite.js build --outDir "$((Resolve-Path ../.tmp/ops-ux-02).Path)/candidate-web"
Pop-Location
$env:KEI_M53_BROWSER_HOLD='1'
$env:KEI_M5_REVIEW_TTL_SECONDS='1200'
backend/.venv/Scripts/python.exe -X utf8 -B .tmp/ops-ux-02/guarded-run.py browser
~~~

最后一条以独立后台进程启动，等本轮新目录写出 browser-endpoints.json。用其 8918 端口和 fixture 标识验证以下路径。

- **search**。在资产库输入 98.76，从无名称匹配点到正文，核对原词已提交及第 2 页文本块 8。向空索引、无匹配和服务失败分支各取一项证据。可用本机 Chrome 自动回归的相应受控响应补充这三项。
- **delivery**。固定引用、园区月报 CSV 第 2 页和 COCO 匹配组。关页重开时比对源行和筛选组，换页的图片摘要保持一致。只对本轮测试来源撤权，确认固定清单显示拒绝且下载按钮消失。
- **todos**。工作台待核对样本由同版本两个运行产生，列表须只显示当前一个，进入指定尝试的核对面板。工作台待恢复订阅进入原任务，看到失败原因及同任务重试入口。隔离样本打开对应版本。返回待办保留位置，已处理条目退出。类别读取失败须显示暂时未读取。
- **browser**。实际用 dsh-browser-cdp 操作工作台待办、同词转正文、固定交付的重开。在桌面和 390 CSS 像素取图并用 read_image 实际检查图像。截图命令指定 E 盘绝对输出路径。图像、插件调用和原始日志应对应同一会话。当前 GLM 路由已支持图片，若上游出现 3008，在冷却后从原请求恢复，同一批工具调用结束可等待 12 秒再回模型以减少并发冲突。
- **regression**。上述守护后端和前端检查均独立执行。可另在全新隔离运行执行 node .tmp/ops-ux-02/check-browser.cjs <新运行目录> 补充回归，该脚本会变更该 schema 的测试样本和许可。保持 55432 和 demo。

结束时按本轮 browser-endpoints.json 中 stop 路径创建标记，等正常退出。核对 lifecycle 中 public 指纹一致、临时 schema 清理和 55433 正常关闭。用原请求号回传 docs/development/stages/operations-ux/m-ux-2-glm-test-report.md，分别填写五个必测项、实际会话和未覆盖项。

[第二批验收范围](m-ux-2-spec.md)
