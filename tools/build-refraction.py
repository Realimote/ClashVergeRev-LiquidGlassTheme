#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-MITNC-1.0
"""build-refraction.py — 生成并注入液态玻璃的边缘折射滤镜（CSS data URI）。

用途
----
Clash Verge Rev 的「CSS 注入」只能写入 CSS 文本，不能插入 <svg> 节点或 JS。
本脚本把「圆角矩形 SDF 位移贴图 + SVG feImage/feDisplacementMap 滤镜」做成
自包含的 data URI，写进 theme.css 的 --lg-refract-* 变量。

重要（Chrome 159 实测，详见 README「实现说明 / 已知限制」）：
  * `backdrop-filter: url(...)` 路径会忽略 feImage 位移图（结果变成整体偏移且丢失模糊），
    因此**不能**用 backdrop-filter 做边缘折射；
  * `filter: url("data:...")` 路径工作正常。主题把极光壁纸以固定背景复制进卡片的
    ::before 伪元素（整卡），再对它施加本滤镜：中心位移为 0（与页面背景对齐），
    边缘 bevel 带内真实弯折 + 6% 色散。页面与副本共用同一张 --lg-wallpaper 图片。
  * 因此 --lg-refract-* 是给 `filter:` 用的完整值：blur(Npx) url(...) saturate(...)；
    --lg-blur-* 则是所有玻璃表面的 backdrop-filter 兜底/基底。
  * 只有卡片 / 全宽卡 / 订阅卡 / 分组头做「壁纸副本折射」；按钮、行、浮层等
    底层是其他 UI 内容，CSS 无法复制，使用真实背景模糊 + 高光/描边。

设计要点（详见 README.md「实现说明」与 .research 调研结论）
------------------------------------------------------------
* 折射只发生在边缘 bevel 带内：t = 1 - 距离/bevel，位移 ∝ t^1.7；中间保持平坦。
* 贴图 R=水平位移、G=垂直位移（128 = 不动），位移为朝向中心的法线方向。
* 根 <svg> 不设 width/height；filter 区域 0/0/100%/100%；feImage 100% +
  preserveAspectRatio="none" 使贴图拉伸到元素边框盒；color-interpolation-filters="sRGB"。
* 模糊必须在 CSS 链中位于 url() 之前（先模糊再折射）。Chrome 159 中若把
  feGaussianBlur 与三通道色散放进同一个 SVG 滤镜，滤镜区域会被截断/偏移（蓝缝）。
* 色散：R/G/B 三次位移（scale×(1±chroma)）→ feColorMatrix 分通道 → feBlend screen。
* 各档贴图按真实元素尺寸设计（340×250 卡片 / 335×56 节点行 / …），
  0.5× 像素密度生成以控制体积；feDisplacementMap scale 仍按 CSS px 计。
* 变量：--lg-blur-<tier> 是玻璃表面的 backdrop-filter 基底；--lg-refract-<tier>
  是给 ::before 副本用的 filter 值（含 blur → url → saturate），两者由本脚本一起生成。
  关闭 / 低功耗：在 :root 里设 `--lg-lens-display: none`（隐藏折射副本，露出底层玻璃），
  或单独把某个 --lg-refract-<tier> 设为 none（只影响该层副本）。

依赖：Python 3.10+、numpy、Pillow（`pip install numpy pillow`）。

用法（在仓库根目录运行）
------------------------
  python3 tools/build-refraction.py                # 生成并写回 theme.css
  python3 tools/build-refraction.py --check        # 只校验 theme.css 是否与生成结果一致
  python3 tools/build-refraction.py --nochroma     # 关闭色散（CSS 体积约省 4 KB）
  python3 tools/build-refraction.py --chroma 0.05  # 自定义色散比例（建议 0.04~0.07）
  python3 tools/build-refraction.py --print        # 只打印变量块，不写文件
  python3 tools/build-refraction.py --theme PATH   # 指定要写入的 CSS 文件
  python3 tools/build-refraction.py --out-dir DIR  # 另存 PNG 贴图与 report.json 供检查

修改折射强度 / 尺寸 / 圆角：编辑下方 TIERS（单位 CSS px），然后重新运行。
注意：贴图按目标元素设计尺寸绘制；元素尺寸与设计值相差过大（>1.5×）时，
透镜感会变淡或圆角错位，建议调整 TIERS 或把选择器切到更接近的档位。
只有 4 档：card / wide / profile / bar；它们由 theme.css 的 @supports 块用于
卡片、全宽卡、订阅卡与代理分组头的 ::before 极光副本。

许可与致谢
----------
本脚本为本项目独立实现（MITNC-1.0，Copyright (c) 2026 Realimote）。折射贴图与
feDisplacementMap 的整体思路受以下项目/文章启发或改写，详见
THIRD_PARTY_NOTICES.md：
  * shuding/liquid-glass (MIT) — feImage + feDisplacementMap 滤镜思路
  * archisvaze/liquid-glass (MIT) — 圆角矩形 SDF 位移图、滤镜区域、先模糊后位移
  * nikdelvin/liquid-glass (MIT) — 三通道位移 + feColorMatrix + feBlend 色散链
  * guanmo-ai/design-style #014（无开源许可，仅学习思路，未复制代码）—
    “折射量 = 边缘坡度”、bevel/edge/mag/chroma、厚度分层、单一光源
  * 种子文章：掘金 limengzhe、liquidglassdesign.com（均非开源，仅思路）
"""
from __future__ import annotations

