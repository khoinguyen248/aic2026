"""draw.io backend for editorial_diagrams.py.

Keeps the editorial layout (coordinates from the builders, scaled x1.5) but renders it
in the house draw.io style of drawio_lib.py: Arial, slate strokes, pale fills, title-band
frames, cylinders for stores, inline edge labels and crow's-foot ER notation.
"""
from __future__ import annotations

import math
from html import escape

from drawio_lib import AMBER, BLUE, EDGE, GREEN, GREY, INK, STROKE, WHITE, Diagram, _attr

S = 1.5

# zone eyebrow -> (frame title, title-band fill)
ZONES = {
    "CLIENT · EDGE": ("Client and edge", BLUE),
    "BACKEND · FLASK": ("Backend (Flask)", GREEN),
    "DATA · MEDIA": ("Data and media", GREY),
    "STAGE 1 · CANDIDATE VIDEOS": ("Stage 1 · candidate videos", BLUE),
    "STAGE 2 · EVENTS IN EACH VIDEO": ("Stage 2 · events in each video", GREEN),
    "STAGE 3 · SEQUENCES": ("Stage 3 · sequences", GREY),
    "TIER A · OFFLINE · GPU BATCH": ("Tier A · offline (GPU, batch)", BLUE),
    "TIER B · ONLINE": ("Tier B · online", GREEN),
    "ACCESS CONTROL · MONGODB": ("Access control (MongoDB)", BLUE),
    "MEDIA INDEX · MONGODB + QDRANT": ("Media index (MongoDB + Qdrant)", GREY),
    "CLIENT": ("Client", BLUE),
    "DOCKER COMPOSE · HOST": ("Docker Compose host", GREEN),
    "HOST FILESYSTEM": ("Host filesystem", GREY),
}
ACRONYMS = {"https": "HTTPS", "http": "HTTP"}
CARD = {("1", "N"): "one_many", ("N", "1"): "many_one", ("1", "0..1"): "one_zeroone"}
STEREO = {"QDRANT POINT": "Qdrant", "ENTITY · LOGICAL": "logical"}


def sc(v: float) -> float:
    return round(v * S, 1)


def nice(label: str) -> str:
    words = label.lower().split(" ")
    return " ".join(ACRONYMS.get(w, w) for w in words)


