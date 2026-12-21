#!/usr/bin/env python3
"""tikurin.dev のOGP画像とアイコンを生成する。

依存ライブラリなし。Python 3 標準ライブラリだけで PNG を書き出す。

使い方:
    python3 scripts/generate-og.py            # public/assets/ に画像を出力
    python3 scripts/generate-og.py --preview  # ASCIIプレビューも表示
"""

import argparse
import os
import struct
import zlib

# --- 5x7 ピクセルフォント (描画に必要な文字のみ) ---
# "." が消灯、"#" が点灯。各行5文字、1文字7行。

GLYPHS = {
    " ": [
        ".....",
        ".....",
        ".....",
        ".....",
        ".....",
        ".....",
        ".....",
    ],
    "$": [
        ".###.",
        "#.#..",
        "#.#..",
        ".###.",
        "..#.#",
        "..#.#",
        ".###.",
    ],
    "c": [
        ".....",
        ".###.",
        "#....",
        "#....",
        "#....",
        "#....",
        ".###.",
    ],
    "a": [
        ".....",
        ".##..",
        "#..#.",
        "#..#.",
        "#####",
        "#..#.",
        "#..#.",
    ],
    "t": [
        ".###.",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
        ".##..",
    ],
    "i": [
        "..#..",
        ".....",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
    ],
    "k": [
        "#....",
        "#....",
        "#..#.",
        "#.#..",
        "##...",
        "#.#..",
        "#..#.",
    ],
    "u": [
        ".....",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        ".###.",
    ],
    "r": [
        ".....",
        ".###.",
        "#..#.",
        "#....",
        "#....",
        "#....",
        "#....",
    ],
    "n": [
        ".....",
        ".##..",
        "#.#..",
        "#..#.",
        "#..#.",
        "#..#.",
        "#..#.",
    ],
    "o": [
        ".....",
        ".###.",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        ".###.",
    ],
    "d": [
        "....#",
        "....#",
        "...##",
        "..#.#",
        ".#..#",
        ".#..#",
        "...##",
    ],
    "e": [
        ".....",
        ".###.",
        "#...#",
        "#####",
        "#....",
        "#...#",
        ".###.",
    ],
    "v": [
        ".....",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        ".#.#.",
        "..#..",
    ],
    "m": [
        ".....",
        "##.##",
        "#.#.#",
        "#.#.#",
        "#.#.#",
        "#.#.#",
        "#.#.#",
    ],
    ".": [
        ".....",
        ".....",
        ".....",
        ".....",
        ".....",
        ".##..",
        ".##..",
    ],
}

# --- 色 (現行サイトの端末配色を踏襲) ---

C_BG_TOP = (0x41, 0x15, 0x3A)   # ページ背景の明るい端
C_BG_BOTTOM = (0x1F, 0x01, 0x13)  # ページ背景の暗い端
C_TERM = (0x30, 0x0A, 0x24)     # 端末ウィンドウ (GNOME Terminal 紫)
C_TERM_EDGE = (0x53, 0x30, 0x48)  # ウィンドウの縁
C_TITLE_TOP = (0x3F, 0x3F, 0x3F)  # タイトルバーの明
C_TITLE_BOTTOM = (0x2D, 0x2D, 0x2D)  # タイトルバーの暗
C_TITLE_LINE = (0x18, 0x18, 0x18)  # タイトルバーの下線
C_DOT = (0x55, 0x55, 0x55)
C_DOT_CLOSE = (0xE9, 0x54, 0x20)  # Ubuntuオレンジ
C_SHADOW = (0x18, 0x01, 0x0E)
C_GREEN = (0x8A, 0xE2, 0x34)     # プロンプトの緑
C_WHITE = (0xEE, 0xEE, 0xEC)     # 本文の白
C_DIM = (0x9C, 0x8F, 0x9B)       # 控えめの行
C_ORANGE = (0xFC, 0xAF, 0x3E)   # カーソルのオレンジ


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