import argparse
import base64
import io
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

try:
    import numpy as np
    from PIL import Image
except ImportError as exc:  # pragma: no cover - friendly dependency message
    raise SystemExit(
        "缺少依赖：需要 numpy 与 Pillow。请先运行：pip install numpy pillow\n"
        f"（原始错误：{exc}）"
    ) from exc

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent
DEFAULT_THEME = REPO_ROOT / "theme.css"

# ---------------------------------------------------------------------------
# 玻璃档位（设计尺寸 = Clash Verge Rev 在 929 CSS px 窗口 / 150% DPI 下的真实元素尺寸）
#   map_w × map_h : 贴图设计尺寸（CSS px）；元素被拉伸时贴图随之拉伸
#   radius        : 贴图圆角，需与 CSS border-radius 对齐
#   bevel         : 边缘折射带宽度（px）；位移最大 ≈ bevel × edge
#   edge          : 最大位移占 bevel 的比例
#   exponent      : t^exponent 衰减（t: 0=平坦内部，1=最外缘）
#   blur          : 先模糊背景再折射（CSS blur() 在 url() 之前）
#   saturate      : CSS saturate()，与 --lg-blur-* 保持一致
#   chroma        : R/G/B 位移差（0.06 = 6%，>0.08 会像廉价 3D 眼镜）
#   map_scale     : 贴图栅格密度（0.5 = 半分辨率，体积小且视觉无损）
#   ss            : SDF 超采样倍数
# ---------------------------------------------------------------------------
TIERS = [
    dict(
        name="card", map_w=340, map_h=250, radius=22, bevel=36, edge=0.88,
        exponent=1.7, blur=5, saturate=1.35, chroma=0.06, map_scale=0.5, ss=3,
        note="卡片 ~340×250（首页 / 设置两列卡片）; radius 22",
    ),
    dict(
        name="wide", map_w=700, map_h=300, radius=22, bevel=40, edge=0.88,
        exponent=1.7, blur=5, saturate=1.35, chroma=0.06, map_scale=0.5, ss=3,
        note="全宽卡片 ~700×300（流量统计等）; radius 22",
    ),
    dict(
        name="profile", map_w=336, map_h=120, radius=22, bevel=26, edge=0.85,
        exponent=1.7, blur=4, saturate=1.33, chroma=0.06, map_scale=0.5, ss=3,
        note="订阅 / 合并 / 脚本卡片 ~335×120 或 335×100; radius 22",
    ),
    dict(
        name="bar", map_w=690, map_h=76, radius=20, bevel=24, edge=0.85,
        exponent=1.7, blur=4, saturate=1.32, chroma=0.06, map_scale=0.5, ss=4,
        note="代理分组头 ~690×76; radius 20",
    ),
]

# ---------------------------------------------------------------------------
# 几何与贴图
# ---------------------------------------------------------------------------


def sdf_round_rect(px, py, w: float, h: float, r: float):
    """圆角矩形有向距离场：内部为正，外部为负。"""
    cx, cy = w / 2.0, h / 2.0
    qx = np.abs(px - cx) - (w / 2.0 - r)
    qy = np.abs(py - cy) - (h / 2.0 - r)
    return -(np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r)


@dataclass
class MapSpec:
    width: int
    height: int
    radius: float
    bevel: float
    edge: float
    exponent: float
    scale: float
    pixel_scale: float = 0.5
    ss: int = 3


