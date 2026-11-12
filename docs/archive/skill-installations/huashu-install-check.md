# Huashu Design 安装核对

## 2026-11-10：更新至 3.3.0

用户明确要求更新并重新开始设计选择。官方 [v3.3.0 Release](https://github.com/alchaincyf/huashu-design/releases/tag/v3.3.0) 的 tag 指向 `e8d1148a80d5a281d4247cffe320add3df017928`，MIT 许可保留。

- 实际安装位置仍为 `E:\Codex存储\KEICurator\.agents\skills\huashu-design`，`SKILL.md` 声明 3.3.0；445 个文件与该提交的官方归档逐字节一致。
- 旧安装与原固定 3.2.0 源仓比较，统一文本换行后内容一致；没有本地定制遗漏。新版新增 5 个文件、修改 38 个文件，无删除，主要增加截图打磨与稳妥轨道，并非新增整批视觉风格。
- 旧技能完整备份：`E:\Codex存储\_skill-sources\huashu-design-backup-3.2.0-20261110`。归档下载、安装暂存与校验文件均在 E 盘，未向 C 盘安装或配置新依赖。
- 完整性证据：`E:\Codex存储\KEICurator\.tmp\skill-update-3.3.0\expected-manifest.json`、`verification-after.json` 和 `normalized-diff.json`。旧副本保留回退条件，不覆盖历史证据。
- 使用 E 盘偏好目录与临时目录，Python `-B` 成功执行 learn 查询、外观账本读取与能力探测。当前没有已批准设计，账本不登记最终交付；用户对首轮排版的反馈仅按原话记为本项目偏好。
- Python Playwright 仍缺失；本次未验证新版 `polish.py` 的截图执行，也未宣称全媒体导出可用。下一轮原型使用已存在的 Node Playwright/Edge 时须按新版打磨要求逐屏查看并记录真实过程。

本轮已直接读取新版主文件、方向、网页模块和提问流程；宿主技能目录预计下一轮自动刷新。技能仍被 Git 忽略。

## 历史初装核对（2026-11-09）

核对日期：2026-11-09。执行者：GPT（Codex）及其只读核对代理。

### 初装结论

技能文件安装完整，当前 Codex 会话的可用技能列表已识别 `huashu-design`。它是项目级本地技能，未加入 Git；截图、PPT、视频等可选功能尚未完成全链路验收，不能与文件安装混为一谈。

实际加载位置：`E:\Codex存储\KEICurator\.agents\skills\huashu-design`。

入口：[SKILL.md](../../../.agents/skills/huashu-design/SKILL.md)。版本：3.2.0；SKILL 与 package.json 一致。

### 初装完整性

- 固定来源：[alchaincyf/huashu-design](https://github.com/alchaincyf/huashu-design)，提交 `b2460b031c33ff32d2bf3b97263527daa231e4de`。
- 校验用源副本：`E:\Codex存储\_skill-sources\huashu-design`。它不是实际技能加载目录；副本 HEAD 与固定提交一致，工作区干净。
- 对照全部 440 个源仓跟踪文件：188 个字节一致，252 个仅检出换行 CRLF 差异；缺失、实质变化、额外文件均为 0。
- 包含 references 43、scripts 41、assets 322、demos 23 个文件；SKILL 引用的 28 个本地路径均存在；14 个 Python 脚本静态语法解析通过。
- `git check-ignore .agents/skills/huashu-design/SKILL.md` 命中根忽略规则；`git ls-files .agents/skills` 为空。

### 初装实际运行核对

先检查 `capabilities.py` 源码，确认它是只读探测，再显式设置 E 盘 `HUASHU_DESIGN_HOME` 与临时目录，用 Python `-B` 运行。脚本成功退出，检测到 Node/npx；未检测到 Python Playwright 或 PATH 内的 ffmpeg。

输出保存在 `E:\Codex存储\KEICurator-review\P0.1\evidence\codex-report-audit\huashu-capabilities.json`。这个脚本不能完整发现宿主自带工具，其 T0 结论不是全部功能能力证明。

### 初装可选运行依赖

- 系统与当前后端 Python 没有 Python Playwright/Pillow/python-pptx。已有桌面运行时有 Pillow 与 python-pptx，可按需使用，Python Playwright 仍未发现。
- 桌面已有 Node 工具依赖，但技能目录自身的裸模块导入不能直接解析 Playwright、pptxgenjs、pdf-lib、sharp；正式使用对应脚本时需正确接入可用运行时，或在 E 盘安装所需依赖。
- Chrome/Edge 文件存在，但本次没有启动浏览器、生成视觉稿、截图或导出；DSH 插件注册状态未核对。

本轮没有重装技能或安装所有可选依赖。下一次实际做前置原型时，先准备那项任务需要的环境并验证真实截图；不需要为了本次安装检查配置视频等无关能力。

后续工具可能默认将偏好和外观账本写入用户目录，执行前继续设置 `HUASHU_DESIGN_HOME=E:\Codex存储\KEICurator\.huashu-design`，缓存、浏览器临时目录和输出同样保持在 E 盘。
