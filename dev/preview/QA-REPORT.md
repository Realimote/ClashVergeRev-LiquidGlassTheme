> Maintainer note: `.research/qa/` evidence referenced below was local scratch and is not shipped in this repository; this report and [`QA-DOCS-AUDIT.md`](./QA-DOCS-AUDIT.md) are preserved as the audit record. The final theme was later touched only by a small `!important` shadow fix on group-header icons and README number corrections.

# Independent QA Report — Liquid Glass Theme (FINAL lens-copy build)

Author: `qa-visual` · Date: 2026-12-17 · Main audited build: `theme.css` 91,831 B @ 14:48:28 (md5 `16814a7b…` family), README 27,091 B @ 14:51:30, THIRD_PARTY_NOTICES 8,515 B @ 14:50:40, NOTICE 2,323 B @ 14:51:56, previews 14:50:54.
Environment: Chrome 159.0.8154.107 headless (same flags as `dev/preview/screenshot.sh`), Firefox 162.0.1, CDP runtime probes (`probe/cdp.mjs`, `probe/probe-page.js`). License/selector/static-CSS sub-audit: `.research/qa/docs-audit.md`.
Historical: the earlier 14:38 build (8-tier `backdrop-filter: url()`) had **P0-1** (Chromium ignores the feImage map in `backdrop-filter`, producing a uniform ~+35 px backdrop shift instead of edge lensing) — independently reproduced by the lead; that architecture was removed. Evidence preserved under `probe/{const-test.html,ctcss-*.png,bf-vs-filter.*,disp-field.html,disp-refract.png,exact2.*,feimage-test.html}` and `shots/{final-match,blur-match,diffs}/`.

---

## 1. Verdict on the FINAL lens-copy build

| # | Area | Verdict | Notes |
|---|---|---|---|
| 1 | Lens: real edge bending + center alignment + corners/seams | **PASS** | diff vs `--lg-lens-display:none` concentrated at edges; visual bending in `preview/折射对比.png`; clean corners/edges, no dark fringe/seam at 150 % and 100 % DPI |
| 2 | Real blur restored (cards / rows / buttons / dialog / menu / tooltip / alerts) | **PASS** | computed: card 5 px, bar 4, row/pill 3.5, overlay 9, menu 7, tooltip 14, alert 16, snackbar 18; hovered row gets 3.5 px; `--lg-lens-display:none` control shows true frosted blur |
| 3 | Fallbacks / reduced modes / low-power / `@scope` | **PASS** | reduced-motion = 0 s transitions + no animation; reduced-transparency hides lens + opaque 0.94 + no blur; contrast hides lens + 0.74 surfaces; Firefox = base glass only; forced `--scope 1` breaks as documented; top-level `@keyframes lg-glint` keeps auto-wrap off |
| 4 | Docs / claims / license | **PASS** | README now explains the `backdrop-filter: url()` failure, states the wallpaper-copy boundary explicitly, documents `--lg-lens-display` + 4 tiers; P1-A/B/C fixed; previews in sync |
| 5 | CSS / tools integrity | **PASS** | 4 maps (`#lg-card/wide/profile/bar`), 4-tier `--check` OK, aurora `--check` OK (8,958 B inline), 0 external requests, no stale `lg-blobs`/`lg-aurora-*`/8-tier claims, `:not(.MuiPaper-root *)` dead selector gone |

**No P0 or P1 blockers found in the final build.** Remaining items are P2 polish (below). Real Windows WebView2 and MUI-JS states (`.Mui-focusVisible`/`.Mui-focused` focus rings, real portals, FPS) remain unverified in this environment.

---

## 2. Final-build evidence

### 2.1 Lens is real and edge-concentrated; centre aligned (P0-1 resolved)
- **Lens-on vs lens-off band analysis** (`shots/new-preview/home.png` vs `shots/new-lensoff/home.png`, lens disabled with temporary `:root{--lg-lens-display:none}` in `probe/theme-lensoff.css`; mean abs diff per channel, by distance from card edge):
  - home card 0: edge 0–8 px **11.2** → 8–20: 9.2 → 20–36: 7.0 → 36–60: 7.1 → 60–120: 6.4 → 120–300: **5.0**
  - card 1: 9.8 → 8.1 → 5.6 → 5.5 → 5.4 → 6.1; card 2: 11.9 → 6.5 → 8.0 → 6.6 → 5.7 → 6.8; card 3: **13.5** → 5.9 → 6.4 → 5.4 → 5.6 → 6.4
  - proxies group header (bar): edge **14.5** → 8.5 → 6.6 → 6.4
  - (Contrast with the old build: diff was highest in card centres 11.3 and lowest at edges 5.8 — exactly inverted. Now lens effect is edge-concentrated as designed; residual ~5–6 at centre is the expected difference between aligned aurora copy+saturate and blurred-backdrop base glass.)
