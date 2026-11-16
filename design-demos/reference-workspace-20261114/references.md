# 右侧工作区原型参考

日期：2026-11-14。保留已认可左导航，右侧按真实资料工作流重排。
完整事实、活跃度、许可、适配代价和未覆盖项见[成熟开源依据](../../docs/research/right-workspace-open-source-20261114.md)。
本轮只借界面结构与交互模式，没有复制第三方实现，没有替换生产或旧原型。

| 原型部分 | 参考与官方源码 | 采用边界 |
|---|---|---|
| 视图、筛选与字段对齐 | Twenty [ViewBar](https://github.com/twentyhq/twenty/blob/1dd1c249ad213de6883be5296deb3bbba8420a22/packages/twenty-front/src/modules/views/components/ViewBar.tsx)、[表格列宽](https://github.com/twentyhq/twenty/blob/1dd1c249ad213de6883be5296deb3bbba8420a22/packages/twenty-front/src/modules/object-record/record-table/components/RecordTableStyleWrapper.tsx) | AGPL主体，只借布局，不搬实现 |
| 稳定工具栏与记录详情 | Supabase [Header](https://github.com/supabase/supabase/blob/33c8ab1dbf6ab4e48b560e1e343d34fc1ee07094/apps/studio/components/grid/components/header/Header.tsx)、[RowEditor](https://github.com/supabase/supabase/blob/33c8ab1dbf6ab4e48b560e1e343d34fc1ee07094/apps/studio/components/interfaces/TableGridEditor/SidePanelEditor/RowEditor/RowEditor.tsx) | 借标题、正文、操作脚分区，用现有组件表达 |
| 连续列表与快速查看 | Label Studio [DataManager](https://github.com/HumanSignal/label-studio/blob/8831d8b9eb507ebb3ce29ab0021e494bc1893a16/web/libs/datamanager/src/components/DataManager/DataManager.jsx)、[Toolbar](https://github.com/HumanSignal/label-studio/blob/8831d8b9eb507ebb3ce29ab0021e494bc1893a16/web/libs/datamanager/src/components/DataManager/Toolbar/Toolbar.jsx) | 保留选择和阅读位置；包许可元数据冲突，未复制 |
| 原内容与问题联动 | CVAT [Review](https://github.com/cvat-ai/cvat/blob/271806df2ec87462dbb9fcdb76323a83182c8ba0/cvat-ui/src/components/annotation-page/review-workspace/review-workspace.tsx)、[Issues](https://github.com/cvat-ai/cvat/blob/271806df2ec87462dbb9fcdb76323a83182c8ba0/cvat-ui/src/components/annotation-page/standard-workspace/objects-side-bar/issues-list.tsx) | 问题位置映射到页码、行列与记录，不复制标注平台 |
| 比对与辅助面板 | VS Code [编辑窗格](https://github.com/microsoft/vscode/blob/4347d45a5a71e1d3c20a953ff727fbc3a4c6b2d1/src/vs/workbench/browser/parts/editor/editorGroupView.ts)、[问题视图](https://github.com/microsoft/vscode/blob/4347d45a5a71e1d3c20a953ff727fbc3a4c6b2d1/src/vs/workbench/contrib/markers/browser/markersView.ts) | 内容为主，问题/日志按需展开，不引入IDE框架 |
| 记录正文与属性分离 | AFFiNE [表格布局](https://github.com/toeverything/AFFiNE/blob/9c615502796516da5d0ff91bed1597b1476c7978/blocksuite/affine/data-view/src/view-presets/table/pc/table-view-style.ts)、[详情内容](https://github.com/toeverything/AFFiNE/blob/9c615502796516da5d0ff91bed1597b1476c7978/blocksuite/affine/blocks/database/src/detail-panel/block-renderer.ts) | 借内容分区，不引入Lit/Yjs/BlockSuite引擎 |

控件沿用项目 shadcn/Radix 底座；桌面详情为普通分栏，窄屏使用Sheet。
官方图和源码说明布局依据，不能替代本地渲染验证、真实API测试或M3独立验收。