def build_map_rgb(spec: MapSpec) -> np.ndarray:
    """计算位移贴图（R=dx、G=dy，128 为中性；B=128）。"""
    W, H = spec.width, spec.height
    ss = spec.ss
    nx, ny = int(W * ss), int(H * ss)
    px = (np.arange(nx) + 0.5) / ss
    py = (np.arange(ny) + 0.5) / ss
    PX, PY = np.meshgrid(px, py)
    d = sdf_round_rect(PX, PY, W, H, spec.radius)

    # SDF 梯度指向内部；归一化得到向内法线。
    gy, gx = np.gradient(d, 1.0 / ss)
    gl = np.hypot(gx, gy) + 1e-9
    inx, iny = gx / gl, gy / gl

    # 坡度：内部平坦（t=0），越靠外缘越陡（t=1）。
    t = np.clip(1.0 - d / max(spec.bevel, 1e-6), 0.0, 1.0)
    slope = t ** spec.exponent

    # 向内取样 → 边缘被拉宽（凸透镜）。只允许圆角矩形内部有位移。
    dx = np.where(d > 0, inx * slope * spec.bevel * spec.edge, 0.0)
    dy = np.where(d > 0, iny * slope * spec.bevel * spec.edge, 0.0)

    # feDisplacementMap: out(x,y) = in(x + scale·(R−0.5), y + scale·(G−0.5))
    s = spec.scale
    r = np.clip(0.5 + dx / s, 0.0, 1.0)
    g = np.clip(0.5 + dy / s, 0.0, 1.0)
    m = np.zeros((ny, nx, 3), dtype=np.uint8)
    m[..., 0] = np.round(r * 255).astype(np.uint8)
    m[..., 1] = np.round(g * 255).astype(np.uint8)
    m[..., 2] = 128

    limb = s * 0.5 - 0.5
    if np.abs(dx).max() > limb or np.abs(dy).max() > limb:
        raise ValueError(
            f"{spec.width}x{spec.height} 位移超出编码范围："
            f"max dx={np.abs(dx).max():.1f}, dy={np.abs(dy).max():.1f} > {limb:.1f}；请增大 scale。"
        )

    ow = max(1, int(round(W * spec.pixel_scale)))
    oh = max(1, int(round(H * spec.pixel_scale)))
    if (m.shape[1], m.shape[0]) != (ow, oh):
        m = np.array(Image.fromarray(m, "RGB").resize((ow, oh), Image.BOX))
    return m


def png_data_uri(arr_rgb: np.ndarray) -> str:
    buf = io.BytesIO()
    Image.fromarray(arr_rgb, "RGB").save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def _uri_escape(svg: str) -> str:
    """为 CSS url("...") 做最小百分号转义。"""
    safe = set("-_.~:/?#[]@!$&'()*+,;=")
    out = []
    for ch in svg:
        if ch.isalnum() or ch in safe:
            out.append(ch)
        else:
            out.append("%%%02X" % ord(ch))
    return "".join(out)


# ---------------------------------------------------------------------------
# SVG 滤镜
# ---------------------------------------------------------------------------


def filter_uri(tier: dict, chroma: float) -> str:
    """生成一个自包含 SVG 滤镜的 data URI（#lg-<tier>）。"""
    name = tier["name"]
    fid = f"lg-{name}"
    max_disp = tier["bevel"] * tier["edge"]
    # 给 R/G 编码留 ~6% 余量，避免 0/255 削顶。
    scale = round(2.0 * max_disp * 1.06, 1)
    ms = MapSpec(
        width=tier["map_w"], height=tier["map_h"], radius=tier["radius"],
        bevel=tier["bevel"], edge=tier["edge"], exponent=tier["exponent"],
        scale=scale, pixel_scale=tier.get("map_scale", 0.5), ss=tier.get("ss", 3),
    )
    map_uri = png_data_uri(build_map_rgb(ms))

    # 关键：根 <svg> 不设 width/height；feImage 100% 拉伸到元素边框盒；
    # 滤镜区域 0/0/100%/100%；sRGB（否则 128 不再等于 0.5，色散也会偏）。
    # 注意：这里不能放 feGaussianBlur —— Chrome 159 会把滤镜区域截断（蓝缝）。
    #      模糊由 CSS 链在 url() 之前施加。
    head = (
        f'<svg xmlns="http://www.w3.org/2000/svg">'
        f'<filter id="{fid}" x="0" y="0" width="100%" height="100%" '
        f'color-interpolation-filters="sRGB">'
        f'<feImage href="{map_uri}" x="0" y="0" width="100%" height="100%" '
        f'preserveAspectRatio="none" result="map"/>'
    )
    if chroma > 0:
        c = chroma
        body = (
            f'<feDisplacementMap in="SourceGraphic" in2="map" scale="{scale * (1 + c):.4f}" '
            f'xChannelSelector="R" yChannelSelector="G" result="dR"/>'
            f'<feDisplacementMap in="SourceGraphic" in2="map" scale="{scale:.4f}" '
            f'xChannelSelector="R" yChannelSelector="G" result="dG"/>'
            f'<feDisplacementMap in="SourceGraphic" in2="map" scale="{scale * (1 - c):.4f}" '
            f'xChannelSelector="R" yChannelSelector="G" result="dB"/>'
            '<feColorMatrix in="dR" type="matrix" '
            'values="1 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0" result="cR"/>'
            '<feColorMatrix in="dG" type="matrix" '
            'values="0 0 0 0 0  0 1 0 0 0  0 0 0 0 0  0 0 0 1 0" result="cG"/>'
            '<feColorMatrix in="dB" type="matrix" '
            'values="0 0 0 0 0  0 0 0 0 0  0 0 1 0 0  0 0 0 1 0" result="cB"/>'
            '<feBlend in="cR" in2="cG" mode="screen" result="rg"/>'
            '<feBlend in="rg" in2="cB" mode="screen" result="rgb"/>'
        )
    else:
        body = (
            f'<feDisplacementMap in="SourceGraphic" in2="map" scale="{scale:.4f}" '
            f'xChannelSelector="R" yChannelSelector="G" result="rgb"/>'
        )
    svg = head + body + "</filter></svg>"
    return f'data:image/svg+xml,{_uri_escape(svg)}#{fid}'


