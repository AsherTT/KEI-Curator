# 原型自检脚本归档

这些文件是实际执行脚本的副本。运行位置假定项目`.tmp/`：复验时先复制回该目录，再用项目现有Node和`frontend/node_modules/@playwright/test`执行，原型服务绑定`127.0.0.1:8896`。不把归档目录直接当工作目录运行，不需要安装依赖。

环境设置`PLAYWRIGHT_BROWSERS_PATH=E:/Codex存储/KEICurator/.cache/playwright-browsers`，TEMP/TMP使用项目E盘`.tmp/task-temp`。脚本只操作独立原型与合成示例，不连接业务API或数据库。首次失败探针与最终记录分别保存，不删除失败历史。

`redesign-capture.cjs 3`验证三尺寸四视图；`redesign-contrast.cjs final`只抽测可确定实底的文本，不确定背景另列；A/B/C交互分别运行；finalize只在前述检查通过后生成比较图和摘要。
