> Maintainer note: paths under `.research/qa/` are not shipped; this audit is preserved for reference.

# qa-docs audit — license accuracy / README facts / selector coverage / static CSS integrity

Audited by `qa-visual/qa-docs` (read-only on deliverables; scratch under `.research/qa/probe/docs/`).
Task: checklist item 5 (license/README) + CSS integrity & selector coverage from item 4.

## Audited snapshot (all deliverables stable during audit)

| file | size | mtime (2026-12-17) | md5 / note |
| --- | --- | --- | --- |
| `theme.css` | 103,189 B / 1,919 lines | 14:38:50 | `f3fa19480a7aeb70315d74c41646698d` |
| `README.md` | 26,556 B / 331 lines | 14:39:38 | `d8a80f5bbb7b193f0eb6ca3a8ecf0127` |
| `THIRD_PARTY_NOTICES.md` | 8,065 B / 95 lines | 14:39:38 | `0023178785fb0f73564bced1fb9fac7b` |
| `LICENSE` | 1,066 B | 13:44 | MIT, `Copyright (c) 2026 Realimote` |
| `preview/*.png` | 6 files | 14:37:43 | 5× 1393×1158 + `折射对比.png` 1123×1016 (new Liquid Glass renders) |
| `dev/preview/{NOTICE,README,NOTES}.md`, `licenses/{GPL-3.0,Apache-2.0}.txt` | 2,116 / 3,004 / 37,022 B; 35,149 / 11,358 B | 14:38 | added during audit |
| `tools/build-refraction.py` | 20,882 B | 14:27 | header provenance present |

Earlier snapshot checks (for the record): at 14:27–14:36 `theme.css` was 105,167 B and README/previews were still the pre-Liquid-Glass versions (README 13:44, flat-glass; old `preview/首页.png` showed flat dark-blue cards). README + previews were rewritten/regenerated at 14:37–14:39; the audit below covers the **new** versions only. Final freshness re-check is recorded at the end of this file.

## Verdict

| area | verdict | worst open finding |
| --- | --- | --- |
| A. License accuracy | **PASS** | P1: `preview/*.png` license-scope contradiction (GPL-3.0 icons/UI vs "MIT") |
| B. README factual audit | **PASS with fixes** | P1: "MuiListItem 包裹已不存在" is false for single-column proxy view |
| C. Selector coverage vs v2.5.6/v2.6.0 | **PASS** | P2: dialog cancel gets primary accent (MUI 9 always emits `MuiButton-colorPrimary`); several MUI-v5 legacy names dead-but-paired; `MuiTypography-colorTextSecondary` dead → dialog secondary text not dimmed |
| D. Static CSS integrity | **PASS** | P2: `img[width="32px"]` box-shadow lacks `!important` → cancelled by app's `* { box-shadow: none !important }` |

**No P0 findings.** No unlicensed code/assets found in deliverables. No dead `--lg-*` variables, no external assets/URLs, no syntax/brace errors, and the `@keyframes` anti-`@scope` guarantee works in both v2.5.6 and v2.6.0 injection code.

## Findings (severity ordered)

### P1-1 — README claims the `MuiListItem` node wrapper "no longer exists"; it does (single-column mode)
- `README.md:262`: "代理节点行（`div:has(> .MuiListItemButton-root + .MuiListItemButton-root) > .MuiListItemButton-root`，不再依赖已不存在的 `MuiListItem` 包裹）".
- Reality: two-column grid (`col > 1`) renders bare `ListItemButton`s (type 4 → `ProxyItemMini`), but **single-column mode (`col <= 1`, including chain mode) still renders `ProxyItem` = `<ListItem><ListItemButton>`**:
  - `src/components/proxy/use-render-list.ts:346-365` (v2.6.0; same in v2.5.6 `:318-330`): `col > 1` → type 4, else type 2; `:138-140` `calculateColumns(...)`; `:262` chain mode type 2.
  - `src/components/proxy/proxy-item.tsx:67,192` (v2.6.0; v2.5.6 `proxy-item.tsx:77,~190`): `<ListItem sx={sx}> … <ListItemButton …> … </ListItem>`.
- Theme is correct (styles **both**): `theme.css:794-799` (`div:has(> .MuiListItemButton-root + .MuiListItemButton-root) > .MuiListItemButton-root, .MuiListItem-root:has(> .MuiListItemButton-root > .MuiListItemIcon-root)`), `:823-829` selected, `:1744-1749` @supports. No visual bug.
- Same inaccurate claim in `dev/preview/NOTES.md:51, 332-333, 487-490` ("node rows no longer match… MuiListItem wrapper gone").
- Fix: reword README/NOTES to "多列模式为裸 `ListItemButton`；单列模式仍为 `ListItem` 包裹；两组选择器均已覆盖" (and keep those selectors).

### P1-2 — `preview/*.png` licence scope contradicts the GPL-3.0 disclosure
- `dev/preview/NOTICE.md:10-12`: `dev/preview/` is GPL-3.0, but "`theme.css`、`tools/`、`README.md` 与 `preview/` 截图仍按根目录 MIT 许可发布". `README.md:308` repeats "`preview/` … 仍按 MIT 发布".
- Yet the same notice (`NOTICE.md:23-24`) and `THIRD_PARTY_NOTICES.md:88` state the screenshots depict Clash Verge Rev's GPL-3.0 UI/icons/logo; `dev/preview/assets/app-icons.js` embeds GPL-3.0 app SVGs (`__iconDark`, `__logo`, 8 nav icons) and `preview/首页.png`/`浮层.png` visibly contain the Clash Verge logo + app icons; `assets/mui-icons.js` is Apache-2.0.
- Fix: state that `preview/*.png` are project-generated renderings but contain GPL-3.0 app icons/UI (so not pure MIT), or remove `preview/` from the MIT sentence in both files. Not a redistribution blocker (GPL/Apache texts + notices are present in `dev/preview/licenses/`), but the licence label is inconsistent.

