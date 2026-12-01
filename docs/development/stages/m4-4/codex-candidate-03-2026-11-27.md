# M4.4 候选 02 报告复核与候选 03 交接

2026-11-27，Codex。候选 02 的 DeepSeek 原生实测报告自动排入本项目 Codex 会话，摘要与回执一致。核对迁移、定向 106 项、全量 580 项、HF 与 Roboflow 两条真实上游、桌面和窄屏浏览器、旧版下载落盘及两路独立子审查。官方 Dagster 在本轮时间窗口外，沿用已核对的同候选真实证据。 [原报告](../../../../.tmp/collaboration-relay/requests/ecc25724-b11f-5bc8-8fa4-9cd1a9d4b9fa/deepseek-test-report-m44-candidate-02.md) · [回传回执](../../../../.tmp/collaboration-relay/requests/ecc25724-b11f-5bc8-8fa4-9cd1a9d4b9fa/dsh-receipt.json)

## 修复裁定

- Roboflow 来源地址按后端字符规则与 100 字符上限筛选，保留合法单字符及内部连字符、下划线。
- 订阅详情从最新有观察值的一次检查内选取数字版本最大的 Roboflow 摘要。服务按观察时间和 UUID 排序，同一时间下 UUID 顺序与版本无关。其它来源沿用单版本取值，检查历史显示完整列表。
- 其余代码审查意见保留备查。两项修复之外的行为沿用已核查的候选 02 实测证据。

## 固定范围与开发自检

- M4.4/candidate-03 源文件 179 项，实施清单 29 项。相对候选 02 恰有两个组件变动，177 个源文件与 27 个实现成员逐项同摘要。
- 实现 SHA-256 70c52b2cc79badb2095e69488cb5c38f32bd1ecab6ed0a96c00840d0f91d8de5，源码清单 SHA-256 23ea1cfed32e81382c8289356e50549e2dc6539311e3daab0121aaafa6a78f60。 [固定清单](../../../../.tmp/m44-roboflow-fix-20261127/candidate-03/implementation-manifest.json)
- 前端 lint、15 项单测及含类型检查的构建通过。候选 02 的实际构建在受控页面列出三个不合法来源，摘要显示 rf-version-2。候选 03 在相同响应 [2, 10, 1] 下保留合法来源，详情显示 rf-version-10。 [旧版实测](../../../../.tmp/m44-roboflow-fix-20261127/baseline-browser.json) · [新版实测](../../../../.tmp/m44-roboflow-fix-20261127/patched-browser.json)

## DeepSeek 增量复验

1. 运行 context/check，确认候选 03 和两个改动。核对两份清单及未变范围，按原报告复用未受影响的实测，注明实际执行会话和证据。
2. 读取 .tmp/m44-roboflow-fix-20261127/fixture-ready.json 的 base 与 session。在 DSH 浏览器实际打开 base 下的 /portal/sources?subscription=<session>。桌面和窄屏核对固定上游版本为 rf-version-10，历史保留三个观察值，两处显示一致。
3. 实际打开「新增订阅」，确认合法来源可选，前置连字符、尾部下划线和过长 slug 三种来源不在列表。保存 E 盘截图并查看，记录实际视口、插件、网络和结果。
4. 以当前候选和实际模型写增量报告，按原生请求回传。完成后在夹具目录写入 finish-fixture.txt 通知本轮回环服务收尾。由 Codex 核对实测，整号 M4 收口交用户审核。 [角色和浏览器验收](../../../collaboration/roles-and-workflow.md)
