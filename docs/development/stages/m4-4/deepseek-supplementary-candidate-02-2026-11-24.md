# M4.4/candidate-02：GPT 所列缺口的独立补验（DeepSeek）

2026-11-24，DeepSeek（deepseek-v4.1-flash，原生 DSH 会话 2cd723e7-41b9-42d6-b718-6724b16ccb6a）。

对象：[GPT 对候选 02 的复核](codex-review-candidate-02-2026-11-24.md)。该文档列出三项待补：独立旧版下载、候选 02 桌面焦点、完整 M4 双轴审查。**三项本轮全部补做。**

## 结论

| GPT 所列缺口 | 本轮结果 |
|---|---|
| 独立下载可交付旧版并核对摘要 | **passed** |
| 候选 02 桌面焦点复验 | **passed**（1440×900） |
| 完整 M4 双轴审查 | **passed**（Standards 0 违规；Spec 11 项，1 项 partial） |

## 一、独立旧版下载

用 GPT 提供的 `seed-deliverable.py`（--port 8099 --marker kei_m44_dsaccept）在受保护环境准备同源表格资产与一个合成 CSV 原件：

| 项 | 值 |
|---|---|
| 资产 | M44 Old delivery 16f6762d |
| 版本 | v1（已发布） |
| 字节 | 24 B |
| 种子 SHA-256 | d0b3fa99e8261b0ee5902e051ef8f2368141457c46d1dedb5ead94a38eff41f6 |

**浏览器内实际下载并复算**：`GET /api/v1/versions/fe45ea0c-…/download` → **200**，24 字节，SHA-256 与种子**完全一致**，内容为 `region,value\nprevious,4\n`。

**UI 点击路径**：点「获取 v1」→ `/download` 200，界面提示「v1 已核验并交给浏览器保存」。

**坏新批次隔离**：

| 步骤 | 结果 |
|---|---|
| 上传损坏 xlsx | 201，状态直接 `quarantined` |
| 尝试发布坏版本 | **409**「质量检查失败的版本不能发布。」 |
| 旧版是否仍可交付 | **200**，24 字节，SHA 匹配 |
| UI 呈现 | 「最新版本：v2（已隔离）」「当前可获取：v1」并存 |

即坏批次被正确隔离，且**不阻断上一可交付版**。

## 二、候选 02 桌面焦点

本会话运行时在每次 `page.goto` 后把视口重置为 500×881，故每次导航后重新施加 1440×900。

| 路径 | 结果 |
|---|---|
| 桌面行 → 详情 → Escape | 焦点回到**原行** `4c598356-7831-4e44-a916-ade46e2f7401`（BUTTON） |
| 桌面直达详情 → 返回列表 | 焦点落到**列表区域**（`aria-label=获取任务列表`、`tabindex=-1`） |

与窄屏行为一致，两条分支在桌面同样成立。截图 `02-desktop-focus.png`（1440×900）显示焦点环。

## 三、完整 M4 双轴审查

审查范围是**完整 29 项实现**，不只是两文件增量。

**Standards 轴**：逐文件读取 27 个 .py/.ts/.tsx 成员，检查仓库约定。

| 检查 | 结果 |
|---|---|
| TS `: any` | 0 |
| console.log/debug | 0 |
| TODO/FIXME/XXX | 0 |
| Python 裸 `except:` | 0 |

另核实 Spec 明列的复用要求：所有订阅组件使用 `@/components/ui/*`（shadcn）与 `@tanstack/react-query`；`invalidateQueries` 出现在详情、获取、对话框三条变更路径，实现按目标失效重读；`components.json` 存在，依赖已声明。`subscriptions.py` 有一处 `typing.Any`，用于 JSON 载荷边界，可接受。

**Spec 轴**：把 spec.md 验收段逐条映射到证据。

| 要求 | 状态 |
|---|---|
| 官方/HF/Roboflow 真实入口 | **partial**：官方真机走通；HF/RF 沿用 M4.2b/M4.2c 已验收证据 + 受控夹具 |
| 订阅创建、日计划、手动检查 | pass |
| 无变化 | pass（outcome=unchanged） |
| 缺凭据 | pass（RF 缺 key 有明确反馈） |
| 许可撤销 | pass（403 + 明确原因 + 可恢复） |
| 429 与中断恢复 | pass（重试后 completed changed） |
| 重复请求 | pass（复用同一已登记版本） |
| 坏新批次及上一可交付版 | pass（本轮补齐） |
| 桌面与窄屏实拍 | pass（500×881 与 1440×900） |
| 既有来源管理、资产、M3 | pass（M3 打开指定固定输入） |
| 后端回归与前端契约 | pass（580/106 沿用，前端本轮重跑） |

## 四、仍未覆盖（如实）

**真实 HF 与 Roboflow 上游**：本轮未重新打真实上游，沿用 M4.2b/M4.2c 的已验收证据与受控夹具。这是 Spec 轴唯一的 partial 项。

## 五、收尾

| 项 | 实测 |
|---|---|
| fixture 8099 | 已停止、端口释放 |
| 55433 | 已停库、无 listener、postgres 进程 0 |
| 55432 | in production，未触碰 |
| HEAD / 暂存 | 未变 / 空 |

## 六、证据

| 内容 | 路径 |
|---|---|
| 证据根 | .tmp/m42b-c04-ds-20261118/m44-c02-verify2/ |
| 种子结果 | seed.json |
| 坏版本验证 | bad-version.json |
| 补充验证汇总 | supplementary.json |
| 双轴审查 | dual-axis.json |
| 截图 | shots/01-old-version-deliverable.png、02-desktop-focus.png |
