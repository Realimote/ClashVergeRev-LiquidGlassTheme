# Third-Party Notices

本项目的原创主题、极光壁纸、构建工具和文档采用 [MIT + NO CLAUDE License（MITNC-1.0）](./LICENSE)（Copyright (c) 2026 Realimote）。
液态玻璃主题在 CSS 结构、材质思路与 SVG 折射滤镜上参考、改写或复用了下列项目/文章；按各自许可要求在此保留声明。

> **许可范围例外**：`dev/preview/` 是开发/预览工具，内含来自 Clash Verge Rev（GPL-3.0）的样式改写与图标资源、以及 Material Icons（Apache-2.0）路径数据，因此该目录整体按 GPL-3.0 分发，**不属于**根目录 MITNC-1.0 许可范围；`preview/*.png` 是展示 Clash Verge Rev 界面的渲染截图（含其名称、图标与界面设计，属 GPL-3.0 应用视觉范畴），仅用于效果预览，同样不适用根目录许可。详见 [`dev/preview/NOTICE.md`](./dev/preview/NOTICE.md) 与 [`dev/preview/licenses/`](./dev/preview/licenses/)。
>
> 2026-12-17 核对原有来源，2026-12-20 补充第三节的玻璃材质参考。未随仓库分发任何第三方壁纸、照片或字体。
> 研究用的本地副本（`.research/`）不随仓库发布。

## 一、改写/复用的 MIT 开源代码

### 1. Clash Verge Rev 玻璃主题的 CSS 选择器与分层骨架

- **camy-x/clash-verge-rev-glass-theme** — https://github.com/camy-x/clash-verge-rev-glass-theme — Copyright (c) 2026 camy-x

本项目早期的 `theme.css` 在其磨砂玻璃主题的选择器结构、分层思路与规则骨架之上改写（当前版本的液态玻璃材质、背景系统、折射层、控件与浮层均为重做/扩展，但选择器脚手架与部分规则仍源自它）。
该仓库内置壁纸（哲风壁纸）不在其 MIT 授权范围内，本项目未使用。

### 2. SVG 边缘折射滤镜

- **shuding/liquid-glass** — https://github.com/shuding/liquid-glass — Copyright (c) 2025 Shu Ding
- **archisvaze/liquid-glass** — https://github.com/archisvaze/liquid-glass — Copyright (c) 2026 Archis Vaze
- **nikdelvin/liquid-glass** — https://github.com/nikdelvin/liquid-glass — Copyright (c) 2025 Nikita Stadnik

具体而言：

- 圆角矩形 SDF 位移贴图、`feImage` + `feDisplacementMap`、`color-interpolation-filters="sRGB"`、滤镜区域 `0/0/100%/100%` 与“先在滤镜内部模糊 `SourceGraphic` 再位移”的配方，参考/改写自 shuding/liquid-glass、archisvaze/liquid-glass 以及 Liquid Glass 社区通行做法；
- R/G/B 三通道分别位移再合成的色散链（`feDisplacementMap` × 3 + `feColorMatrix` + `feBlend`），改写自 nikdelvin/liquid-glass 的实现思路；
- 位移贴图生成器（`tools/build-refraction.py`）为本项目独立实现，未复制上述项目源码；滤镜中 `feImage` 使用自包含 PNG data URI、根 `<svg>` 不设宽高、`feImage` 100% 拉伸以适配任意元素尺寸，这些是本案针对“纯 CSS 注入”约束做的适配；
- archisvaze/liquid-glass 的示例照片与图片来源不在其 MIT 授权内，本项目未使用。

上述项目的版权声明与以下许可声明适用于本节列出的项目：