- **Visual:** `preview/折射对比.png` (checker wallpaper, 1128×1040): bottom half shows checker cells and letters bending at card edges/corners while the centre tracks the page checker; top half (`--lg-lens-display:none`) is real blur only. `shots/diffs/new-card0-left-lens-vs-off.png`: lens (left) vs lens-off (right) at card edge/corner — no dark fringe, no clip leak, rounded corners clean; no seams visible on home/proxies/profiles/settings/overlays at 150 % or at 100 % DPI (`shots/new-native/home.png`).
- **Mechanism control** (same filter data URI as theme, before the final build): fixed-background `::before` copy aligns with the page background at offset (0,0) (MSE 129, mean abs 1.5); with `filter: blur(5px) url(#lg-card)`, centre is pixel-identical to blur-only (MSE 0.0) while edges sample inward (`probe/lensproto/{proto1,proto2,lens,ref,v-*}.png`). This is the same mechanism the final build uses.
- **Selector targeting:** 13 lens targets total across the harness DOM — visible on home: 4 card + 1 wide (no nested stat tiles matched; hidden pages: 3 profile + 1 bar + 4 settings cards). No unintended `::before` collisions (`::after` used for ring, pseudo z-index −1, clip-path on radius; `--lg-lens-radius` 22/20 set on all targets).
- **Scroll alignment:** fixed wallpaper on `body::before`, fixed copy on `::before` → both are viewport-anchored; page background and copy move together under scroll (by construction). Not separately pixel-measured deep-scroll; at scroll 0 all 5 pages aligned.

### 2.2 Real blur restored
Computed (CDP, `probe/n-overlays.json`, `n-home.json`, `n-hover-row.json`): dialog `blur(9px) saturate(1.35)`; menu `blur(7px)`; tooltip `blur(14px)`; alert root `blur(16px)`; card `blur(5px)`; group header `blur(4px)`; node row (selected/hover) `blur(3.5px)`; nav selected pill + header buttons `blur(3.5px)`; unselected rows no blur until hover (hover test: hovered "故障转移" row gains `blur(3.5px)`). Visible in `new-preview/overlays.png` (background behind dialog is now genuinely blurred) and `new-lensoff/proxies.png` (real frosted rows). No `backdrop-filter: url()` remains (`grep url(` only in `filter:` on `::before`).

### 2.3 Fallbacks / toggles / reduced modes
- **Low-power:** `--lg-lens-display: none` hides all lens copies; card backdrop blur/highlights/shadows remain (`shots/new-lensoff/`). README §「低功耗模式 / 关闭折射」 matches.
- **`prefers-reduced-motion: reduce`:** `body::after`/glint animation none; nav transition 0 s, card transition 0 s (`probe/n-home-rm.json`; P1-C fixed). `--lg-lens-display` unchanged (static refraction kept, as README says).
- **`prefers-reduced-transparency: reduce`:** `::before` display none, `--lg-lens-display:none`, card `backdrop-filter:none`, bg `rgba(12,17,32,0.94)`, nav bf none (`probe/rt-lens.json`, `n-home-rt.json`).
- **`prefers-contrast: more`:** `::before` display none, card bg `rgba(7,11,24,0.74)`, text #fff / dim 0.9, borders 0.56 (`probe/hc-lens.json`, `n-home-hc.json`).
- **Firefox 162:** `paint(lg)` false → no lens copies; base aurora + real blur glass renders cleanly (`firefox/final-home.png`; synchronous-theme-link harness copy `firefox/preview/`).
- **`@scope`:** `--scope 1` wraps theme → root vars unset, theme collapses as documented (wrapped=1, 0 filters); normal load wrapped=0, top-level `@keyframes lg-glint` present (`theme.css:196`).
- **Toggles:** old `--lg-refract-X: var(--lg-blur-X)` toggle is gone; README now documents `--lg-lens-display` (verified) and `--lg-blur-*`/`--lg-refract-*` as separate blur vs lens-filter values.

