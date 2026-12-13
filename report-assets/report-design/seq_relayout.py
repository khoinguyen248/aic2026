"""Re-lay out UML sequence diagrams in the house draw.io style.

Reads an existing sequence .drawio (either the hand-made UML export with data-uml
attributes, or a drawio_lib lifeline diagram), extracts lifelines, messages, fragments
and refs in vertical order, and writes a clean re-layout: even row spacing, activation
bars recomputed, guards placed beside the fragment tab, no page title.

    python seq_relayout.py 05_sequence_hybrid [...]      -> diagrams/<name>_v2.drawio
"""
from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

from drawio_lib import EDGE, INK, STROKE, WHITE, Diagram, _attr

HERE = Path(__file__).resolve().parent
DIAG = HERE / "diagrams"


NAMES = {"07b_sequence_query_expansion": "queryExpansion"}

# ----------------------------------------------------------------------------- model
@dataclass
class Msg:
    y: float
    src: int
    dst: int
    label: str
    reply: bool


@dataclass
class Frag:
    kind: str
    y0: float
    y1: float
    guards: list = field(default_factory=list)   # (y, text)
    text: str = ""                                # ref body


@dataclass
class Seq:
    name: str
    lanes: list
    msgs: list
    frags: list
    notes: list                                   # (y, text) free annotations


def _clean(v: str) -> str:
    v = (v or "").replace("�", "")
    v = re.sub(r"<br\s*/?>", "\n", v)
    v = re.sub(r"<[^>]+>", "", v)
    return v.replace("&nbsp;", " ").strip()


def parse(path: Path) -> Seq:
    root = ET.parse(path).getroot()
    cells = {c.get("id"): c for c in root.iter("mxCell")}

    def geo(c):
        g = c.find("mxGeometry")
        if g is None:
            return 0.0, 0.0, 0.0, 0.0
        return tuple(float(g.get(k, 0) or 0) for k in ("x", "y", "width", "height"))

    def absxy(cid):
        x = y = 0.0
        while cid and cid in cells and cid not in ("0", "1"):
            c = cells[cid]
            gx, gy, _, _ = geo(c)
            if c.get("edge") != "1":
                x, y = x + gx, y + gy
            cid = c.get("parent")
        return x, y

    def style(c):
        return c.get("style") or ""

    lanes: list[tuple[float, str]] = []
    # format A: group with header + data-uml lifeline child
    for cid, c in cells.items():
        if c.get("data-uml") == "lifeline":
            group = c.get("parent")
            gx, gy = absxy(group)
            _, _, gw, _ = geo(cells[group])
            header = next((k for k in cells.values() if k.get("parent") == group and _clean(k.get("value"))), None)
            lanes.append((gx + gw / 2, _clean(header.get("value")) if header is not None else "?"))
    # format B: drawio_lib umlLifeline
    for c in cells.values():
        if "shape=umlLifeline" in style(c):
            x, y, w, h = geo(c)
            lanes.append((x + w / 2, _clean(c.get("value"))))
    lanes.sort()
    lane_x = [x for x, _ in lanes]

    def lane_of(x):
        return min(range(len(lane_x)), key=lambda i: abs(lane_x[i] - x))

    msgs: list[Msg] = []
    used_text: set[str] = set()
    for c in cells.values():
        if c.get("edge") != "1":
            continue
        st = style(c)
        g = c.find("mxGeometry")
        pts = {p.get("as"): (float(p.get("x") or 0), float(p.get("y") or 0)) for p in g.iter("mxPoint") if p.get("as")} if g is not None else {}
        if c.get("source") and c.get("target"):
            sx, sy = absxy(c.get("source"))
            tx, ty = absxy(c.get("target"))
        elif "sourcePoint" in pts and "targetPoint" in pts:
            (sx, sy), (tx, ty) = pts["sourcePoint"], pts["targetPoint"]
        else:
            continue
        if "endArrow=none" in st:
            continue  # lifelines and alt operand separators drawn as edges
        reply = c.get("data-uml") == "reply" or ("dashed=1" in st and "endArrow=open" in st)
        a, b = lane_of(sx), lane_of(tx)
        msgs.append(Msg(sy, a, b, _clean(c.get("value")), reply))

    frags: list[Frag] = []
    texts = []
    for cid, c in cells.items():
        st = style(c)
        if "shape=umlFrame" in st:
            x, y = absxy(cid)
            _, _, w, h = geo(c)
            kind = (c.get("data-uml") or "").replace("fragment:", "") or _clean(c.get("value")).split()[0]
            frags.append(Frag(kind, y, y + h))
            frags[-1].x0, frags[-1].x1 = x, x + w
            frags[-1].label = _clean(c.get("value"))
        elif c.get("vertex") == "1" and _clean(c.get("value")) and c.get("data-uml") is None:
            x, y = absxy(cid)
            _, _, w, h = geo(c)
            if any(k.get("data-uml") == "lifeline" for k in cells.values() if k.get("parent") == c.get("parent")):
                continue  # lifeline header
            if "shape=umlLifeline" in st:
                continue
            texts.append((x, y, w, h, _clean(c.get("value"))))
    sd = next((f for f in frags if f.kind == "sd"), None)
    name = sd.label.replace("sd", "", 1).strip() if sd else NAMES.get(path.stem, path.stem)
    frags = [f for f in frags if f.kind != "sd"]
    notes = []
    for x, y, w, h, t in texts:
        if y < 90 and h > 30 and w > 300:      # page title
            continue
        host = None
        for f in sorted(frags, key=lambda f: f.y1 - f.y0):
            if f.y0 - 2 <= y <= f.y1 and f.x0 - 2 <= x <= f.x1:
                host = f
                break
        if host and t.startswith("["):
            host.guards.append((y, t))
        elif host and host.kind == "ref":
            host.text = t
        elif t.startswith("[") and host is None:
            notes.append((y, t))
        else:
            notes.append((y, t))
    for f in frags:
        f.guards.sort()
    # self-call labels: attach a free note that sits just above/beside a self message
    for m in msgs:
        if m.src == m.dst and not m.label:
            near = min(notes, key=lambda n: abs(n[0] - m.y), default=None)
            if near and abs(near[0] - m.y) < 80:
                m.label = near[1]
                notes.remove(near)
    msgs.sort(key=lambda m: m.y)
    return Seq(name, [t for _, t in lanes], msgs, frags, notes)


