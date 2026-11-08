# 后端运行底座

当前阶段 P0.1，仅提供服务进程健康检查和默认 OpenAPI 文档；数据库、采集、数据质量、权限与 Agent 尚未实现。

需要已有 Python 3.12、uv 和 PowerShell。项目放在 `E:\Codex存储` 内，从仓库根目录执行：

```powershell
.\scripts\backend.ps1 sync
.\scripts\backend.ps1 check
.\scripts\backend.ps1 serve
```

默认仅监听本机 `127.0.0.1:8000`，可以用 `-Port 8001` 换端口；Ctrl+C 停止。所有操作先按 `uv.lock` 同步环境，`check` 依次运行 Ruff、格式检查、mypy 和 pytest。任一检查失败即返回失败，不自动修正代码或锁文件。

- 健康接口：`http://127.0.0.1:8000/api/v1/health`
- 交互文档：`http://127.0.0.1:8000/docs`
- OpenAPI：`http://127.0.0.1:8000/openapi.json`

健康响应为 `{"status":"ok","service":"kei-curator"}`。它表示当前服务能够响应，不证明外部依赖和数据处理能力可用。

虚拟环境在 `backend/.venv`，uv 缓存和临时目录在 `E:\Codex存储\工具缓存\KEICurator`。脚本禁止自动下载 Python，使用已有系统解释器，不改变用户的 HOME 或全局安装位置。系统 uv/Python 可以从现有 C 盘安装位置读取；项目不向那里安装依赖。

依赖声明位于 `pyproject.toml`，解析结果在 `uv.lock`。当前仅验证 Python 3.12 的最小后端；后续数据处理和 Agent 依赖需要各自阶段验证兼容性。

P0.1 的历史范围见 [Spec](../docs/collaboration/records/P0.1/SPEC.md)。用户已调整为小阶段自检后继续，大阶段结束再交 GLM 全量测试与审查；当前状态见 [协作入口](../docs/collaboration/CURRENT_STATE.md)。
