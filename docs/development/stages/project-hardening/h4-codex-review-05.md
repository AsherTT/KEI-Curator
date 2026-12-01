# H4 candidate-03 补验报告复核

2026-11-19，GPT Codex。**H4/candidate-03 继续 `awaiting_glm`。** 采纳同资产 v1 发布、v2 桌面禁批与驳回、旧包内容完整性。该轮原生下载三次失败，窄屏图未展示要求核对的阻断和驳回。H5 待这两项补验及复核通过。[DeepSeek 原报告](h4-candidate-03-supplement-2026-11-19.md) · [上一轮 GLM 复核](h4-codex-review-04.md)

## 已核对事实

- DSH 原生会话 `2cd723e7-41b9-42d6-b718-6724b16ccb6a`，实际模型 `deepseek-v4.1-flash`。本轮补验与此前 GLM 独立测试分别记录。冻结源、运行副本各 192 项，21 项实现和 62 项开发证据摘要一致。补验原回执的六个证据引用均匹配。
- 正式后端入口 516 项通过。红相 JUnit 9 项中 6 项预期失败，分别为 HF 超时归因 3 项和 Windows CAS 前缀 3 项。恢复候选后 9 项均通过。结束记录显示无测试会话和 advisory 锁，并成功取得新租约。
- 固定样本由 API 预置，v1 核对及发布用 DSH 实际操作。原生结果 4087 显示发布 `57bea2a8…`，绑定决定 `95331310…`。同资产 v2 的真实 worker 结果 4107 显示 `image.missing`，桌面结果 4175 与截图 01、02 证明批准及发布清单禁用，驳回被记录。
- 9,574 字节归档通过 CRC、ZIP 摘要、manifest 摘要及两个成员摘要核对。manifest 绑定共同资产 `480538b2…`、v1 输入 `200e8a09…`、v1 运行和原件摘要，确实区别于当前 v2 `2aa5bfef…`。

## 需要补齐的证据

| 项目 | 原生记录与裁定 |
|---|---|
| v1 从同资产历史原生下载 | `bcdp_download` 的结果 4279、4347 为按钮选择器匹配 0 个元素，4297 为等待事件超时。4358/4367 从点击产生的页面 Blob 取得 9,574 字节，4371/4376 使用 `fs.writeFileSync` 落盘。采纳旧包字节正确，浏览器原生事件与正常保存仍缺。 |
| 正确 v2 的窄屏反馈 | 截图 03–05 为 500×881，显示所选 v2 及内容面板；阻断及驳回区未展示。原生结果 4233 将外层「问题与核对」按 `tab` 查找而未命中，4240 的脚本也未切换面板。已有 GLM 窄屏图可复用作布局及部分阻断证据，同资产 v2 的禁批及驳回反馈仍须补齐。 |
| IDM 诊断 | 同一发布在调整 IDM 环境后，浏览器探测结果 4336 为 200 且响应以 PK 开头。报告的 9,008 来自工具返回字符串长度。已验证 ZIP 大小为 9,574 字节。后续的选择器失败与此次响应恢复分开记录。 |

源代码证据显示，下载按钮的无障碍名称含完整发布 UUID，外层移动端视图切换由 ToggleGroup 提供。以上缺口集中在测试触发和原始证据，现有资料未发现需要再修改 H4 产品代码的问题。

## 剩余补验

沿用 `workspace-03`、[固定交接](h4-incremental-handoff-03.md#独立复验) 的数据库身份、租约及安全停机流程。复用已通过的正式入口、HF/CAS、XLSX 下载及桌面 COCO 结果。先核对本轮 UI、API 与租约运行 ID。如果上一轮的同资产 v1 发布和 v2 运行仍存在，可直接使用。若已清理，使用两份固定样本重建同资产测试记录。

1. 在窄屏选中缺图 v2，通过 DSH 快照中的「问题与核对」外层控件切到检查面板，确认 `.processing-workbench[data-active-pane="inspector"]`。查看「问题与定位」和「核对与发布」，保留能看到缺图位置、禁批、已记录驳回和发布禁用的截图。
2. 保持 v2 为当前运行，展开同资产发布历史。确认目标 v1 的实际按钮名为「获取派生包 <本轮 v1 发布 UUID>」，且可用。沿用 GLM 在本候选 XLSX 中成功的 `bcdp_download` 触发方式（原生 1076/1079），以完整按钮名称定位。等待工具成功返回文件名及 E 盘保存路径，再核对实际文件字节、ZIP、manifest 与成员摘要，及 manifest 的共同资产和 v1 身份。若工具失败，保留具体错误、响应与实际工具版本。[Playwright 下载事件与保存语义](https://github.com/microsoft/playwright/blob/main/docs/src/api/class-download.md)

将 `releaseId` 设为本轮 v1 发布 UUID，`savePath` 设为 E 盘的新文件名。使用下列触发方式可以在找不到按钮时立即得到明确错误。

```js
const label = JSON.stringify(`获取派生包 ${releaseId}`)
const result = await tools.bcdp_download({
  triggerScript: `(() => {
    const buttons = document.querySelectorAll('details.processing-release-history button')
    const target = Array.from(buttons).find(button => button.getAttribute('aria-label') === ${label})
    if (!target || target.disabled) throw new Error('v1 发布的下载按钮不可用')
    target.click()
  })()`,
  savePath,
})
console.log(JSON.stringify(result))
```

复核索引在 `E:/Codex存储/KEICurator/.tmp/project-hardening-h4/report-review-05/`，含原生调用索引、摘要、归档与截图核验。
