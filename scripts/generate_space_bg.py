"""背景の宇宙柄（星空・星座）SVGを生成する一度きりのツール。

- space-stars-{dark,light}.svg … 敷き詰めて使う星空のタイル（継ぎ目が出ないよう端から離して配置）
- constellation-{dark,light}.svg … 画面右上の角に固定表示する星座（ノードと線）
  アプリアイコンの「ネットワーク」モチーフを、夜空の星座として表現したもの。

出力先: templates/assets/。build_site.py が docs/assets/ にコピーして使う。
再生成したい場合は: python scripts/generate_space_bg.py
"""
import math
import random

OUT_DIR = "templates/assets"

THEMES = {
    "dark": {"star": "#ffffff", "glow": "#7cc4ff", "line": "#8fc3ff", "node": "#e8f4ff",
             "star_opacity": 1.0, "line_opacity": 0.45},
    "light": {"star": "#1e3a6e", "glow": "#3b82f6", "line": "#2563eb", "node": "#1d4ed8",
              "star_opacity": 0.45, "line_opacity": 0.35},
}


def stars_svg(theme: dict, rng: random.Random) -> str:
    size = 640
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}">']
    for _ in range(190):
        x, y = rng.uniform(4, size - 4), rng.uniform(4, size - 4)
        r = rng.choice([0.5, 0.6, 0.7, 0.8, 0.9, 1.1, 1.3])
        op = round(rng.uniform(0.25, 0.95) * theme["star_opacity"], 2)
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{theme["star"]}" opacity="{op}"/>')
    # ひときわ明るい星（にじみつき）
    for _ in range(7):
        x, y = rng.uniform(12, size - 12), rng.uniform(12, size - 12)
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{theme["glow"]}" opacity="{0.18 * theme["star_opacity"]:.2f}"/>')
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.5" fill="{theme["star"]}" opacity="{theme["star_opacity"]}"/>')
    parts.append("</svg>")
    return "\n".join(parts)


def constellation_svg(theme: dict, rng: random.Random) -> str:
    w, h = 900, 640
    # 右上に寄せて星を配置（左下ほどまばらにする）
    nodes = []
    while len(nodes) < 16:
        x, y = rng.uniform(260, w - 20), rng.uniform(20, h - 140)
        # 左下ほど置かれにくくする
        if rng.random() > (x - 200) / (w - 200) * (1 - y / h) + 0.15:
            continue
        if all(math.dist((x, y), n) > 70 for n in nodes):
            nodes.append((x, y))
    # 最小全域木で線をつなぎ、少しだけ追加の線を足して星座らしくする
    edges, used = [], {0}
    while len(used) < len(nodes):
        best = min(((i, j) for i in used for j in range(len(nodes)) if j not in used),
                   key=lambda e: math.dist(nodes[e[0]], nodes[e[1]]))
        edges.append(best)
        used.add(best[1])
    for _ in range(4):
        i, j = rng.sample(range(len(nodes)), 2)
        if math.dist(nodes[i], nodes[j]) < 220 and (i, j) not in edges and (j, i) not in edges:
            edges.append((i, j))

    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
             '<defs><radialGradient id="g"><stop offset="0" stop-color="' + theme["glow"] +
             '" stop-opacity="0.7"/><stop offset="1" stop-color="' + theme["glow"] + '" stop-opacity="0"/></radialGradient></defs>']
    for i, j in edges:
        (x1, y1), (x2, y2) = nodes[i], nodes[j]
        parts.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{theme["line"]}" '
                     f'stroke-width="1" opacity="{theme["line_opacity"]}"/>')
    for x, y in nodes:
        big = rng.random() < 0.35
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{16 if big else 10}" fill="url(#g)"/>')
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{3.2 if big else 2.2}" fill="{theme["node"]}"/>')
    parts.append("</svg>")
    return "\n".join(parts)


def main() -> None:
    for name, theme in THEMES.items():
        with open(f"{OUT_DIR}/space-stars-{name}.svg", "w", encoding="utf-8") as f:
            f.write(stars_svg(theme, random.Random(42)))
        with open(f"{OUT_DIR}/constellation-{name}.svg", "w", encoding="utf-8") as f:
            f.write(constellation_svg(theme, random.Random(7)))
    print("生成しました:", OUT_DIR)


if __name__ == "__main__":
    main()
