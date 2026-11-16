# 前端第三方来源与许可声明

核对日期：2026-11-12。本文件记录M3-UI直接复用的组件、路由、动效与字体来源；各依赖及传递依赖随包携带的原始许可仍需保留，不能用本文件替换或删除它们。准确依赖版本以`package-lock.json`为准。

2026-11-14视觉修订：当前首页与Portal按本仓库Apple玻璃v3原型的DOM、CSS与SVG还原，固定银墨灰；旧Three/GSAP模块及Three、GSAP、Geist依赖已移除。以下旧场景、字体及KeiDashboard主题描述属于M3-UI历史版本，许可原文继续保留供历史源码核对；当前图表为本项目SVG组件，未引入ECharts运行依赖。最新实现与范围见[前端说明](README.md)和[视觉还原Spec](../docs/development/stages/m3-visual-fidelity/spec.md)。

## 组件、布局与主题

- [shadcn/ui](https://github.com/shadcn-ui/ui)：MIT，Copyright (c) 2023 shadcn。官方CLI 4.23.0将`new-york-v4` / Radix组件安装到`src/components/ui/`，记录见[COMPONENTS_PROVENANCE.json](COMPONENTS_PROVENANCE.json)。源码许可核对于固定上游[dd41d19e的LICENSE.md](https://github.com/shadcn-ui/ui/blob/dd41d19e2f80ff6891951f7ced74c2c9a650b065/LICENSE.md)。
- 布局参考[dashboard-01](https://ui.shadcn.com/view/new-york-v4/dashboard-01)，本项目按用户批准的KeiDashboard结构适配真实API行为，保留base CSS主题；官方样例数据与2024年曲线不作为KEI业务数据。
- [Radix UI](https://github.com/radix-ui/primitives)：本地`radix-ui` 1.8.1，MIT，Copyright (c) 2022 WorkOS。核对文件：`node_modules/radix-ui/LICENSE`。

## 路由与三维

- [React Router](https://github.com/remix-run/react-router)：8.5.1，MIT；版权原文为Copyright (c) React Training LLC 2015-2019、Copyright (c) Remix Software Inc. 2020-2021、Copyright (c) Shopify Inc. 2022-2023。核对文件：`node_modules/react-router/LICENSE.md`。
- [Three.js](https://github.com/mrdoob/three.js)：0.186.1，MIT，Copyright © 2010-2026 three.js authors。核对文件：`node_modules/three/LICENSE`。本项目资料场景从本仓库首页第二轮原型迁移，不包含外部模型或交易数据。

上述四个MIT来源适用以下许可；交付其副本或实质部分时保留各自版权及完整许可。

```text
MIT License

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## GSAP 与 ScrollTrigger

[GSAP](https://github.com/greensock/GSAP)及ScrollTrigger为3.15.0。采用[Standard "No Charge" GSAP License](https://gsap.com/standard-license)，属于自定义许可，**不是MIT**。许可允许的界面使用与对竞品可视化动画构建工具的限制，以原条款为准，不能由“免费”推导为无条件使用。

本地`node_modules/gsap/package.json`声明该许可；`gsap-core.js`与`ScrollTrigger.js`保留以下版权和许可链接。包未提供独立`LICENSE`文件，不编造本地许可文件路径。

```text
Copyright 2008-2026, GreenSock. All rights reserved.
Subject to the terms at https://gsap.com/standard-license
```

官方许可页面同时声明Copyright (©) 2025, Webflow。本项目保留原包声明，不将该库重新授权为MIT；构建和再分发时保留其专有通知。

## Geist 字体

本地`@fontsource-variable/geist` 5.3.0的`package.json`与`LICENSE`声明**SIL Open Font License 1.1（OFL-1.1）**。字体作者依据实际LICENSE为The Geist Project Authors，不将Fontsource包元数据中的打包作者当作字体版权作者。[字体源项目](https://github.com/vercel/geist-font)，[Fontsource打包来源](https://github.com/fontsource/font-files/tree/main/fonts/variable/geist)。字体由本地依赖加载，不向外部字体CDN请求。

以下保留本机`node_modules/@fontsource-variable/geist/LICENSE`原文：

```text
Copyright 2024 The Geist Project Authors (https://github.com/vercel/geist-font) Geist-Italic[wght].ttf: Copyright 2024 The Geist Project Authors (https://github.com/vercel/geist-font)

This Font Software is licensed under the SIL Open Font License, Version 1.1.
This license is copied below, and is also available with a FAQ at:
http://scripts.sil.org/OFL


-----------------------------------------------------------
SIL OPEN FONT LICENSE Version 1.1 - 26 February 2007
-----------------------------------------------------------

PREAMBLE
The goals of the Open Font License (OFL) are to stimulate worldwide
development of collaborative font projects, to support the font creation
efforts of academic and linguistic communities, and to provide a free and
open framework in which fonts may be shared and improved in partnership
with others.

The OFL allows the licensed fonts to be used, studied, modified and
redistributed freely as long as they are not sold by themselves. The
fonts, including any derivative works, can be bundled, embedded,
redistributed and/or sold with any software provided that any reserved
names are not used by derivative works. The fonts and derivatives,
however, cannot be released under any other type of license. The
requirement for fonts to remain under this license does not apply
to any document created using the fonts or their derivatives.

DEFINITIONS
"Font Software" refers to the set of files released by the Copyright
Holder(s) under this license and clearly marked as such. This may
include source files, build scripts and documentation.

"Reserved Font Name" refers to any names specified as such after the
copyright statement(s).

"Original Version" refers to the collection of Font Software components as
distributed by the Copyright Holder(s).

"Modified Version" refers to any derivative made by adding to, deleting,
or substituting -- in part or in whole -- any of the components of the
Original Version, by changing formats or by porting the Font Software to a
new environment.

"Author" refers to any designer, engineer, programmer, technical
writer or other person who contributed to the Font Software.

PERMISSION & CONDITIONS
Permission is hereby granted, free of charge, to any person obtaining
a copy of the Font Software, to use, study, copy, merge, embed, modify,
redistribute, and sell modified and unmodified copies of the Font
Software, subject to the following conditions:

1) Neither the Font Software nor any of its individual components,
in Original or Modified Versions, may be sold by itself.

2) Original or Modified Versions of the Font Software may be bundled,
redistributed and/or sold with any software, provided that each copy
contains the above copyright notice and this license. These can be
included either as stand-alone text files, human-readable headers or
in the appropriate machine-readable metadata fields within text or
binary files as long as those fields can be easily viewed by the user.

3) No Modified Version of the Font Software may use the Reserved Font
Name(s) unless explicit written permission is granted by the corresponding
Copyright Holder. This restriction only applies to the primary font name as
presented to the users.

4) The name(s) of the Copyright Holder(s) or the Author(s) of the Font
Software shall not be used to promote, endorse or advertise any
Modified Version, except to acknowledge the contribution(s) of the
Copyright Holder(s) and the Author(s) or with their explicit written
permission.

5) The Font Software, modified or unmodified, in part or in whole,
must be distributed entirely under this license, and must not be
distributed under any other license. The requirement for fonts to
remain under this license does not apply to any document created
using the Font Software.

TERMINATION
This license becomes null and void if any of the above conditions are
not met.

DISCLAIMER
THE FONT SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO ANY WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT
OF COPYRIGHT, PATENT, TRADEMARK, OR OTHER RIGHT. IN NO EVENT SHALL THE
COPYRIGHT HOLDER BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY,
INCLUDING ANY GENERAL, SPECIAL, INDIRECT, INCIDENTAL, OR CONSEQUENTIAL
DAMAGES, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING
FROM, OUT OF THE USE OR INABILITY TO USE THE FONT SOFTWARE OR FROM
OTHER DEALINGS IN THE FONT SOFTWARE.

```

## 其它直接运行依赖

以下许可标识读取自本机已安装包的package.json，仅列直接依赖；完整条款和版权按各包原声明保留：

| 包 | 版本 | 许可 |
|---|---|---|
| react / react-dom | 19.3.1 | MIT |
| @tanstack/react-query | 5.107.1 | MIT |
| class-variance-authority | 0.7.1 | Apache-2.0 |
| cn | 0.5.2 | MIT |
| lucide-react | 1.72.0 | ISC |
| papaparse | 5.7.0 | MIT |
| tw-animate-css | 1.4.0 | MIT |

Tailwind、Vite等构建工具及传递依赖的许可继续随各包保留。本文件不声明所有前端依赖均为MIT，也不代表已完成生产分发审计。
