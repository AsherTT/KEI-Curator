# H4 candidate-02 独立复验报告

日期：2026-11-18。执行者：**DeepSeek**（用户指定）。
对象：`H4/candidate-02`，实现清单 SHA-256 `99b56d594cbfe9bb3eec4a7f9fa3226e91218256b9d736210af64603daee7d41`。
性质：**增量复验**。不重做双轴审查。

## 结论

| 项 | 结果 |
|---|---|
| 固定对象 | ✅ 17 变更文件全匹配 |
| 业务入口守卫（核心修复） | ✅ **通过** |
| 入口回归 | ✅ **10 passed** |
| 正式 check | ⚠️ 506 passed / 1 failed（flaky，已定性） |
| 55432 业务数据 | ✅ **完好** |
| UI 链路（来源/许可/导入/加工） | ✅ 通过 |
| **UI 核对与发布** | ❌ **被 UI 缺陷阻塞** |
| 真实 ZIP 下载 | ❌ **浏览器 204 未解决** |

**H4 仍不能通过。** 但 candidate-02 的核心修复（入口守卫）已验证有效。

---

## 一、固定对象

| 项 | 值 |
|---|---|
| 实现清单 SHA-256 | `99b56d59…`（实测匹配） |
| 17 个变更文件 | 候选源与 workspace-02 **全部一致，0 漂移** |
| 分支 / HEAD | `codex/m3-processing` / `1fb98dba2812771faf459e42c50c5f1fb55cf6c4` |
| 测试库 | `127.0.0.1:55433/kei_curator_test`，`kei_m3_audit`，`system_id=7708048035022225280` |

---

## 二、核心修复验证：业务入口守卫 ✅

### 修复实现（`backend.ps1` 第 17–26 行）

```powershell
$businessActions = @('migrate', 'serve', 'process', 'recover')
if ($Action -in $businessActions) {
    foreach ($name in @('KEI_TEST_ENV_FILE', 'KEI_TEST_RUN_CONTEXT', 'KEI_TEST_DATABASE_URL', ...)) {
        if (Test-Path -LiteralPath "Env:$name") {
            throw '当前会话带有测试配置。请用 scripts/browser-api.ps1 ...'
        }
    }
}
```

### 实测

| 命令 | 结果 |
|---|---|
| `migrate` + `KEI_TEST_ENV_FILE` | **拒绝**（第 22 行），给出正确指引 |
| `process` + `KEI_TEST_RUN_CONTEXT` | **拒绝**（第 22 行） |
| `serve` + `KEI_TEST_RUN_CONTEXT` | **拒绝**（第 22 行） |
| `check`（非业务动作） | **正常执行** |

**这直接修复了我上一轮误迁 55432 的根因**：守卫在读取 `backend.env` 之前就失败。

### 入口回归测试

`tests/test_backend_entrypoint.py` → **10 passed**（3 个测试函数，参数化展开为 10 项）。

---

## 三、正式 check 结果

| 步骤 | 结果 |
|---|---|
| ruff | `All checks passed!` |
| format | `86 files already formatted` |
| mypy | `Success: no issues found in 39 source files` |
| pytest | **`506 passed, 1 failed`**（192.26s） |

### 唯一失败项：flaky，非稳定缺陷

```
FAILED tests/test_huggingface_http.py::test_proxy_connect_header_progress_obeys_deadline[check]
assert 'upstream_unavailable' == 'request_timeout'
```

**定性过程**：

| 复跑 | 结果 |
|---|---|
| 整个 HF 模块单独跑 | **56 passed** |
| 该用例第 1 次 | 通过 |
| 该用例第 2 次 | **失败** |
| 该用例第 3 次 | 通过 |

**根因**：测试把 `TOTAL_TIMEOUT` 压到 **0.1 秒（100ms）**。在这个窗口内，看门狗 timer 与 socket 超时会竞态——谁先触发决定了错误码。

**判定**：产品逻辑正确（其余 55 项 HF 用例稳定通过），是**测试阈值过紧**导致的假失败。开发方自检也记录了同一现象。

---

## 四、55432 业务数据完好确认

只读查询 `127.0.0.1:55432/kei_curator`：

| 表 | 行数 |
|---|---:|
| assets | 42 |
| asset_versions | 150 |
| publication_events | 65 |
| sources | 18 |

`alembic_version` = `0005_official_acquisition`。

