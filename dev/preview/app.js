/* =========================================================================
   Clash Verge Rev preview harness — runtime
   -------------------------------------------------------------------------
   1. hydrates inline icons (MUI paths + original app SVGs)
   2. injects theme.css into <style id="verge-theme"> using the same logic as
      src/pages/_layout/hooks/use-custom-theme.ts in v2.5.6:
        - detects top-level-only at-rules (incl. @keyframes) -> no @scope wrap
        - otherwise wraps in @scope ([data-css-injection-root]) to (:is(...) > *)
        - appends the app's own globalStyles AFTER the theme (important: it
          contains `* { outline: none !important; box-shadow: none !important }`)
   3. sets the same CSS custom properties the app sets on <html>
   4. switches pages via ?page=home|proxies|profiles|settings|overlays
   5. draws the two traffic canvases (the app uses canvas; no DOM inside)
   ========================================================================= */
(function () {
  'use strict'

  var params = new URLSearchParams(location.search)
  var PAGE = (params.get('page') || 'home').toLowerCase()
  var THEME_PARAM = params.get('theme') || 'theme.css'
  var SCOPE_PARAM = params.get('scope') // '1' | '0' | null(auto)
  var TITLEBAR = (params.get('titlebar') || 'native').toLowerCase()
  var STATE = { page: PAGE, themeUrl: null, wrapped: false, themeLoaded: false }

  /* ------------------------------------------------------------------ */
  /* 1. icon hydration                                                   */
  /* ------------------------------------------------------------------ */
  function capitalize(s) {
    return s.charAt(0).toUpperCase() + s.slice(1)
  }

  function buildMuiSvg(name, opts) {
    opts = opts || {}
    var paths = (window.MUI_ICON_PATHS || {})[name]
    if (!paths) {
      console.warn('[hv] missing MUI icon:', name)
      return ''
    }
    var classes = ['MuiSvgIcon-root', 'MuiSvgIcon-fontSize' + capitalize(opts.size || 'medium')]
    if (opts.color) classes.push('MuiSvgIcon-color' + capitalize(opts.color))
    if (opts.cls) classes.push(opts.cls)
    var body = paths
      .map(function (p) {
        var extra = ''
        if (p.fillRule) extra += ' fill-rule="' + p.fillRule + '"'
        if (p.clipRule) extra += ' clip-rule="' + p.clipRule + '"'
        if (p.fillOpacity) extra += ' fill-opacity="' + p.fillOpacity + '"'
        if (p.opacity) extra += ' opacity="' + p.opacity + '"'
        return '<path d="' + p.d + '"' + extra + '></path>'
      })
      .join('')
    return (
      '<svg class="' +
      classes.join(' ') +
      '" focusable="false" aria-hidden="true" viewBox="0 0 24 24">' +
      body +
      '</svg>'
    )
  }

  function hydrateIcons(root) {
    root.querySelectorAll('[data-mui]').forEach(function (el) {
      var html = buildMuiSvg(el.getAttribute('data-mui'), {
        size: el.getAttribute('data-size') || 'medium',
        color: el.getAttribute('data-color') || '',
        cls: el.getAttribute('data-class') || '',
      })
      var tmp = document.createElement('span')
      tmp.innerHTML = html
      var svg = tmp.firstElementChild
      if (svg) el.replaceWith(svg)
    })
    root.querySelectorAll('[data-app-svg]').forEach(function (el) {
      var key = el.getAttribute('data-app-svg')
      var decoded = key === 'iconDark' || key === 'iconDarkMini' ? '__iconDark' : key === 'logo' ? '__logo' : key
      var asset = (window.APP_SVGS || {})[decoded]
      if (!asset) {
        console.warn('[hv] missing app svg:', key)
        return
      }
      if (key === 'iconDark' || key === 'logo') {
        var cls = key === 'logo' ? 'the-logo__wordmark' : 'MuiSvgIcon-root MuiSvgIcon-fontSizeMedium the-logo__icon'
        var style =
          key === 'logo'
            ? ''
            : ' style="height: 36px; width: 36px; margin-top: -3px; margin-right: 5px; margin-left: -3px"'
        el.outerHTML =
          '<svg class="' +
          cls +
          '" focusable="false" aria-hidden="true" viewBox="' +
          asset[0] +
          '"' +
          style +
          '>' +
          asset[1] +
          '</svg>'
        return
      }
      if (key === 'iconDarkMini') {
        // replaces the whole <span class="hv-os-icon"> placeholder, so size it here
        el.outerHTML =
          '<svg width="16" height="16" viewBox="' + asset[0] + '" focusable="false" aria-hidden="true" style="width: 16px; height: 16px; display: block">' + asset[1] + '</svg>'
        return
      }
      // colorful nav item icon: insert the original SVG markup as-is
      el.outerHTML = asset
    })
  }

  /* ------------------------------------------------------------------ */
  /* 2. theme injection (mirrors use-custom-theme.ts v2.5.6)             */
  /* ------------------------------------------------------------------ */
  var CSS_INJECTION_SCOPE_ROOT = '[data-css-injection-root]'
  var CSS_INJECTION_SCOPE_LIMIT =
    ':is(.monaco-editor .view-lines, .monaco-editor .view-line, .monaco-editor .margin, .monaco-editor .margin-view-overlays, .monaco-editor .view-overlays, .monaco-editor [class^="mtk"], .monaco-editor [class*=" mtk"])'
  var TOP_LEVEL_AT_RULES = [
    '@charset',
    '@import',
    '@namespace',
    '@font-face',
    '@keyframes',
    '@counter-style',
    '@page',
    '@property',
    '@font-feature-values',
    '@color-profile',
  ]

  function canUseCssScope() {
    try {
      var testStyle = document.createElement('style')
      testStyle.textContent = '@scope (:root) { }'
      document.head.appendChild(testStyle)
      var supported = !!(testStyle.sheet && testStyle.sheet.cssRules && testStyle.sheet.cssRules.length)
      document.head.removeChild(testStyle)
      return supported
    } catch (e) {
      return false
    }
  }

  function wrapCssInjectionWithScope(css) {
    if (!css || !css.trim()) return ''
    var lowerCss = css.toLowerCase()
    var hasTopLevelOnlyRule = TOP_LEVEL_AT_RULES.some(function (rule) {
      return lowerCss.indexOf(rule) !== -1
    })
    if (hasTopLevelOnlyRule) return null
    var scopeRoot = CSS_INJECTION_SCOPE_ROOT
    var scopeLimit = CSS_INJECTION_SCOPE_LIMIT + ' > *'
    return '@scope (' + scopeRoot + ') to (' + scopeLimit + ') {\n' + css + '\n}'
  }

  var FONT_FAMILY =
    "-apple-system, BlinkMacSystemFont, 'Microsoft YaHei UI', 'Microsoft YaHei', Roboto, 'Helvetica Neue', Arial, 'Liberation Sans', 'Noto Sans CJK SC', 'Noto Sans SC', sans-serif, 'Apple Color Emoji', 'Noto Color Emoji'"

  function buildGlobalStyles() {
    // verbatim structure of globalStyles in use-custom-theme.ts (dark mode,
    // no user background image)
    return (
      '\n        /* 修复滚动条样式 */\n' +
      '        ::-webkit-scrollbar {\n' +
      '          width: 8px;\n' +
      '          height: 8px;\n' +
      '          background-color: var(--scrollbar-bg);\n' +
      '        }\n' +
      '        ::-webkit-scrollbar-thumb {\n' +
      '          background-color: var(--scrollbar-thumb);\n' +
      '          border-radius: 4px;\n' +
      '        }\n' +
      '        ::-webkit-scrollbar-thumb:hover {\n' +
      "          background-color: #666666;\n" +
      '        }\n' +
      '\n' +
      '        /* 背景图处理 */\n' +
      '        body {\n' +
      '          font-family: ' +
      FONT_FAMILY +
      ';\n' +
      '          background-color: var(--background-color);\n' +
      '        }\n' +
      '\n' +
      '        /* 修复可能的白色边框 */\n' +
      '        .MuiPaper-root {\n' +
      '          border-color: var(--window-border-color) !important;\n' +
      '        }\n' +
      '\n' +
      '        /* 确保模态框和对话框也使用暗色主题 */\n' +
      '        .MuiDialog-paper {\n' +
      '          background-color: #2E303D !important;\n' +
      '        }\n' +
      '\n' +
      '        /* 移除可能的白色点或线条 */\n' +
      '        * {\n' +
      '          outline: none !important;\n' +
      '          box-shadow: none !important;\n' +
      '        }\n' +
      '      '
    )
  }

  function applyRootVars() {
    var rootEle = document.documentElement
    // values from use-custom-theme.ts, dark mode + defaultDarkTheme
    var vars = {
      '--divider-color': 'rgba(255, 255, 255, 0.06)',
      '--background-color': '#2E303D',
      '--selection-color': '#3E3E3E',
      '--scroller-color': '#555555',
      '--primary-main': '#0A84FF',
      '--background-color-alpha': 'rgba(10, 132, 255, 0.1)',
      '--window-border-color': '#1E1E1E',
      '--scrollbar-bg': '#2E303D',
      '--scrollbar-thumb': '#555555',
      '--user-background-image': 'none',
      '--background-blend-mode': 'normal',
      '--background-opacity': '1',
    }
    Object.keys(vars).forEach(function (k) {
      rootEle.style.setProperty(k, vars[k])
    })
    rootEle.setAttribute('data-css-injection-root', 'true')
  }

  function resolveThemeUrl() {
    // relative theme paths resolve from the repo root (two levels above /dev/preview/)
    var repoRoot = new URL('../../', location.href)
    if (/^(https?:)?\/\//.test(THEME_PARAM) || THEME_PARAM.charAt(0) === '/') {
      return new URL(THEME_PARAM, location.href).href
    }
    return new URL(THEME_PARAM, repoRoot).href
  }

  function injectTheme() {
    var themeUrl = resolveThemeUrl()
    STATE.themeUrl = themeUrl
    var styleElement = document.getElementById('verge-theme')
    if (!styleElement) {
      styleElement = document.createElement('style')
      styleElement.id = 'verge-theme'
      document.head.appendChild(styleElement)
    }

    function apply(themeCss, source) {
      var scopedCss = null
      var scopeSupported = canUseCssScope()
      var wrappedAuto = scopeSupported && wrapCssInjectionWithScope(themeCss)
      if (SCOPE_PARAM === '1') {
        // force @scope wrap (to test the wrapped path even if the CSS has a
        // top-level at-rule such as @keyframes)
        scopedCss = '@scope (' + CSS_INJECTION_SCOPE_ROOT + ') to (' + CSS_INJECTION_SCOPE_LIMIT + ' > *) {\n' + themeCss + '\n}'
      } else if (SCOPE_PARAM === '0') {
        scopedCss = null
      } else {
        scopedCss = wrappedAuto
      }
      var effectiveInjectedCss = scopedCss == null ? themeCss : scopedCss
      var globals = buildGlobalStyles()
      styleElement.innerHTML = effectiveInjectedCss + globals
      STATE.wrapped = scopedCss != null
      STATE.themeLoaded = true
      STATE.themeSource = source
      document.documentElement.setAttribute('data-theme-loaded', '1')
      document.documentElement.setAttribute('data-theme-wrapped', STATE.wrapped ? '1' : '0')
      document.documentElement.setAttribute('data-theme-has-top-level-at-rule', wrappedAuto === null ? '1' : '0')
      console.log(
        '[hv] theme loaded:',
        themeUrl,
        '| wrapped:',
        STATE.wrapped,
        '| scope supported:',
        scopeSupported,
        '| topLevelAtRule:',
        wrappedAuto === null,
        '| bytes:',
        themeCss.length
      )
    }

    return fetch(themeUrl, { cache: 'no-store' })
      .then(function (res) {
        if (!res.ok) throw new Error('HTTP ' + res.status)
        return res.text()
      })
      .then(function (text) {
        apply(text, 'fetch')
      })
      .catch(function (err) {
        // file:// fallback: <link> can still load an external stylesheet
        console.warn('[hv] fetch theme failed (' + err.message + '); falling back to <link> for', themeUrl)
        var link = document.createElement('link')
        link.rel = 'stylesheet'
        link.href = themeUrl
        link.id = 'verge-theme-link'
        document.head.appendChild(link)
        var globalsStyle = document.createElement('style')
        globalsStyle.id = 'verge-globals'
        globalsStyle.textContent = buildGlobalStyles()
        document.head.appendChild(globalsStyle)
        STATE.themeLoaded = true
        STATE.themeSource = 'link-fallback'
        STATE.wrapped = false
        document.documentElement.setAttribute('data-theme-loaded', '1')
        document.documentElement.setAttribute('data-theme-wrapped', '0')
      })
  }

  /* ------------------------------------------------------------------ */
  /* 3. page switching                                                   */
  /* ------------------------------------------------------------------ */
  var PAGE_ALIASES = {
    home: 'home',
    proxies: 'proxies',
    profiles: 'profiles',
    settings: 'settings',
    overlays: 'overlays',
  }

  function setPage(page) {
    var p = PAGE_ALIASES[page] ? page : 'home'
    STATE.page = p
    document.body.setAttribute('data-page', p)
    var visible = p === 'overlays' ? 'home' : p
    document.querySelectorAll('.hv-page').forEach(function (el) {
      el.classList.toggle('hv-page--active', el.getAttribute('data-page') === visible)
    })
    // sidebar selected state matches the page; overlays shows home selected
    var navIdx = { home: 0, proxies: 1, profiles: 2, settings: 7 }[visible]
    document.querySelectorAll('.the-menu .MuiListItemButton-root').forEach(function (btn, i) {
      btn.classList.toggle('Mui-selected', i === navIdx)
      if (i === navIdx) btn.setAttribute('aria-current', 'page')
      else btn.removeAttribute('aria-current')
    })
    return p
  }

  function applyChrome() {
    document.body.setAttribute('data-titlebar', TITLEBAR === 'custom' ? 'custom' : 'native')
  }

  /* ------------------------------------------------------------------ */
  /* 4. traffic canvases (the app draws these on <canvas>)               */
  /* ------------------------------------------------------------------ */
  function setupCanvas(canvas) {
    if (!canvas) return null
    var dpr = window.devicePixelRatio || 1
    var rect = canvas.getBoundingClientRect()
    var w = Math.max(1, Math.round(rect.width))
    var h = Math.max(1, Math.round(rect.height))
    canvas.width = Math.round(w * dpr)
    canvas.height = Math.round(h * dpr)
    var ctx = canvas.getContext('2d')
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
    return { ctx: ctx, w: w, h: h }
  }

  function roundRect(ctx, x, y, w, h, r) {
    ctx.beginPath()
    ctx.moveTo(x + r, y)
    ctx.arcTo(x + w, y, x + w, y + h, r)
    ctx.arcTo(x + w, y + h, x, y + h, r)
    ctx.arcTo(x, y + h, x, y, r)
    ctx.arcTo(x, y, x + w, y, r)
    ctx.closePath()
  }

  function drawSidebarTraffic() {
    var c = setupCanvas(document.getElementById('sidebar-traffic-canvas'))
    if (!c) return
    var ctx = c.ctx
    var w = c.w
    var h = c.h
    ctx.clearRect(0, 0, w, h)
    // baseline
    var base = h - 8
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.22)'
    ctx.lineWidth = 1
    ctx.beginPath()
    ctx.moveTo(0, base)
    ctx.lineTo(w, base)
    ctx.stroke()

    function series(peak, color, peakX, phase) {
      ctx.strokeStyle = color
      ctx.lineWidth = 2
      ctx.lineJoin = 'round'
      ctx.lineCap = 'round'
      ctx.beginPath()
      for (var x = 0; x <= w; x += 1.5) {
        var t = x / w
        // flat line with a sharp traffic spike near peakX
        var bump = Math.exp(-Math.pow((t - peakX) / 0.035, 2))
        var bump2 = Math.exp(-Math.pow((t - (peakX + 0.045)) / 0.025, 2)) * 0.55
        var noise = 0.02 + 0.015 * Math.abs(Math.sin(t * 23 + phase))
        var y = base - (bump * peak + bump2 * peak * 0.6 + noise * peak) * (h - 20)
        if (x === 0) ctx.moveTo(x, y)
        else ctx.lineTo(x, y)
      }
      ctx.stroke()
    }
    var peakX = 0.76
    series(0.85, '#ff9f0a', peakX, 0.4)
    series(0.72, '#0a84ff', peakX + 0.03, 1.7)
    // dashed vertical marker just right of the spike
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.55)'
    ctx.lineWidth = 1
    ctx.setLineDash([2, 2])
    var mx = Math.round(w * (peakX + 0.075))
    ctx.beginPath()
    ctx.moveTo(mx, 2)
    ctx.lineTo(mx, base)
    ctx.stroke()
    ctx.setLineDash([])
  }

  function drawHomeTraffic() {
    var c = setupCanvas(document.getElementById('home-traffic-canvas'))
    if (!c) return
    var ctx = c.ctx
    var w = c.w
    var h = c.h
    ctx.clearRect(0, 0, w, h)
    var font = "'Liberation Sans', 'Noto Sans CJK SC', Arial, sans-serif"

    // horizontal grid lines
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.07)'
    ctx.lineWidth = 1
    for (var i = 0; i < 4; i++) {
      var gy = 46 + i * ((h - 60) / 3)
      ctx.beginPath()
      ctx.moveTo(14, Math.round(gy) + 0.5)
      ctx.lineTo(w - 14, Math.round(gy) + 0.5)
      ctx.stroke()
    }

    // top-left max label
    ctx.fillStyle = 'rgba(255, 255, 255, 0.55)'
    ctx.font = '11px ' + font
    ctx.textBaseline = 'middle'
    ctx.textAlign = 'left'
    ctx.fillText('1.9MB', 18, 28)

    // range pill: 10分钟
    var pill = '10分钟'
    ctx.font = '11px ' + font
    var tw = ctx.measureText(pill).width
    ctx.fillStyle = 'rgba(255, 255, 255, 0.09)'
    roundRect(ctx, 58, 15, tw + 18, 22, 6)
    ctx.fill()
    ctx.fillStyle = 'rgba(255, 255, 255, 0.86)'
    ctx.fillText(pill, 67, 26.5)

    // legend
    ctx.textAlign = 'right'
    ctx.fillStyle = '#ff9f0a'
    ctx.fillText('上传', w - 16, 20)
    ctx.fillStyle = '#4aa8ff'
    ctx.fillText('下载', w - 16, 46)

    // activity spark near the left (matches the reference screenshot)
    var base = h - 8
    ctx.strokeStyle = '#4aa8ff'
    ctx.lineWidth = 2
    ctx.lineJoin = 'round'
    ctx.beginPath()
    var sx = w * 0.22
    for (var x = sx - 26; x <= sx + 26; x += 1.5) {
      var d = (x - sx) / 7
      var y = base - Math.exp(-d * d) * (h - 70)
      if (x === sx - 26) ctx.moveTo(x, y)
      else ctx.lineTo(x, y)
    }
    ctx.stroke()

    // baseline
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.16)'
    ctx.lineWidth = 1
    ctx.beginPath()
    ctx.moveTo(14, base + 0.5)
    ctx.lineTo(w - 14, base + 0.5)
    ctx.stroke()
  }

  function drawTraffic() {
    drawSidebarTraffic()
    drawHomeTraffic()
  }

  // Opt-in DevTools probe. Keep the normal preview and injected CSS unchanged.
  async function benchmarkScroll(frames = 60) {
    const page = STATE.page
    const root = document.querySelector('.hv-page--active')
    const cases = {
      home: ['.base-container > section', '.sx-home-grid', 2],
      settings: ['.base-container > section', '.sx-settings-grid', 2],
      proxies: ['#hv-proxy-root > div', '.sx-proxy-cols:last-child', 30],
      profiles: ['.sx-profile-scroll', '.sx-profile-item', 25],
    }
    if (!cases[page]) throw new Error('Choose home, settings, proxies or profiles')
    if (!Number.isInteger(frames) || frames < 1) throw new Error('Expected a positive frame count')
    const [scrollSelector, itemSelector, count] = cases[page]
    const scroller = root.querySelector(scrollSelector)
    const item = root.querySelector(itemSelector)
    const initialTop = scroller.scrollTop
    const copies = []
    const nextFrame = () => new Promise(resolve => requestAnimationFrame(resolve))
    try {
      for (let i = 0; i < count; i++) {
        const copy = item.cloneNode(true)
        copy.querySelectorAll('[id]').forEach(el => el.removeAttribute('id'))
        copy.querySelectorAll('[aria-selected]').forEach(el => el.setAttribute('aria-selected', 'false'))
        item.parentNode.appendChild(copy)
        copies.push(copy)
      }
      scroller.scrollTop = 0
      await new Promise(resolve => setTimeout(resolve, 600))
      const distance = Math.min(11 * frames, scroller.scrollHeight - scroller.clientHeight)
      if (distance < frames) throw new Error('Insufficient scroll range. Reduce the window or frame count.')
      const intervals = []
      const start = await nextFrame()
      let previous = start
      for (let i = 1; i <= frames; i++) {
        scroller.scrollTop = (distance * i) / frames
        const now = await nextFrame()
        intervals.push(now - previous)
        previous = now
      }
      if (STATE.page !== page || Math.abs(scroller.scrollTop - distance) > 1) {
        throw new Error('Scroll interrupted. Keep the same page in the foreground.')
      }
      intervals.sort((a, b) => a - b)
      const percentile = p => intervals[Math.ceil(frames * p) - 1]
      return {
        page, frames, distance, totalMs: previous - start,
        medianMs: percentile(0.5), p95Ms: percentile(0.95),
      }
    } finally {
      copies.forEach(el => el.remove())
      scroller.scrollTop = initialTop
    }
  }

  /* ------------------------------------------------------------------ */
  /* 5. boot                                                             */
  /* ------------------------------------------------------------------ */
  function boot() {
    hydrateIcons(document)
    applyRootVars()
    applyChrome()
    setPage(PAGE)
    injectTheme().then(function () {
      // wait one frame so theme layout is applied before drawing canvases
      requestAnimationFrame(function () {
        requestAnimationFrame(drawTraffic)
      })
      // expose for debugging / scripted screenshots
      window.__HV = {
        state: STATE,
        setPage: setPage,
        redraw: drawTraffic,
        benchmarkScroll,
        reloadTheme: function () {
          var el = document.getElementById('verge-theme')
          if (el) el.remove()
          return injectTheme()
        },
      }
      window.__HV_READY = true

      // ?debug=<selector>&debug=<selector>... -> dumps computed styles into
      // <pre id="hv-debug"> so they can be read with `chrome --dump-dom`.
      var debugSelectors = params.getAll('debug')
      if (debugSelectors.length) {
        setTimeout(function () {
          var st = document.getElementById('verge-theme')
          var meta = {
            themeSource: STATE.themeSource,
            themeUrl: STATE.themeUrl,
            wrapped: STATE.wrapped,
            styleTextLength: st ? st.textContent.length : -1,
            sheets: document.styleSheets.length,
          }
          try {
            var rules = st.sheet ? st.sheet.cssRules : []
            meta.ruleCount = rules.length
            var hits = []
            for (var ri = 0; ri < rules.length; ri++) {
              var r = rules[ri]
              if (r.selectorText && r.selectorText.indexOf('MuiGrid-container > .MuiGrid-root') !== -1) {
                hits.push({ sel: r.selectorText.slice(0, 200), bg: r.style.backgroundColor, radius: r.style.borderRadius, important: r.style.getPropertyPriority('background-color') })
              }
            }
            meta.gridCardRules = hits
          } catch (e) { meta.ruleError = String(e) }
          var report = debugSelectors.map(function (sel) {
            var els = Array.prototype.slice.call(document.querySelectorAll(sel))
            return {
              selector: sel,
              count: els.length,
              items: els.slice(0, 4).map(function (el) {
                var cs = getComputedStyle(el)
                var r = el.getBoundingClientRect()
                return {
                  tag: el.tagName,
                  cls: String(el.className || '').slice(0, 160),
                  color: cs.color,
                  bg: cs.backgroundColor,
                  bgImage: cs.backgroundImage.slice(0, 60),
                  borderRadius: cs.borderRadius,
                  border: cs.borderColor,
                  borderLeft: cs.borderLeft,
                  lgTint: cs.getPropertyValue('--lg-tint'),
                  rootTint: getComputedStyle(document.documentElement).getPropertyValue('--lg-tint'),
                  rect: [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)],
                }
              }),
            }
          })
          var pre = document.createElement('pre')
          pre.id = 'hv-debug'
          pre.textContent = JSON.stringify({ meta: meta, report: report }, null, 1)
          pre.style.cssText = 'position: fixed; left: -99999px; top: 0'
          document.body.appendChild(pre)
        }, 350)
      }
    })
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot)
  } else {
    boot()
  }
})()
