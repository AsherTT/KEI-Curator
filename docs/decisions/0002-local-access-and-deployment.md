# 0002：本机访问与后续部署路径

日期：2026-11-10。依据用户原话：“目前暂时在本机使用，后续打包到docker再进行k8s部署上线”。

## M2 当前范围

使用者是这台电脑的本人，操作系统账号及本机进程属于可信环境。本阶段使用回环监听和浏览器同源保护，不新增账号、密码或多角色管理界面；这不是网络身份认证。没有Origin的本机脚本仍能调用API。

- 前端、后端及PostgreSQL启动入口只绑定回环地址。
- 后端检查实际连接方为回环IP；Uvicorn关闭代理头解析，不根据`X-Forwarded-For`赋予本机身份。
- 复用Starlette的TrustedHostMiddleware，允许localhost、127.0.0.1和带方括号的IPv6回环Host；同时校验端口、重复头及畸形地址。
- 浏览器Origin若存在，须与当前请求协议、Host和有效端口一致。拒绝其它来源、null/file来源、重复Origin及Sec-Fetch-Site的跨源/跨站请求，检查覆盖读写接口。
- Vite代理保留原Host（changeOrigin:false），关闭开发服务跨源访问；前端统一使用相对`/api`地址。自定义开发端口无需放宽到通配来源。
- 响应声明same-origin资源策略、nosniff及no-store，实际文件获取仍逐次执行已有许可、发布状态和原件完整性校验。

没有Origin/Fetch Metadata的本机进程可以操作数据，因此该方案不隔离同机的其他程序或其他操作系统用户。M2不宣称有账号登录、多租户或对外服务能力。不能通过改监听地址直接将此版本当成可公网部署的版本。

## 开源依据

2026-11-10核实[Starlette](https://github.com/Kludex/starlette)未归档，12,717 Star，BSD-3-Clause；最近核实代码提交为2026-11-06的`271c277da0ff64e2048a4d46ecc812b9d61db5f6`。使用既有锁文件安装的Starlette1.10.0，不新增依赖。已比对[官方TrustedHost实现](https://github.com/Kludex/starlette/blob/271c277da0ff64e2048a4d46ecc812b9d61db5f6/starlette/middleware/trustedhost.py)，它负责主机名验证；连接方、端口、Origin与Fetch Metadata由一个集中ASGI入口处理，不在每个业务接口重复。

## Docker 与 Kubernetes

后续交付顺序确定为Docker镜像/本地容器运行验证，再进入Kubernetes部署验收，归入M7部署工作。当前不安装Docker/K8s，也不创建未经验证的部署文件。

容器与集群接入前，须引入适用的身份认证/授权和明确的反向代理信任规则，验证同一份业务门禁；数据库、原件、密钥、备份与恢复另有持久化方案。本机Docker运行数据仍须遵守E盘要求；集群的存储、入口和运维成本在目标环境确定后核实，不把容器启动视为上线验收。