# ---------------------------------------------------------------------------
# CSS 变量块
# ---------------------------------------------------------------------------


def build_values(chroma: float = 0.06) -> list[dict]:
    out = []
    for tier in TIERS:
        max_disp = tier["bevel"] * tier["edge"]
        scale = round(2.0 * max_disp * 1.06, 1)
        uri = filter_uri(tier, chroma)
        css_value = f'blur({tier["blur"]:g}px) url("{uri}") saturate({tier["saturate"]:g})'
        out.append({
            "tier": tier["name"],
            "design_px": [tier["map_w"], tier["map_h"]],
            "map_px": [int(round(tier["map_w"] * tier["map_scale"])), int(round(tier["map_h"] * tier["map_scale"]))],
            "radius": tier["radius"], "bevel": tier["bevel"], "max_disp_px": max_disp,
            "scale": scale, "blur_px": tier["blur"], "saturate": tier["saturate"],
            "chroma": chroma, "note": tier["note"],
            "map_uri": png_data_uri(build_map_rgb(MapSpec(
                width=tier["map_w"], height=tier["map_h"], radius=tier["radius"],
                bevel=tier["bevel"], edge=tier["edge"], exponent=tier["exponent"],
                scale=scale, pixel_scale=tier["map_scale"], ss=tier["ss"],
            ))),
            "filter_uri": uri,
            "css_value": css_value,
        })
    return out


def render_block(values: list[dict], chroma: float, indent: str = "  ") -> str:
    lines = [f"{indent}/* @refraction:start */"]
    lines.append(
        f"{indent}/* 以下参数由 tools/build-refraction.py 生成（chroma {chroma * 100:g}%），请勿手改 base64；"
    )
    lines.append(
        f"{indent}   修改 TIERS 后重新运行脚本即可。--lg-blur-* 为玻璃表面的 backdrop-filter 基底，"
    )
    lines.append(
        f"{indent}   --lg-refract-* 为卡片 ::before 极光副本的 filter 值（blur() 在 url() 之前，滤镜内无 feGaussianBlur）。 */"
    )
    for v in values:
        lines.append(
            f"{indent}/* {v['tier']}: 设计 {v['design_px'][0]}×{v['design_px'][1]} → 贴图 {v['map_px'][0]}×{v['map_px'][1]}，"
            f"r{v['radius']:g}，bevel {v['bevel']:g}，blur {v['blur_px']:g}px，"
            f"max-disp {v['max_disp_px']:.1f}px，chroma {v['chroma'] * 100:g}% — {v['note']} */"
        )
        lines.append(f"{indent}--lg-blur-{v['tier']}: blur({v['blur_px']:g}px) saturate({v['saturate']:g});")
        lines.append(f"{indent}--lg-refract-{v['tier']}: {v['css_value']};")
    lines.append(f"{indent}/* @refraction:end */")
    return "\n".join(lines)


BLOCK_RE = re.compile(
    r"^(?P<indent>[ \t]*)/\* @refraction:start \*/.*?^[ \t]*/\* @refraction:end \*/",
    re.MULTILINE | re.DOTALL,
)


