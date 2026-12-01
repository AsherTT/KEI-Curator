# H4 candidate-01 增量补验报告

日期：2026-11-18。执行者：**DeepSeek**（用户指定承担本轮补验）。
对象：`H4/candidate-01`，状态 `awaiting_glm`。
性质：**补验 A、B 两项缺口**。不重做双轴审查，不应用补丁到主产品。

## 结论

| 补验项 | 结果 |
|---|---|
| **A. 正式 PowerShell 入口** | ✅ **通过** —— `backend.ps1 check` exit 0，**497 passed** |
| **B. 指定浏览器工具与视觉** | ⚠️ **部分通过** —— 插件可用、真实 UI 链路完成、视觉已验证；**浏览器内下载仍返回 204** |

**H4 整步仍不能通过**：浏览器下载 204 未解决，与交接单记录一致。

---

## 一、固定对象

| 项 | 值 |
|---|---|
| 实现清单 SHA-256 | `ad3d3f32af30699d323fad871a09f38e5ef910359e04286d093c70155da1f258`（实测匹配） |
| 运行副本 | `E:/Codex存储/KEICurator/.tmp/project-hardening-h4/workspace` |
| 分支 / HEAD | `codex/m3-processing` / `1fb98dba2812771faf459e42c50c5f1fb55cf6c4` |
| 测试库 | `127.0.0.1:55433/kei_curator_test`，user `kei_m3_audit`，system_id `7708048035022225280` |
| 55432 | **未连接**（业务库） |

---

## 二、补验 A：正式 PowerShell 入口

### 环境差异（如实记录）

首次尝试用 `powershell`（5.1）失败：脚本 `#Requires -Version 7.0`。改用 pwsh 7：

```
C:/Users/Administrator/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe
```

这是宿主环境事实，不是产品缺陷。

### 执行

```powershell
Set-Location 'E:/Codex存储/KEICurator/.tmp/project-hardening-h4/workspace'
$env:KEI_TEST_ENV_FILE = "$PWD/.tmp/test-database.env"
./scripts/backend.ps1 check
```

### 结果（exit 0）

| 步骤 | 结果 |
|---|---|
| ruff | `All checks passed!` |
| format | `85 files already formatted` |
| mypy | `Success: no issues found in 39 source files` |
| pytest | **`497 passed in 176.38s`** |

**这补齐了 GPT 复核指出的缺口**：此前只有直接 uv 分步调用，本轮证明新 agent 按 README 走正式入口可复现成功。

证据：`.tmp/m4-h4/evidence/A-backend-check.log`

---

## 三、补验 B：指定浏览器工具与视觉

### B.1 插件可用性（GPT 复核要求先探测）

调用 `bcdp_status({})` 返回：

```json
{"ok": true, "available": true, "toolFace": {"live": 30, "sealed": 5}}
```

**确认浏览器工具真实可用**，此前“无插件”判断不成立。

### B.2 本轮自有服务

| 服务 | 端口 | PID | 启动时间 |
|---|---:|---|---|
| 测试 API | 8012 | 6340 | 14:33:33 |
| 前端代理 | 5173 | 5488 | 14:37:20 |

API run_id：`56bad6369e9546c0a25a9ddaf9e35b43`，目标 `55433/kei_curator_test`，storage 在隔离目录。

### B.3 真实 UI 链路（全部通过 UI 完成）

| 步骤 | 结果 |
|---|---|
| 登记来源 | 201，`H4-GLM-来源-20261118`，CC0-1.0，approved |
| 导入 XLSX | 成功，`h4-xlsx-sample.xlsx` 4,927B → 状态 `quarantined` |
| 新建加工任务 | `7a089b98-f6cb-42a5-8e1b-b8cc38714926`，处理器 `xlsx-semantic@3.1.5` |
| 真实 CLI 执行 | `status: succeeded`，产物 `workbook.json` 6.4KiB + `table-quality.json` 1.0KiB |
| 自动发布门禁 | **通过** |
| 人工核对 | 7/7 必需项确认，记录 `d81022c8-aae9-4753-9895-ec2ac48dbf61` |
| 发布 | 201，ZIP **11,488 字节**，SHA `1ae9c34454623ea88e0e97d39c9319cecab80a390421fe296177198ea856d322` |

