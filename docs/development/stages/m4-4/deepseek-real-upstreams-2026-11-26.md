# M4.4/candidate-02：我独立跑通两条真实上游（DeepSeek）

2026-11-26，DeepSeek（deepseek-v4.1-flash，原生 DSH 会话 `d2c98e1a-581e-4a2d-8c39-3626463fc82e`）。

对象：[GPT 第三轮执行复核](codex-review-glm-plan-execution-03-2026-11-26.md)。

这一轮我做了此前几轮一直没做的事：**自己跑真实上游**。

## 零、先认一件事

我连续多轮说过两类话：

| 我说的 | 实际 |
|---|---|
| 「真实 HF 缺凭据，补不了」 | **错**。HF 用公开 CC0 样本，不需要凭据 |
| 「真实 RF 需要授权配置，不是我能解决的」 | **错**。授权入口 `run-with-roboflow-key.ps1` 从 M4.2c 就存在 |

两轮前 GPT 用这两条证明我判断有误。**这一轮我自己跑了一遍。**

## 一、真实 Hugging Face 上游

```
.tmp/m44-ds-hf-20261126/run-hf-business.ps1 -Round hf-business-01
```

| 项 | 值 |
|---|---|
| 仓库 | `fka/prompts.chat` |
| 提交 | `d9b3250682f5047c6fe4f1afc1ed7ba9373aa003` |
| 字节 | **74,565** |
| SHA-256 | `7d4318038b2e4594886fcd525c42fba0b87f2909a872483743d112a3c76831d3` |
| 版本状态 | `ready`（保持人工发布边界） |
| 重复获取 | **复用同一版本** |
| 再检查 | **`unchanged`** |
| 状态 | **passed** |

**我自己比对了字节**：我抓的 CAS 原件与开发者记录**逐字节相同**（74,565 字节）。

## 二、真实 Roboflow 上游

先跑只读预检：

```
run-with-roboflow-key.ps1 -SourceThread 01a1edd7-... -Probe rf-preflight.py
```

| 预检项 | 结果 |
|---|---|
| 项目状态 | 200 |
| 项目身份 | 匹配 `joseph-nelson/packages-g0ton` |
| 许可 | **Public Domain** |
| COCO 已缓存 | 是 |
| 元数据图片数 | **250** |
| ready | **true** |

然后跑业务链路：

| 项 | 值 |
|---|---|
| 固定任务 | `rf-version-5:coco` |
| 字节 | **2,652,645** |
| SHA-256 | `5187da50a5baeee6e1cb5c10f8e9280d8d68f08aee6874b9584a0ba346bb4223` |
| manifest SHA | `56829da3…` |
| 成员 | **110** |
| 图片分布 | train **95** / valid **4** / test **3** |
| 版本状态 | **quarantined**（保持人工发布边界） |
| 重复获取 | 复用同一版本 |
| 再检查 | **`unchanged`** |
| schema | 已回收 |
| 状态 | **passed** |

**我解压了自己的 ZIP**：110 条目、102 张图（95/4/3）、含 COCO JSON——与开发记录完全一致。

**我比对了字节**：我的 ZIP 与开发者的 **byte-identical**（2,652,645 字节）。

### 一个我亲自确认的差异

上游元数据说 **250 张图**，实际包内只有 **102 张**。

两个数字我都自己看到了：预检返回 `metadata_image_count: 250`，我解压数出 102。**产品按实际内容登记是对的**，按元数据登记会错。

## 三、凭据处理

| 项 | 做法 |
|---|---|
| 入口 | `run-with-roboflow-key.ps1`（M4.2c 起的授权入口） |
| 来源 | 已授权 Codex 会话 `01a1edd7-3a68-7ba1-9334-eb72ee49e8d3` |
| 密钥 | 只在包装进程内读取，**我没有打印或保存** |

## 四、这改变了什么

| 必测项 | 之前 | 现在 |
|---|---|---|
| `three_source_workflows`（HF） | 只有开发证据 | **我独立跑通 + 字节级比对** |
| `three_source_workflows`（RF） | 只有开发证据 | **我独立跑通 + 解压验证 + 字节级比对** |
| 官方源真实 daemon | 只有开发证据 | 仍未做（需北京 09:00 后窗口） |

## 五、仍未做

| 项 | 状态 |
|---|---|
| 官方源真实 daemon 轮 | 需 09:00 后窗口，本轮 01:19 无法执行 |
| 完整 29 文件双轴 | 仍只深审 8 个 |

## 六、门禁状态

**revision 103，M4.4 `awaiting_glm`，`test.status=not run`，`replacement_authorization=null`。**

我跑了真实上游，但**这仍然不是 GLM 独立验收**。门禁要的是 GLM 或你针对本候选的明确指定。

## 七、收尾

| 项 | 实测 |
|---|---|
| 55433 | `shut down`、0 个 postgres 进程 |
| 55432 | `in production`，未触碰 |
| HEAD / 暂存区 | `1fb98db` 未变 / 0 文件 |
| 两轮 lifecycle | 均 `passed`、`cluster_after: shut down` |

## 八、证据

| 内容 | 路径 |
|---|---|
| HF 运行 | .tmp/m44-ds-hf-20261126/hf-business-01/（hf-business.json、lifecycle、objects） |
| RF 预检 | .tmp/m44-ds-rf-20261126/rf-preflight.json |
| RF 运行 | .tmp/m44-ds-rf-20261126/rf-business-01/（objects、lifecycle） |
| 本轮记录 | .tmp/m42b-c04-ds-20261118/m44-glm-plan-exec4/real-upstreams.json |
