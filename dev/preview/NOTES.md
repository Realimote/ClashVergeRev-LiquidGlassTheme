> 说明：本文件是开发期的 DOM / 选择器 / 版本差异笔记；文中引用的 `.research/...`
> 目录为作者本地研究资料，不随仓库发布。`dev/preview/` 的许可与第三方声明见
> [`NOTICE.md`](./NOTICE.md)。

# Clash Verge Rev DOM preview harness — notes

Static HTML/CSS/JS replica of Clash Verge Rev **v2.5.6** (with v2.6.0 deltas noted below)
for testing `theme.css` in Chromium. It reproduces the app's real DOM structure,
custom classes, MUI v9 class conventions and CSS-injection pipeline, so theme
selectors can be exercised and screenshotted in Chrome (the locally installed
Linux app uses WebKitGTK, which cannot render `backdrop-filter: url()`).

- Harness: `dev/preview/`
- Screenshots (current `theme.css`): `.research/dom/shots/{home,proxies,profiles,settings,overlays}.png`
- Screenshots (draft `.research/theme-new.css`): `.research/dom/shots-new/`
- Fetched source used as reference: `.research/dom/src-ref/` (v2.5.6),
  `.research/dom/src-ref-260/` (v2.6.0 subset), `.research/dom/mui-icons-raw/`
  (`@mui/icons-material@9.4.0` path data), `.research/dom/icons/` (app SVG assets).

---

## 1. Render / run

```bash
# from repo root — no manual server needed (script starts + stops its own)
dev/preview/screenshot.sh                                  # theme.css, all 5 states -> .research/dom/shots/
dev/preview/screenshot.sh --theme .research/theme-new.css --out .research/dom/shots-new
dev/preview/screenshot.sh --pages home,overlays
dev/preview/screenshot.sh --native                         # 1393x1158 CSS @1x instead of 929x772 @1.5
dev/preview/screenshot.sh --scope 1                        # force @scope wrap
dev/preview/screenshot.sh --titlebar custom                # hide OS chrome, show app .the_titlebar
dev/preview/screenshot.sh --port 8799                      # pin HTTP port (default: random free port)
```

Open interactively: `python3 -m http.server 8791` at the repo root, then
`http://127.0.0.1:8791/dev/preview/index.html?page=home&theme=theme.css`.
`file://.../dev/preview/index.html` also works (theme falls back to a `<link>`).

URL parameters (`dev/preview/app.js`):

| param | values | meaning |
| --- | --- | --- |
| `page` | `home` \| `proxies` \| `profiles` \| `settings` \| `overlays` | page to show (`overlays` = home + dialog/menu/tooltip/alerts) |
| `theme` | path relative to repo root, or absolute URL | default `theme.css`; e.g. `.research/theme-new.css` |
| `scope` | `1` \| `0` \| omitted | `1` force `@scope` wrap, `0` force raw, omitted = app's auto logic |
| `titlebar` | `native` (default) \| `custom` | native = emulate Windows titlebar, no app `.the_titlebar`; custom renders app `.the_titlebar` (36px) |
| `debug` | CSS selector (repeatable) | after render, writes computed styles + rects to `<pre id="hv-debug">` (read with `chrome --dump-dom`) |

### Why 929×772 CSS @ DPR 1.5 is the default ("match" mode)

`preview/*.png` are 1393×1158 physical pixels from the Windows app at **150 % DPI**:
sidebar border at x=300 physical = 200 CSS (`layout.scss` `flex: 1 0 200px`);
base content left edge at x=318 physical = 212 CSS (200 + 10 section margin + 2 padding);
first-row card width 506 physical = 337.5 CSS = (929 − 200 − 20 − 12)/2.
So the CSS viewport was ≈ **929×772**, and the screenshots include the ~44 physical px
Windows native titlebar. `screenshot.sh` renders 929×772 CSS at DPR 1.5 (1394×1158),
crops 1 px → exactly 1393×1158 for 1:1 comparison with `preview/*.png`.
`--native` renders 1393×1158 CSS at DPR 1.0 instead.

---

## 2. Theme injection — exact replication

`dev/preview/app.js` mirrors `src/pages/_layout/hooks/use-custom-theme.ts` (v2.5.6):

1. Sets the same CSS custom properties on `<html>` (`--divider-color`,
   `--background-color`, `--primary-main`, `--scrollbar-*`, …) and
   `data-css-injection-root="true"` (inline style, so a theme needs `!important`
   to override e.g. `--divider-color`, exactly like the real app).
