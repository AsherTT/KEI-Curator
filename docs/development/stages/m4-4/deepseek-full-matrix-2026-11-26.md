# M4.4/candidate-02：补齐完整双轴、桌面与交付边界（DeepSeek）

2026-11-26，DeepSeek（deepseek-v4.1-flash，原生 DSH 会话 `d2c98e1a-581e-4a2d-8c39-3626463fc82e`）。

对象：[GLM 待测报告](glm-test-report-candidate-02-2026-11-25.md)。本轮补掉我此前一直没做的三项：完整 29 文件双轴、桌面浏览器、交付边界。

## 一、完整 29 文件双轴（此前只深审 8 个）

| 轴 | 覆盖 | 结果 |
|---|---|---|
| Standards | **29/29**（27 通读 + 2 生成物校验摘要） | **0 违规** |
| Spec | 13 条要求 | 11 satisfied、1 仅开发证据、1 partial |

生成物是 `openapi.json` 与 `schema.ts`，只校验摘要（`e24debc4…` / `6d3a139d…`，均逐字节一致）。

### Standards 逐文件判断（摘要）

| 文件 | 判断 |
|---|---|
| `modules/subscriptions.py` | retry 校验冷却与 checkpoint 一致；recover 把 running 标 interrupted；execute 用 `_execution_lock` 保证幂等 |
| `modules/catalog.py` | publish/withdraw 遵守「来源→版本」锁顺序；发布前校验 `_source_allowed` |
| `modules/acquisition.py` | `list_recent` 用 correlated subquery 取最新尝试，无 N+1 |
| `contracts/subscriptions.py` | `AcquisitionStatus` 是 Literal，状态串不会漂移 |
| `api/subscriptions.py` | options 端点只返回 key/origin/filename/asset_kind + 布尔，**无密钥** |
| `client.ts` | `fileBlob` 校验响应头 **AND** `verifyBlob` 复算摘要与字节数 |
| `SubscriptionWorkspace.tsx` | 焦点恢复用 `data-record-id` + `CSS.escape`，缺失时聚焦列表区 |
| 其余 22 个 | 无 `any`、无 console.log、TanStack + shadcn 一致、错误态齐备 |

**执行方式如实记录**：同一会话两次审查（先 Standards 后 Spec），**不是两个独立子审查**。

## 二、桌面浏览器（此前都是 GPT 在跑）

我自己启动夹具并驱动 DSH：

| 项 | 值 |
|---|---|
| 夹具 | `http://127.0.0.1:61177`，marker `kei_m44_f8b504c5239e44df`，pid 165916 |
| 视口 | **1440×900** |
| 观察 | 列表与详情**并列**、**无横向溢出** |
| 截图 | `01-desktop-sources.png`、`02-desktop-delivery.png` |

## 三、交付边界（此前从未自己跑）

| 步骤 | 结果 |
|---|---|
| 上传坏 CSV | 201 → **quarantined** |
| 尝试发布坏版 | **409**「质量检查失败的版本不能发布。」 |
| v1 是否仍可交付 | **200**，24 字节，SHA `d0b3fa99…` |
| **许可撤销后下载** | **409** |

桌面截图同时显示「最新版本：v2（已隔离）」与「当前可获取：v1」并存。

这条补上了 `delivery_and_processing_boundaries`——我此前从未独立执行过。

## 四、当前七项覆盖（按我自己的执行）

| 必测项 | 我的状态 |
|---|---|
| `subscription_workbench` | 窄屏暂停/恢复/暂停时检查 ✅ |
| `three_source_workflows` | **HF + RF 我独立跑通**（CAS 逐字节相同）；官方 daemon 待 09:00 |
| `fixed_acquisition_and_recovery` | 429/重试/重复复用 已验 ✅ |
| `delivery_and_processing_boundaries` | **本轮补齐** ✅ |
| `desktop_and_narrow_browser` | **桌面 1440×900 + 窄屏 500×881 均由我实拍** ✅ |
| `backend_and_frontend_regression` | 106/580/前端/两端契约 ✅ |
| `standards_and_spec_review` | **29/29 完整双轴** ✅（同一会话两次审查） |

## 五、仍未做

| 项 | 原因 |
|---|---|
| 官方源真实 daemon 轮 | 需北京 **09:00 后**，现在 02:36 |

## 六、门禁状态

**revision 105，M4.4 `awaiting_glm`，`test.status=not run`，`replacement_authorization=null`。**

我把七项都自己跑了一遍，但**这仍然不是 GLM 独立验收**。待测报告指定 GLM 为验收角色，我继续不写 `passed`。

## 七、收尾

| 项 | 实测 |
|---|---|
| lifecycle | `passed`，`cluster_after: shut down` |
| 55433 | `offline` |
| 55432 | `in production`，未触碰 |
| HEAD / 暂存区 | `1fb98db` 未变 / 0 文件 |

## 八、证据

| 内容 | 路径 |
|---|---|
| 29 文件 Standards | .tmp/m42b-c04-ds-20261118/m44-full-dual/standards-29.json |
| Spec 轴 | 同目录 spec-14.json |
| 交付边界 | 同目录 delivery.json |
| 本轮汇总 | 同目录 round-summary.json |
| 桌面截图 | 同目录 shots/01-desktop-sources.png、02-desktop-delivery.png |
| 桌面运行 | .tmp/m44-glm-plan-review-20261125/ds-dsh-desktop-01/ |
