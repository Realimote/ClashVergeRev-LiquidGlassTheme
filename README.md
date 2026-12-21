# Clash Verge Rev · 液态玻璃主题 (Liquid Glass)

一套通过 **CSS 注入**（`theme.css`）实现的液态玻璃主题：极光壁纸 + 玻璃卡片 + **极光副本边缘折射** + 渐变高光描边 + 色散 + 真实背景模糊 + 厚薄分层的浮层。

它比普通「模糊 + 半透明白」的毛玻璃（glassmorphism）多走了一步：卡片、全宽卡、订阅卡与代理分组头会把极光壁纸复制到 `::before`，用 **SVG 位移贴图（`feDisplacementMap`）** 在边缘 bevel 带内真实弯折并叠 6% RGB 色散；中心区域位移为 0，与页面背景对齐，文字与控件位于滤镜之上，不会被扭曲。其余控件（节点行、按钮、对话框、菜单等）使用真实的 `backdrop-filter` 模糊 + 高光/描边/投影。

> 适配 **Clash Verge Rev v2.5.x / v2.6.x**（按 v2.5.6 与 v2.6.0 源码核对选择器），仅支持 **深色模式**。
> 折射增强层在 **Windows WebView2 / Chromium** 中生效；macOS WKWebView、Linux WebKitGTK、Firefox 会跳过折射副本，保留完整的真实模糊玻璃基底层。
> 非 Clash Verge Rev 官方主题。技术取舍、灵感与许可见下文及 [`THIRD_PARTY_NOTICES.md`](./THIRD_PARTY_NOTICES.md)。

## 效果预览

| 首页 | 代理 |
| :--: | :--: |
| ![首页](./preview/首页.png) | ![代理](./preview/代理.png) |
| **订阅** | **设置** |
| ![订阅](./preview/订阅.png) | ![设置](./preview/设置.png) |
| **浮层（对话框 / 菜单 / 气泡 / 通知）** | **折射验证（棋盘壁纸：上=仅模糊 / 下=边缘折射）** |
| ![浮层](./preview/浮层.png) | ![折射对比](./preview/折射对比.png) |

> **预览说明**：以上图片由 [`dev/preview`](./dev/preview) 按 Clash Verge Rev v2.5.6 的真实 DOM 结构与样式复刻，在 **Chromium 159** 中以 929×772 CSS（150% DPI）渲染为 1393×1158（`折射对比.png` 为其中两张卡片的局部裁切，1128×1040），**不是桌面端实机截图**（本机 Linux 版 Clash Verge 使用 WebKitGTK，无法渲染该折射层）。Windows WebView2 同为 Chromium 内核，预期呈现一致效果；实机观感与帧率请以你的 WebView2 为准。
> `折射对比.png` 使用临时替换的棋盘/文字壁纸来让折射可见（仅用于验证，不随主题内置）：上图关闭折射副本（`--lg-lens-display: none`），下图开启默认的极光副本 + 边缘折射；可看到卡片边缘的方格与字母被弯折，而中心与背景对齐。

## 实现说明：为什么不是 `backdrop-filter: url()`？

我们最初按参考文章的做法，把 SVG 位移滤镜写进 `backdrop-filter: blur(5px) url("data:image/svg+xml,…") saturate(1.35)`，在 Chrome 159 中做了分项验证，结果发现：

- **`backdrop-filter` 的 SVG 滤镜路径会忽略 `feImage` 位移图**：把位移图换成常量黑（0）、中性灰（128）、白（255）或真实 SDF 贴图，输出完全相同；`backdrop-filter` 实际把背景整体偏移约 +35px，并且前置的 `blur()` 也失效（卡片后方的背景既没被正确模糊，也没有边缘弯折）。
- **同一套滤镜在 `filter: url(...)` 路径下工作正常**：`filter: blur(5px) url("data:image/svg+xml,…") saturate(1.35)` 能按贴图在边缘带内真实位移，中心保持不动；`data:` URI 滤镜在该路径下可用，无需插入 SVG DOM。

Clash Verge Rev 的 CSS 注入只能写 CSS，不能插入 `<svg>` 节点或脚本。因此本主题采用 **CSS-only 的可行方案**：