# ----------------------------------------------------------------------------- layout
ROW = 52          # message row
SELF = 64
FRAG_TOP = 64     # tab + guard line
FRAG_BOT = 22
REF_H = 84
HEAD_H = 62
HEAD_Y = 74
MIN_SPAN = 1140   # lifeline span; keeps few-lane diagrams page-wide
LANE_W = 200


def text_w(t: str, size: int = 15) -> float:
    return max(len(line) for line in t.split("\n")) * size * 0.52


def render(seq: Seq, key: str) -> Diagram:
    n = len(seq.lanes)
    # lane spacing from the longest label between adjacent lanes
    gaps = [260.0] * (n - 1)
    for m in seq.msgs:
        if m.src != m.dst:
            a, b = sorted((m.src, m.dst))
            need = text_w(m.label) + 60
            per = need / (b - a)
            for i in range(a, b):
                gaps[i] = max(gaps[i], per)
    for m in seq.msgs:
        if m.src == m.dst and m.src < n - 1:
            gaps[m.src] = max(gaps[m.src], text_w(m.label) + 100)
    gaps = [max(g, LANE_W + 40) for g in gaps]
    # never narrower than MIN_SPAN: spread few lifelines across the page
    if n > 1 and sum(gaps) < MIN_SPAN:
        extra = (MIN_SPAN - sum(gaps)) / (n - 1)
        gaps = [g + extra for g in gaps]
    xs = [130.0]
    for g in gaps:
        xs.append(xs[-1] + g)

    # vertical event stream: (orig_y, priority, kind, obj)
    events = []
    for f in seq.frags:
        events.append((f.y0, 0, "open", f))
        events.append((f.y1, 2, "close", f))
        for gy, gt in f.guards[1:]:
            events.append((gy, 1, "else", (f, gt)))
    for m in seq.msgs:
        events.append((m.y, 1, "msg", m))
    for ny, nt in seq.notes:
        events.append((ny, 1, "note", nt))
    events.sort(key=lambda e: (e[0], e[1]))

    top = HEAD_Y + HEAD_H + 34
    y = top
    placed_msgs = []
    frag_box = {}
    elses = []
    notes = []
    depth = 0
    last = None
    for _, _, kind, obj in events:
        if kind == "open":
            frag_box[id(obj)] = [obj, y, None, depth]
            depth += 1
            y += REF_H if obj.kind == "ref" else FRAG_TOP
        elif kind == "close":
            depth -= 1
            box = frag_box[id(obj)]
            if obj.kind != "ref":
                if last == "msg":
                    y -= (SELF if placed_msgs[-1][0].src == placed_msgs[-1][0].dst else ROW) - (44 if placed_msgs[-1][0].src == placed_msgs[-1][0].dst else 22)
                else:
                    y += FRAG_BOT - 8
            box[2] = y
            y += 26
        elif kind == "else":
            f, gt = obj
            y += 10
            elses.append((f, y, gt))
            y += 40
        elif kind == "msg":
            placed_msgs.append((obj, y))
            y += SELF if obj.src == obj.dst else ROW
        elif kind == "note":
            notes.append((y, obj))
            y += 40
        last = kind
    bottom = y + 30

    width = int(xs[-1] + 130)
    height = int(bottom + 50)
    d = Diagram(key, "", width, height)
    d.vertex(20, 20, width - 40, height - 40, f"sd  {seq.name}",
             f"shape=umlFrame;width={int(text_w(seq.name, 16) + 70)};height=34;fillColor=none;fontStyle=1;"
             "fontSize=16;align=left;verticalAlign=top;spacingLeft=10;spacingTop=4;")
    for x, label in zip(xs, seq.lanes):
        d.vertex(x - LANE_W / 2, HEAD_Y, LANE_W, HEAD_H, label, f"rounded=0;fillColor={WHITE};fontSize=16;")
        d.vertex(x - 1, HEAD_Y + HEAD_H, 2, bottom - HEAD_Y - HEAD_H, "",
                 "shape=line;direction=south;dashed=1;dashPattern=6 4;fillColor=none;strokeWidth=1.2;")

    # fragments (frames now; guards last so they mask lifelines and bars)
    left, right = xs[0] - LANE_W / 2 - 6, xs[-1] + LANE_W / 2 + 6
    guards = []
    for f, y0, y1, dep in frag_box.values():
        x0, x1 = left + 8 * dep, right - 8 * dep
        if f.kind == "ref":
            d.vertex(x0, y0 - 4, x1 - x0, REF_H - 24, "ref",
                     "shape=umlFrame;width=56;height=26;fillColor=#ffffff;fontStyle=1;fontSize=14;align=left;"
                     "verticalAlign=top;spacingLeft=10;spacingTop=1;")
            d.text(x0 + 70, y0 + 4, x1 - x0 - 140, REF_H - 40, f.text, size=16)
            continue
        d.vertex(x0, y0, x1 - x0, y1 - y0, f.kind,
                 "shape=umlFrame;width=64;height=28;fillColor=none;swimlaneFillColor=none;fontStyle=1;"
                 "fontSize=14;align=left;verticalAlign=top;spacingLeft=10;spacingTop=2;")
        if f.guards:
            guards.append((x0 + 76, y0 + 3, f.guards[0][1]))
    for f, gy, gt in elses:
        box = frag_box[id(f)]
        x0, x1 = left + 8 * box[3], right - 8 * box[3]
        d.vertex(x0, gy, x1 - x0, 1, "", "line;strokeWidth=1;dashed=1;dashPattern=6 4;fillColor=none;")
        guards.append((x0 + 10, gy + 6, gt))

    # activation bars
    bars = []   # (lane, y0, y1)
    msgs = placed_msgs
    if msgs:
        first = msgs[0]
        bars.append((first[0].src, first[1] - 8, msgs[-1][1] + 14))
    for i, (m, my) in enumerate(msgs):
        if m.src == m.dst or m.reply:
            continue
        end = None
        # last reply back to the caller before the caller calls this lane again
        for m2, y2 in msgs[i + 1:]:
            if not m2.reply and m2.src == m.src and m2.dst == m.dst:
                break
            if m2.reply and m2.src == m.dst and m2.dst == m.src:
                end = y2
        if end is not None:
            bars.append((m.dst, my, end))
    level = {}
    drawn = []
    for lane, y0, y1 in bars:
        lv = sum(1 for l2, a, b in drawn if l2 == lane and a <= y0 <= b)
        drawn.append((lane, y0, y1))
        level[(lane, y0)] = lv
        d.vertex(xs[lane] - 6 + 6 * lv, y0, 12, max(y1 - y0, 16), "",
                 f"rounded=0;fillColor=#eeeeee;strokeColor={STROKE};strokeWidth=1;")

    def edge_x(lane, y, toward_right):
        lv = max((level[(l, a)] for l, a, b in drawn if l == lane and a <= y <= b), default=-1)
        if lv < 0:
            return xs[lane]
        return xs[lane] + 6 * lv + (6 if toward_right else -6)

    for m, my in msgs:
        if m.src == m.dst:
            x = edge_x(m.src, my, True)
            cid = d._id()
            style = EDGE + "endArrow=block;endFill=1;edgeStyle=none;align=left;spacingLeft=8;fontSize=15;"
            geo = (f'<mxPoint x="{x}" y="{my}" as="sourcePoint"/><mxPoint x="{x}" y="{my + 30}" as="targetPoint"/>'
                   f'<Array as="points"><mxPoint x="{x + 48}" y="{my}"/><mxPoint x="{x + 48}" y="{my + 30}"/></Array>')
            d.cells.append(f'<mxCell id="{cid}" value="{_attr(m.label)}" style="{style}" edge="1" parent="1">'
                           f'<mxGeometry x="-0.1" relative="1" as="geometry">{geo}'
                           f'<mxPoint x="10" y="0" as="offset"/></mxGeometry></mxCell>')
            continue
        right = xs[m.dst] > xs[m.src]
        x1 = edge_x(m.src, my, right)
        x2 = edge_x(m.dst, my, not right)
        style = EDGE + ("endArrow=open;endFill=0;dashed=1;dashPattern=7 5;" if m.reply else "endArrow=block;endFill=1;")
        style += "edgeStyle=none;verticalAlign=bottom;fontSize=15;"
        cid = d._id()
        d.cells.append(f'<mxCell id="{cid}" value="{_attr(m.label)}" style="{style}" edge="1" parent="1">'
                       f'<mxGeometry relative="1" as="geometry"><mxPoint x="{x1}" y="{my}" as="sourcePoint"/>'
                       f'<mxPoint x="{x2}" y="{my}" as="targetPoint"/></mxGeometry></mxCell>')
    for gx, gy, gt in guards:
        d.vertex(gx, gy, text_w(gt, 14) + 16, 24, gt,
                 "text;strokeColor=none;fillColor=#ffffff;align=left;verticalAlign=middle;fontSize=14;")
    for ny, nt in notes:
        d.text(xs[0] - LANE_W / 2, ny - 8, width - 2 * (xs[0] - LANE_W / 2), 28, nt, size=14, italic=True, align="left")
    return d


def main(names):
    for name in names:
        seq = parse(DIAG / f"{name}.drawio")
        d = render(seq, f"{name}_v2")
        out = d.save(DIAG)
        print("wrote", out, f"lanes={len(seq.lanes)} msgs={len(seq.msgs)} frags={len(seq.frags)} notes={len(seq.notes)}")


if __name__ == "__main__":
    main(sys.argv[1:])
