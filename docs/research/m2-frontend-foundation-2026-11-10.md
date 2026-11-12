# M2 正式前端底座核实

2026-11-10，通过GitHub官方仓库API和npm官方registry核实；Star仅为当日观察值，不表示适配或安全结论。

| 项目 | Star | 最近核实提交 | 采用判断 |
|---|---:|---|---|
| [Vite](https://github.com/vitejs/vite) | 83,902 | 2026-11-10 `b8c8270f` | MIT、未归档，沿用官方React/TS入口，按本项目组织功能目录 |
| [TanStack Query](https://github.com/TanStack/query) | 50,546 | 2026-11-07 `8f6da1e2` | MIT、未归档，处理请求状态/失效刷新；该提交为CI维护，不夸作业务功能更新 |
| [Radix Primitives](https://github.com/radix-ui/primitives) | 19,488 | 2026-10-14 `eb3a2b70` | MIT、未归档，已评估；当前原生dialog足够，暂不引入 |
| [Papa Parse](https://github.com/mholt/PapaParse) | 13,593 | 2026-10-27 `1fcb83c6` | MIT、未归档，近期测试工具升级；用于正确处理CSV引号/换行，避免自己写解析器 |

采用精确版本并保留npm锁文件。React 19.3.1、Vite8.3.7、Query5.107.1、Papa5.7.0；构建/类型生成工具以package.json为准。TypeScript最新7.0.2与当前openapi-typescript7.13.0声明的`^5.x`不兼容，实际选择5.9.3，未使用force/legacy-peer-deps绕过。

选择成熟库解决具体问题，不照搬全栈模板的多用户认证、管理面板或部署配置。正式UI按已选A实现；未实现的采集、Agent、OCR不做假入口。