1. **单张极光壁纸**（`--lg-wallpaper`，内置原创 SVG，或替换成你的照片）+ 一层统一暗色遮罩。
2. **卡片/分组头**：`::before` 用 `background-attachment: fixed` 复制整张壁纸与遮罩/压暗/高光层（与页面背景逐像素对齐），再施加 `filter: blur() url("data:…#lg-card|wide|profile|bar") saturate()`。位移贴图中心为中性灰 → 中心与背景一致；边缘 bevel 带内按坡度向内取样 → 真实弯折 + 6% RGB 色散。文字在伪元素之上，永不被弯折。
3. **其余控件**（节点行、导航胶囊、按钮、输入框、对话框、菜单、Tooltip、通知）：使用真实的 `backdrop-filter: blur() saturate()`（不同厚度不同模糊：3.5 / 5 / 7 / 9px）+ 同一套高光、渐变描边、内阴影与投影。
4. **降级**：折射副本只写在 `@supports (background: paint(lg))` 内（Chromium 专属）；其它内核不启用副本，底层真实模糊玻璃始终存在。`prefers-reduced-transparency` / `prefers-contrast: more` 也会隐藏副本并改用实色玻璃。

**边界（请务必知悉）**：CSS 无法复制并扭曲任意底层 UI 内容，所以本主题的位移折射**只作用于极光壁纸层**（对卡片类表面而言，底层几乎只有壁纸，观感接近真实折射）；**对话框、菜单、按钮、节点行不折射其下方的页面内容**，只做真实背景模糊与高光。这是 Clash Verge Rev「纯 CSS 注入」约束下的诚实上限；若未来 WebView2 修复 `backdrop-filter` 对 `feImage` 的支持，或允许注入 DOM SVG，可再升级为全背景折射。

## 主题特点

- **真实边缘弯折（壁纸层）**：4 档 SDF 位移贴图（卡片 340×250 / 全宽 700×300 / 订阅卡 336×120 / 分组头 690×76），bevel 24–40px，最大位移 20.4–35.2px，6% 色散；圆角与 CSS `border-radius` 对齐。
- **真实磨砂玻璃**：所有玻璃表面都有真实 `backdrop-filter: blur() saturate()`（不是“只偏移不模糊”）；节点行只在 hover / 选中时启用模糊，避免长列表几十层滤镜。
- **统一材质语言**：单一左上主光、135° 渐变高光描边、顶部内高光、底部内阴影、悬浮投影；卡片、导航、按钮、开关、输入框、滑块、Chip、菜单、通知共用变量。
- **极光壁纸**：深海蓝底 + 靛蓝/青/青绿/粉/琥珀色团 + 光带 + 光斑（原创 `tools/aurora.svg`，约 6.5 KB 内联）；离线可用，可一键替换成自己的图片。
- **可读性**：卡片中心压暗渐变（`--lg-veil`）+ 遮罩 + 文字阴影；选中行次要文字/延迟提亮；浮层使用更深染色与更大模糊；支持「降低透明度 / 更高对比度」。
- **跟随主色**：选中态、按钮、焦点环、Chip、进度条自动读取应用主色（`color-mix` 兜底）。
- **可维护**：`tools/build-aurora.py` 内联壁纸；`tools/build-refraction.py` 生成并注入 4 档折射滤镜；`dev/preview/` 在 Chromium 中复现真实 DOM 并截图；选择器按 v2.5.6 / v2.6.0 核对。

## 安装

1. 将主题模式切换为 **「深色」**（仅按深色模式设计，浅色下不可读）。
2. 进入 **设置 → Verge 基础设置 → 主题设置 → CSS 注入 → 编辑 CSS**。
3. 在 CSS 编辑器中 `Ctrl+A` 全选删除旧内容，粘贴 [`theme.css`](./theme.css) 的**全部内容**（约 96 KiB，含内联壁纸与 4 档滤镜；请完整复制，不要截断）。
4. 保存 CSS 编辑器，再保存外层主题设置；如未立即刷新，重启应用。
5. 建议先把主色改为与极光呼应的颜色（见下）。

### 推荐配色

在「主题设置」里修改主色即可；其余颜色留空走默认：

```text
主色: #5AB0F8
次色: #F58BA6
信息色: #7FC8FF
警告色: #F5B45C
错误色: #FF6B80
成功色: #3FD3A8
```

不修改主色也可以：选中态、按钮、焦点环与 Chip 会自动跟随 `--primary-main`。

## 更换背景

默认极光壁纸完全内置（`--lg-wallpaper` 为一张原创 SVG 内联图片），无需联网。

### 使用网络图片

编辑 `theme.css` 顶部变量区（**必须保持单张图片/单个渐变**，卡片折射副本才能与背景对齐）：

