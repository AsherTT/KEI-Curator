# M4 人工审核材料

2026-11-27，M4.4/candidate-03。Codex 已核对 DeepSeek 两轮原始证据，技术复核通过。现停在整号 M4 用户审核，当前协作账本维持提交前停点。

## 交付与验证

- 候选 02 完成本轮独立工程、上游、桌面和窄屏及双轴审查。迁移往返通过，后端定向 106 项、全量 580 项均通过。前端 15 项、lint、类型与构建通过，OpenAPI 和 TypeScript 契约与固定版本一致。Hugging Face 与 Roboflow 实际固定获取通过，官方 Dagster 沿用已核实的同候选真实运行。旧版下载为 24 字节，复算 SHA-256 和固定样本一致。
- 候选 03 只修正 Roboflow 来源地址筛选和多版本摘要。开发自检和 DeepSeek 增量实测都显示合法来源保留，三种非法地址被过滤，详情显示 rf-version-10 且完整保留三条观察。桌面和窄屏的原始记录已核对。DSH 第 4 轮原生时间是北京时间 03:19:43–03:25:35，报告保留原始记录。 [候选 03 交接](codex-candidate-03-2026-11-27.md)
- 179 个源文件、29 个实现成员及 11 个固定证据逐项匹配，候选 03 相对候选 02 只有两个组件变化。测试夹具端口已释放，55433 已离线。
- 其余审查意见包含少量代码重复和契约耦合，原报告留档。本轮实测与增量复核未发现需继续修正的功能失败。

## 自动报告与接续

两份报告由指定 DSH 原生会话执行并自动排入本项目接收队列。原生队列的接收会话、请求号和报告 SHA-256 已核对，本轮 Codex 已从 E 盘回执复核。CLI 返回的恢复警告表明非活动 Codex 会话自动唤醒尚未证实。数据中台与评测集中台分别使用自己的会话、队列目的地和请求目录。 [派发、回传和接续](../../../collaboration/dsh-report-relay.md)

Codex 报告路由沿已经验证的接棒记录解析。DSH 现场监测已运行，两个真实请求都在容量阈值之前完成。DSH 的容量轮换以隔离宿主的原生测试模型复验为证，真实桌面接续以实际达到阈值后取得的原生后继回执为准。

## 审核对象

- 分支 codex/m3-processing，HEAD 1fb98dba2812771faf459e42c50c5f1fb55cf6c4。
- 实现清单 SHA-256 70c52b2cc79badb2095e69488cb5c38f32bd1ecab6ed0a96c00840d0f91d8de5。 [冻结清单](../../../../.tmp/m44-roboflow-fix-20261127/candidate-03/implementation-manifest.json)
- [候选 02 原报告](../../../../.tmp/collaboration-relay/requests/ecc25724-b11f-5bc8-8fa4-9cd1a9d4b9fa/deepseek-test-report-m44-candidate-02.md) · [候选 03 增量报告](../../../../.tmp/collaboration-relay/requests/97aba4e0-80f1-57c2-83f0-bf58d61c021a/deepseek-incremental-test-report-m44-candidate-03.md) · [独立验收回执](../../../../.tmp/m44-roboflow-fix-20261127/m4-review/deepseek-test-receipt-candidate-03.json)

独立测试按用户指定的 DSH 会话登记。Codex 技术复核在本轮完成，正式复核栏在 M4 人审核对当前执行者和阶段结果后登记。提交、推送、合并和部署各按用户授权。