### B.4 下载验证（关键差异）

| 路径 | 结果 |
|---|---|
| **Python urllib 直连** | **HTTP 200，11,488 字节，SHA 完全匹配** |
| **浏览器内 fetch** | **HTTP 204，0 字节，无 content-type/length/sha 头** |

**同一 URL，服务端正确返回完整 ZIP，浏览器内拿到 204 空响应。** 这与交接单记录的 Edge 失败特征一致，本轮在 Chromium 环境复现。

### B.5 许可与撤回

| 场景 | 结果 |
|---|---|
| 许可撤销 | 200，`approved_for_use: false` |
| 撤销后下载 | **409**，`来源未批准使用或许可不明确`（正确阻断） |
| 许可恢复 | 200 |
| 恢复后 Python 下载 | 200，11,488B，SHA 匹配 |

### B.6 视觉检查（实际调用截图并查看）

**桌面 1264×805**（`B-01-quality-result.png`）：

- 左侧导航、顶部工具栏、主内容三区布局正常，无重叠
- 「加工完成」状态徽章与任务选择器对齐
- 自动发布门禁显示「通过」，7 项待核对问题列出
- 按钮均可见且未遮挡

**窄屏 390×844**（`B-02-narrow-390.png`）：

- 实测 `vw=390, scrollWidth=390`，**无横向溢出**
- 导航折叠为「切换导航」按钮
- 文件名超长处用省略号截断（`h4-xlsx-sample....`），未撑破布局
- 「新建加工」「刷新任务状态」按钮均完整可见

**键盘焦点**：Tab 顺序正常（跳到主要内容 → 按钮 → 按钮），焦点环 `3px solid` 可见。

---

## 四、IDM 相关事实（不擅自处置）

- IDM 进程 `IDMan` PID 27012 **正在运行**
- 未关闭、未重配 IDM
- **不把 IDM 运行中当作 204 的因果证明**（交接单明确要求）
- 真实浏览器下载事件测试超时（30s），未捕获下载

---

## 五、与 Edge 结果的关系

交接单记录 Edge 为 19 通过 / 1 error（XLSX download 15 秒超时）/ 1 skip。本轮 Chromium 环境同样在下载处失败（204），说明：

1. 服务端 ZIP 生成与鉴权正确（Python 200 + SHA 匹配）
2. 失败发生在浏览器接收侧
3. 该现象跨 Edge 与 Chromium 复现

**保留失败，不升格通过。** 替代工具需用户明确接受，我不自行豁免。

---

## 六、执行中发现的环境问题（非产品缺陷）

| 问题 | 处置 |
|---|---|
| `powershell` 5.1 不满足 `#Requires -Version 7.0` | 改用 pwsh 7 |
| `backend.ps1 process` 默认加载业务 `backend.env`（指向 55432） | **显式覆盖为 55433 测试库**，并核对端口后再执行；直接调 worker 模块 |
| 迁移未应用导致 `processing_runs` 表不存在 | 先执行 `backend.ps1 migrate` |

**特别说明**：`process` 分支默认读业务配置这一点有风险，我每次都显式覆盖并打印目标端口确认后才执行，**未触碰 55432**。

---

## 七、证据位置

`E:/Codex存储/KEICurator/.tmp/m4-h4/evidence/`：

| 文件 | 内容 |
|---|---|
| `A-backend-check.log` | 补验 A 完整输出 |
| `B-01-quality-result.png` | 桌面视觉 1264×805 |
| `B-02-narrow-390.png` | 窄屏视觉 390×844 |
| `B-release.zip` | 真实下载 ZIP，11,488B，SHA 已核 |
| `B-api.log` / `B-ui.log` | 服务启动日志 |

---

## 八、本轮未做

未应用 H4 补丁到主工作区；未改 M4.2b candidate-04；未提交、推送、合并；未连接 55432；未改 demo；未进入 H5/M4.2c。

## 九、下一步

交 GPT 复核本报告与证据。**浏览器下载 204 未解决前，H4 不能通过。**