```css
--lg-wallpaper: url("https://example.com/wallpaper.jpg");
--lg-scrim-top: 0.35;      /* 明亮照片建议 0.3 ~ 0.5 */
--lg-scrim-bottom: 0.55;
```

### 使用本地图片（Windows）

本地路径不能直接写 `C:\...`，需转换为 `asset.localhost` 地址。在 PowerShell 中执行：

```powershell
$picturePath = 'D:\下载\我的壁纸.jpg'
'http://asset.localhost/' + [uri]::EscapeDataString($picturePath)
```

把输出的地址填入：

```css
--lg-wallpaper: url("这里粘贴 PowerShell 输出的地址");
```

> 单张 CSS 渐变也可以，例如：`--lg-wallpaper: linear-gradient(158deg, #081a33 0%, #102a4c 48%, #071426 100%);`。
> 不建议把 `--lg-wallpaper` 写成多图层渐变/图片列表：`::before` 副本的背景层数量是固定的，多图层会导致 `background-size` 错位、折射对不齐。
> 换成照片后，若觉得卡片太透，可调大 `--lg-tint`、`--lg-veil` 中心 alpha 或 `--lg-scrim-*`。

## 调参

所有可调项集中在 `theme.css` 顶部 `:root`。改完保存 CSS 编辑器即可；折射贴图的坡度/bevel/圆角/尺寸请用下方工具重新生成。

### 背景与遮罩

| 变量 | 作用 | 默认 / 建议 |
| --- | --- | --- |
| `--lg-wallpaper` | 壁纸（单张图片或单个 CSS 渐变）；默认内置极光 SVG | 由 `tools/build-aurora.py` 从 `tools/aurora.svg` 生成 |
| `--lg-wp-blur` / `--lg-wp-saturate` | 壁纸模糊 / 饱和度 | `0px` / `1.08`；**保持 `0px`**，否则页面背景被模糊而卡片副本不模糊，会对不齐 |
| `--lg-scrim-top` / `--lg-scrim-bottom` | 全局暗色遮罩（越大越暗） | `0.22` / `0.36`；亮壁纸可加到 `0.35 ~ 0.55` |
| `--lg-scrim` | 遮罩渐变本身（页面与副本共用） | 一般无需改 |

### 玻璃材质

| 变量 | 作用 | 默认 / 建议 |
| --- | --- | --- |
| `--lg-tint` | 玻璃底色（深色底） | `rgba(8, 12, 26, 0.16)`；**主透明度开关**，调小更透、调大更实 |
| `--lg-veil` | 卡片中心压暗渐变（边透中暗） | 中心 `0.40` → 边缘 `0.04`；文字发虚时增大中心 alpha（折射副本同样使用它） |
| `--lg-tint-strong` | 卡片 hover 底色 | `0.28` |
| `--lg-row-bg` / `--lg-row-bg-node` | 列表行 / 节点行底色 | `0.28` / `0.42`；节点行直接压在极光上，建议 ≥ `0.36` |
| `--lg-hover` | 悬停叠加 | `rgba(255,255,255,0.08)` |
| `--lg-sheen` / `--lg-gloss` | 对角高光 / 左上柔光 | 建议只微调，保持同一光源方向 |
| `--lg-border` / `--lg-border-soft` / `--lg-border-hover` | 描边 | `0.22` / `0.10` / `0.38` |
| `--lg-radius` / `--lg-radius-sm` / `--lg-radius-overlay` | 卡片 / 列表行 / 浮层圆角 | `22px` / `14px` / `26px`；改卡片圆角后需同步重生成贴图（分组头固定 20px、菜单 18px） |
| `--lg-shadow` / `--lg-shadow-soft` / `--lg-shadow-overlay` | 卡片 / 控件 / 浮层投影 | 可独立调整 |
| `--lg-highlight` / `--lg-edge` / `--lg-rim` / `--lg-ring` | 顶部高光 / 内侧亮边 / 完整内阴影 / 1px 渐变描边 | 决定玻璃边缘的光泽 |
| `--lg-lens-tint` | 折射副本顶部的叠加层（选中 / 悬停卡片时自动换为主色或微白） | 默认透明，一般无需改 |
| `--lg-lens-display` | 折射副本显示开关 | `block`；设为 `none` 即低功耗模式（隐藏副本，露出底层真实玻璃） |

### 模糊与折射