### P2-1 — Dialog cancel button gets the primary-accent style (theme comment's intent not achieved)
- `theme.css:1430-1432`: `.MuiDialogActions-root .MuiButton-root.MuiButton-colorPrimary, …MuiButton-textPrimary, …MuiButton-contained` → primary accent.
- MUI 9.4.0 always emits `MuiButton-colorPrimary` when `color` is omitted (`Button.js:41` `color${capitalize(color)}`, `Button.js:497` `color = 'primary'`), so **cancel** buttons match too:
  - `src/components/base/base-dialog.tsx:63` cancel `<Button variant="outlined" onClick={onCancel}>`; `:68` OK `<Button variant="contained" …>`; other dialogs pass no `color` as well (`profile-*-editor-viewer`, `provider-button`, `home.tsx:224`).
  - Confirmed visually in `preview/浮层.png`: 取消 and 保存 are identical accent-blue pills. Theme comment `theme.css:1411` ("取消 = 玻璃胶囊，保存/主操作 = 主色玻璃胶囊") is not realised. README does not claim the distinction (`README.md:329` only says "玻璃胶囊"), so this is a visual/design mismatch rather than a doc error.
- Fix option: drop `.MuiButton-colorPrimary` from the primary rule and key only on `.MuiButton-contained` (OK) vs `.MuiButton-outlined`/`:not(.MuiButton-contained)` (cancel/hint), or style non-contained dialog buttons as glass after the primary rule.

### P2-2 — `MuiTypography-colorTextSecondary` does not exist in MUI 9.4.0 → dialog secondary text not dimmed; preview masks it
- `@mui/material@9.4.0` Typography utility classes (`Typography/typographyClasses.js`) = `root,h1..h6,subtitle1/2,body1/2,inherit,button,caption,overline,align*,noWrap,gutterBottom` — **no `colorTextSecondary`**; `color` is applied via styled variants (`Typography.js:62-75`), not a `Mui*` class.
- Theme uses it at `theme.css:720` and `:905` (both paired with live `.MuiListItemText-secondary` → OK) and `:1457` (only paired with `.MuiFormHelperText-root`). The `--lg-text-dim` rule at `:1457` therefore cannot match real MUI 9 DOM; the generic `theme.css:1453` `body .MuiDialog-paper .MuiTypography-root { color: var(--lg-text) }` (specificity 0,2,1) most likely wins over MUI's variant styling, so `<Typography color="text.secondary">` inside dialogs (`connection-rule-dialog.tsx`, `sysproxy-privilege-dialog.tsx`, `log-viewer.tsx`, `backup-history-viewer.tsx`, `lite-mode-viewer.tsx`, `provider-button.tsx`) renders full-bright instead of `--lg-text-dim` (or at best MUI's `text.secondary`). Cosmetic only; fix by targeting the element actually used in dialogs or dropping the generic color override.
- `dev/preview/index.html` emits the legacy class 16× (`MuiTypography-colorTextSecondary`) plus `MuiGrid-item` 16×, `MuiButton-outlinedPrimary` 7×, `MuiButton-containedPrimary` 4× — none exist in MUI 9.4.0 — so the preview **masks** this dead selector and `README.md:306` ("使用真实 MUI v9 类名") overstates harness fidelity (NOTES §7 does disclose approximations). Theme selectors still work in the harness because they key on variant classes (`MuiButton-contained`/`outlined`, `MuiListItemText-secondary`).

### P2-3 — `img[width="32px"]` group-icon box-shadow is cancelled by the app's global reset
- `theme.css:745-752`: `border-radius: 9px !important;` (ok) but `box-shadow: 0 4px 10px …, 0 0 0 1px rgba(255,255,255,.16), inset …;` **without `!important`**.
- App appends `* { outline: none !important; box-shadow: none !important; }` after the injected CSS (`use-custom-theme.ts` globalStyles; mirrored in `dev/preview/app.js:195-196`); `!important` on `*` beats a normal declaration at any specificity → the intended ring/inset highlight on group icons is dropped (the `filter: drop-shadow(...)` on the next line still applies).
- This is the **only** one of 56 `box-shadow` declarations in theme.css without `!important` (55/56 have it; all other shadow selectors have non-zero specificity, none use `:where()`/`*`). Add `!important` if the ring is wanted.

### P2-4 — README: preview size claim off for `折射对比.png`; 5 user-facing vars undocumented; 2 minor wording issues
- `README.md:21` says all images "渲染为 1393×1158"; `preview/折射对比.png` is **1123×1016** (a crop/comparison composite; `THIRD_PARTY_NOTICES.md:89` correctly calls it "局部对比图"). Mention it separately.
- Main `:root` has **76 unique `--lg-*` vars**; README covers 71 (via names or `--lg-accent*`/`--lg-blur-*`/`--lg-refract-*`). Undocumented user-facing vars: `--lg-body-bg` (`theme.css:29`), `--lg-radius-pill` (`:80`), `--lg-success-soft` (`:147`), `--lg-warning-soft` (`:149`), `--lg-error-soft` (`:151`). (No dead/unused `--lg-*` vars remain — earlier dead `--lg-active`, `--lg-highlight-soft`, `--lg-overlay-blur`, `--lg-text-faint` were removed.)
- `README.md:30` / `:42` "列表行（轻，仅 hover/选中折射）": only **node rows** get refraction on hover/selected (`theme.css:869-875`, `@supports` `:1744-1749`); settings list rows never get a backdrop filter. Minor wording.
- `README.md:185` "改 blur 无需重生成贴图": rendering-wise true, but any manual edit of the generated block makes `tools/build-refraction.py --check` report a mismatch (and next regen overwrites). Worth a one-line caveat.
- `README.md:44` "带 color-mix 兜底": only the 5 accent custom properties have explicit `rgba` fallbacks (`theme.css:134-143`); 31 rule-level `color-mix()` declarations have no prior same-property fallback (e.g. `:1066-1091`, `:1290-1307`, `:1429-1447`). Fine for modern WebView2 (Chromium ≥111); in an old engine those declarations drop and base styles remain.