class Canvas:
    def __init__(self, w, h, bg_top, bg_bottom):
        self.w = w
        self.h = h
        self.px = []
        for y in range(h):
            row = [lerp(bg_top, bg_bottom, y / (h - 1))] * w
            self.px.append(list(row))

    def put(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.put(xx, yy, c)

    def _inside_rounded(self, x, y, rx, ry, rw, rh, r):
        if x < rx or x >= rx + rw or y < ry or y >= ry + rh:
            return False
        r = min(r, rw // 2, rh // 2)
        if r <= 0:
            return True
        # 四隅の角丸判定
        corners = [
            (rx + r, ry + r),
            (rx + rw - 1 - r, ry + r),
            (rx + r, ry + rh - 1 - r),
            (rx + rw - 1 - r, ry + rh - 1 - r),
        ]
        cx = x
        cy = y
        for ccx, ccy in corners:
            in_corner_x = (x < ccx if ccx == rx + r else x > ccx)
            in_corner_y = (y < ccy if ccy == ry + r else y > ccy)
            if in_corner_x and in_corner_y:
                dx = x - ccx
                dy = y - ccy
                if dx * dx + dy * dy > r * r:
                    return False
        return True

    def round_rect(self, x, y, w, h, r, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                if self._inside_rounded(xx, yy, x, y, w, h, r):
                    self.put(xx, yy, c)

    def round_rect_border(self, x, y, w, h, r, c, t=2):
        for yy in range(y - t, y + h + t):
            for xx in range(x - t, x + w + t):
                outer = self._inside_rounded(xx, yy, x, y, w, h, r)
                inner = self._inside_rounded(
                    xx, yy, x + t, y + t, w - 2 * t, h - 2 * t, max(r - t, 0)
                )
                if outer and not inner:
                    self.put(xx, yy, c)

    def vgrad_rect(self, x, y, w, h, c_top, c_bottom):
        for i, yy in enumerate(range(y, y + h)):
            c = lerp(c_top, c_bottom, i / max(h - 1, 1))
            for xx in range(x, x + w):
                self.put(xx, yy, c)

    def round_vgrad_rect(self, x, y, w, h, r, c_top, c_bottom):
        for i, yy in enumerate(range(y, y + h)):
            c = lerp(c_top, c_bottom, i / max(h - 1, 1))
            for xx in range(x, x + w):
                if self._inside_rounded(xx, yy, x, y, w, h, r):
                    self.put(xx, yy, c)

    def circle(self, cx, cy, rad, c):
        for yy in range(cy - rad, cy + rad + 1):
            for xx in range(cx - rad, cx + rad + 1):
                dx = xx - cx
                dy = yy - cy
                if dx * dx + dy * dy <= rad * rad:
                    self.put(xx, yy, c)

    def text(self, x, y, s, scale, c):
        """文字列を描画。1文字 5x7、送り幅 6px (scale倍)。描いた右端の次のxを返す。"""
        cx = x
        for ch in s:
            g = GLYPHS.get(ch)
            if g is None:
                g = GLYPHS[" "]
            for ry, row in enumerate(g):
                for rx, col in enumerate(row):
                    if col == "#":
                        self.rect(cx + rx * scale, y + ry * scale, scale, scale, c)
            cx += 6 * scale
        return cx

    def text_width(self, s, scale):
        if not s:
            return 0
        return len(s) * 6 * scale - scale

    def preview(self, step=8):
        """縮小ASCIIプレビューを文字列で返す。"""
        marks = " .:-=+*#%@"
        out = []
        for y in range(0, self.h, step):
            line = []
            for x in range(0, self.w, step):
                r = g = b = 0
                n = 0
                for yy in range(y, min(y + step, self.h)):
                    for xx in range(x, min(x + step, self.w)):
                        c = self.px[yy][xx]
                        r += c[0]
                        g += c[1]
                        b += c[2]
                        n += 1
                lum = (0.299 * r + 0.587 * g + 0.114 * b) / n / 255
                line.append(marks[min(int(lum * len(marks)), len(marks) - 1)])
            out.append("".join(line))
        return "\n".join(out)

    def to_png_bytes(self):
        raw = b""
        for y in range(self.h):
            raw += b"\x00"
            for x in range(self.w):
                raw += bytes(self.px[y][x])
        return encode_png(self.w, self.h, raw)


def encode_png(w, h, raw_rgb):
    def chunk(ctype, data):
        c = ctype + data
        return (
            struct.pack(">I", len(data))
            + c
            + struct.pack(">I", zlib.crc32(c) & 0xFFFFFFFF)
        )

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(raw_rgb, 9))
        + chunk(b"IEND", b"")
    )


def build_og(preview=False):
    W, H = 1200, 630
    cv = Canvas(W, H, C_BG_TOP, C_BG_BOTTOM)

    win_x, win_y, win_w, win_h = 120, 105, 960, 420
    radius = 20

    # 影 → ウィンドウ本体 → 縁
    cv.round_rect(win_x, win_y + 24, win_w, win_h, radius, C_SHADOW)
    cv.round_rect(win_x, win_y, win_w, win_h, radius, C_TERM)
    cv.round_rect_border(win_x, win_y, win_w, win_h, radius, C_TERM_EDGE, t=2)

    # タイトルバー (上だけ角丸)
    bar_h = 60
    for yy in range(win_y, win_y + bar_h):
        for xx in range(win_x, win_x + win_w):
            if cv._inside_rounded(xx, yy, win_x, win_y, win_w, win_h, radius):
                c = lerp(C_TITLE_TOP, C_TITLE_BOTTOM, (yy - win_y) / (bar_h - 1))
                cv.put(xx, yy, c)
    cv.rect(win_x, win_y + bar_h, win_w, 2, C_TITLE_LINE)

    # ウィンドウボタン (右: 閉じるだけオレンジ)
    dot_y = win_y + bar_h // 2
    dot_r = 9
    cv.circle(win_x + win_w - 44, dot_y, dot_r, C_DOT)
    cv.circle(win_x + win_w - 76, dot_y, dot_r, C_DOT)
    cv.circle(win_x + win_w - 108, dot_y, dot_r, C_DOT_CLOSE)

    # 中身
    pad_x = win_x + 68
    line1_y = win_y + bar_h + 58          # $ cat intro.md
    line2_y = line1_y + 35 + 42           # tikurin.dev (大)
    bars_y = line2_y + 77 + 30            # 打ちかけの行
    prompt_y = bars_y + 2 * 12 + 34       # $ ▊

    # 1行目: プロンプト
    x = cv.text(pad_x, line1_y, "$", 5, C_GREEN)
    cv.text(x + 5 * 6 * 1, line1_y, "cat intro.md", 5, C_WHITE)

    # 2行目: サイト名
    name = "tikurin.dev"
    x2 = cv.text(pad_x, line2_y, name, 11, C_WHITE)
    # 点滅カーソル風の白ブロック
    cv.rect(x2 + 18, line2_y + 26, 40, 50, C_WHITE)

    # 途中の行 (控えめのバー)
    cv.rect(pad_x, bars_y, 560, 12, C_DIM)
    cv.rect(pad_x, bars_y + 28, 480, 12, C_DIM)

    # 最後のプロンプト: $ ▊
    xp = cv.text(pad_x, prompt_y, "$", 5, C_GREEN)
    cv.rect(xp + 5 * 6 * 1 + 14, prompt_y + 3, 26, 30, C_ORANGE)

    if preview:
        print(cv.preview(step=8))
    return cv.to_png_bytes()


def build_touch_icon(preview=False):
    S = 180
    cv = Canvas(S, S, C_TERM, C_TERM)
    # 下線 "_" を大きく
    cv.round_rect(42, 112, 96, 22, 4, C_GREEN)
    if preview:
        print(cv.preview(step=2))
    return cv.to_png_bytes()


def glyph_preview():
    chars = "cat intro.md$ tikurin.dev"
    seen = []
    for ch in chars:
        if ch not in seen:
            seen.append(ch)
    for ch in seen:
        g = GLYPHS.get(ch)
        if g is None:
            print(f"[{ch!r}] なし")
            continue
        print(f"-- {ch} --")
        for row in g:
            print(row.replace(".", " ").replace("#", "#"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", action="store_true", help="ASCIIプレビューを表示")
    ap.add_argument("--glyphs", action="store_true", help="フォントグリフを表示")
    ap.add_argument("--outdir", default="public/assets", help="出力ディレクトリ")
    args = ap.parse_args()

    if args.glyphs:
        glyph_preview()

    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.dirname(here)
    outdir = os.path.join(root, args.outdir)
    os.makedirs(outdir, exist_ok=True)

    og = build_og(preview=args.preview)
    with open(os.path.join(outdir, "og.png"), "wb") as f:
        f.write(og)

    icon = build_touch_icon(preview=args.preview)
    with open(os.path.join(outdir, "apple-touch-icon.png"), "wb") as f:
        f.write(icon)

    print(f"OK: {os.path.join(outdir, 'og.png')} ({len(og)} bytes)")
    print(f"OK: {os.path.join(outdir, 'apple-touch-icon.png')} ({len(icon)} bytes)")


if __name__ == "__main__":
    main()
