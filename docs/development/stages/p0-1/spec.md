# P0.1：后端运行底座

> 历史范围：当前用户要求小阶段自检后继续、大阶段才交 GLM。本文保留当时验收设计，不再阻止后续开发，也不将未执行的 GLM 测试改写为通过。

日期：2026-11-09。开发者：GPT（Codex）。独立验收者：GLM。

## 目标

建立可安装、可启动、可用真实 HTTP 检查的最小后端，供后续逐阶段开发与 GLM 验收。阶段完成后停止，不自动提交、不推送、不继续下一阶段。

## 范围

- Python `src/kei` 包布局与 FastAPI 应用工厂。
- `GET /api/v1/health` 返回 HTTP 200 和 `{"status":"ok","service":"kei-curator"}`，只说明进程能响应，不表示数据库、采集或 Agent 可用。
- 默认 OpenAPI 文档可用：`/docs`、`/openapi.json`。
- uv 锁定依赖，提供 Windows PowerShell 的同步、检查与本机启动入口。
- 运行时采用本机已有 Python 3.12；安装环境、依赖、缓存、临时文件保存在 E 盘，不自动下载 Python 到其它盘。
- 完成必要开发自检，交付运行方法、真实结果及未提交代码快照。

## 不在本阶段

前端设计/实现、PostgreSQL 与迁移、用户身份与业务授权、真实数据获取、Roboflow 连接器、Dagster、Docling、Deep Agents、RAG、容器部署和公网发布。本阶段不创建这些能力的虚假实现或空目录。

## 验收矩阵

| 编号 | 验收要求 | GLM 的验证入口 |
|---|---|---|
| P01-01 | skills 保留本地，Git 候选文件中没有其内容 | `git check-ignore .agents/skills/code-review/SKILL.md`；查看 Git 待加入文件 |
| P01-02 | 已有 Python 3.12 可按锁文件安装包 | `scripts/backend.ps1 sync`；记录 Python 与锁文件版本 |
| P01-03 | 静态检查、类型检查与接口测试通过 | `scripts/backend.ps1 check`，保存实际输出 |
| P01-04 | 独立进程提供真实 HTTP 健康接口 | 启动服务后请求 `/api/v1/health`，核对状态码与 JSON |
| P01-05 | OpenAPI 描述与接口一致 | 请求 `/openapi.json`；在 DSH 使用 dsh-browser-cdp 打开真实 `/docs`，执行健康接口 |
| P01-06 | 入口默认只监听本机，可正常停止/重启 | 启动、停止、重启后重复健康检查；不以本接口判断外部依赖就绪 |
| P01-07 | 包能从项目以外目录导入 | 同步后从 E 盘临时目录通过虚拟环境 Python 导入应用工厂 |
| P01-08 | 代码未经提交，验收对象可固定 | 核对基线/候选快照与哈希，按双轴审查实际差异 |

若 DSH、插件或 GLM 不可用，相关项记录 blocked，本阶段保持待 GLM 验收；开发者不会用自身测试替代。

## 开源参考与适配依据

开发前重新核对 [FastAPI 官方全栈模板](https://github.com/fastapi/full-stack-fastapi-template) 及其 [backend/pyproject.toml](https://github.com/fastapi/full-stack-fastapi-template/blob/master/backend/pyproject.toml)、[应用入口](https://github.com/fastapi/full-stack-fastapi-template/blob/master/backend/app/main.py)。沿用包管理、应用路由和开发检查思路，不整仓复制认证、邮件和前端等当前无关能力。

调研时模板要求 Python >=3.14；本机是 Python 3.12.10，本阶段单独解析并锁定兼容依赖。此结果只证明最小后端兼容，不能据此声称后续整套数据与 Agent 依赖已经兼容。

当前 Starlette TestClient 推荐 `httpx2`；本阶段将它作为测试依赖锁定，避免沿用已弃用的旧 `httpx` 路径。[官方 TestClient 说明](https://starlette.dev/testclient/)