2. Appends `<style id="verge-theme">` and fills it with
   `effectiveInjectedCss + globalStyles`, where:
   - `effectiveInjectedCss` is the raw theme, **unless** the app's
     `wrapCssInjectionWithScope()` decides to wrap it. The app's logic is a
     case-insensitive **substring** check for
     `@charset @import @namespace @font-face @keyframes @counter-style @page @property @font-feature-values @color-profile`;
     if any occurs anywhere, it returns `null` and the CSS is **not** wrapped.
     Otherwise it wraps in
     `@scope ([data-css-injection-root]) to (:is(.monaco-editor …) > *) { … }`
     (only when `@scope` is supported). `?scope=1` forces the wrapped form for
     testing; `?scope=0` forces raw.
   - `globalStyles` is appended **after** the theme and contains, in the app's
     own order: scrollbar rules, `body { font-family; background-color }`,
     `.MuiPaper-root { border-color: var(--window-border-color) !important }`,
     `.MuiDialog-paper { background-color: #2E303D !important }`, and
     `* { outline: none !important; box-shadow: none !important }`.
     Consequences to keep in mind while authoring the theme:
     - box-shadows/outlines need `!important` (theme's `!important` + a class
       selector beats the app's `* !important`; a plain declaration loses).
     - a `.MuiDialog-paper` background rule must have specificity **> (0,1,0)**
       (e.g. `.MuiDialog-paper.MuiPaper-root`), otherwise the app's later
       `#2E303D !important` wins; the same applies to `.MuiPaper-root` border-color.
   - `body` font-family comes from this appended block, so the harness puts
     `'Liberation Sans', 'Noto Sans CJK SC'` into the same stack (Windows:
     Microsoft YaHei + Arial) to render on Linux.
3. `file://` fallback: if `fetch(theme)` fails, the harness adds
   `<link id="verge-theme-link" rel="stylesheet">` + a separate globals `<style>`
   (equivalent order), and sets `data-theme-loaded="1"`.

Current status: `theme.css` and `.research/theme-new.css` both contain a
top-level `@keyframes`, so auto mode keeps them **unwrapped**
(`data-theme-wrapped="0"`, `data-theme-has-top-level-at-rule="1"`), as in the app.

---

## 3. DOM / class map (v2.5.6 source truth)

The app shells out of `src/pages/_layout.tsx` +
`src/assets/styles/layout.scss` / `page.scss`. Classes below are the **real**
classes; `sx-*` and `hv-*` are harness stand-ins only (see §6).

### Shell (`src/pages/_layout.tsx`)

```
body
└─ .hv-os-titlebar                      (harness-only Windows native chrome; not app DOM)
└─ .hv-app                              (webview area below native titlebar)
   ├─ div.windows.layout.MuiPaper-root.MuiPaper-elevation.MuiPaper-elevation0
   │  ├─ .the_titlebar                  (custom titlebar; app renders it only when
   │  │   ├─ .the_titlebar-drag-region  decorated === false; hidden in native mode)
   │  │   └─ .MuiBox-root > button.MuiIconButton-root × 3
   │  └─ .layout-content
   │     ├─ .layout-content__left       (flex: 1 0 200px; border-right: 1px solid var(--divider-color))
   │     │  ├─ .the-logo                (div[data-tauri-drag-region=true] > cat svg + wordmark svg)
   │     │  ├─ ul.MuiList-root.MuiList-padding.the-menu
   │     │  │  └─ li.MuiListItem-root > div.MuiButtonBase-root.MuiListItemButton-root
   │     │  │       (Mui-selected on active)
   │     │  │       ├─ div.MuiListItemIcon-root > <svg> colorful itemicon
   │     │  │       └─ div.MuiListItemText-root > span.MuiTypography-body1.MuiListItemText-primary
   │     │  └─ .the-traffic > Box > div(style="width:100%;height:60px;margin-bottom:6px") > canvas
   │     │        + rows .MuiBox-root > svg.MuiSvgIcon-root + span.MuiTypography-body1 × 2
   │     └─ .layout-content__right
   │        ├─ .the-bar                 (36px; empty)
   │        └─ .the-content             (position:absolute; top:5px on windows/linux)
   │           └─ .base-page > header + .base-container > section > .base-content
   └─ #hv-overlays                      (dialog / menu / tooltip / notices; only on ?page=overlays)
```

Real inline styles reproduced in the harness (important for `[style*=…]` hooks):
- root Paper: `style="border-top-left-radius: 0px; border-top-right-radius: 0px"`
- `.base-page > header`: `style="user-select: none"`
- `.base-container` and `> section`: `style="background-color: rgb(30, 31, 39)"` (dark mode)
- `.base-content`: home `style="padding: 2px"`; proxies/profiles `style="height: 100%"`; settings none
- proxy group header wrapper: `style="padding: 4px 8px"` ← theme's `div[style*="padding: 4px 8px"]`
- proxy group header `ListItemButton`: `style="background: rgb(40, 42, 54); height: 100%; border-radius: 8px"`
- sidebar traffic wrapper/canvas: `style="width: 100%; height: 60px; margin-bottom: 6px"` / `style="width: 100%; height: 100%"`
- home traffic chart inner: `style="height: 100%; position: relative"`
- proxy sticky wrapper: `style="pointer-events: auto; position: sticky; top: 0px; z-index: 2"`; virtual-list scroll container: `style="overflow-y: auto; contain: strict; width: 100%; height: 100%; overflow-anchor: none"`
- proxy group count box: `style="min-width: 50px; display: flex; justify-content: end; align-items: center"`
- menu list: `style="padding-top: 4px; padding-bottom: 4px"` (slotProps list `sx={{ py: 0.5 }}`)

### 首页 (`src/pages/home.tsx`, `components/home/*`)

```
.base-page
├─ header > p.MuiTypography-root.MuiTypography-body1 (sx-page-title = 20px/700)
│          + 3 × button.MuiIconButton-root.MuiIconButton-sizeSmall.MuiIconButton-colorInherit
└─ .base-container > section > .base-content
   └─ div.MuiGrid-root.MuiGrid-container (display:grid, 12 cols, gap 12px)
      ├─ div.MuiGrid-root.MuiGrid-item.MuiGrid-grid-xs-6.MuiGrid-grid-sm-6.MuiGrid-grid-md-6
      │  └─ div.MuiBox-root (EnhancedCard root: height:100%; flex column; radius 16; bg #282a36)
      │     ├─ .MuiBox-root (header: px16 py8; border-bottom 1px divider; flex; space-between)
      │     │  ├─ icon Box (38×38, radius 12, tinted alpha(color,0.12)) > svg.MuiSvgIcon-root
      │     │  ├─ title > h6.MuiTypography-root.MuiTypography-h6 (18px/500)
      │     │  └─ action > button.MuiButton-root.MuiButton-outlined.MuiButton-sizeSmall
      │     └─ .MuiBox-root (body: p 16px)
      │        ├─ profile card: .MuiStack-root[spacing 2]
      │        │    ├─ .MuiStack-root[row] > svg + p.MuiTypography-body2.colorTextSecondary.noWrap
      │        │    │      + button.MuiButtonBase-root.MuiLink-root > span + svg
      │        │    ├─ .MuiStack-root[row] × 2
      │        │    └─ Box(mt 8) > p.MuiTypography-caption + .MuiLinearProgress-root > .MuiLinearProgress-bar
      │        ├─ current proxy card:
      │        │    ├─ node box (p8, mb16, radius 4, bg alpha(primary,.05), border alpha(primary,.1))
      │        │    │    + p.MuiTypography-body1 + span.MuiTypography-caption + .MuiChip-root.outlined +
      │        │    │      .MuiChip-root.MuiChip-filled.MuiChip-colorSuccess (latency)
      │        │    └─ custom select × 2 (PersistentSelect): 
      │        │         div.sx-select-field
      │        │           ├─ button.MuiButtonBase-root[role=combobox] > value Box + svg.MuiSvgIcon-root
      │        │           └─ fieldset.MuiBox-root > legend.MuiBox-root   ← real app: Box component="fieldset"/"legend"
      │        ├─ network card: .MuiStack-root[row] > .MuiPaper-root.sx-tab-btn × 2 (+ ::after indicator)
      │        │       + .MuiTypography-caption desc box + .MuiBox-root > .MuiBox-root > .MuiSwitch-* row
      │        └─ mode card: .MuiStack-root[row] > .MuiPaper-root.sx-mode-btn × 3 + desc Typography
      └─ div.MuiGrid-root.MuiGrid-item.MuiGrid-grid-xs-12.MuiGrid-grid-md-12  (流量统计, size=12)
         └─ EnhancedCard > ... > .MuiGrid-container (nested) > Grid items > Paper chart + 6 stat Papers
```

Latency chips: `<div class="MuiChip-root MuiChip-filled MuiChip-colorSuccess MuiChip-sizeSmall"><span class="MuiChip-label">208</span></div>`
(delay colors from `delayManager.formatDelayColor`: <250 success, <400 primary, ≥400 warning, error → error).
The app's traffic charts are `<canvas>`; the harness draws approximations on canvas (§6).

### 代理 (`src/pages/proxies.tsx`, `components/proxy/*`)

```
header > p title (代理组) + .MuiButtonGroup-root (规则/全局/直连: contained + 2 outlined)
       + button.MuiButton-root.MuiButton-outlined (链式代理, startIcon LanOutlined)
.base-container.no-padding > section > .base-content[style="height: 100%"]
└─ div[style="position: relative; height: 100%"]          (ProxyGroups root)
   └─ div[style="overflow-y: auto; contain: strict; …"]    (StickyVirtualList scroll parent)
      └─ div.sx-proxy-inner (position:relative; width:100%; padding-bottom:10px)
         ├─ div[style="pointer-events: auto; position: sticky; top: 0px; z-index: 2"]
         │  └─ div[style="padding: 4px 8px"]                ← ProxyRender type 0
         │     └─ div.MuiButtonBase-root.MuiListItemButton-root.MuiListItemButton-dense
         │        (style="background: rgb(40, 42, 54); height: 100%; border-radius: 8px")
         │        └─ Box > Box[row] > [nameBlock] [toolsBlock] [ExpandLess svg]
         │           nameBlock  = Box > .MuiListItemText-root
         │             ├─ span.MuiListItemText-primary > span (16px/700 group name)
         │             └─ div.MuiTypography-body2.MuiListItemText-secondary
         │                 └─ Box > span.Box > [div.Box "Selector" typebox] + [span subtitle]
         │           toolsBlock = Box > .MuiBox-root (6 × IconButton) + count Box > Chip("34")
         └─ div (member columns: display:grid; height:56px; margin:4px 0; gap:8px;
                 padding:0 16px; grid-template-columns: repeat(2, 1fr))     ← ProxyRender type 4
            └─ 2 × div.MuiButtonBase-root.MuiListItemButton-root.MuiListItemButton-dense
                  (+ .Mui-selected on current node; NO MuiListItem / MuiGrid wrapper!)
               ├─ Box (name + `now` + TypeBoxes: span.sx-typebox; delay right: .the-delay)
               └─ Box (right side: .the-delay / .the-check[hidden] / .the-icon or .the-pin/.the-unpin)
```

Important for v2.5.6/v2.6.0: 2-column node items are **bare**
`.MuiListItemButton-root`s inside a grid `Box`; there is **no**
`MuiListItem-root`, no `MuiGrid` item and no `MuiList-root` wrapper around them.
Single-column nodes (`ProxyRender type 2`) are `ListItem > ListItemButton` (not
in the harness fixture). Group header is `div[style="padding: 4px 8px"] >
.MuiListItemButton-root` (theme hook works). If `group.icon` were set, an
`<img width="32px" alt={group.name} style="margin-right:12px;border-radius:6px">`
would precede the ListItemText; the fixture group has no icon.

### 订阅 (`src/pages/profiles.tsx`, `components/profile/*`)

```
header > title 订阅 + 4 IconButtons (CheckBoxOutlineBlankRounded, RefreshRounded,
                                   TextSnippetOutlined, LocalFireDepartmentRounded color=primary)
.base-container.no-padding > section > .base-content[style="height: 100%"]
├─ .MuiStack-root[row] (toolbar: pt8, mb4, mx10, h36)
│  ├─ .MuiFormControl-root.MuiTextField-root > .MuiInputBase-root.MuiOutlinedInput-root.MuiInputBase-sizeSmall
│  │    > input + .MuiInputAdornment-root (paste IconButton) + fieldset.MuiOutlinedInput-notchedOutline
│  ├─ button.MuiButton-contained.MuiButton-sizeSmall.Mui-disabled (导入)
│  └─ button.MuiButton-contained.MuiButton-sizeSmall (新建)
└─ .MuiBox-root (scroll: pl10 pr10; height calc(100% - 48px); overflow-y auto)
   ├─ .MuiBox-root (grid: repeat(auto-fill, minmax(260px, 1fr)); gap 8px; px 4px; mb 12px)
   │  └─ .MuiBox-root (ProfileItem wrapper: position relative; radius 8px)
   │     └─ .MuiBox-root[aria-selected="true|false"]   ← ProfileBox (role/button-ish, clickable)
   │        ├─ Box > Box[row] > DragIndicator svg + h2.MuiTypography-h6 (18px/600) + refresh IconButton
   │        ├─ .MuiBox-root (h26 row) > p(host) + Box > span(1 天前)
   │        ├─ .MuiBox-root (h26 row) > span(33.6GB / 220GB) + span(-)
   │        └─ .MuiLinearProgress-root > .MuiLinearProgress-bar
   ├─ hr.MuiDivider-root.MuiDivider-middle (width calc(100% - 32px))
   └─ .MuiBox-root (mt 12 mb 10) > .MuiGrid-container (2 cols, gap 8)
      ├─ Grid item > .MuiBox-root[sx-profile-box]   ← ProfileMore, NO wrapper Box around it
      └─ Grid item > .MuiBox-root[sx-profile-box]
```

ProfileItem's `aria-selected` is the app's selection hook (React renders
`aria-selected="false"` for non-selected profiles too; ProfileMore has **no**
`aria-selected` attribute at all). `current` profile title is `primary.main`
(theme switches it) and the selected box gets `border-left: 3px solid` + shifted width.

### 设置 (`src/pages/settings.tsx`, `components/setting/*`)

```
header > title 设置 + .MuiButtonGroup-root.MuiButtonGroup-contained (3 IconButtons: help/telegram/github)
.base-content > .MuiGrid-container (12 cols, gap 12)
├─ Grid item (6/12) > .MuiBox-root (card: radius 16, bg #282a36, mb 12) > ul.MuiList-root
│  ├─ li.MuiListSubheader-root (16px/700, transparent bg)   ← SettingList title
│  ├─ ProxyControlSwitches: .MuiBox-root(p100, pr16) > .MuiBox-root (SwitchRow: flex between, p8 pr16, radius 12)
│  │     left: Play/Pause svg + p.MuiTypography-subtitle1(15px/500) + TooltipIcon buttons
│  │     right: span.MuiSwitch-root > switchBase/thumb/track
│  ├─ non-clickable SettingItem: li.MuiListItem-root (padding 5px 0-ish) > .MuiListItemText-root
│  │     > p.MuiTypography-body1.MuiListItemText-primary > div.Box(label + extra)
│  │     + trailing control (Switch / MuiSelect / TextField / p)
│  └─ clickable SettingItem: li.MuiListItem-root(disablePadding) > div.MuiListItemButton-root
│        > ListItemText + svg.ChevronRightRounded
└─ Grid item (6/12) > 2 × .MuiBox-root cards
```

Settings controls follow `base-switch.tsx` (42×26 switch, 22px thumb, translateX(16px)),
MUI `Select size="small"` (`MuiInputBase-root.MuiOutlinedInput-root.MuiSelect-root` >
`div.MuiSelect-select[role=combobox]` + input + svg.MuiSelect-icon + fieldset.MuiOutlinedInput-notchedOutline),
and `TextField size="small"` for 端口设置 / 订阅链接. 启动脚本 is a disabled
`Input disableUnderline` (no `MuiInput-underline` class) with an end-adornment
`MuiButton-text` 浏览.

### Overlays (`?page=overlays`; real DOM of each component)

- **Dialog** (`HomeSettingsDialog`): `.MuiDialog-root > .MuiBackdrop-root` +
  `.MuiDialog-container > .MuiPaper-root.MuiDialog-paper.MuiDialog-paperWidthXs.MuiDialog-paperFullWidth`
  > `h2.MuiDialogTitle-root`, `.MuiDialogContent-root` with
  `label.MuiFormControlLabel-root` × 9 (`.MuiCheckbox-root` + hidden input +
  `svg.MuiCheckbox-icon`), `.MuiDialogActions-root` with 2 text buttons.
- **Menu** (sidebar context menu, `anchorPosition`): `.MuiPopover-root.MuiModal-root.MuiMenu-root`
  > `.MuiPaper-root.MuiPopover-paper.MuiMenu-paper` > `ul.MuiList-root.MuiList-padding.MuiMenu-list`
  > `li.MuiButtonBase-root.MuiMenuItem-root.MuiMenuItem-gutters.MuiMenuItem-dense`
  (third item `Mui-disabled`).
- **Tooltip**: `.MuiTooltip-popper.MuiPopper-root` > `.MuiTooltip-tooltip.MuiTooltip-tooltipArrow.MuiTooltip-tooltipPlacementTop[role=tooltip]`.
- **Notices** (`NoticeManager`): fixed Box (top 20px / right 20px, z-index 1500,
  max-width 360px) > `.MuiSnackbar-root.MuiSnackbar-anchorOriginTopRight` >
  `.MuiPaper-root.MuiPaper-elevation0.MuiAlert-root.MuiAlert-colorSuccess.MuiAlert-filled[role=alert]`
  with `.MuiAlert-icon` (svg), `.MuiAlert-message`, `.MuiAlert-action` (close IconButton).
  Two filled notices (success + warning) are shown.

---

## 4. MUI v9 class facts verified against `@mui/material@9.4.0` source

- **Alert** (`variant="filled"`): root classes are
  `MuiPaper-root MuiPaper-elevation MuiPaper-elevation0 MuiAlert-root MuiAlert-colorSuccess MuiAlert-filled`
  (`root`, `color${Severity}`, `${variant}`). There is **no** `MuiAlert-filledSuccess`
  and **no** `MuiAlert-standardSuccess` in MUI v9. NoticeManager only ever uses
  `severity` + `variant="filled"`.
- **Snackbar**: root is `MuiSnackbar-root MuiSnackbar-anchorOriginTopRight`;
  with `children` it renders children directly (the `MuiSnackbarContent-root`
  Paper appears only when using the `message` prop, which the app does not).
- **Chip**: `MuiChip-root`, `MuiChip-sizeSmall`, `MuiChip-filled`/`MuiChip-outlined`,
  `MuiChip-colorPrimary/Success/Warning/Error`, `MuiChip-label` (no `labelSmall` class).
- **ListItemIcon**: `min-width: 36px` in v9 (not 56px), which is why the
  `marginLeft: -35px` + centered-label math in `LayoutItem` works.
- **ListItemButton**: `flex-grow: 1`; dense/regular padding 4/8px vertical.
- **Tooltip**: `MuiTooltip-popper`, `MuiTooltip-tooltip`, `MuiTooltip-tooltipArrow`,
  `MuiTooltip-tooltipPlacementTop`.
- **Menu**: `MuiPopover-root MuiModal-root MuiMenu-root` > `MuiPaper-root MuiPopover-paper MuiMenu-paper`
  > `MuiList-root MuiList-padding MuiMenu-list` > `MuiMenuItem-root …`.
- **Select**: `MuiInputBase-root MuiOutlinedInput-root MuiSelect-root` >
  `MuiSelect-select[role=combobox]` + `MuiSelect-nativeInput` + `MuiSelect-icon` + `MuiOutlinedInput-notchedOutline`.

---

## 5. Selector audit: original `theme.css` (32 KB, commit `700df2a`) vs current DOM

The theme that shipped before the Liquid Glass rewrite had these mismatches.
The same DOM is present in v2.5.6 and v2.6.0 unless noted.

| old theme selector (group) | status against v2.5.6/v2.6.0 DOM |
| --- | --- |
| `.base-content [class*="MuiGrid"] > .MuiBox-root .MuiListItemButton-root*`, `.base-content .MuiList-root > .MuiListItem-root > .MuiListItemButton-root*` | **Intended for proxy node rows, but multi-column node rows no longer match** (bare `ListItemButton` inside a grid `Box`; single-column rows still use a `ListItem` wrapper). These old selectors instead hit **settings clickable rows** (settings card is `Grid item > Box`, and clickable rows are `ListItemButton`). Result: proxy `.Mui-selected` styling never applies; settings rows get node styling. The new theme covers both bare grid buttons and single-column wrapped rows. |
| `.base-content [class*="MuiGrid"] > .MuiBox-root .MuiListItem-root`, `.base-content .MuiList-root > .MuiListItem-root` | Intended for node wrappers → now hits **settings list rows** (`.MuiListItem-root` inside settings cards). Gives settings rows borders/row backgrounds (visible in old-theme settings render). |
| `.base-content div[style*="padding: 4px 8px"] > .MuiListItemButton-root` | ✅ still matches group header in v2.5.6 and v2.6.0. |
| `.base-content [class*="MuiGrid"] > .MuiBox-root` (card glass) | ✅ matches home/settings cards; note traffic card now has `MuiGrid-grid-md-12`. |
| `.base-content [class*="MuiGrid"] > .MuiBox-root > .MuiBox-root` | matches EnhancedCard header/body Boxes (transparent) — harmless. |
| `.base-content .MuiBox-root[aria-selected]` | ✅ matches ProfileItem boxes (`true` and `false`); `[aria-selected="true"]` selected. |
| `.base-content > .MuiGrid-container > .MuiGrid-root > .MuiBox-root .MuiStack-root > .MuiPaper-root` (+ `::after`) — README called it legacy settings | **Mismatch:** it no longer matches settings cards, but it **does** match home 网络设置 tab Papers and 代理模式 Papers (inside EnhancedCard boxes). Old theme was still restyling those home buttons with "row" styling/indicator. |
| `.MuiAlert-standardSuccess/Warning/Error/Info` | ❌ dead: NoticeManager uses `variant="filled"`; v9 classes are `MuiAlert-filled` + `MuiAlert-color*`. |
| `.MuiSnackbarContent-root.MuiPaper-root` | ❌ dead: Snackbar renders Alert as child; no SnackbarContent Paper. |
| `.base-content div[style*="position: sticky"] > div[style*="display: flex"]` | Not hit on 代理 (sticky wrapper's child is `div[style="padding: 4px 8px"]`). Probably targets the 连接 page table header (not implemented in harness). |
| `.base-content .MuiTable*`, `.MuiAccordion*`, `.MuiTabs*`, `.MuiTab*`, `.MuiSlider*`, `.MuiFilledInput-root`, `.MuiDialog-paper .MuiListItem-root` | Not exercised by the 4 harness pages (connections/rules/logs and some dialogs use them; HomeSettingsDialog uses checkboxes, not ListItems). |
| `.base-content .MuiChip-root.MuiChip-filled.MuiChip-colorSuccess` etc. | ✅ matches latency chips (`MuiChip-filled MuiChip-colorSuccess`); Merge/Script chips are `.MuiChip-outlined.MuiChip-colorPrimary`. |
| `.MuiDialog-paper.MuiPaper-root`, `.MuiPopover-paper.MuiPaper-root`, `.MuiMenu-paper.MuiPaper-root` | ✅ match; specificity needed to beat app globals (§2). |
| `.the-logo svg`, `.the-logo svg path`, `.the-menu …`, `.the-traffic …`, `.the_titlebar` | ✅ exist. `.the_titlebar` only rendered when `decorated === false` (use `--titlebar custom`). |
| `img[width="32px"]` (group icon) | Valid v2.5.6+ hook, but fixture group has no icon → not exercised. |
| `#initial-loading-overlay` | Startup-only element; not in harness. |

---

## 6. v2.5.6 → v2.6.0 differences relevant to the theme

Spot-checked `v2.5.6` vs `v2.6.0` tag for `_layout.tsx`, `layout-sidebar.tsx`,
`layout-item.tsx`, `layout-traffic.tsx`, `window-controller.tsx`,
`notice-manager.tsx`, `proxy-render.tsx`, `proxy-item-mini.tsx`,
`home-profile-card.tsx`, `current-proxy-card.tsx`, `profile-item.tsx`,
`profile-more.tsx`, `layout.scss`:

- **layout-item.tsx (nav)**: v2.6.0 adds `expandedColorful` mode: the
  `ListItemButton` becomes `display:grid; grid-template-columns: 1fr minmax(0,max-content) 1fr;
  padding-right:1px`, `.MuiListItemIcon-root { min-width:auto; mr:0.5 }`, and the
  ListItemText drops `marginLeft:-35px`. Net visual result ≈ same centered label
  as v2.5.6 (and as `preview/*.png`); harness uses the v2.5.6 markup.
- **layout-traffic.tsx**: v2.6.0 adds an "unavailable" error state
  (`ErrorOutlineRounded` + message) when traffic/memory data is unavailable;
  normal rows unchanged. Harness renders the normal state.
- **notice-manager.tsx**: v2.6.0 enriches the service-permission notice (adds
  `<Box component="details">` etc.); `Snackbar` + `Alert variant="filled"`
  structure and positions are unchanged.
- **current-proxy-card.tsx**: v2.6.0 adds hierarchical group selection
  (`level:` prefix, `role="option"` items) inside the custom Popper selects;
  closed-select DOM/classes unchanged.
- **proxy-render.tsx**: still `div[style="padding: 4px 8px"]` group header with
  inline `background/height/border-radius`; member columns still
  `height:56; my:0.5; gap:1; px:2; repeat(col,1fr)` with bare `ProxyItemMini`
  `ListItemButton`s. Group header refactored into `ProxyGroupHeader`; no class
  changes relevant to the theme.
- **profile-item.tsx / profile-more.tsx**: logic/selection changes only; DOM
  classes unchanged. ProfileMore still returns a fragment (`<ProfileBox>` direct
  child of the Grid item).
- **layout-sidebar.tsx**: sortable wrapper omitted when not in reorder mode
  (ARIA/DnD only). DOM unchanged.

No theme selector should need to distinguish v2.5.6 from v2.6.0 for these pages;
`theme.css` currently targets both.

---

## 7. Harness approximations & deliberate deltas

**Architecture**
- Static HTML (`index.html`) + base CSS (`base.css`, `harness.css`) + runtime
  (`app.js`); no build step. `assets/mui-icons.js` and `assets/app-icons.js`
  embed icon path data / SVGs so everything works offline.
- MUI `sx={{…}}` styles are reproduced as readable `sx-*` classes in
  `harness.css` instead of Emotion-generated `css-xxxx` classes. **No**
  `style="…"` is used for sx-derived values on purpose, so that theme
  `[style*=…]` hooks only match elements where the app itself uses React
  `style={{…}}` (see §3 list). The visible DOM is the real MUI class structure.
- MUI v9 defaults are approximated (not the full Emotion output). Typography,
  dark palette, shadows=none, Button/IconButton/ButtonGroup/List/Switch/Select/
  TextField/Chip/LinearProgress/Dialog/Menu/Tooltip/Alert/Snackbar match the
  reference screenshots closely; rare states (focus rings, loading, ripples,
  transitions) are simplified.
- **Titlebar**: `preview/*.png` include the Windows native titlebar (app icon +
  "Clash Verge" + min/max/close) and do **not** show the app's custom
  `.the_titlebar` (in the app it is only rendered when `decorated === false`).
  The harness emulates the native bar as `.hv-os-titlebar` (not app DOM;
  unaffected by theme.css) and keeps a real `.the_titlebar` in the DOM, hidden
  in native mode and shown with `?titlebar=custom`. App DOM starts below the
  29.33 CSS px (44 physical) chrome; `.layout { height: 100vh }` is overridden
  to `100%` inside `.hv-app`, while theme fixed layers (`body::before/after`,
  `.layout::before`) still cover the full 929×772 viewport (wallpaper gradient
  is ~29 CSS px taller than in the real app; otherwise identical).
- **Canvases**: the two traffic graphs are hand-drawn approximations in
  `app.js` (no real data): sidebar sparkline matches the reference curve shape
  (flat baseline, orange + blue spike, dashed marker, 0.00 B/s / 62.3 MB
  rows); the home chart draws grid lines, "1.9MB", "10分钟" pill, 上传/下载
  legend and a small spark. Home stat cards below the chart are real DOM with
  fixture values.
- **Fonts**: Windows "Microsoft YaHei UI/Microsoft YaHei" + Arial →
  `'Noto Sans CJK SC'` + `'Liberation Sans'`; flags use Noto Color Emoji
  (preview used Windows/Twemoji flags). Latin text is slightly narrower, so
  the current-node name on 首页 fits on one line (in the preview it wraps after
  "3.1X |"); the app's node box is slightly narrower due to older padding.
- **Proxy page**: one expanded group ("CyberGuard", count 34) with 18 of 34
  nodes in 9 × 2-column rows. Group icon `<img>` is omitted (fixture has no
  icon). Sticky header is simplified: an in-flow
  `div[style="position: sticky; top: 0"]` wrapping the real
  `div[style="padding: 4px 8px"]` instead of the virtual list's absolute
  overlay + hidden measuring copy; no filter/sort/context popovers; single-column
  `ProxyItem` rows and `ProxyItemMini` hover (`检测`/`.the-check`) are not shown.
- **首页**: profile/traffic/network/mode/traffic-stats cards are included; the
  below-the-fold 网站测试 / IP 信息 / Clash 信息 / 系统信息 cards are not
  implemented. HomeSettingsDialog uses the real 9 card checkboxes.
- **连接 / 规则 / 日志 / 测试** pages are not implemented (nav items are inert).
  Sticky table-header hooks in the old theme therefore can't be verified here.
- **Overlays state** composes Dialog + Menu + Tooltip + 2 filled Notices in one
  frame; the app only shows one at a time. Positions are harness CSS
  (`.hv-menu-paper` 526/190, tooltip 526/332, dialog left 32/top 86, notices
  top-right 50/20) so all are readable at 929 CSS width.
- **Fixtures** are static (CyberGuard / cyberguard.cfd / 33.6GB / 220GB / "1 天前"
  / 2026-08-31 11:22 / node names & delays / 34 count / v2.5.6) mirroring the
  reference screenshots; no live data or interactions. Links are inert.

**Deliberate deltas vs `preview/*.png` (previews predate v2.5.6)**
- Profile grid uses v2.5.6's `repeat(auto-fill, minmax(260px, 1fr))` → the
  CyberGuard card is ~346 CSS px wide instead of the preview's ~232 px
  (old grid likely `minmax(220px,1fr)`); Merge/Script cards keep full width.
- Proxy rows use current source height (56 CSS + 4px margins → 64 CSS pitch vs
  ~60 in preview); settings rows follow current `p:5px` etc. so vertical rhythm
  differs by a few px (first row ~8 px higher, cumulative ~15 CSS).
- Home current-proxy card: the preview's selects are filled dark boxes and the
  node name wraps; current DOM/theme gives outlined/filled per theme CSS and a
  single-line name (font width).
- Nav labels are compact ("首页", "代 理" → "代理") to match `preview/*.png`;
  v2.5.6 zh locale actually ships spaced labels (`首 页`, `代 理`, …). Change
  the eight `MuiListItemText-primary` texts in `index.html` to switch.
- "Selector" tag: current `StyledTypeBox` uses primary-tinted border/text (base
  CSS); new theme overrides it.
- Current-proxy header sort icon is `AccessTimeRounded` (sortType=1) to match
  the preview's clock icon; source can also show `SortRounded`/`SortByAlphaRounded`.

**Known source-version oddities kept for fidelity**
- `.the-menu` list padding: MUI List padding 8px 0 wins over layout.scss
  `padding-top: 4px`; nav item centers measured ≈ 199/293/385/477/568/660/752/845
  physical, matching `preview/首页.png` within 1–2 px.
- `?scope=1` wraps even when a top-level `@keyframes` exists (to exercise the
  wrapped path); auto mode matches the app (raw for current theme).
- The app's `initial-loading-overlay` and `WindowResizeHandles` are not rendered.

---

## 8. Notes for theme authoring (things the harness revealed)

1. **Root Paper**: `.layout` is itself `.MuiPaper-root` (from `_layout.tsx`).
   Any selector using `:not(.MuiPaper-root *)` **never matches inside the app**
   (every `base-content` element is a descendant of the root Paper). The
   current theme pairs those selectors with `.base-content .MuiGrid-container >
   .MuiGrid-root > .MuiBox-root` fallbacks, which do match; avoid relying on
   the `:not(...)` variant alone (e.g. wide-card rule line ~1770 has no direct
   fallback but is saved by the `:has(> .MuiBox-root .MuiGrid-container)`
   selector; reduced-transparency/contrast blocks are paired as well).
2. **Notices**: target `.MuiAlert-root.MuiAlert-filled` +
   `.MuiAlert-colorSuccess/Warning/Error/Info` (MUI v9). `.MuiAlert-standard*`
   and `.MuiSnackbarContent-root` are not produced by NoticeManager.
3. **Proxy node rows**: bare `.MuiListItemButton-root` children of a grid Box
   (`div:has(> .MuiListItemButton-root + .MuiListItemButton-root) >
   .MuiListItemButton-root`) — current theme already styles them that way;
   single-column rows would be `li.MuiListItem-root >
   .MuiListItemButton-root` (not in fixture).
4. **App globals win ties**: `* { box-shadow: none !important }` and
   `.MuiDialog-paper { background: #2E303D !important }` are appended after the
   theme — keep `!important` + sufficient specificity for box-shadow / dialog
   background, and `!important` for `:root` variable overrides that the app sets
   inline on `<html>` (`--divider-color`, `--background-color`, `--primary-main`, …).
5. **`@scope`**: any occurrence of `@keyframes` (or the other at-rules in
   `TOP_LEVEL_AT_RULES`, even in a comment) disables wrapping in the real app.
   Keep a top-level `@keyframes` so the theme stays unwrapped. Test wrapped
   behaviour with `?scope=1`.
6. **Select hooks**: real app uses `image`-less custom `ButtonBase[role=combobox]`
   + `fieldset`/`legend` for the home proxy selectors (PersistentSelect) and
   MUI `Select` (`.MuiSelect-select[role=combobox]` + `fieldset`) in settings;
   `:has(> [role=combobox]) fieldset` works for both.
7. **Dialog/menu/tooltip in overlays**: all use MUI portal-level DOM in the
   harness; notice container is fixed top-right (top 20px in app webview).
8. **`preview/*.png` vs harness**: see §7 for the list of intentional deltas; the
   harness follows current source DOM over old screenshots where they conflict.

---

## 9. Regenerating embedded assets (if ever needed)

- App SVGs: `.research/dom/icons/{icon_dark,logo,itemicon/*}.svg` fetched from
  `clash-verge-rev/clash-verge-rev@v2.5.6` `src/assets/image/` (GPL-3.0).
- MUI icon paths: `.research/dom/mui-icons-raw/*.js` fetched from
  `unpkg.com/@mui/icons-material@9.4.0/` (Apache-2.0); `.research/dom/fetch-list.txt`
  / `mui-icon-list.txt` list the files; generation script logic is documented in
  this repo's history (extract `d:` from `"path", {…}` and emit `assets/mui-icons.js`).
- `dev/preview/assets/app-icons.js` holds the raw app SVGs; `window.APP_SVGS`
  keys: `home`, `proxies`, `profiles`, `connections`, `rules`, `logs`, `unlock`,
  `settings`, `__iconDark`, `__logo`.

## 10. Verification log

- Headless Chrome 159 (`google-chrome-stable --headless=new`), 929×772 CSS @
  DPR 1.5 → 1393×1158 PNGs; all 5 states render with no missing assets; console
  shows only `[hv] theme loaded: … | wrapped: false | topLevelAtRule: true`.
- Tested: `--theme theme.css` and `--theme .research/theme-new.css`; `--native`
  (1393×1158 @1); `--titlebar custom` (app `.the_titlebar` visible, OS chrome
  hidden); `--scope 1` (wrapped injection; rendered); `file://` open (theme via
  `<link>` fallback, `data-theme-loaded="1"`).
- Checked against `preview/*.png` via side-by-side crops (home current-proxy
  card, proxy group header, settings right column).