```text
MIT License

Copyright (c) 2025 Shu Ding
Copyright (c) 2026 Archis Vaze
Copyright (c) 2025 Nikita Stadnik
Copyright (c) 2026 camy-x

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

## 二、仅学习思路、未复制代码的来源

以下内容**不是开源软件**，没有可复用的开源许可；本项目只学习了其设计原则与光学参数思路，没有复制其中代码或素材。

- **guanmo-ai/design-style — 014 · 液态玻璃 Liquid Glass**
  https://github.com/guanmo-ai/design-style （发布页：https://github.com/guanmo-ai/design-style/releases/tag/day-14）
  仓库无 `LICENSE` 文件。借鉴的设计原则：折射量 = 边缘坡度（bevel / edge / t^p）、中间整体放大（mag）、R/G/B 色散（chroma）、厚度即层级、单一左上光源、降级与“降低透明度”回退。位移贴图生成与滤镜链为本项目独立实现，未复制其 `glass.py` 或 `tokens.css`。感谢作者 **观默 @guanmo_ai**。
- **掘金文章《HTML + CSS 实现 Liquid Glass 液态玻璃效果》** — 作者 **limengzhe**，2025-06-12
  https://juejin.cn/post/7514618352829448244
  博客文章，非开源；仅借鉴“只在边缘做置换、中间不变形”的思路与方案对比。未复制文章代码或其码上掘金示例。
- **Liquid Glass Design 博客《Liquid Glass 代码：用 CSS 和 SVG 做出真正的折射》**
  https://liquidglassdesign.com/zh/blog/liquid-glass-css-svg （英文：https://liquidglassdesign.com/blog/liquid-glass-css-svg ）
  博客文章，非开源；仅借鉴“CSS 玻璃基底层 + SVG 折射增强层 + 不支持时自动降级”的分层结构、sRGB / bezel 等概念与上线检查清单。未复制文章代码片段；其关联的 Liqui 库未使用。

## 三、生态参考（未使用代码）

- [kevinbism/liquid-glass-effect](https://github.com/kevinbism/liquid-glass-effect/blob/main/style.css) — 参考其在玻璃表面分开处理高光、内阴影与背景模糊的方式。
- [kayozxo/ulauncher-liquid-glass](https://github.com/kayozxo/ulauncher-liquid-glass/blob/main/liquid-glass-dark/theme.css) — 参考深色 GTK 主题在选中项上使用渐变和对角内高光的方式。
- [xanaxknight/liquid-glass-css-svg](https://github.com/xanaxknight/liquid-glass-css-svg) — 参考其对侧双高光和边缘折射的分层思路。
- **rdev/liquid-glass-react** — https://github.com/rdev/liquid-glass-react — MIT，LICENSE 版权行为 `Copyright 2025 MAX ROVENSKY`。仅作为生态方案对比参考，未使用其代码。
- **Clash Verge Rev** — https://github.com/clash-verge-rev/clash-verge-rev — GPL-3.0。
  本项目是为其制作的非官方 CSS 主题；`theme.css` 通过官方「CSS 注入」功能加载，不修改、不包含应用源码。`preview/*.png` 展示其界面（含名称、图标与界面设计），仅用于效果预览。
  - `dev/preview/`（开发/预览工具）按其 v2.5.6 源码结构、`layout.scss`/`page.scss` 与 MUI 主题规则复刻页面，并在 `assets/app-icons.js` 中内嵌了其 `src/assets/image` 的 SVG 图标与 Logo；这些内容属于 GPL-3.0 范围，见 [`dev/preview/NOTICE.md`](./dev/preview/NOTICE.md)，许可全文见 [`dev/preview/licenses/GPL-3.0.txt`](./dev/preview/licenses/GPL-3.0.txt)。该目录不适用根目录的 MITNC-1.0 许可，也不随 `theme.css` 被注入应用。
- **Material Icons**（经 `@mui/icons-material@9.4.0` 提取 path 数据）— Apache-2.0，Copyright Google LLC。
  - 仅用于 `dev/preview/assets/mui-icons.js` 的离线图标渲染；许可全文见 [`dev/preview/licenses/Apache-2.0.txt`](./dev/preview/licenses/Apache-2.0.txt)。

## 四、资产说明

- 主题运行时（`theme.css`）的内置极光壁纸（`tools/aurora.svg` 内联为 `--lg-wallpaper`）与所有玻璃装饰均由 CSS 渐变 / 原创内联 SVG 生成，不依赖任何第三方图片；`tools/build-refraction.py` 生成的位移贴图与 SVG 滤镜同样为原创计算产物。
- 预览图（`preview/*.png`）由 `dev/preview/` 在 Chromium 中渲染生成：页面结构、图标、Logo 与 UI 视觉来自 Clash Verge Rev 的界面（GPL-3.0 应用，图标/Logo 见 `dev/preview/NOTICE.md`）；渲染截图仅用于展示主题效果，不含第三方照片或壁纸。
- `preview/折射对比.png` 使用临时替换的棋盘/文字壁纸（仅验证用，不随主题内置），对比关闭与开启折射副本的同一页面区域，由本项目生成。
- 推荐配色与语义色为常见 UI 颜色值，不来自第三方素材。

## 五、维护说明

- 修改 `theme.css` 或 `tools/build-refraction.py` 时，如新增对第三方代码/素材的复用，请同步更新本文件。
- 根目录 [LICENSE](./LICENSE) 中的 MITNC-1.0 许可适用于本项目的原创部分。第一节列出的第三方代码保留原 MIT 许可。`dev/preview/` 因包含上述第三方 GPL/Apache 内容而另行按 GPL-3.0 分发，`preview/*.png` 仅作 GPL 应用界面预览（见 [`dev/preview/NOTICE.md`](./dev/preview/NOTICE.md)）。
