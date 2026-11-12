# P0.1 开发者自检

执行者：GPT（Codex）。日期：2026-11-09。

这些结果属于开发者自检，不能替代用户指定的 GLM 测试链路和独立代码审查。

## 最终结果

| 检查 | 实际结果 | 证据 |
|---|---|---|
| 依赖同步、Ruff、格式、mypy、pytest | 通过；2 项接口测试通过，最终无警告 | `E:\Codex存储\KEICurator-review\P0.1\evidence\checks.log` |
| 真实 HTTP 启动/终止后重启 | 两个独立子进程周期均得到健康接口 200，OpenAPI 和文档 200 | 同目录 `http-smoke.json`、`uvicorn-cycle-1.log`、`uvicorn-cycle-2.log` |
| 项目外目录导入 | 从 E 盘临时目录用已安装的环境导入 `kei.bootstrap:create_app` 成功 | `http-smoke.json` |
| 正式 PowerShell 启动入口 | `scripts/backend.ps1 serve -Port 8877` 实际运行；三个 HTTP 入口均 200；实际只监听 127.0.0.1 | `serve-entry.json` |
| Ctrl+C 停止 | 终端记录到 Uvicorn shutdown complete；服务已停止 | 本轮终端输出，GLM 应自行重复操作并保存其证据 |
| Git 排除本地技能 | `git check-ignore` 命中两个技能路径；没有技能文件加入索引 | 实际 Git 检查；GLM 应复核 |

环境：Windows，Python 3.12.10，uv 0.11.7。当前主要锁定结果为 FastAPI 0.162.2、Pydantic 2.14.3、Uvicorn 0.54.0、Starlette 1.10.0、httpx2 2.16.0、pytest 9.2.0；以 `backend/uv.lock` 为完整依据。

虚拟环境与依赖位于项目 `backend/.venv`；uv 缓存、构建临时文件显式放 `E:\Codex存储\工具缓存\KEICurator`。已有系统 Python/uv 从原安装位置读取，未向 C 盘安装项目依赖。

## 自检过程中处理的事项

- 测试文件未写入完成时曾触发 pytest 无用例退出；完成两项测试后重新执行。
- 测试文件有一处格式检查失败，按 Ruff 格式化后复查通过。
- 原测试依赖触发 Starlette 弃用警告。核对官方文档与实际安装源码后改用 `httpx2`，重锁并重新检查，最终无警告。

没有将开发过程中的失败记成最终通过，也没有跳过失败检查或屏蔽警告。

## 未执行

GLM 独立验收、DSH/dsh-browser-cdp 浏览器测试、阶段双轴代码审查均未执行。真实数据库、数据源、Roboflow、周期更新、Agent、前端和部署均不在 P0.1 范围内，不给出这些能力的通过结论。
