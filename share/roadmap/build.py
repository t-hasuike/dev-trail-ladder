"""roadmap.json から、roadmap.svg（全体の図）と roadmap.md（図と表）を作る。

使い方: python3 share/roadmap/build.py
"""
import json
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).parent
data = json.loads((HERE / "roadmap.json").read_text(encoding="utf-8"))

W = 1100
CX = W // 2
PHASE_W, PHASE_H = 380, 52
SCENE_W, SCENE_H = 264, 48
LEAF_W, LEAF_H = 250, 30
LEAF_GAP = 60
LEFT_X = CX - SCENE_W // 2 - LEAF_GAP - LEAF_W
RIGHT_X = CX + SCENE_W // 2 + LEAF_GAP
BOX_X, BOX_W = LEFT_X - 20, (RIGHT_X + LEAF_W + 20) - (LEFT_X - 20)
FONT = "'Hiragino Sans','Noto Sans JP','Noto Sans CJK JP','Yu Gothic',Meiryo,sans-serif"

BLUE, BLUE_DARK = "#2563eb", "#1d4ed8"
YELLOW, INK = "#fde047", "#111827"
LEAF_FILL, LEAF_EDGE, DOT = "#f3f4f6", "#9ca3af", "#6b7280"
BOX_FILL, BOX_EDGE = "#eff6ff", "#93c5fd"

back, lines, boxes = [], [], []
flip = [0]


def text(x, y, s, size, weight="400", fill=INK, anchor="middle"):
    return (f'<text x="{x}" y="{y}" dy=".35em" text-anchor="{anchor}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}">{escape(s)}</text>')


def split_methods(methods):
    n = len(methods)
    flip[0] ^= 1
    if n == 4:
        return methods[:2], methods[2:]
    if n == 3:
        return (methods[:2], methods[2:]) if flip[0] else (methods[:1], methods[1:])
    return methods[:1], methods[1:]