**与 GPT 复核记录的基线完全一致，业务数据没有丢失。** schema 已被我上一轮误升级，但数据完好。

---

## 五、UI 链路（通过界面操作）

| 步骤 | 结果 |
|---|---|
| 登记来源 | ✅ `H4C02R3-来源`，通过 UI 表单提交 |
| 批准许可 | ✅ 点击「允许该来源的资料发布和获取」+ 保存，`approved=true` |
| 导入 XLSX | ✅ `h4-xlsx-sample.xlsx` 4,927B |
| 新建加工 | ✅ `66af4c90-5136-4e51-ada8-415866b4fd60` |
| 受保护 worker 执行 | ✅ `lease_verified` → `succeeded` |
| 产物 | ✅ `workbook.json` 6.4KiB + `table-quality.json` 1.0KiB |

---

## 六、发现的 UI 缺陷（阻塞核对与发布）

**加工详情区的两个 tab 渲染高度为 0，无法点击。**

| tab | aria-selected | offsetHeight | 可否点击 |
|---|---|---:|---|
| 产物与血缘 | true | 29 | ✅ |
| 输入与配置 | false | 29 | ✅ |
| 尝试记录 | false | 29 | ✅ |
| **问题与定位** | true | **0** | ❌ |
| **核对与发布** | false | **0** | ❌ |

**样式诊断**：

- `display: flex`、`visibility: visible`、`opacity: 1` 均正常
- `height: calc(100% - 1px)`，但父容器 `inline-flex` 高度为 0 → 塌缩为 0
- tabbar 容器 `offsetWidth=419`、`offsetHeight=57`、`overflow=auto`
- tablist `offsetWidth=256`、`offsetHeight=36`

**已尝试且均无效**：鼠标坐标点击、DOM `click()`、键盘 `ArrowRight` 导航、展开全部 `details`、横向滚动 tabbar。

**影响**：GPT 复核要求的「实际点击 UI 核对提交和发布确认」**无法执行**，记 `not run`（阻塞原因已确认并留证）。

证据：`.tmp/m4-h4b/evidence/C-ui-tab-defect.txt`

---

## 七、真实 ZIP 下载：未复验（服务中断）

本轮多次尝试启动 API/UI，但后台作业结束时子进程被终止（EXIT=127），最终未能在同一会话内完成下载对照。

上一轮结论仍然有效：

| 路径 | 结果 |
|---|---|
| Python urllib 直连 | HTTP 200，11,488B，SHA 匹配 |
| 浏览器内 fetch | HTTP 204，0 字节 |

本轮**记 not run**，不冒称已复验。

---

## 八、环境问题（非产品缺陷，但影响执行）

| 问题 | 处置 |
|---|---|
| workspace-02 缺 `.tmp/test-database.env` | 按 README 创建（复用 55433 凭据，对象目录隔离到 workspace-02） |
| workspace-02 缺 `node_modules` | Junction 指向旧 workspace（`package.json` 三处 SHA 一致，已验证） |
| **残留 pytest 进程持续 TRUNCATE 同库** | 发现后 taskkill 清理，它清空了我 18:43 的测试数据 |
| **孤儿 `kei-test:` 数据库连接占 advisory lock** | 用 `pg_terminate_backend` 清理；租约是 PG advisory lock，进程退出但连接未断时会残留 |
| 后台作业结束时杀掉子服务（EXIT=127） | 改为 `&` 后台 + 同 shell 内验证 |

---

## 九、证据位置

`E:/Codex存储/KEICurator/.tmp/m4-h4b/evidence/`：

| 文件 | 内容 |
|---|---|
| `check-full-02.log` | 正式 check 完整输出（506 passed / 1 failed） |
| `C-ui-tab-defect.txt` | UI tab 缺陷证据 |
| `api*.log` / `ui*.log` | 服务启动日志 |

---

## 十、本轮未做

未应用 H4 补丁到主工作区；未改 M4.2b candidate-04；未提交、推送、合并；未进入 H5/M4.2c；未处置 55432 业务库（仅只读核对）。

## 十一、下一步建议

1. **UI tab 缺陷需修复**，否则核对与发布无法通过 UI 验证
2. flaky 用例建议把 `TOTAL_TIMEOUT` 从 0.1s 放宽，或改用确定性同步机制
3. 真实 ZIP 下载对照需在服务稳定的会话中重做