| 变量 | 作用 | 默认 |
| --- | --- | --- |
| `--lg-blur-card` / `--lg-refract-card` | 卡片基底模糊（`backdrop-filter`）/ 副本折射滤镜（`filter`） | `blur(5px) saturate(1.35)` / 同模糊 + `url(…lg-card)` |
| `--lg-blur-wide` / `--lg-refract-wide` | 全宽卡片（流量统计） | 700×300，bevel 40，blur 5px |
| `--lg-blur-profile` / `--lg-refract-profile` | 订阅 / 合并 / 脚本卡片 | 336×120，bevel 26，blur 4px |
| `--lg-blur-bar` / `--lg-refract-bar` | 代理分组头 | 690×76，bevel 24，blur 4px |
| `--lg-blur-row` | 节点行（仅 hover / 选中） | `blur(3.5px) saturate(1.32)` |
| `--lg-blur-pill` | 侧栏选中胶囊、按钮、分段控件 | `blur(3.5px) saturate(1.32)` |
| `--lg-blur-overlay` / `--lg-blur-menu` | 对话框 / 菜单与下拉 | `blur(9px)` / `blur(7px)` |
| `--lg-refract-*` | 仅 4 档：`card / wide / profile / bar`；格式为 `blur(Npx) url("data:image/svg+xml,…#lg-xxx") saturate(S)` | 由 `tools/build-refraction.py` 生成 |

- 模糊在 `url()` **之前**，先模糊再折射，边缘弯折不会被糊掉。
- 手改模糊：直接改对应 `--lg-blur-*` 与 `--lg-refract-*` 中的 `blur(Npx)`（两边一致），无需重生成贴图。
- 改位移强度 / bevel / 圆角 / 贴图尺寸：编辑 `tools/build-refraction.py` 的 `TIERS` 后重新运行（会同时更新对应的 `--lg-blur-*` 与 `--lg-refract-*`）。

### 浮层 / 文本 / 强调色 / 控件

| 变量 | 作用 | 默认 / 建议 |
| --- | --- | --- |
| `--lg-overlay-tint` | 对话框 / 菜单 / 通知的玻璃染色 | `rgba(9, 13, 27, 0.62)`；内容太透就调大 |
| `--lg-backdrop` | 对话框遮罩 | `rgba(3, 6, 14, 0.5)` |
| `--lg-tooltip-bg` | Tooltip 底色 | `rgba(8, 11, 20, 0.84)` |
| `--lg-text` / `--lg-text-dim` | 主文字 / 次要文字 | `0.96` / `0.76` |
| `--lg-tshadow` / `--lg-tshadow-strong` | 正文 / 标题文字阴影 | 壁纸较花时保留；浮层/控件内已自动关闭 |
| `--lg-accent*` | 强调色体系（自动取 `--primary-main`） | 改应用主色即可；各 `--lg-accent-*` 为派生 |
| `--lg-success` / `--lg-warning` / `--lg-error` | 语义色 | 可自定义 |
| `--lg-input-bg` / `--lg-chip-bg` / `--lg-sticky-bg` | 输入槽 / Chip / 吸顶表头 | 可独立调深浅 |
| `--lg-scrollbar` / `--lg-scrollbar-hover` | 滚动条 | 默认半透明白 |
| `--lg-body-bg` | 页面兜底底色（壁纸加载前/透明处） | `#05070d` |
| `--lg-radius-pill` | 胶囊 / 圆角按钮圆角 | `999px`；也可单独覆盖 |
| `--lg-shadow-soft` / `--lg-shadow-overlay` | 控件 / 浮层投影（见上表） | 一般随主题使用，无需改 |

## 性能与滚动

默认配置保留 4 档位移贴图、6% RGB 色散和原有模糊半径。优化集中在以下几处。

- 选中导航项只在悬停或键盘聚焦时扫光一次。空闲时主题不会持续播放动画，切换导航也无需逐帧改变背景模糊半径。
- 卡片、导航、分段按钮和对话框共用渐变描边。支持 `background-clip: border-area` 的内核直接绘制边框，旧内核继续用双遮罩。左上角的主光与右下角的反光更集中，选中节点也增加了右下内高光。
- 滚过卡片和节点时保留颜色过渡，阴影直接切换到目标状态。Chromium 只给折射副本设置 `will-change: opacity` 合成提示，避免对文字、控件和整行节点做同样处理。卡片本体保留内阴影，副本省去重复绘制。
- 未选中且未悬停的订阅卡片使用短投影，底部暗边由渐变绘制。选中或悬停时保留完整的阴影和光晕。

### 本地滚动测试

