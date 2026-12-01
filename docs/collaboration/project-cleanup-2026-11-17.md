# 项目残留目录清理

日期：2026-11-17。执行者：GPT Codex。用户授权清理 `.agent` 及确认无用的项目残留。配置迁移开发自检完成，`awaiting_glm`；独立验收 `not run`。本次不改变 H2 或产品门禁。

## 实际结果

- `.agent` 已退出项目根目录。其唯一文件 `handoff.json` 仍在使用，已原样迁至 [.agents/handoff.json](../../.agents/handoff.json)；旧 `skills` 为空目录。
- 通用交接运行器、既有配置测试、SKILL 和接入说明统一使用 `.agents/handoff.json`。显式 `--config` 仍可用；旧项目升级此技能时须迁移配置或显式指定旧文件，避免采用默认账本。移除 `.gitignore` 中已无用途的 `/.agent/skills/` 规则。
- 原 `.tmp/kei-handoff` 账本、阈值、信号和技能路径保留；`.codex/hooks.json`、协作状态和产品实现不在修改范围。历史报告中的旧路径按当时事实保留，以本记录和[技能目录迁移](context-handoff-path-migration-2026-11-17.md)定位当前入口。
- 20 个缓存目录退出原位置：Python `__pycache__`、mypy、ruff、pytest 缓存，共 105 个文件、72,829,805 字节（约 69.46 MiB）。它们可重新生成，未来运行工具可能再次出现。

自动安全审查拒绝了批量永久删除，返回 `blocked by policy`，未提供更具体理由；本轮改用可恢复移动。上述缓存与旧 `.agent` 保存在 `E:/Codex存储/KEICurator/.tmp/project-cleanup-20261117/quarantine/`，**没有释放这些文件占用的磁盘空间**。

## 扫描与保留范围

扫描 27,923 个文件；不深入 `.git`、`node_modules`、`.venv`，不跟随 Junction 或符号链接。另检查源码/文档/设计目录中的 `.bak/.old/.orig/.rej/.tmp`、编辑器备份及系统垃圾文件，未发现额外候选。未把“未跟踪”“被忽略”或“目录名含 tmp”直接视为无用。

保留仍有用途的设计稿、Playwright 浏览器及设计工具二进制、依赖环境、运行数据、交接账本、冻结候选和验收证据。`.tmp` 中多处路径被现行交接与历史报告引用，未整体清空；`frontend/dist` 也未作为无用文件删除。

## 验证与恢复

交接行为测试 24 项通过；跨项目测试 1 项通过，覆盖两个隔离项目；技能结构校验通过；协作 `check` 在迁移前后通过（revision 7）。新配置与旧配置字节相同，读取结果保留原账本目录和项目信号。实际桌面自动触发没有在本轮重新验收。

首次调用系统 Windows PowerShell 子进程被其执行策略拒绝，原日志保留；随后通过当前可用 PowerShell 入口完成协作检查，没有修改执行策略。

扫描清单、迁移前像、验证日志、移动清单及本次候选保存在 `E:/Codex存储/KEICurator/.tmp/project-cleanup-20261117/`。`moved.json` 逐项记录来源和隔离位置；仅在原位置不存在且确认无需保留新生成文件时才恢复。配置迁移需要同时恢复旧配置路径、运行器和技能说明，不能只把旧目录移回。此前交接候选保持原样，不回写哈希。

未安装清理软件，使用已有 Git 和文件工具核对范围；参考 [Git 官方仓库](https://github.com/git/git)及[清理命令说明](https://git-scm.com/docs/git-clean)，未执行全仓 `git clean`、提交、推送或数据库测试。
