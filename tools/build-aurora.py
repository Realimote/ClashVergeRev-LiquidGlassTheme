#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-MITNC-1.0
"""build-aurora.py — 把 tools/aurora.svg 内联进 theme.css 的 --lg-wallpaper。

内置极光壁纸既要作为页面背景，又要被玻璃表面以 fixed 副本复制（用于边缘折射），
因此必须是**单个自包含图片**。本脚本读取 tools/aurora.svg，base64 编码后写入
theme.css 的 `/* @aurora:start */ … /* @aurora:end */` 标记之间。

用法：
  python3 tools/build-aurora.py             # 重新生成并写回 theme.css
  python3 tools/build-aurora.py --check     # 校验 theme.css 是否与 aurora.svg 一致
  python3 tools/build-aurora.py --print     # 只打印变量块
  python3 tools/build-aurora.py --theme PATH
  python3 tools/build-aurora.py --out PATH  # 另存独立 SVG（给设计工具查看）

换成自己的背景：直接改 theme.css 的 --lg-wallpaper 为 url("...") 即可；
改内置极光请编辑 tools/aurora.svg 后重新运行本脚本。
依赖：仅 Python 标准库。
"""
from __future__ import annotations

import argparse
import base64
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent
DEFAULT_THEME = REPO_ROOT / "theme.css"
DEFAULT_SVG = HERE / "aurora.svg"

BLOCK_RE = re.compile(
    r"^(?P<indent>[ \t]*)/\* @aurora:start \*/.*?^[ \t]*/\* @aurora:end \*/",
    re.MULTILINE | re.DOTALL,
)


def render_block(svg_bytes: bytes, indent: str = "  ") -> str:
    b64 = base64.b64encode(svg_bytes).decode("ascii")
    lines = [
        f"{indent}/* @aurora:start */",
        f"{indent}/* 内置极光壁纸（原创 SVG，MITNC-1.0）；由 tools/build-aurora.py 从 tools/aurora.svg 生成。",
        f"{indent}   必须是单张图片：页面背景与卡片折射副本共用它，靠 background-attachment: fixed 对齐。",
        f"{indent}   换自己的壁纸：直接把 --lg-wallpaper 改成 url(\"https://...\") 或本地 asset.localhost 地址即可。 */",
        f'{indent}--lg-wallpaper: url("data:image/svg+xml;base64,{b64}");',
        f"{indent}/* @aurora:end */",
    ]
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="把 tools/aurora.svg 内联进 theme.css（--lg-wallpaper）")
    ap.add_argument("--theme", default=str(DEFAULT_THEME), help="theme.css 路径")
    ap.add_argument("--svg", default=str(DEFAULT_SVG), help="极光 SVG 源文件")
    ap.add_argument("--check", action="store_true", help="只校验是否一致")
    ap.add_argument("--print", dest="print_only", action="store_true", help="只打印变量块")
    ap.add_argument("--out", default=None, help="另存一份独立 SVG")
    args = ap.parse_args(argv)

    svg_path = Path(args.svg)
    if not svg_path.exists():
        print(f"✗ 找不到 {svg_path}", file=sys.stderr)
        return 1
    svg_bytes = svg_path.read_bytes()
    block = render_block(svg_bytes)

    if args.out:
        Path(args.out).write_bytes(svg_bytes)
        print(f"✓ SVG 已另存到 {args.out}（{len(svg_bytes)} B）")
    if args.print_only:
        print(block)
        return 0

    theme_path = Path(args.theme)
    if not theme_path.exists():
        print(f"✗ 找不到 {theme_path}", file=sys.stderr)
        return 1
    css = theme_path.read_text(encoding="utf-8")
    m = BLOCK_RE.search(css)
    if not m:
        print(f"✗ {theme_path} 中找不到 @aurora:start / @aurora:end 标记", file=sys.stderr)
        return 1
    if args.check:
        if m.group(0) == block:
            print(f"✓ {theme_path} 的 --lg-wallpaper 与 {svg_path.name} 一致（内联 {len(block)} B）")
            return 0
        print("✗ 不一致；运行 python3 tools/build-aurora.py 重新生成。", file=sys.stderr)
        return 1
    new_css = css[:m.start()] + block + css[m.end():]
    changed = new_css != css
    if changed:
        theme_path.write_text(new_css, encoding="utf-8")
    print(f"{'✓ 已更新' if changed else '• 无需改动'} {theme_path}：内联 --lg-wallpaper = {len(block)} B（SVG {len(svg_bytes)} B）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