下表为静态预览中同一段滚动的总耗时，单位为毫秒，数值越小越好。左侧为 `0d45ba1`，右侧为优化版。窗口为 929 × 772 CSS 像素，每次动画帧回调滚动 11 CSS 像素。测试临时复制了卡片或节点，其中订阅页共 26 张订阅卡。

| Linux 无头预览环境 | 首页 | 代理 | 订阅 | 设置 |
| --- | ---: | ---: | ---: | ---: |
| Chrome 159，软件渲染，1.5×，60 步，正反顺序各测一次取均值 | 1858 → 1267 | 1000 → 1000 | 1625 → 1008 | 1917 → 1225 |
| WebKitGTK 2.54，GTK Broadway，1×，20 步，单次测量 | 3241 → 1024 | 1900 → 562 | 3658 → 2779 | 3549 → 1122 |

请在同一行内比较前后版本。两行的步数、缩放和渲染方式不同。WebKitGTK 的长订阅列表在此环境中仍有明显卡顿。测试没有运行 Clash Verge Rev 客户端，也没有模拟实时流量和延迟更新。

可以在[预览工具](./dev/preview/README.md#scroll-benchmark)的控制台运行 `await window.__HV.benchmarkScroll(60)`，比较不同版本在同一窗口和缩放下的滚动耗时。该工具仅用于开发，安装主题只需复制 CSS。

### 低功耗模式 / 关闭折射

在 Chromium 上，每张折射卡片仍需复制壁纸并运行 SVG 滤镜。若希望进一步降低开销，可手动设置以下变量。使用 WebKit 的客户端原本就不绘制副本，修改此项对它们没有影响。

```css
:root {
  --lg-lens-display: none;   /* 隐藏全部卡片/分组头的极光副本，露出底层真实模糊玻璃 */
}
```

- 这只隐藏折射副本；所有玻璃表面仍保留真实 `backdrop-filter` 模糊、渐变高光、描边、投影与极光背景，主题仍然完整。
- 也可以只隐藏某一类：给对应选择器设 `--lg-lens-display: none`（例如只关订阅卡）。默认情况下，节点行、按钮、对话框、菜单本来就没有副本折射。
- 系统开启「减少透明度」或「更高对比度」时，会自动隐藏折射副本并改用实色玻璃；无需手动设置。
- 不要用 `--lg-refract-*: none` 来关闭折射：那只会让副本失去滤镜，变成一张清晰未模糊的壁纸，而不是回到玻璃。

## 重新生成资产与贴图

```bash
pip install numpy pillow              # 仅 build-refraction.py 需要（首次）

# 1) 内置极光壁纸（tools/aurora.svg → --lg-wallpaper 内联 data URI）
python3 tools/build-aurora.py
python3 tools/build-aurora.py --check

# 2) 4 档位移贴图与滤镜（→ --lg-refract-* / --lg-blur-*）
python3 tools/build-refraction.py
python3 tools/build-refraction.py --check
python3 tools/build-refraction.py --nochroma    # 关闭 6% 色散（约省 4 KB）
python3 tools/build-refraction.py --chroma 0.05 # 自定义色散（建议 0.04–0.07，勿超 0.08）
python3 tools/build-refraction.py --print       # 只打印变量块
python3 tools/build-refraction.py --out-dir build/maps  # 另存 PNG 贴图与 report.json
```

编辑 `tools/build-refraction.py` 顶部 `TIERS` 调参：

| 字段 | 含义 |
| --- | --- |
| `map_w` / `map_h` | 贴图设计尺寸（CSS px），应取元素实际尺寸 |
| `radius` | 圆角，需与 CSS `border-radius` 一致（card/wide/profile 22，bar 20） |
| `bevel` | 边缘折射带宽度；越大玻璃越"厚"、弯折带越宽 |
| `edge` | 最大位移 = `bevel × edge` |
| `exponent` | 坡度衰减 `t^exponent`（1.7–1.8 在极光上较自然） |
| `blur` / `saturate` | 模糊与饱和度（同时写入 `--lg-blur-*` 与 `--lg-refract-*`） |
| `chroma` | RGB 位移差；`0.06` 已足够，> `0.08` 会像廉价 3D 眼镜 |
| `map_scale` / `ss` | 贴图栅格密度 / SDF 超采样 |

> 贴图为固定像素拉伸：元素尺寸与设计值差 ±1.5× 时仍干净，只是透镜感变淡；差 > 1.5× 时建议换档或按实际尺寸重生成。默认按 **929 CSS px 宽窗口（150% DPI 下约 1393 物理像素）** 的真实元素尺寸设计；窗口大很多时卡片会更宽，可调整 `TIERS`。
> 修改 `radius` 时请同步 `theme.css` 的 `--lg-radius`（card/wide/profile 用 22px，bar 固定 20px）。

## 兼容性与降级

| 环境 | 真实背景模糊 + 高光/描边/投影 | 卡片/分组头壁纸边缘折射 |
| --- | --- | --- |
| Windows WebView2 / Chrome / Edge（Chromium） | ✅ | ✅（`@supports (background: paint(lg))` 命中，`filter: url(data)` 生效） |
| macOS WKWebView（Clash Verge macOS） | ✅ | ❌ 自动降级（不命中 `paint(lg)`；仍显示真实模糊玻璃） |
| Linux WebKitGTK（Clash Verge Linux） | ✅ | ❌ 同上 |
| Firefox | ✅ | ❌（`paint(lg)` 为 false；只走玻璃基底层） |
| 系统「减少透明度」 | 实色玻璃（关闭模糊/折射副本） | ❌ |
| 系统「更高对比度」 | 更深表面 + 更强描边 + 关闭折射副本 + 更强的遮罩 | ❌ |
| 系统「减少动态效果」 | 关闭全部过渡与动画（含导航高光流动） | 保留（静态折射） |

**选择器与版本核对**

- 已按 **v2.5.6** 与 **v2.6.0** 源码核对；v2.6.0 在导航布局、流量不可用状态、分组选择器层级、服务提示等方面有改动，但代理节点行、`div[style*="padding: 4px 8px"]` 分组头、Snackbar+Alert、卡片/设置/订阅结构保持兼容。
- 针对 v2.5.6+ 的真实 DOM 重新对齐了旧主题里错位的选择器：
  - 代理节点行：**多列/两列模式是 Grid Box 下的裸 `ListItemButton`；单列模式仍是 `ListItem > ListItemButton`**，两种均已覆盖（`div:has(> .MuiListItemButton-root + .MuiListItemButton-root) > .MuiListItemButton-root` 与 `.MuiListItem-root:has(> .MuiListItemButton-root > .MuiListItemIcon-root)`）。
  - 首页全宽流量卡（嵌套 Grid 结构兜底）、订阅合并/脚本卡（`ProfileBox` 直接位于 Grid item 下）、自定义下拉（真实 `<fieldset>` + `[role="combobox"]`）、MUI v9 的 `MuiAlert-color*` 填充通知等。
- 依赖 Chromium 能力：`:has()`、`color-mix()`、`filter: url("data:…")`（仅折射副本）与 `@supports (background: paint(lg))` 门控；现代 WebView2 均支持。
- **仅深色模式**；浅色模式下本主题未适配。

**关于顶层 `@keyframes`（重要）**

不要删除 `theme.css` 顶层的 `@keyframes lg-glint`（或其它顶层 at-rule）。Clash Verge Rev 在支持 `@scope` 的 WebView2 上，如果注入的 CSS **没有**顶层 at-rule，会把整段 CSS 包进 `@scope ([data-css-injection-root]) to (…monaco…)`；存在顶层 `@keyframes` 时它会放弃包裹。一旦被包裹，`:root` 上的变量与 `@supports` 可能不再按预期生效，主题会整体失效。

## 已知限制

- **折射只作用于极光壁纸副本**：卡片、全宽卡、订阅卡、分组头会弯折/色散其背后的**壁纸**；不会折射下方的其他 UI 内容。对话框、菜单、按钮、节点行、输入框等没有位移折射，只做真实背景模糊 + 高光/描边。这是纯 CSS 注入 + Chromium `backdrop-filter` 不支持 `feImage` 的约束下的取舍，详见「实现说明」。
- **纯 CSS 固定贴图**：无法为每个元素实时生成位移图；4 档贴图按 929 CSS px 窗口的真实尺寸设计，极宽/极窄窗口或自行大幅改布局后，边缘带/圆角与贴图会有偏差（通常仍干净，但折射变淡）。需要更精确时用工具按你的尺寸重生成。
- **性能受设备影响**。高分屏和大量订阅卡片会增加绘制开销，独立合成层也可能占用额外显存。预览测试不涵盖客户端实时数据刷新，桌面端帧率取决于 WebView 版本和图形加速状态。
- **色散较克制**：6% RGB 位移在平滑极光上比较微妙，在光带/光斑/高对比背景上更明显；这是有意避免“3D 眼镜”效果。可改 `--chroma 0.07`（不建议 > `0.08`）。
- **菜单 / Tooltip**：Tooltip 仅深色磨砂玻璃；菜单只做真实模糊与高光（无位移）。
- **体积**：`theme.css` 约 96 KiB（内联极光约 9 KiB、4 档滤镜约 12 KiB，其余为样式规则与注释）；请完整复制到 CSS 编辑器。
- **预览为 DOM 复刻渲染**：见「效果预览」；`dev/preview` 未覆盖连接、规则、日志、首页测试/IP/信息卡等页面；实机页面结构若变化需按 [`dev/preview/NOTES.md`](./dev/preview/NOTES.md) 重新核对。
- **未在真实 Windows 实机验证**：本仓库在 Linux 环境开发，折射/降级/响应式用 Chromium 159、Firefox 162 与源码核对验证；真实 WebView2 版本差异、GPU 性能与字体渲染请以实机为准。
- 应用升级后若页面结构变化，个别选择器可能需要重新适配；历史经验是布局类名稳定，变化多集中在行内样式与元素属性上。

## 开发与预览

| 目录 / 文件 | 说明 |
| --- | --- |
| [`theme.css`](./theme.css) | 主题本体（粘贴到 CSS 注入编辑器） |
| [`tools/aurora.svg`](./tools/aurora.svg) + [`tools/build-aurora.py`](./tools/build-aurora.py) | 内置极光壁纸源文件与内联脚本 |
| [`tools/build-refraction.py`](./tools/build-refraction.py) | 4 档 SDF 位移贴图 + SVG 滤镜生成器，自动写入 `theme.css` |
| [`dev/preview/`](./dev/preview) | Clash Verge Rev v2.5.6 静态 DOM 复刻预览工具（首页 / 代理 / 订阅 / 设置 / 浮层），含截图脚本与选择器笔记；**按 GPL-3.0 分发**，不适用根目录的 MITNC-1.0 许可 |
| [`dev/preview/QA-REPORT.md`](./dev/preview/QA-REPORT.md) / [`QA-DOCS-AUDIT.md`](./dev/preview/QA-DOCS-AUDIT.md) | 独立 QA 结论与文档/选择器/许可审计记录（历史审计；`.research/qa` 证据为本地 scratch，不随仓库） |
| [`preview/`](./preview) | 主题预览图（由 `dev/preview` 在 Chromium 中渲染） |

```bash
# 渲染全部页面（默认输出到 .research/dom/shots；929×772 CSS @1.5 DPR → 1393×1158，与旧版 preview 对齐）
dev/preview/screenshot.sh
dev/preview/screenshot.sh --out ./my-shots

# 渲染指定页面 / 原生 1393 CSS 宽 / 强制 @scope 包裹 / 自定义标题栏
dev/preview/screenshot.sh --pages home,overlays
dev/preview/screenshot.sh --theme theme.css --native
dev/preview/screenshot.sh --scope 1      # 本主题应保持未包裹
dev/preview/screenshot.sh --titlebar custom

# 无头浏览器交互调试
python3 -m http.server 8791
# http://127.0.0.1:8791/dev/preview/index.html?page=home&theme=theme.css
```

`dev/preview` 会启动临时静态服务器并用无头 Chrome 渲染；页面使用真实 MUI v9 类名、真实 app 布局类名，并复刻 `use-custom-theme.ts` 的注入逻辑（自动判断是否 `@scope` 包裹、追加应用全局样式、`* { box-shadow: none !important }` 等），可直接验证选择器与样式优先级。细节、DOM 结构、v2.5.6↔v2.6.0 差异与已知近似见 [`dev/preview/README.md`](./dev/preview/README.md) 与 [`dev/preview/NOTES.md`](./dev/preview/NOTES.md)。

> `dev/preview` 的许可：因包含来自 Clash Verge Rev（GPL-3.0）的样式改写与图标、以及 Material Icons（Apache-2.0）路径数据，该目录整体按 **GPL-3.0** 分发；`theme.css`、`tools/`、`README.md` 中的原创内容按根目录 **MITNC-1.0** 发布。`preview/*.png` 是展示 Clash Verge Rev 界面的渲染截图，包含其名称、图标与界面设计（GPL-3.0 范围），仅用于效果预览，不适用根目录的 MITNC-1.0 许可。详见 [`dev/preview/NOTICE.md`](./dev/preview/NOTICE.md)。

## 致谢与许可

本主题的材质思路、折射滤镜与校验方法学习/改写了以下来源（完整许可文本与逐项说明见 [`THIRD_PARTY_NOTICES.md`](./THIRD_PARTY_NOTICES.md)）：

- **camy-x/clash-verge-rev-glass-theme**（MIT）— 早期版本的选择器结构、分层骨架与玻璃主题思路；当前版本在液态玻璃材质、背景、折射与控件层面重做，但选择器脚手架仍源自它。
- **shuding/liquid-glass**（MIT）、**archisvaze/liquid-glass**（MIT）、**nikdelvin/liquid-glass**（MIT）— 圆角 SDF 位移图、`feImage` + `feDisplacementMap` + `sRGB`、滤镜区域、先模糊后位移、三通道 RGB 色散链（`feColorMatrix` + `feBlend screen`）。本项目在 Chromium 上验证了 `backdrop-filter: url()` 路径忽略 `feImage` 的问题，改为把同一套滤镜用于卡片壁纸副本的 `filter:` 路径。
- **设计参考（仅学习思路、未复制代码）**：
  - [guanmo-ai/design-style · 014 液态玻璃](https://github.com/guanmo-ai/design-style)（无开源许可；感谢 观默 @guanmo_ai）— 「折射量 = 边缘坡度」、bevel/edge/chroma、厚度即层级、单一光源、降级清单；
  - [掘金《HTML + CSS 实现 Liquid Glass 液态玻璃效果》](https://juejin.cn/post/7514618352829448244)（作者 limengzhe）— 只在边缘做置换、中心不变形的思路与方案对比；
  - [Liquid Glass Design 博客：用 CSS 和 SVG 做出真正的折射](https://liquidglassdesign.com/zh/blog/liquid-glass-css-svg) — CSS 基底层 + SVG 折射增强层 + 自动降级的分层结构与上线检查清单。
- **Clash Verge Rev** — 主题所适配的应用（GPL-3.0）；`dev/preview` 的页面复刻与图标资源属于其 GPL-3.0 范围，详见 [`dev/preview/NOTICE.md`](./dev/preview/NOTICE.md)。
- **Material Icons**（Apache-2.0）— `dev/preview` 离线图标；见 [`dev/preview/licenses/Apache-2.0.txt`](./dev/preview/licenses/Apache-2.0.txt)。

本项目的原创主题代码、极光壁纸、构建工具及文档采用 [MIT + NO CLAUDE License（MITNC-1.0）](./LICENSE)，Copyright (c) 2026 Realimote。许可标识为 `LicenseRef-MITNC-1.0`。第 2 节列出了被排除的主体，包括 Anthropic, PBC。

分发副本或实质性部分时，请按第 1 节保留版权声明、授权声明及第 2 节，并保留适用的第三方许可。单独分享 `theme.css` 时请保留文件末尾的许可注释。第三方代码、预览工具及截图的许可范围见 [`THIRD_PARTY_NOTICES.md`](./THIRD_PARTY_NOTICES.md)。

## 与旧版（v1 磨砂玻璃）的主要差异

- 从「整块毛玻璃」升级为 **真实磨砂玻璃 + 卡片壁纸副本的边缘折射（4 档 SDF 贴图 + 6% 色散）**；并明确记录了 Chromium `backdrop-filter` 忽略 `feImage` 的实测限制与替代方案。
- 背景改为单张原创极光 SVG（光团 + 光带 + 光斑）+ 统一遮罩；卡片/分组头通过 fixed 副本与背景对齐。
- 卡片 / 分组头 / 按钮 / 输入框 / 开关 / 浮层 / 通知全部重做材质与层级；统一左上主光与渐变高光描边；对话框底部按钮改为玻璃胶囊（最后一个主色、其余玻璃）。
- 修正旧版对 v2.5.6 DOM 的错位选择器（代理节点行、分组头、设置卡片、合并/脚本卡片、自定义下拉、MUI v9 填充通知等）；修复选中节点行次要文字/延迟对比度、分组类型标签样式、减少动态效果未覆盖过渡等问题。
- 新增 `dev/preview`、`tools/build-aurora.py`、`tools/build-refraction.py`，便于后续升级适配与调参。
- 保留旧版的核心变量名（`--lg-wallpaper`、`--lg-tint`、`--lg-scrim-*`、`--lg-accent*`、语义色等），但默认值与含义有调整（`--lg-tint` 现在是深色玻璃底；`--lg-overlay-blur` 已由 `--lg-blur-overlay` / `--lg-blur-menu` 取代；`--lg-blob-*` / `--lg-aurora-*` 已并入单张极光壁纸）；以本 README 为准。