def scene(name, methods, top):
    cy = top + SCENE_H // 2
    left, right = split_methods(methods)
    for group, x, from_x, to_x in ((left, LEFT_X, CX - SCENE_W // 2, LEFT_X + LEAF_W),
                                   (right, RIGHT_X, CX + SCENE_W // 2, RIGHT_X)):
        tops = [cy - LEAF_H - 4, cy + 4] if len(group) == 2 else [cy - LEAF_H // 2]
        for label, t in zip(group, tops):
            lines.append(f'<line x1="{from_x}" y1="{cy}" x2="{to_x}" y2="{t + LEAF_H // 2}" '
                         f'stroke="{DOT}" stroke-width="1.5" stroke-dasharray="2 5" stroke-linecap="round"/>')
            boxes.append(f'<rect x="{x}" y="{t}" width="{LEAF_W}" height="{LEAF_H}" rx="6" '
                         f'fill="{LEAF_FILL}" stroke="{LEAF_EDGE}"/>')
            boxes.append(text(x + LEAF_W // 2, t + LEAF_H // 2, label, 12.5))
    boxes.append(f'<rect x="{CX - SCENE_W // 2}" y="{top}" width="{SCENE_W}" height="{SCENE_H}" rx="8" '
                 f'fill="{YELLOW}" stroke="{INK}" stroke-width="1.5"/>')
    boxes.append(text(CX, cy, name, 15, "700"))
    return top, top + SCENE_H


def spine(y1, y2, arrow=True, dashed=False):
    dash = ' stroke-dasharray="6 8"' if dashed else ""
    end = y2 - 9 if arrow else y2
    lines.append(f'<line x1="{CX}" y1="{y1}" x2="{CX}" y2="{end}" stroke="{BLUE}" stroke-width="4"{dash}/>')
    if arrow:
        lines.append(f'<path d="M{CX - 9} {y2 - 13} L{CX} {y2 - 1} L{CX + 9} {y2 - 13} Z" fill="{BLUE}"/>')


y = 150
prev_bottom = None
for phase in data["phases"]:
    label = f'局面 {phase["number"]}: {phase["name"]}' + ("（1〜6 と並行）" if phase["alongside"] else "")
    if prev_bottom is not None:
        spine(prev_bottom, y, arrow=not phase["alongside"], dashed=phase["alongside"])
    boxes.append(f'<rect x="{CX - PHASE_W // 2}" y="{y}" width="{PHASE_W}" height="{PHASE_H}" rx="10" fill="{BLUE_DARK}"/>')
    boxes.append(text(CX, y + PHASE_H // 2, label, 17, "700", "#ffffff"))
    prev_bottom = y + PHASE_H
    y = prev_bottom
    for step in phase["steps"]:
        if "parallel" in step:
            box_top = y + 34
            first_top = box_top + 44
            t = first_top
            inner_prev = None
            for item in step["parallel"]:
                top, bottom = scene(item["scene"], item["methods"], t)
                if inner_prev is None:
                    spine(prev_bottom, top)
                else:
                    spine(inner_prev, top, arrow=False)
                inner_prev = bottom
                t += 96
            box_bottom = inner_prev + 30
            back.append(f'<rect x="{BOX_X}" y="{box_top}" width="{BOX_W}" height="{box_bottom - box_top}" rx="12" '
                        f'fill="{BOX_FILL}" stroke="{BOX_EDGE}" stroke-width="1.5" stroke-dasharray="7 6"/>')
            back.append(text(BOX_X + 16, box_top + 18, "同時並行（どれからでもよい）", 12.5, "700", BLUE_DARK, "start"))
            prev_bottom = inner_prev
            y = box_bottom
        else:
            top, bottom = scene(step["scene"], step["methods"], y + 48)
            spine(prev_bottom, top)
            prev_bottom = bottom
            y = bottom
    y += 64

H = y
legend_y = 104
legend = [
    f'<rect x="60" y="{legend_y - 11}" width="34" height="22" rx="5" fill="{BLUE_DARK}"/>',
    text(102, legend_y, "局面", 12.5, anchor="start"),
    f'<rect x="160" y="{legend_y - 11}" width="34" height="22" rx="5" fill="{YELLOW}" stroke="{INK}" stroke-width="1.5"/>',
    text(202, legend_y, "場面", 12.5, anchor="start"),
    f'<rect x="260" y="{legend_y - 11}" width="34" height="22" rx="5" fill="{LEAF_FILL}" stroke="{LEAF_EDGE}"/>',
    text(302, legend_y, "手法と指標", 12.5, anchor="start"),
    f'<path d="M{423 - 7} {legend_y - 2} L423 {legend_y + 9} L{423 + 7} {legend_y - 2} Z" fill="{BLUE}"/>',
    f'<line x1="423" y1="{legend_y - 11}" x2="423" y2="{legend_y}" stroke="{BLUE}" stroke-width="4"/>',
    text(440, legend_y, "矢印の順に進む", 12.5, anchor="start"),
    f'<rect x="570" y="{legend_y - 11}" width="34" height="22" rx="5" fill="{BOX_FILL}" stroke="{BOX_EDGE}" stroke-width="1.5" stroke-dasharray="5 4"/>',
    text(612, legend_y, "枠の中は、どれからでもよい", 12.5, anchor="start"),
]
svg = "\n".join([
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{FONT}">',
    f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
    text(60, 44, data["title"], 22, "700", anchor="start"),
    text(60, 74, "1 つの案件の中で使う順に、上から下へ並べている。学ぶ順ではない。", 13, anchor="start"),
    *legend, *back, *lines, *boxes, "</svg>", "",
])
(HERE / "roadmap.svg").write_text(svg, encoding="utf-8")

md = [f'# {data["title"]}', "",
      "事業と技術をつなぐ役に要るスキルを、1 つの案件の中で使う順に並べたもの。7 つの局面があり、局面の中に場面、場面ごとに手法と指標がある。", "",
      "![ロードマップの全体図](roadmap.svg)", "",
      "## 読み方", "",
      "- **青が局面、黄色が場面、灰色がその場面で使う手法と指標。**",
      "- **矢印**: その順に進む。",
      "- **「同時並行」の枠**: 中の場面は、どれからでもよい。",
      "- **並びは「使う順」**: 学ぶ順ではない。学ぶのは、手薄なところからでよい。",
      "- **局面 7 は、局面 1〜6 と並行して進める。**", ""]
for phase in data["phases"]:
    md += [f'## 局面 {phase["number"]}: {phase["name"]}' + ("（1〜6 と並行）" if phase["alongside"] else ""), ""]
    order = []
    rows = []
    for step in phase["steps"]:
        items = step.get("parallel") or [step]
        order.append(" ∥ ".join(i["scene"] for i in items))
        rows += [f'| {i["scene"]} | {"／".join(i["methods"])} |' for i in items]
    md += ["並び: " + " → ".join(order), "", "| 場面 | 手法と指標 |", "| :-- | :-- |", *rows, ""]
md += ["## 出どころ", "",
       "| 部分 | 出どころ |", "| :-- | :-- |",
       "| 局面、場面、順番と同時並行の区分 | 一般的な整理。特定の出典は無い |",
       "| 手法と指標 | それぞれ実在する既存の手法。どれを選び、どの場面に置くかはこの文書の判断で、原典の定義との照合はしていない |",
       "| 図の形 | [roadmap.sh](https://roadmap.sh/) のロードマップを参考にした。借りたのは形だけ |", "",
       "## 作り方", "",
       "図とこの文書は、`roadmap.json` から `build.py` で作っている。中身を変えるときは `roadmap.json` を直し、`python3 share/roadmap/build.py` を実行する。", "",
       "## 未作成", "",
       "- 場面ごとの手引き（押さえるポイント、具体的に何をするか）。",
       "- 場面ごとの「AI に任せること」「人が握ること」。", ""]
(HERE / "roadmap.md").write_text("\n".join(md), encoding="utf-8")
print(f"roadmap.svg {W}x{H}")
