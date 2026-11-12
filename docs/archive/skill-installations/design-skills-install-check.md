# Impeccable 与 UI UX Pro Max 安装核对

日期：2026-11-11（北京时间）。用户授权合适的设计技能安装后，本轮已完成两个项目级技能的固定版本安装及最小运行核对。技能文件与引擎安装不代表用户已经选定新布局，也不代表已批准用它们替代完整设计流程。

## 实际安装

| 项目 | 固定来源 | 本机内容 |
|---|---|---|
| Impeccable | [pbakaus/impeccable](https://github.com/pbakaus/impeccable/tree/c1e0e5492fbb524f5df84d635ecfae7dc438ec45)，SHA `c1e0e5492fbb524f5df84d635ecfae7dc438ec45` | [项目 SKILL](../../../.agents/skills/impeccable/SKILL.md) 声明 4.8.2；63 个上游技能文件，额外保存根 Apache-2.0 LICENSE，合计64文件。 |
| UI UX Pro Max | [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/6ae86f61f520d6ca229d2f40e070410638c908c5)，SHA `6ae86f61f520d6ca229d2f40e070410638c908c5` | [项目 SKILL](../../../.agents/skills/ui-ux-pro-max/SKILL.md)、检索脚本与数据，共75个上游技能文件，额外保存根 MIT LICENSE，合计76文件。 |

两个技能目录均位于 `E:\Codex存储\KEICurator\.agents\skills\`，已由项目 `.gitignore` 忽略。本次没有安装到用户全局技能目录。文件已就绪，按安装器说明在下一轮对话使用新技能；其它宿主是否自动发现需在各自环境确认。

## 文件校验与证据

本地上游清单为 `E:\Codex存储\KEICurator\.tmp\design-tool-research\upstream-manifests.json`，每项含相对路径及 Git blob SHA。核对按 Git blob 的 `blob <字节长度>\0<文件内容>` 计算 SHA-1，并与固定上游清单比较；这不同于直接对文件计算普通 SHA-1。

- 初检记录 `install-verification.json`：Impeccable 63/63 匹配，其中62项需将 CRLF 归一为LF后比较；Pro Max 75/75原始匹配，两者 `bad=[]`。
- 本次文档收尾重新读取当前实际文件：Impeccable 63/63、Pro Max 75/75均以原始字节直接匹配，均无额外归一化且 `bad=[]`。本次复核没有修改技能文件，不推测两个检查时点之间的换行处理过程。
- 两个根 LICENSE 额外复制保存，不混入63/75的上游技能清单计数。

以上证明当前安装文件与所记录上游 blob 一致，不证明技能所有功能都已运行通过。

## Impeccable 引擎与 E 盘入口

固定引擎0.1.22位于：

`E:\Codex存储\工具缓存\KEICurator\impeccable\engine-0.1.22\impeccable.exe`

实际大小 **21,696,392字节**；SHA-256：

`4bacf8c756ec3fda3b9fcb69bf1869d4d700ff471be1e31cbff669222dcd8ff2`

本次实际读取引擎确认大小和摘要，并与本地固定技能的 `scripts/engine-checksums.txt` 中 `0.1.22 impeccable-windows-x64.exe` 项一致。`scripts/VERSION` 为0.1.22，不能与技能版本4.8.2混为一谈。

本机包装入口为：

`E:\Codex存储\工具配置\KEICurator\impeccable\Invoke-Impeccable.ps1`

已读取其实际内容：启动前验证引擎摘要；为当前调用进程及其引擎子进程临时设置 E 盘 `USERPROFILE`、`APPDATA`、`LOCALAPPDATA`、`TEMP`、`TMP`、`IMPECCABLE_HOME` 与技能/引擎路径，`finally`恢复原进程环境。它不持久修改用户或系统环境。profile位于E盘工具配置目录，临时目录位于 `E:\Codex存储\工具缓存\KEICurator\tmp`。入口同时设置禁用遥测及 live copy-agent 的变量；这只是明确配置，不是对所有未来功能路径的全盘写入审计。

## 已执行与未执行

| 核对项 | 实际结果与边界 |
|---|---|
| Impeccable `engine-probe` | 本轮主执行会话返回exit0；仅证明该最小探测入口可运行。 |
| Impeccable `context` | 本轮主执行会话返回exit0；输出保留在 `.tmp/design-tool-research/impeccable-context.txt`，属于上下文识别结果，不是设计验收。 |
| Pro Max Apple Native Experience本地查询 | 本轮主执行会话返回exit0，能读取本地设计知识。没有据此选定风格或生成生产界面。 |
| 完整设计与变体 | `new-work`、`roll`、`live`未运行；未执行产品前端重设计。 |
| 项目长期配置 | 未安装Impeccable hooks；根 `PRODUCT.md`、`DESIGN.md`均不存在，本轮未创建。 |

`context --target frontend` 输出 `targetExists=true`、`hasVisualImplementation=false`。项目实际已有通过M2验收的React前端，故后一项是此次识别的假阴性，不能据此称为从零项目或跳过现有页面核查。它报告没有PRODUCT/DESIGN及hooks；这些属于本次未执行的可选或后续流程边界，不据此自动安装hooks、创建产品文档或改动项目规范。

当前尚未确认正式新布局和完整流程替代方案。后续若开展设计，由用户参与界定任务与视觉方向，再按所选技能的具体流程执行；当前安装检查不代替业务测试、浏览器设计评审或大阶段独立验收。