class Dio:
    def __init__(self, slug: str, h: int, width: int = 1280):
        self.slug = slug
        self.d = Diagram(slug, "", int(width * S), int(h * S))
        self.rects: list[tuple[str, float, float, float, float]] = []  # cid, x, y, w, h (layout units)
        self.zones: list[tuple] = []
        self.nodes: list = []          # deferred vertex builders
        self.wires: list[dict] = []
        self.texts: list = []

    # ------------------------------------------------------------- vertices
    def _reg(self, cid, x, y, w, h):
        self.rects.append((cid, x, y, w, h))
        return cid

    def zone(self, x, y, w, h, label, dashed=False, lx=12):
        title, fill = ZONES.get(label, (label.title(), BLUE))
        self.zones.append((x, y, w, h, title, fill, dashed, lx))

    def _label(self, name, subs, stereo=None):
        lines = []
        if stereo:
            lines.append(f"<i>«{escape(stereo)}»</i>")
        lines.append(escape(name))
        lines += [escape(s) for s in subs]
        return "<br>".join(lines)

    def node(self, x, y, w, h, name, subs=(), kind="plain", tag=None, dashed=False, shape=None):
        fill = {"plain": WHITE, "backend": BLUE, "store": GREY, "ext": AMBER, "focal": AMBER}[kind]
        stereo = {"BIND": "bind mount", "VOLUME": "named volume"}.get(tag, tag.lower() if tag else None)
        label = self._label(name, subs, stereo)
        shape = shape or ("cylinder" if kind == "store" else "box")
        self.nodes.append(("node", x, y, w, h, label, fill, dashed or kind == "ext", shape))

    def dnode(self, x, y, w, h, tag, name, port, chips=(), subs=(), kind="plain"):
        lines = [f"<i>«{escape(tag.lower())}»</i>", f"<b>{escape(name)}</b>"]
        lines += [f"{escape(c)} ({escape(v)})" for c, v in chips]
        lines += [escape(s) for s in subs]
        if port:
            lines.append(escape(port))
        fill = AMBER if kind == "focal" else WHITE
        self.nodes.append(("node", x, y, w, h, "<br>".join(lines), fill, False, "box"))

    def entity(self, x, y, w, name, fields, eyebrow="ENTITY", focal=False, stereo=None):
        h = 46 + 18 * len(fields)
        attrs = []
        for fn, ft in fields:
            key = fn
            if fn.startswith("# "):
                key = "PK " + fn[2:]
            elif fn.startswith("→ "):
                key = "FK " + fn[2:]
            elif fn.startswith("· "):
                key = "  " + fn[2:]
            if ft.startswith("→ "):
                attrs.append(f"{key} {ft}")
            else:
                attrs.append(f"{key} : {ft}" if ft else key)
        if "OCR_METADATA" in eyebrow:
            name = f"{name} (ocr_metadata)"
        stereo = stereo or STEREO.get(eyebrow, "MongoDB")
        fill = AMBER if focal else (GREY if stereo == "logical" else WHITE)
        self.nodes.append(("entity", x, y, w, h, name, attrs, stereo, fill))
        return h

    def annotate(self, x, y, lines, anchor="start"):
        for i, t in enumerate(lines):
            self.texts.append((x, y + 14 * i - 11, max(len(t) * 6.2, 40), 16, t))

    def dot(self, x, y):
        self.nodes.append(("dot", x, y))

    def legend(self, items, y=684):
        pass

    def card(self, cx, cy, text):
        pass  # crow's-foot ends carry cardinality in draw.io

    # ------------------------------------------------------------- edges
    def wire(self, pts, kind="solid", hops=()):
        self.wires.append({"pts": list(pts), "kind": kind, "label": "", "t": 0.5, "hops": bool(hops), "er": None})

    def _attach(self, ax, ay, text):
        best = None
        for w in reversed(self.wires):
            pts = w["pts"]
            total = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
            run = 0.0
            for i in range(len(pts) - 1):
                (x1, y1), (x2, y2) = pts[i], pts[i + 1]
                seg = math.dist(pts[i], pts[i + 1])
                if seg == 0:
                    continue
                u = max(0.0, min(1.0, ((ax - x1) * (x2 - x1) + (ay - y1) * (y2 - y1)) / seg ** 2))
                px, py = x1 + u * (x2 - x1), y1 + u * (y2 - y1)
                dist = math.dist((ax, ay), (px, py))
                if best is None or dist < best[0] - 0.01:
                    best = (dist, w, (run + u * seg) / total)
                run += seg
            if best and best[0] < 1:
                break
        if best and best[0] < 2:
            best[1]["label"] = nice(text)
            best[1]["t"] = best[2]
        else:
            self.texts.append((ax - 40, ay - 8, 80, 16, nice(text)))

    def lab_h(self, cx, y, text, below=False, color=None):
        self._attach(cx, y, text)

    def lab_v(self, x, cy, text, side="right", color=None):
        self._attach(x, cy, text)

    def rel_h(self, x1, x2, y, c1, c2, label, kind="line"):
        self.rel_path([(x1, y), (x2, y)], c1, c2, label, kind)

    def rel_v(self, x, y1, y2, c1, c2, label, kind="line", color=None):
        self.rel_path([(x, y1), (x, y2)], c1, c2, label, kind)

    def rel_path(self, pts, c1, c2, label, kind="line"):
        self.wires.append({"pts": list(pts), "kind": kind, "label": nice(label), "t": None,
                           "hops": False, "er": CARD[(c1, c2)]})

    # ------------------------------------------------------------- output
    def _end(self, p):
        px, py = p
        for cid, x, y, w, h in self.rects:
            on_v = (abs(px - x) < 1 or abs(px - x - w) < 1) and y - 1 <= py <= y + h + 1
            on_h = (abs(py - y) < 1 or abs(py - y - h) < 1) and x - 1 <= px <= x + w + 1
            if on_v or on_h:
                return cid, (round((px - x) / w, 4), round((py - y) / h, 4))
        return None, None

    def page(self, eyebrow, title, desc):
        d = self.d
        for x, y, w, h, t, fill, dashed, lx in self.zones:
            dash = "dashed=1;dashPattern=6 4;" if dashed else ""
            d.vertex(sc(x), sc(y), sc(w), sc(h), "", "rounded=0;fillColor=none;" + dash)
            d.vertex(sc(x), sc(y), sc(w), 34, t,
                     f"rounded=0;fillColor={fill};fontStyle=1;fontSize=16;align=left;"
                     f"spacingLeft={max(14, round(lx * S))};{dash}")
        for n in self.nodes:
            if n[0] == "node":
                _, x, y, w, h, label, fill, dashed, shape = n
                if shape == "cylinder":
                    cid = d.vertex(sc(x), sc(y), sc(w), sc(h), label,
                                   f"shape=cylinder3;boundedLbl=1;size=10;fillColor={fill};fontSize=15;")
                else:
                    cid = d.box(sc(x), sc(y), sc(w), sc(h), label, fill=fill, dashed=dashed, size=15)
                self._reg(cid, x, y, w, h)
            elif n[0] == "entity":
                _, x, y, w, h, name, attrs, stereo, fill = n
                head = f"<i>«{escape(stereo)}»</i><br><b>{escape(name)}</b>"
                body = "<br>".join(escape(a) for a in attrs)
                label = (f'<div style="text-align:center;padding:2px 0">{head}</div><hr size="1">'
                         f'<div style="text-align:left;padding:0 6px;line-height:1.35">{body}</div>')
                cid = d.vertex(sc(x), sc(y), sc(w), sc(h), label,
                               f"verticalAlign=top;align=left;overflow=fill;fontSize=15;rounded=0;fillColor={fill};"
                               "spacing=2;spacingTop=2;")
                self._reg(cid, x, y, w, h)
            elif n[0] == "dot":
                _, x, y = n
                d.vertex(sc(x) - 3.5, sc(y) - 3.5, 7, 7, "", f"ellipse;fillColor={STROKE};strokeColor={STROKE};")
        for x, y, w, h, t in self.texts:
            d.text(sc(x), sc(y), sc(w), sc(h), t, size=14, align="left", italic=True)
        styles = {
            "solid": "endArrow=block;endFill=1;",
            "link": "endArrow=block;endFill=1;",
            "dashed": "endArrow=block;endFill=1;dashed=1;dashPattern=6 4;",
            "accent": "endArrow=block;endFill=1;strokeWidth=2.6;fontStyle=1;",
            "bus": "endArrow=none;",
            "line": "endArrow=none;",
            "accent-line": "endArrow=none;strokeWidth=2.6;fontStyle=1;",
        }
        # hopped edges last, so their line jumps are drawn over the edges they cross
        for w in sorted(self.wires, key=lambda w: w["hops"]):
            pts = w["pts"]
            src, sxy = self._end(pts[0])
            tgt, txy = self._end(pts[-1])
            style = EDGE + "edgeStyle=none;rounded=0;fontSize=14;"
            if w["er"]:
                from drawio_lib import Diagram as _D  # noqa: F401  (styles live in Diagram.edge)
                er = {
                    "one_many": "endArrow=ERmany;startArrow=ERmandOne;",
                    "many_one": "endArrow=ERmandOne;startArrow=ERmany;",
                    "one_zeroone": "endArrow=ERzeroToOne;startArrow=ERmandOne;",
                }[w["er"]]
                style += er + "endFill=0;startFill=0;endSize=12;startSize=12;"
                if w["kind"] == "accent-line":
                    style += "strokeWidth=2.6;fontStyle=1;"
            else:
                style += styles[w["kind"]]
            if w["hops"]:
                style += "jumpStyle=arc;jumpSize=12;"
            if src:
                style += f"exitX={sxy[0]};exitY={sxy[1]};exitDx=0;exitDy=0;exitPerimeter=0;"
            if tgt:
                style += f"entryX={txy[0]};entryY={txy[1]};entryDx=0;entryDy=0;entryPerimeter=0;"
            geo_x = "" if w["t"] is None else f' x="{round(2 * w["t"] - 1, 4)}"'
            inner = ""
            if not src:
                inner += f'<mxPoint x="{sc(pts[0][0])}" y="{sc(pts[0][1])}" as="sourcePoint"/>'
            if not tgt:
                inner += f'<mxPoint x="{sc(pts[-1][0])}" y="{sc(pts[-1][1])}" as="targetPoint"/>'
            if len(pts) > 2:
                inner += '<Array as="points">' + "".join(
                    f'<mxPoint x="{sc(px)}" y="{sc(py)}"/>' for px, py in pts[1:-1]) + "</Array>"
            links = (f' source="{src}"' if src else "") + (f' target="{tgt}"' if tgt else "")
            cid = d._id()
            d.cells.append(
                f'<mxCell id="{cid}" value="{_attr(w["label"])}" style="{style}" edge="1" parent="1"{links}>'
                f'<mxGeometry{geo_x} relative="1" as="geometry">{inner}</mxGeometry></mxCell>'
            )
        return d.xml()