### P2-5 — repo hygiene: no `.gitignore`; `.research/` (200 MB) and new deliverables untracked
- `git ls-files` = only `LICENSE, README.md, theme.css, preview/{首页,代理,订阅,设置}.png`; `git status` shows `M README.md`, `M theme.css`, `M` 4 previews, and untracked `THIRD_PARTY_NOTICES.md`, `dev/`, `tools/`, `preview/浮层.png`, `preview/折射对比.png`, `.research/`, `.chrome-profile*/`, plus `tools/__pycache__/`.
- README links `THIRD_PARTY_NOTICES.md`, `dev/preview/*`, `tools/build-refraction.py`, the two new previews — all must be `git add`-ed before publish.
- No `.gitignore`: `.research/` contains third-party study copies (shuding clone, designstyle `glass.py`/tokens, Juejin HTML, archisvaze/nik refs, CVR source tarball/tree) and 200 MB of scratch; `THIRD_PARTY_NOTICES.md:9` says it is not distributed, so add `.gitignore` (`.research/`, `.chrome-profile*/`, `__pycache__/`, `*.pyc`) to enforce that. `tools/__pycache__/` should not ship.

### P3 — precision notes (no action strictly required)
- `README.md:268` wrap rule: app checks `lowerCss.includes(rule)` for 10 at-rule strings (`TOP_LEVEL_AT_RULES`, `use-custom-theme.ts:17-28,47-59` / `.research/cvr/use-custom-theme.ts:17-30,47-59`), i.e. **any** occurrence (even in a comment) of `@keyframes` etc. disables `@scope`; it is not strictly "顶层 at-rule". The actionable advice ("keep `@keyframes lg-blobs`") is correct.
- `README.md:276`: "8 档折射值约 23.6 KB" measured 24,255 B (23.7 KiB) and "丝带+光斑约 9.3 KB" measured 9,324 B (9.1 KiB) — fine as approximations; `--nochroma` saves 8,016 B ≈ 8 KB (verified).
- `dev/preview/NOTES.md:340` / §8 "`MuiSnackbarContent-root` dead" is **incorrect**: `connection-detail.tsx:38-51` (v2.5.6) / `:63-80` (v2.6.0) uses `<Snackbar message={…}>`, and MUI 9 `Snackbar.js:238-240` renders `SnackbarContent` (Paper) when `children` is absent → `theme.css:1606` (`body .MuiSnackbarContent-root.MuiPaper-root`) and `:1816` (reduced transparency) are **live**. Likewise `NOTES.md:341` "sticky hook probably targets connections": it matches the real connections table header (`connection-table.tsx:775-790` v2.5.6 / `:841-850` v2.6.0). Update NOTES (and don't let README repeat "dead").

## A. Licence accuracy — PASS (details)

Compared `THIRD_PARTY_NOTICES.md` + `LICENSE` + `README.md:310-323` against `.research/notes/LICENSE-NOTES.md` and `license-raw.md`:
- MIT notices required and present with **exact** copyright lines from raw LICENSE evidence: camy-x `Copyright (c) 2026 camy-x` (`THIRD_PARTY_NOTICES.md:15,41`), shuding `Copyright (c) 2025 Shu Ding` (`:22,38`), archisvaze `Copyright (c) 2026 Archis Vaze` (`:23,39`), nikdelvin `Copyright (c) 2025 Nikita Stadnik` (`:24,40`); standard MIT body reproduced (`:35-60`); camy-x disclosed as adapted scaffold (not just inspiration) + wallpapers excluded (`:17-18`); archisvaze photos excluded (`:31`).
- `rdev/liquid-glass-react`: listed as ecosystem reference with exact `Copyright 2025 MAX ROVENSKY` (`:78`), no code used — notice not required, correct.
- Ideas-only, no code copied, clearly marked non-OSS: guanmo-ai/design-style #014 (no LICENSE, credit 观默 @guanmo_ai), Juejin article (limengzhe, 2025-06-12), liquidglassdesign.com blog (zh/en URLs) (`:62-74`; README `:316-319`). No code copied from them (independent generator check below).
- Clash Verge Rev GPL-3.0 + `dev/preview/` exception (`THIRD_PARTY_NOTICES.md:6,79-83`; `dev/preview/NOTICE.md`; `dev/preview/licenses/GPL-3.0.txt` 674 lines = full GPLv3; `licenses/Apache-2.0.txt` 202 lines = full Apache-2.0; Material Icons credit `Copyright Google LLC`). Before the 14:38 update this was a gap (app-icons.js GPL + mui-icons Apache unmentioned); it is now disclosed.
- `theme.css` header points to README + `THIRD_PARTY_NOTICES.md` (`theme.css:12`); `tools/build-refraction.py:44-55` carries provenance/credits.
- No verbatim upstream identifiers/comments in deliverables (`grep` for shuding/archisvaze/nikdelvin/camy/rdev/getDisplacementFilter/ChromaticAberration in theme.css = 0; the only third-party names are in `tools/build-refraction.py` credits and notices).
- Generator independence (`tools/build-refraction.py` vs study refs; normalised lines ≥24 chars, longest common block / shared unique lines):
  `glasslab.py` 11 / 30 (same-project ancestor), `gen_glass_filters.py` 1 / 2, `designstyle-glass.py` 1 / 3, `nik-liquidGlass.ts` 0 / 0, `nik-LiquidGlass.astro` 0 / 0, `shuding liquid-glass.js` 0 / 0, `archisvaze-index.html` 0 / 0. No upstream copy signs. `--check` passes (`8 档，chroma 6%`).
- camy-x overlap could not be re-measured offline (no local `injection.css`); `LICENSE-NOTES.md:74-79` records the measurement on the earlier 1004-line theme (160 lines / 41 rules); notice honestly says early scaffold adapted / current version heavily reworked. Optional: re-measure if you publish the claim.
- Assets: theme's embedded `--lg-aurora-ribbons`/`--lg-aurora-bokeh` decode byte-identical to project-original `.research/glass-lab/harness/{ribbons,bokeh}.svg` (sha256 `073f61c3…`, `10ef87c9…`); no third-party wallpapers/photos in `theme.css`, `preview/`, or `dev/preview/`.
- `.research/` copies: NOT tracked (`git ls-files` excludes them) ✓; no `.gitignore` enforcement (P2-5).
- `LICENSE` unchanged MIT (`Copyright (c) 2026 Realimote`) ✓; README licence section links `THIRD_PARTY_NOTICES.md` ✓. All relative links in README/THIRD_PARTY/NOTICE/README/NOTES resolve (25 + 8 + 6 + 2 + 1 links, 0 broken; 6 preview images exist).
- Remaining licence nuance: P1-2 (`preview/*.png` MIT claim vs GPL icons/UI).

## B. README factual audit — PASS with fixes

**Install steps** (`README.md:48-54`): UI labels match v2.6.0 zh locale — `components.verge.basic.title = Verge 基础设置`, `components.verge.theme.title = 主题设置`, `fields.cssInjection = CSS 注入`, `actions.editCss = 编辑 CSS`; `ThemeViewer` emits "CSS 注入" row + "编辑 CSS" button (`theme-viewer.tsx:172-184`). Path "设置 → Verge 基础设置 → 主题设置 → CSS 注入 → 编辑 CSS" is correct; dark-mode requirement matches theme; "约 100 KB" = 100.8 KiB ✓.

**Variables table** (`README.md:143-199`) vs `theme.css:13-172`: every documented var exists; defaults verified:
- `--lg-tint` `rgba(8,12,26,.16)` ✓; `--lg-tint-strong` `.28` ✓; `--lg-veil` `.40→.25→.04` ✓; `--lg-row-bg` `.28`, `--lg-row-bg-node` `.42` ✓; `--lg-hover` `.08` ✓; borders `.22/.10/.38` ✓; radii `22/14/999/26` ✓; scrims `.22/.36` ✓; `--lg-wp-blur 0px`/`--lg-wp-saturate 1.08` ✓; blob opacity `.55`, blur `64px`, motion `44s` ✓; `--lg-overlay-tint rgba(9,13,27,.62)` ✓, `--lg-backdrop rgba(3,6,14,.5)` ✓, `--lg-tooltip-bg rgba(8,11,20,.84)` ✓, text `.96/.76` ✓, input/chip/sticky `.42/.07/.58` ✓, scrollbar `.22/.38` ✓, semantic colors ✓, accent `var(--primary-main,#5ab0f8)` ✓.
- Refraction table (`README.md:171-181`): all 8 tiers exist with matching design sizes / blur / max-disp / saturate vs `tools/build-refraction.py` `TIERS` (`card 340×250 blur5 31.7`; `wide 700×300 blur5 35.2`; `profile 336×120 blur4 22.1`; `bar 690×76 blur4 20.4`; `row 336×56 blur3.5 17.2`; `pill 160×44 blur3.5 15.3`; `overlay 500×400 blur9 38.7`; `menu 260×280 blur7 22.1`) and theme comments (`theme.css:95-122`). `--lg-blur-*` = same blur/saturate ✓. Radius mapping claim (`README.md:245`) verified: card/wide/profile map r22 ↔ CSS 22px; bar r20 ↔ group header `border-radius:20px` (`theme.css:702`); row r14 ↔ `--lg-radius-sm` (`:759`); overlay r26 ↔ `--lg-radius-overlay` (`:1377`); menu r18 ↔ overlay base `18px` (`:1362`) ✓.
- Missing vars: P2-4 (5 vars). `--lg-overlay-blur` mentioned only as removed/replaced (`README.md:331`) — correct (old var removed; replaced by `--lg-blur-overlay`/`--lg-blur-menu`).
- No dead vars: 76/76 main `:root` `--lg-*` used via `var()`.

**Compatibility & fallback claims**:
- `README.md:8, 35, 247-257, 263`: refraction gated by `@supports (background: paint(lg))` (`theme.css:1717`), base `--lg-blur-*` outside; Chromium only, WebKit/Firefox fall back — consistent with `FILTER-RECOMMENDATIONS.md:120-135` and NOTES; Firefox 162.0.1 + Chrome 159.0.8154.107 installed here (README:279 "Chromium 159、Firefox 162" ✓; FILTER-RECOMMENDATIONS' "Firefox 159" is stale, not README).
- `README.md:214` `--lg-refract-X: none` caveat vs `var(--lg-blur-X)`/`initial`: **correct** — all uses are `var(--lg-refract-x, var(--lg-blur-x))` (`theme.css:1720-1772`), so `none` resolves to `none` (drops blur too), `initial` invalidates the custom property and takes the `var()` fallback (blur-only); verified in `FILTER-RECOMMENDATIONS.md:124-132`.
- `README.md:266-268` `@keyframes`: app's wrap trigger (`use-custom-theme.ts:17-28,47-59`, identical in v2.5.6 and v2.6.0 except scope limit) disables wrap when any `@keyframes` substring exists; theme has top-level `@keyframes lg-blobs` at `theme.css:201` (`@media (prefers-reduced-motion: no-preference)` at `:229` only gates the `animation`, `animation: lg-blobs …` at `:231`) → stays unwrapped in both versions ✓. (`@supports` and `@media` are not in the trigger list.) Precision note P3.
- `README.md:255-257`: reduced-transparency closes blur/refraction and hides blobs+ribbons (`theme.css:1794-1862`; all base blur selectors covered, incl. `MuiSnackbarContent-root`, `MuiAlert-root`, `MuiBackdrop-root`); reduced-motion kills animations/transitions (`:1781-1791`); reduced-contrast darkens surfaces/text/borders and hides blobs/ribbons while **keeping** refraction (`:1864-1897` — no `backdrop-filter` override) — matches README table.
- `README.md:205-213` low-power: `:root` override example works (later `:root` wins); commented block at `theme.css:1906-1918` contains all 8 `--lg-refract-* → var(--lg-blur-*)` ✓.
- `README.md:276` size claims: 103,189 B = 100.8 KiB ✓; refract block 24,255 B ✓; aurora 9,324 B ✓; `--nochroma` saves 8,016 B ✓.
- `README.md:118-135` presets: use vars that exist (`--lg-wallpaper` gradient list, `--lg-blob-a..d`) ✓; `:75-105` wallpaper recipes (`--lg-wallpaper`, `--lg-aurora-*`, `--lg-blob-opacity`, `--lg-scrim-*`) all valid; "screen 混合" ✓ `theme.css:246`.
- `README.md:277` Tooltip = blur only (`theme.css:1529-1541`, blur 14px, no url; not in @supports) ✓; menu 260×280 ✓.
- `README.md:21` preview disclosure: DOM-replica render, Chromium 159, 929×772@150% → 1393×1158, not real app screenshots, 折射对比 top=blur-only/bottom=default — verified against `dev/preview/screenshot.sh:76-86`, `dev/preview/NOTES.md:389-470`, and the images themselves (`首页/代理/订阅/设置/浮层` are new Liquid Glass; `折射对比.png` top blur-only / bottom refracted). Only size claim for `折射对比.png` is off (P2-4).
- `README.md:21` "不是桌面端实机截图" ✓ (old previews were real-app-like flat-glass; replaced).
- `README.md:278` "dev/preview 未覆盖连接、规则、日志、首页测试/IP/信息卡等页面": accurate; also **not** covered: 测试/解锁测试页 (`/unlock`, `pages/unlock.tsx`) and the `Card` selectors that only it exercises — verified from source only (see C).
- `README.md:262` problems: P1-1 (`MuiListItem`); "首页全宽流量卡（嵌套 Grid 结构兜底）" ✓ (`theme.css:629-635` + `@supports:1725-1728`, matches `enhanced-traffic-stats.tsx:262-275`); "ProfileBox 直接位于 Grid item 下" ✓ (`profile-more.tsx:122-124`; `profile-item.tsx:649-650`; `profile-box.tsx` = `styled(Box)`); "真实 `<fieldset>` + `[role="combobox"]`" ✓ (`current-proxy-card.tsx:359-411`); "MUI v9 的 MuiAlert-color*" ✓.
- `README.md:331` "保留旧版核心变量名": old vars (git `HEAD:theme.css`, 54 names) — kept 49; removed `--lg-active`, `--lg-highlight-soft`, `--lg-overlay-blur` (README calls out overlay-blur; the other two are internal) ✓ accurate as stated ("核心…等").
- `README.md:306` "真实 MUI v9 类名" overstated (P2-2); P1-1 wordings.

## C. Selector coverage vs real app source (v2.5.6 + v2.6.0)

Method: full v2.5.6 (`v2.5.6` tag, 238 `src/**/*.{ts,tsx,scss}`) and v2.6.0 (258 files) downloaded from GitHub raw to `.research/qa/probe/docs/{app256,app260}/full/` + `@mui/material@9.4.0`/`@mui/system@9.4.0` sources in `.research/qa/probe/docs/mui/`; theme selectors extracted with `.research/qa/probe/docs/analyze_css.py`. Both versions use `@mui/material ^9.4.0` (`package.json:53` / `:48`).

### Verified matches (live selectors)
| group | theme selectors (lines) | source evidence |
| --- | --- | --- |
| Shell/layout | `.layout`, `.layout-content__left`, `.layout-content__right`, `.the-bar`, `.the-content`, `.the_titlebar`, `.base-page > header`, `.base-container > section`, `.base-content` (`theme.css:275-330`, `:429-435`) | `_layout.tsx:97,158,190-195`; `layout-256.tsx:55,130,162-167`; `base-page.tsx:24-43`; `layout.scss:30-100,201-234` |
| Sidebar/nav | `.the-logo`, `.the-menu`, `.the-menu .MuiListItemButton-root.Mui-selected`, `.the-traffic` (`:330-423`) | `layout-sidebar.tsx:120-146,174,223` (v2.6.0; v2.5.6 `:120-144,221`); `layout-item.tsx:38-92` (`selected` → `Mui-selected`); `class="the-newbtn"` |
| Cards (home/settings) | `.base-content .MuiGrid-container > .MuiGrid-root > .MuiBox-root` + `::after` + `> .MuiBox-root:first-child` (`:537-580`) | `home.tsx:257-262,350-354`; `settings.tsx:77-116`; `enhanced-card.tsx:65-94`; home card roots: `EnhancedCard`/`Box` (`current-proxy-card.tsx:956-957`, `proxy-tun-card.tsx:180-181`, `clash-mode-card.tsx:158-159`) |
| Unlock/test page cards | `.base-content [class*="MuiGrid"] > .MuiCard-root`, `.base-content .MuiCard-root` (`:679-691`) | `pages/unlock.tsx:235-279` (route `/unlock` = 侧栏「测试」/解锁测试; `_navigation.tsx:68-71`; `_navigation-meta.ts:17-19`; `tabs.unlock = 测 试`, `tests.unlock.page.title = 解锁测试`): `<BasePage><Grid container><Grid size={1}><Card>` → Card direct child of Grid item ✓ |
| Wide traffic card | `:has(> .MuiBox-root .MuiGrid-container)` (`:629-635`, `@supports:1725-1728`) | `home.tsx:285-293`; `enhanced-traffic-stats.tsx:262-275` (nested `<Grid container>` inside `EnhancedCard` Box) |
| Profile cards + selected accent bar | `.base-content .MuiBox-root[aria-selected]` / `[aria-selected="true"]` + `::after` + `h2`/`Chip` (`:537-627`, `:932-946`) | `profile-item.tsx:649-650` (`aria-selected={selected}`), `profile-box.tsx:3-59` (`styled(Box)`, selected left-border 3px, `& h2`); `profiles.tsx:728-801` (Grid inside `.base-content > .MuiBox-root`); `profile-more.tsx:122-124` (no `aria-selected`; matched by `:623` nested rule) |
| Group header | `div[style*="padding: 4px 8px"] > .MuiListItemButton-root` (`:698-708`, `:719-750`) | `proxy-render.tsx:213` v2.5.6 / `:191` v2.6.0 (inline `style={{padding:'4px 8px'}}` > `ListItemButton`) |
| Group icon `img[width="32px"]` | `:745` | `proxy-render.tsx:100-120` v2.5.6 / `:79-99` v2.6.0 (`width="32px"`) |
| Node rows — 2-col | `div:has(> .MuiListItemButton-root + .MuiListItemButton-root) > .MuiListItemButton-root` (+ `:hover`, `.Mui-selected`) (`:761-873`) | `proxy-render.tsx` type 4 (`:279-296` v2.5.6 / `:290-300` v2.6.0) > `proxy-item-mini.tsx:39-45` (bare `ListItemButton`, `selected` → `Mui-selected`, siblings inside grid `Box`); `.the-check/.the-delay/.the-icon` `proxy-item-mini.tsx:166-213` |
| Node rows — 1-col | `.MuiListItem-root:has(> .MuiListItemButton-root > .MuiListItemIcon-root)` (+ hover/selected), `.MuiListItem-root > .MuiListItemButton-root` (`:777-873`) | `proxy-render.tsx` type 2 → `proxy-item.tsx` v2.6.0 `:67,74,86-192` (`ListItem > ListItemButton > ListItemText + ListItemIcon`); v2.5.6 `:77-121`; `use-render-list.ts:360-365` (col<=1) |
| Settings rows | `.MuiListItem-root` / `MuiListItemButton-root` / `MuiListItemText-*` / `MuiListSubheader-root` / `MuiDivider-root` (`:755-800`, `:884-936`) | `setting-comp.tsx:52-92` (`SettingItem` = `ListItem`/`ListItemButton`; `SettingList` = `List > ListSubheader`); `setting-*.tsx` (all render `SettingList`) |
| Sticky header | `div[style*="position: sticky"] > div[style*="display: flex"]` (`:965`) | `connection-table.tsx:775-790` v2.5.6 / `:841-850` v2.6.0 (both inline `style`; verified in raw tag files). Proxy sticky wrapper's child is `div[style="padding: 4px 8px"]` → not matched (by design). |
| Buttons | `.MuiButton-root`, `-contained`, `-outlined`, `-text`, `-sizeSmall`, `-colorError/Success/Warning/Info` (`:1007-1100`) | `buttonClasses.js`; `Button.js:41,497` (`MuiButton-color*` always emitted); app uses `color="error|warning|..."` buttons (`enhanced-traffic-stats.tsx:176` etc.) |
| Switch | `.MuiSwitch-track`, `.MuiSwitch-switchBase.Mui-checked + .MuiSwitch-track`, `.MuiSwitch-thumb` (`:1157-1179`) | `Switch.js:211-330` (track sibling after switchBase; `Mui-checked` on switchBase); ~77–78 `<Switch>` uses across 19–20 files |
| Inputs/Select/combobox/fieldset | `.MuiOutlinedInput-root`, `.MuiSelect-select`, `.MuiSelect-icon`, `.MuiInputLabel-root`, `.MuiFormHelperText-root`, `[role="combobox"]`, `fieldset`, `:has(> [role="combobox"])` (`:1124-1155`, `:1186-1240`) | `SelectInput.js:718` (`role="combobox"`); `NotchedOutline.js:16` (`fieldset`); `current-proxy-card.tsx:359-411` (ButtonBase `role=combobox` + `Box component="fieldset"`); `base-styled-select.tsx` (MUI Select); settings `Select`s |
| Chip | `.MuiChip-root`, `-outlined`, `-filled`, `-colorPrimary/Success/Warning/Error`, `-icon/-label` (`:1268-1316`) | `chipClasses.js`; latency chips `color={convertDelayColor(...)}` → success/warning/error/primary (`current-proxy-card.tsx:155-170,526,597,1141`); Merge/Script chips outlined+primary (`profile-more.tsx:153`) |
| Tabs | `.MuiTabs-root`, `.MuiTab-root.Mui-selected`, `.MuiTabs-indicator` (`:1321-1339`) | `backup-history-viewer.tsx:343-359` (v2.5.6 & v2.6.0) |
| Dialog | `.MuiDialog-paper.MuiPaper-root`, `.MuiDialogTitle-root`, `.MuiDialogActions-root .MuiButton-root`, `.MuiBackdrop-root` (`:1356-1460`, `:1522-1526`) | `base-dialog.tsx:46-73`; 22–24 `<Dialog>` uses; `dialogClasses.js` |
| Menu/Popover/Popper | `.MuiPopover-paper.MuiPaper-root`, `.MuiMenu-paper.MuiPaper-root`, `.MuiPopper-root > .MuiPaper-root`, `.MuiMenu-list`, `.MuiMenuItem-root` (+ selected/hover) (`:1356-1372`, `:1470-1498`) | `Menu.js:43-48,123-133` (popover paper + menu paper; list); `Popper.js:20` + `popoverClasses.js`/`popperClasses.js`; `current-proxy-card.tsx:384-412` (`Popper > Paper > MenuList > MenuItem`); `layout-sidebar.tsx:179-211` (`Menu > MenuItem`) |
| Tooltip | `.MuiTooltip-tooltip`, `.MuiTooltip-arrow` (`:1529-1545`) | `tooltipClasses.js`; `Tooltip.js:50,600-601`; 36 `<Tooltip>` uses (incl. `arrow`) |
| Alert / Snackbar | `.MuiAlert-root.MuiAlert-colorSuccess/Warning/Error/Info`, `.MuiAlert-icon`, `.MuiAlert-action .MuiIconButton-root`, `.MuiSnackbarContent-root.MuiPaper-root` (`:1548-1618`) | `alertClasses.js`; `Alert.js`; `notice-manager.tsx:267-308` v2.5.6 / `:326-367` v2.6.0 (`Snackbar > Alert severity variant="filled" action=…`); 20–23 `<Alert>` uses incl. standard/outlined; `connection-detail.tsx` `<Snackbar message=…>` → `SnackbarContent` Paper (`Snackbar.js:238-240`; `SnackbarContent.js:33` styled(Paper)) |
| Disabled / error / focus | `.Mui-disabled`, `Mui-error`, `Mui-focusVisible`, `Mui-focused` (`:1625-1670`) | MUI 9 classes (`buttonClasses`, `formHelperTextClasses`, `inputLabelClasses`, `outlinedInputClasses`, `listItemButtonClasses`, `menuItemClasses`, `switchClasses`, `sliderClasses`, `tabClasses`); `body .MuiDialog-root`, `body .MuiPopover-root` exist on Menu/Select roots (`Popover.js:73-74,344`; `Menu.js:43,123`) |
| Scrollbars / selection | `body *::-webkit-scrollbar*`, `::selection` (`:1678-1705`) | app `index.scss` sets same pseudo-elements; theme wins via later `!important`/specificity |
| Keyboard focus ring | `outline: 2px solid … !important` on `body .Mui*:focus-visible`/`Mui-focusVisible` + `[role=combobox]:focus-visible` (`:1656-1666`) | beats appended `* { outline: none !important }` (higher specificity) — verified by cascade; not visually exercised here (qa-visual) |

### Dead but harmless (no real element — or legacy MUI v5 names paired with live MUI 9 selectors)
- `MuiSlider-*` (`theme.css:1245-1277`): **0** `<Slider>`/`slider` in v2.5.6/v2.6.0 sources — dead family, harmless. README mentions "滑块" (`:41`) though the app does not currently use Slider.
- `MuiAccordion-root` (`:889-900`, `:1343-1353`): **0** `<Accordion>` uses — dead, harmless.
- `MuiTableCell-*` / `MuiTableRow-*` (`:972-990`): app uses a custom div-based connection table (`connection-table.tsx`), **0** MUI Table imports — dead, harmless; the real table header is covered by the sticky hook (live, above).
- Legacy MUI v5 aliases, all paired with live MUI 9 selectors: `MuiAlert-standardSuccess/Warning/Error/Info` & `-filled*` (`:1548-1556`, `:1571-1572`, …; live part = `.MuiAlert-root` and `.MuiAlert-color*`); `MuiButton-contained{Error,Success,Warning,Info}` (`:1067,1074,1081,1088`; live = `MuiButton-color*`); `MuiButton-textPrimary` (`:1431,1446`; live = `MuiButton-colorPrimary` / `MuiButton-contained`); `MuiTypography-colorTextSecondary` at `:720`, `:905` (live = `MuiListItemText-secondary`).
- **Misses real elements (minor):** `MuiTypography-colorTextSecondary` at `:1457` (dialog secondary Typography — P2-2). `MuiButton-textPrimary`/`MuiAlert-filled*` etc. alone would miss, but each is paired.
- `div[style*="position: sticky"] > div[style*="display: flex"]`: **live** (connection table header); corrections to NOTES noted in P3.

### Real DOM hooks — all verified
| hook | verdict | evidence |
| --- | --- | --- |
| `div[style*="padding: 4px 8px"]` | ✅ matches group-header wrapper in v2.5.6 & v2.6.0 | `proxy-render.tsx:213` / `:191`; theme `:693, 698-708, 719-745, 1738` |
| `div[style*="position: sticky"] > div[style*="display: flex"]` | ✅ matches connection table sticky header in both versions | `connection-table.tsx:775-790` / `:841-850`; theme `:965` |
| `[aria-selected]` (scoped `.MuiBox-root[aria-selected]`) | ✅ matches `ProfileBox` (`styled(Box)` → `MuiBox-root`) in both versions; `aria-selected` on `MenuItem` (`current-proxy-card.tsx:490,1181`) is **not** `MuiBox-root`, so unaffected; `TestBox` (`styled(Box)` that reads an `aria-selected` prop) is rendered **without** the attribute (`test-item.tsx:62`) → no over-match | `profile-item.tsx:627/650`; `profile-box.tsx`; theme `:537-627, 932-946` |
| `img[width="32px"]` | ✅ valid hook; not exercised in preview fixture (group has no icon) | `proxy-render.tsx:102,110,118` / `:81,89,97`; theme `:745` (box-shadow caveat P2-3) |
| `[role="combobox"]` + `fieldset` | ✅ PersistentSelect (`ButtonBase role=combobox` + `Box component=fieldset`) and MUI Select (`role=combobox` + `OutlinedInput fieldset`) | `current-proxy-card.tsx:359-411`; `SelectInput.js:718`; `NotchedOutline.js:16`; theme `:1124-1155` |
| `#initial-loading-overlay` | ⚠ not present in fetched `src/`; referenced by `initial-loading-overlay.ts:6` (element in app entry HTML, not fetched) — unverified but low-risk | theme `:267` |

### Corrections to `dev/preview/NOTES.md` (owned by clash-dom)
- `:51, 332-333, 487-490` "node rows no longer have `MuiListItem` wrapper": false for `col<=1` (see P1-1).
- `:340`, `:485-486` "`MuiSnackbarContent-root` dead / app never uses `message` prop": false — `connection-detail.tsx` uses `message=`; Snackbar renders `SnackbarContent` Paper → theme `:1606` is live.
- `:341` sticky selector: live on connection table header (not "probably").
- `:339` legacy settings selector: correct analysis; note final `theme.css` (14:36+) **removed** that selector, and mode/tab buttons now correctly get accent `MuiPaper-elevation2` styling (visible in `preview/首页.png`).
- `:301-321` MUI v9 class facts are accurate; harness `index.html` itself still uses some v5 names (P2-2).

## D. Static CSS integrity — PASS

Commands: `.research/qa/probe/docs/analyze_css.py theme.css`, ad-hoc Python (see `.research/qa/probe/docs/`), `python3 tools/build-refraction.py --check`.
- Size/structure: **103,189 B / 1,919 lines / 206 rules**; braces `{}=0`, parens `()=0`; 112 double-quoted strings, 0 single quotes; no unbalanced quotes; no duplicate non-custom property within any rule; data URIs parse (8 PNG headers valid, 8 SVG filters decode, filter IDs `lg-{card,wide,profile,bar,row,pill,overlay,menu}` match `#fragment`s, no raw `#`/whitespace/unsafe chars inside data URIs).
- **Top-level at-rules** (wrap trigger): `@keyframes lg-blobs` `:201` (only keyframes; `0/50/100%`); `@media (prefers-reduced-motion: no-preference)` `:229`; `@supports (background: paint(lg))` `:1717`; `@media (prefers-reduced-motion: reduce)` `:1781`; `@media (prefers-reduced-transparency: reduce)` `:1794`; `@media (prefers-contrast: more)` `:1864`. `@charset/@import/@namespace/@font-face/...` = 0. App wrap check = substring test for 10 at-rule names (`use-custom-theme.ts:17-28,47-59` both versions) → `@keyframes` present ⇒ **never @scope-wrapped**; `@supports`/`@media` are not triggers. No `@import`, no external `url()`; only `http://` outside comments is the SVG `xmlns` inside the 8 percent-encoded data URIs (`:100,103,…,121`) — not network fetches.
- **@supports gate**: base rules declare `backdrop-filter: var(--lg-blur-*)` (`:378,446,549,624,630,705,873,1018,1041,1371,1378`); `@supports` (`:1717-1774`) overrides with `var(--lg-refract-*, var(--lg-blur-*))` for cards/wide/profile/bar/row(hover+selected)/pill/dialog/menu. `paint(lg)` is Chromium-only; Firefox/Safari/WebKitGTK skip the block and keep the base blur ✓.
- **Data URI budget**: 10 `url(data:…)` total = **32,644 B** (31.6% of file): 2 base64 aurora SVGs (2,008 B + 4,899 B) + 8 refraction SVGs (each holds a PNG map 543–1,592 B; 3× `feDisplacementMap` + 3× `feColorMatrix` + 2× `feBlend screen` + `feImage` 100%/preserveAspectRatio=none, filter region 0/0/100%/100%, `color-interpolation-filters="sRGB"` all verified). `--check`: "折射变量块与生成结果一致（8 档，chroma 6%）" ✓.
- **Duplicates / fallbacks**: only intentional custom-property pairs (5 accent vars: rgba fallback then `color-mix`, `:134-143`; contrast `:root` overrides `:1864-1877`). No duplicate regular declarations. 36 `color-mix()` uses; rule-level ones have no same-property fallback (P2-4); accent vars do.
- **`!important` vs app-appended globals** (`use-custom-theme.ts` globalStyles; mirrored `dev/preview/app.js:158-200`): app appends `* { outline: none !important; box-shadow: none !important }`, `.MuiPaper-root { border-color: … !important }`, `.MuiDialog-paper { background-color: … !important }` *after* the theme. Theme has 491 `!important` declarations (incl. box-shadow 55/56, outline 2/2); all shadow/outline-bearing selectors have specificity > (0,0,0) (no `:where`/`*`), so theme wins; `.base-content .MuiPaper-root` border (0,2,0) beats app `.MuiPaper-root` (0,1,0); `body .MuiDialog-paper.MuiPaper-root` bg (0,2,1) beats app `.MuiDialog-paper` (0,1,0); focus ring (`outline … !important`, `:1656-1666`) beats app `*` reset. Sole exception: P2-3 icon shadow.
- **Accessibility blocks**: reduced-motion kills blob animation + transitions (`:1781-1791`); reduced-transparency hides `body::after`/`.layout::before`/`.layout::after` and forces `backdrop-filter: none !important` on every blurred selector + opaque backgrounds (`:1794-1862`); contrast raises text/border/alpha vars, darkens cards, hides blobs/ribbons, keeps refraction (`:1864-1897`). Low-power commented block covers all 8 tiers (`:1899-1918`).
- **`!important` on `:root` app vars**: `--divider-color/--scrollbar-bg/--scrollbar-thumb/--scroller-color` overridden `!important` (`:168-171`) to beat runtime inline vars (`use-custom-theme.ts:199-220`).
- No `http(s)` remote assets, no fonts, no `@import`, no external images.

## Still pending / not audited (by design or ownership)
- **Rendered/visual checks** (qa-visual): pixel comparison, @scope-wrapped rendering (`--scope 1`), focus-visible/disabled/error visual states, Firefox actual render, scroll performance. README's "主题会整体失效 if wrapped" is hedged ("可能") and not re-tested here; app trigger logic is verified.
- **Real Windows WebView2 / macOS WKWebView / Linux WebKitGTK** on-device behaviour (README honestly marks unverified; environment has Chrome 159 + Firefox 162 only).
- **camy-x current overlap re-measurement**: no local `injection.css`; notice phrase relies on earlier measurement (`LICENSE-NOTES.md:74-79`).
- **`#initial-loading-overlay`** real DOM (app entry HTML not in fetched src) and `dev/preview` fidelity beyond `NOTES.md` (approximations documented there; some MUI v5 legacy classes remain in `index.html`). **`/unlock`（测试/解锁测试）page** is not in the harness, so its `MuiCard-root`/`MuiGrid > Card` styling is source-verified only, not render-verified.
- **`tools/build-refraction.py --nochroma` runtime variant** not rendered; only byte-size delta verified (8,016 B).
- **`theme.css` file says "适用 v2.5.x / v2.6.x"**: selector checks done for v2.5.6 + v2.6.0 only; earlier 2.5.x patches not individually checked.
- **No `.gitignore`** → publish process must exclude `.research/` and include all new deliverables (P2-5).

## Artifacts / commands
- `python3 .research/qa/probe/docs/analyze_css.py theme.css > .research/qa/probe/docs/theme-analysis.json` (vars/selectors/at-rules/data URIs/duplicates).
- `python3 tools/build-refraction.py --check`; `--print [--nochroma]` (byte counts).
- App sources: `.research/qa/probe/docs/app256/full/` (238 files), `.research/qa/probe/docs/app260/full/` (258 files), `app260/{v2.5.6_,v2.6.0_}src_components_connection_connection-table.tsx`, `app260/*use-custom-theme*`; MUI 9.4.0 sources `.research/qa/probe/docs/mui/` (`Grid/*`, `*Classes.js`, `Button.js`, `Typography.js`, `Switch.js`, `Snackbar.js`, `SnackbarContent.js`, `Menu.js`, `Popover.js`, `Popper.js`, `Tooltip.js`, `SelectInput.js`); theme analysis JSON; decoded aurora SVGs; `old-vars.txt` / `new-vars.txt`; `zh-settings.json`.
- Key checks reproducible: `grep -n 'MuiListItem-root\|MuiBox-root\[aria-selected\]\|img\[width="32px"\]\|position: sticky\|MuiTypography-colorTextSecondary' theme.css`; `grep -n 'type: 2\|type: 4\|col > 1' .research/qa/probe/docs/app260/full/src_components_proxy_use-render-list.ts`; `grep -n 'ListItem' .research/qa/probe/docs/app260/full/src_components_proxy_proxy-item.tsx`.


## Final freshness re-check (before delivery)

- Polled `stat -c '%s %y'` / `md5sum` through 14:48: `README.md` 26,556 B @14:39:38 `d8a80f5b…`, `theme.css` 103,189 B @14:38:50 `f3fa1948…`, `THIRD_PARTY_NOTICES.md` 8,065 B @14:39:38 `00231787…`, previews @14:37:43, `dev/preview/{NOTICE,README,NOTES}` @14:38:19 — **identical to the audited snapshot**; no post-audit edits observed. If anything changes after this point, re-run the commands in "Artifacts / commands" (the report's line numbers refer to the hashes above).
- qa-docs wrote only `.research/qa/docs-audit.md` and `.research/qa/probe/docs/**`; deliverables untouched.
