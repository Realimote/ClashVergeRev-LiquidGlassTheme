# Preview harness — third-party notice & license scope

`dev/preview/` 是**开发/预览工具**，不属于 `theme.css` 主题运行时的一部分。
它按 Clash Verge Rev v2.5.6 的公开源码复刻真实 DOM 与样式，用于在 Chromium 中
渲染、截图与调试主题（Linux 版 Clash Verge 使用 WebKitGTK，无法运行 Chromium
专属的卡片极光副本 `filter: url(data:...)` 折射层）。

## 许可范围

`dev/preview/` 中包含来自以下项目的代码/资源，因此**本目录整体按 GPL-3.0 分发**
（不是仓库根目录的 MIT 许可）。`theme.css`、`tools/`、`README.md` 等主题代码与文档
仍按根目录 MIT 许可发布；`preview/*.png` 是展示本应用界面的渲染截图，包含其名称、
图标与界面设计（GPL-3.0 范围），仅用于效果预览，不纳入 MIT 主题代码：

1. **Clash Verge Rev** — https://github.com/clash-verge-rev/clash-verge-rev — GPL-3.0
   - `index.html` / `base.css` / `harness.css` / `app.js` 按其 v2.5.6 源码结构、
     `layout.scss` / `page.scss` 与 MUI 主题规则复刻/改写；
   - `assets/app-icons.js` 内嵌其 `src/assets/image` 的 SVG 图标与 Logo；
   - 许可全文见 [`licenses/GPL-3.0.txt`](./licenses/GPL-3.0.txt)。
2. **Material Icons**（经 `@mui/icons-material@9.4.0` 提取路径数据）— Apache-2.0
   - `assets/mui-icons.js` 内嵌 Material Icons 的 SVG path 数据；
   - 许可全文见 [`licenses/Apache-2.0.txt`](./licenses/Apache-2.0.txt)。

`preview/*.png` 与 `dev/preview/shots` 渲染结果展示的是上述应用界面，仅用于本主题的
效果预览；其中出现的 Clash Verge 名称、图标与界面设计归其原作者所有。
本项目与 Clash Verge Rev 官方无关，不是官方主题。

## 不包含的内容

- 未内嵌任何第三方壁纸、照片或字体；极光/丝带/光斑与玻璃材质均由主题 CSS 与原创
  内联 SVG 生成。
- 研究阶段的源码副本、图标抓取脚本与原始下载文件（`.research/`）不随仓库发布。

## 相关文件

- 主题与项目的许可：根目录 [`LICENSE`](../../LICENSE)（MIT）与
  [`THIRD_PARTY_NOTICES.md`](../../THIRD_PARTY_NOTICES.md)
- Harness 用法与结构：[`README.md`](./README.md)
- DOM / 选择器 / 版本差异笔记：[`NOTES.md`](./NOTES.md)
