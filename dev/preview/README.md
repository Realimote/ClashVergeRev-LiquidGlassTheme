# Clash Verge Rev — static preview harness

Faithful static HTML/CSS replica of Clash Verge Rev **v2.5.6** for testing
`theme.css` in Chromium (the Linux app is WebKitGTK and cannot run the
Chromium-only card lens layer `filter: url(data:...)`). Real app DOM, real custom
classes, real MUI v9 class conventions and the app's real CSS-injection pipeline
— no build step, no network assets.

```bash
# render all pages with the current theme.css -> .research/dom/shots/*.png
dev/preview/screenshot.sh

# render a draft theme instead, to a different folder
dev/preview/screenshot.sh --theme .research/theme-new.css --out .research/dom/shots-new

# one page, or 1393x1158 CSS @1x instead of 929x772 @1.5 (reference-match)
dev/preview/screenshot.sh --pages home,overlays
dev/preview/screenshot.sh --native
```

Open interactively (any static server rooted at the repo root, or file://):

```
http://127.0.0.1:8791/dev/preview/index.html?page=home&theme=theme.css
```

| URL param | values | notes |
| --- | --- | --- |
| `page` | `home`, `proxies`, `profiles`, `settings`, `overlays` | `overlays` = home + dialog/menu/tooltip/notices |
| `theme` | path from repo root or absolute URL | default `theme.css` |
| `scope` | `1`, `0`, omitted | force `@scope` wrap / force raw / use the app's auto logic |
| `titlebar` | `native` (default), `custom` | native chrome (as in `preview/*.png`) vs app `.the_titlebar` |
| `debug` | CSS selector (repeatable) | dumps computed styles + rects to `<pre id="hv-debug">`; read with `chrome --dump-dom` |

### Scroll benchmark

Open `home`, `proxies`, `profiles` or `settings` in a foreground tab. Keep the
pointer outside the preview. Run this in DevTools after the theme loads.

```js
await window.__HV.benchmarkScroll(60)
```

The probe temporarily duplicates the current grid or list to allow scrolling.
It waits 600 ms for layout and styling, scrolls up to 11 CSS pixels per
`requestAnimationFrame` callback, then restores the DOM and scroll position.
It reports distance, elapsed time, median and 95th percentile callback
intervals in milliseconds. Compare the same page, frame count, distance,
viewport, scale and renderer with different `?theme=` paths. These timings
measure the static preview. They exclude live proxy updates and do not
measure frames presented by the desktop compositor.

Files:

- `index.html` — app shell + all pages/overlay DOM (static, real classes)
- `base.css` — MUI dark-theme defaults + app `layout.scss`/`page.scss` rules; `harness.css` — `sx-*` stand-ins, harness chrome, overlay placement
- `app.js` — icon hydration, theme injection (mirrors `use-custom-theme.ts`), page switching, traffic canvases, `?debug=`
- `assets/` — embedded MUI icon paths (Apache-2.0) and app SVGs (GPL-3.0), offline
- `screenshot.sh` — headless Chrome renderer; starts/stops its own server on a free port, 929×772 CSS @1.5 DPR → 1393×1158 PNG (reference match), `--native` for 1393×1158 @1

Details, selector audit, v2.5.6↔v2.6.0 deltas and approximations:
[`NOTES.md`](./NOTES.md). 许可范围与第三方声明：[`NOTICE.md`](./NOTICE.md)。
其中来自 Clash Verge Rev (GPL-3.0) 与 Material Icons (Apache-2.0) 的代码/资源仅用于
本预览工具，`dev/preview/` 整体按 GPL-3.0 分发，不适用根目录的 MITNC-1.0 许可。

> 旧版 `preview/*.png`（2026-09-01）早于 v2.5.6；本仓库当前 `preview/*.png`
> 已由本 harness 重新渲染，并在根 README 中标注为「Chromium DOM 复刻渲染」。
> 这些截图展示 Clash Verge Rev 界面（含其名称/图标/界面设计，GPL-3.0 范围），
> 仅用于效果预览，不适用根目录的 MITNC-1.0 许可。
> 本 harness 始终以 v2.5.6 / v2.6.0 源码为准（例如代理节点行不再有
> `MuiListItem` 包裹层，订阅卡片网格为 `minmax(260px, 1fr)`）。

> 研究阶段的参考源码、图标原始抓取和截图证据（`.research/`）不随仓库发布；
> `NOTES.md` 中保留的 `.research/...` 路径仅作开发记录。