def inject(theme_path: Path, block: str) -> bool:
    css = theme_path.read_text(encoding="utf-8")
    m = BLOCK_RE.search(css)
    if not m:
        raise SystemExit(
            f"在 {theme_path} 中找不到 @refraction:start / @refraction:end 标记。\n"
            "请确认主题文件包含这两行注释（位于 :root 内）。"
        )
    new_css = css[:m.start()] + block + css[m.end():]
    if new_css == css:
        return False
    theme_path.write_text(new_css, encoding="utf-8")
    return True


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def main(argv: Optional[list[str]] = None) -> int:
    ap = argparse.ArgumentParser(
        description="生成并注入 Liquid Glass 边缘折射滤镜（CSS data URI）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__.split("用法（在仓库根目录运行）")[-1].split("```")[0] if __doc__ else None,
    )
    ap.add_argument("--theme", default=str(DEFAULT_THEME), help="要写入/校验的 theme.css 路径（默认仓库根 theme.css）")
    ap.add_argument("--check", action="store_true", help="只校验 theme.css 中的生成块是否与当前参数一致，不写入")
    ap.add_argument("--print", dest="print_only", action="store_true", help="只打印变量块，不写入文件")
    ap.add_argument("--nochroma", action="store_true", help="关闭色散（chroma = 0，体积约省 4 KB）")
    ap.add_argument("--chroma", type=float, default=None, help="色散比例（默认 0.06；建议 0.04~0.07，不要超过 0.08）")
    ap.add_argument("--out-dir", default=None, help="另存 PNG 贴图与 report.json 的目录")
    args = ap.parse_args(argv)

    if args.nochroma and args.chroma is not None:
        ap.error("--nochroma 与 --chroma 不能同时使用")
    chroma = 0.0 if args.nochroma else (0.06 if args.chroma is None else args.chroma)
    if not 0.0 <= chroma <= 0.12:
        ap.error("--chroma 建议在 0~0.08 之间（超过 0.12 会明显失真）")

    values = build_values(chroma)
    theme_path = Path(args.theme)
    block = render_block(values, chroma)

    if args.print_only:
        print(block)
        return 0

    if args.check:
        if not theme_path.exists():
            print(f"✗ 找不到 {theme_path}", file=sys.stderr)
            return 1
        css = theme_path.read_text(encoding="utf-8")
        m = BLOCK_RE.search(css)
        if not m:
            print(f"✗ {theme_path} 缺少 @refraction 标记", file=sys.stderr)
            return 1
        if m.group(0) == block:
            print(f"✓ {theme_path} 的折射变量块与生成结果一致（{len(values)} 档，chroma {chroma * 100:g}%）")
            return 0
        print(
            f"✗ {theme_path} 的折射变量块与当前 TIERS 不一致；运行 python3 tools/build-refraction.py 重新生成。",
            file=sys.stderr,
        )
        return 1

    if not theme_path.exists():
        print(f"✗ 找不到 {theme_path}", file=sys.stderr)
        return 1
    changed = inject(theme_path, block)
    total = sum(len(v["css_value"]) for v in values)
    maps = sum(len(v["map_uri"]) for v in values)
    print(
        f"{'✓ 已更新' if changed else '• 无需改动'} {theme_path}：{len(values)} 档，"
        f"chroma {chroma * 100:g}%，CSS 值合计 {total} B（PNG 贴图 {maps} B）"
    )
    for v in values:
        print(
            f"  {v['tier']:8s} {v['design_px'][0]:>4d}×{v['design_px'][1]:<3d} → "
            f"{v['map_px'][0]:>3d}×{v['map_px'][1]:<3d}  blur {v['blur_px']:g}px  "
            f"max-disp {v['max_disp_px']:.1f}px  r{v['radius']:g}"
        )

    if args.out_dir:
        out = Path(args.out_dir)
        out.mkdir(parents=True, exist_ok=True)
        maps_dir = out / "maps"
        maps_dir.mkdir(exist_ok=True)
        for v in values:
            payload = base64.b64decode(v["map_uri"].split(",", 1)[1])
            (maps_dir / f"{v['tier']}.png").write_bytes(payload)
        report = {
            "generator": "tools/build-refraction.py",
            "chroma": chroma,
            "tiers": [
                {k: v[k] for k in (
                    "tier", "design_px", "map_px", "radius", "bevel", "max_disp_px",
                    "scale", "blur_px", "saturate", "chroma", "note",
                )}
                for v in values
            ],
            "totals": {
                "tiers": len(values),
                "css_values_bytes": total,
                "map_b64_bytes": maps,
                "filter_uri_bytes": sum(len(v["filter_uri"]) for v in values),
            },
        }
        (out / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"  贴图与报告已写入 {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