### 2.4 Docs / license / sync
- README rewritten: "为什么不是 `backdrop-filter: url()`" explains the Chrome finding; explicit boundary section ("位移折射只作用于极光壁纸层…对话框、菜单、按钮、节点行不折射其下方内容"); 4-tier table; `--lg-lens-display`; single-wallpaper constraint; 90 KB size; previews labeled Chromium DOM-replica, 折射对比 explained (1128×1040 composite — README:21 wording "以上图片…1393×1158" still slightly loose for the composite: P2).
- **P1-A fixed:** README:232 now says multi-column = bare `ListItemButton`, single-column = `ListItem > ListItemButton`, both covered. **P1-B fixed:** `preview/*.png` = GPL-3.0 app-UI previews, `dev/preview/` GPL-3.0, theme/tools/docs MIT — consistent across README:281, THIRD_PARTY_NOTICES:6/95, NOTICE:10-13. **P1-C fixed** (see 2.3).
- **Sync:** `preview/{首页,代理,订阅,设置,浮层}.png` equal fresh renders of final `theme.css` (mean diff 0.00, max ≤ 14/765); `preview/折射对比.png` matches new architecture; `tools/build-refraction.py --check` ✓ (4 tiers, chroma 6 %); `tools/build-aurora.py --check` ✓ (8,958 B inline).
- **Old P2s fixed:** dialog buttons now 取消 = neutral glass pill, 保存 = accent pill (`new-preview/overlays.png`, computed bg); selected-row subtitle 2.97 → **4.87:1**; group "Selector" badge 1.88 → **3.14:1**; README no longer claims old toggle/8-tier/ribbons/bokeh/lg-blobs; dead `:not(.MuiPaper-root *)` gone; new tools `aurora.svg`/`build-aurora.py` documented.

---

## 3. Remaining P2 / notes (not blockers)

1. **Blue (primary) delay colour on warm rows is still low contrast:** e.g. `283` in `new-preview/proxies.png` measured **2.98:1** (rgb(10,131,253) on amber-tinted row ~ (73,57,46)); green 8.6:1 and red 5.1:1 are fine. App-default `--primary-main`; optional fix: raise/lighter blue for `.the-delay` when using primary, or add text-shadow (already has?) — minor readability.
2. **"Selector" badge** improved but still **3.14:1** at 10 px (light-blue on blue pill); acceptable as decorative type label, not body text.
3. **100 % DPI / 1393 CSS:** cards render ~574 px wide vs 340 px `card` map design (1.7×); native render looks clean (`new-native/home.png`), corners fine, lens gentler at edges; README:213 already notes fixed-px design at 929 CSS and to regenerate for larger windows — fine, just keep the caveat visible.
4. **760 CSS narrow:** prior P2 (current-node card title clipped, mode buttons wrap) was not re-verified in the new build (layout rules unchanged); treat as inherited harness/app-layout polish if the app allows <900 CSS.
5. **README:21** "以上图片…渲染为 1393×1158" vs `折射对比.png` 1128×1040 — one-line clarification ("除折射对比外").
6. Focus rings rely on MUI's `.Mui-focusVisible`/`.Mui-focused` classes (not executed by static harness) — inspect in real app.
7. Real Windows WebView2 behaviour of the `::before` fixed-copy + `filter: url(data:…)` path (expected to work as Chromium; not tested on device). FPS of per-card SVG filter not measured.

---

## 4. Evidence map (before `.research` cleanup)

- **Final-build renders:** `shots/new-preview/` (5 pages, 929×772@1.5), `shots/new-lensoff/` (home, proxies with `--lg-lens-display:none`), `shots/new-native/` (home, overlays @100 %), `shots/new-narrow/home.png`, `shots/diffs/new-*` (lens-vs-off crops).
- **Runtime probes:** `probe/n-{home,proxies,profiles,settings,overlays}.json`, `probe/n-home-{rm,rt,hc}.json`, `n-home-scope1.json`, `n-hover-row.json`, `lens-home.json`, `rt-lens.json`, `hc-lens.json`, `checker-home.json`.
- **Lens mechanism:** `probe/lensproto/` (`proto1/2`, `lens`, `ref`, `v-*`, `checker-home-*`, `blob-home-*`), `probe/theme-lensoff.css`, `probe/stripe-*.js`.
- **Firefox:** `firefox/final-home.png`, `firefox/preview/` (harness copy with synchronous theme link).
- **Old-build P0 evidence (historical):** `probe/{const-test.html,const-filter-row.png,ctcss-*.png,bf-vs-filter.html/png,disp-field.html,disp-*.png,exact2.html,feimage-test.html,map-show.png,iso2-sidebyside.png}`, `shots/{final-match,blur-match,diffs}/`, old `preview/折射对比.png` no longer applicable.
- **Docs/license/selectors:** `docs-audit.md` (updated for new build in its final section).
