"""Tiny draw.io (mxGraph) writer used to generate the report diagrams.

The visual style matches the hand-made diagrams D02-D13 (Arial, slate strokes, pale
fills) so that generated and edited diagrams look like one set.
"""
from __future__ import annotations

from xml.sax.saxutils import escape

INK = "#233444"
STROKE = "#526779"
BLUE = "#eaf1f8"
GREEN = "#ecf4ee"
GREY = "#f4f6f8"
AMBER = "#fff4dc"
RED = "#fbeaea"
WHITE = "#ffffff"

BASE = (f"html=1;whiteSpace=wrap;fontFamily=Arial;fontSize=16;fontColor={INK};"
        f"strokeColor={STROKE};strokeWidth=1.35;spacing=6;")
EDGE = (f"html=1;fontFamily=Arial;fontSize=14;fontColor={INK};strokeColor={STROKE};"
        f"strokeWidth=1.35;labelBackgroundColor=#ffffff;")


def _attr(value: str) -> str:
    return escape(value, {'"': "&quot;", "\n": "&#xa;"})


class Diagram:
    def __init__(self, key: str, title: str, width: int, height: int):
        self.key, self.title, self.width, self.height = key, title, width, height
        self.cells: list[str] = []
        self._n = 1
        if title:
            self.text(30, 18, width - 60, 40, title, size=24, bold=True, align="left")

    # ------------------------------------------------------------------ primitives
    def _id(self) -> str:
        self._n += 1
        return f"c{self._n}"

    def vertex(self, x, y, w, h, value="", style="", parent="1") -> str:
        cid = self._id()
        self.cells.append(
            f'<mxCell id="{cid}" value="{_attr(value)}" style="{BASE}{style}" vertex="1" parent="{parent}">'
            f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>'
        )
        return cid

    def text(self, x, y, w, h, value, size=16, bold=False, align="center", color=INK, italic=False):
        style = (f"text;strokeColor=none;fillColor=none;align={align};verticalAlign=middle;fontSize={size};"
                 f"fontColor={color};fontStyle={(1 if bold else 0) + (2 if italic else 0)};")
        return self.vertex(x, y, w, h, value, style)

    def box(self, x, y, w, h, value, fill=BLUE, rounded=True, bold=False, dashed=False, size=16,
            align="center", valign="middle", extra=""):
        style = (f"rounded={1 if rounded else 0};arcSize=8;fillColor={fill};align={align};verticalAlign={valign};"
                 f"fontSize={size};fontStyle={1 if bold else 0};" + ("dashed=1;dashPattern=6 4;" if dashed else "") + extra)
        return self.vertex(x, y, w, h, value, style)

    def frame(self, x, y, w, h, title, fill=BLUE, dashed=False, title_h=40, size=17, align="center"):
        """Container with a title band (system boundary, package, layer, swimlane)."""
        body = self.vertex(x, y, w, h, "", "rounded=0;fillColor=none;" + ("dashed=1;dashPattern=6 4;" if dashed else ""))
        self.vertex(x, y, w, title_h, title,
                    f"rounded=0;fillColor={fill};fontStyle=1;fontSize={size};align={align};spacingLeft=14;"
                    + ("dashed=1;dashPattern=6 4;" if dashed else ""))
        return body

    def actor(self, x, y, label, w=44, h=80):
        return self.vertex(x, y, w, h, label,
                           "shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;fillColor=#ffffff;"
                           "fontSize=16;labelBackgroundColor=none;")

    def usecase(self, x, y, w, h, label, fill=WHITE, dashed=False):
        return self.vertex(x, y, w, h, label, f"ellipse;fillColor={fill};fontSize=15;"
                           + ("dashed=1;dashPattern=6 4;" if dashed else ""))

    def start(self, x, y):
        return self.vertex(x, y, 30, 30, "", f"ellipse;fillColor={INK};strokeColor={INK};")

    def end(self, x, y):
        return self.vertex(x, y, 34, 34, "", f"ellipse;shape=doubleEllipse;fillColor={INK};strokeColor={INK};")

    def decision(self, x, y, label, w=150, h=80):
        return self.vertex(x, y, w, h, label, f"rhombus;fillColor={AMBER};fontSize=14;")

    def database(self, x, y, w, h, label, fill=GREY):
        return self.vertex(x, y, w, h, label, f"shape=cylinder3;boundedLbl=1;size=12;fillColor={fill};fontSize=15;")

    def uml_class(self, x, y, w, name, attrs, methods=(), stereotype="", fill=WHITE, h=None):
        rows = len(attrs) + len(methods) + (1 if stereotype else 0) + 1
        h = h or 30 + rows * 21 + (8 if methods else 0)
        head = (f"<i>«{escape(stereotype)}»</i><br>" if stereotype else "") + f"<b>{escape(name)}</b>"
        attr_html = "<br>".join(escape(a) for a in attrs)
        meth_html = "<br>".join(escape(m) for m in methods)
        label = (f'<div style="text-align:center;padding:2px 0">{head}</div><hr size="1">'
                 f'<div style="text-align:left;padding:0 6px">{attr_html}</div>')
        if methods:
            label += f'<hr size="1"><div style="text-align:left;padding:0 6px">{meth_html}</div>'
        cid = self._id()
        style = (f"{BASE}verticalAlign=top;align=left;overflow=fill;fontSize=13;rounded=0;fillColor={fill};"
                 "spacing=2;spacingTop=2;")
        self.cells.append(
            f'<mxCell id="{cid}" value="{_attr(label)}" style="{style}" vertex="1" parent="1">'
            f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>'
        )
        return cid

    # ------------------------------------------------------------------ edges
    def edge(self, src, tgt, label="", kind="arrow", points=None, exit=None, entry=None, extra=""):
        styles = {
            "arrow": "endArrow=block;endFill=1;",
            "open": "endArrow=open;endFill=0;",
            "assoc": "endArrow=none;",
            "include": "endArrow=open;endFill=0;dashed=1;dashPattern=7 5;",
            "extend": "endArrow=open;endFill=0;dashed=1;dashPattern=7 5;",
            "gen": "endArrow=block;endFill=0;endSize=14;",
            "dep": "endArrow=open;endFill=0;dashed=1;dashPattern=7 5;",
            "reply": "endArrow=open;endFill=0;dashed=1;dashPattern=7 5;",
            "one_many": "endArrow=ERmany;startArrow=ERmandOne;endFill=0;startFill=0;endSize=12;startSize=12;",
            "one_zeroone": "endArrow=ERzeroToOne;startArrow=ERmandOne;endFill=0;startFill=0;endSize=12;startSize=12;",
            "many_one": "endArrow=ERmandOne;startArrow=ERmany;endFill=0;startFill=0;endSize=12;startSize=12;",
            "comp": "endArrow=none;startArrow=diamondThin;startFill=1;startSize=16;",
            "agg": "endArrow=none;startArrow=diamondThin;startFill=0;startSize=16;",
        }
        if kind == "include" and not label:
            label = "«include»"
        if kind == "extend" and not label:
            label = "«extend»"
        style = EDGE + styles[kind] + "edgeStyle=orthogonalEdgeStyle;rounded=0;" + extra
        if exit:
            style += f"exitX={exit[0]};exitY={exit[1]};exitDx=0;exitDy=0;"
        if entry:
            style += f"entryX={entry[0]};entryY={entry[1]};entryDx=0;entryDy=0;"
        pts = ""
        if points:
            pts = "<Array as=\"points\">" + "".join(f'<mxPoint x="{px}" y="{py}"/>' for px, py in points) + "</Array>"
        cid = self._id()
        self.cells.append(
            f'<mxCell id="{cid}" value="{_attr(label)}" style="{style}" edge="1" parent="1" source="{src}" target="{tgt}">'
            f'<mxGeometry relative="1" as="geometry">{pts}</mxGeometry></mxCell>'
        )
        return cid

    def straight(self, src, tgt, label="", kind="arrow", extra=""):
        return self.edge(src, tgt, label, kind, extra="edgeStyle=none;" + extra)

    def message(self, x1, x2, y, label, reply=False, self_call=False):
        """Sequence-diagram message between lifeline x positions at height y."""
        cid = self._id()
        if self_call:
            style = EDGE + "endArrow=block;endFill=1;edgeStyle=none;align=left;spacingLeft=6;"
            geo = (f'<mxPoint x="{x1}" y="{y}" as="sourcePoint"/><mxPoint x="{x1 + 6}" y="{y + 30}" as="targetPoint"/>'
                   f'<Array as="points"><mxPoint x="{x1 + 60}" y="{y}"/><mxPoint x="{x1 + 60}" y="{y + 30}"/></Array>')
            self.cells.append(f'<mxCell id="{cid}" value="{_attr(label)}" style="{style}" edge="1" parent="1">'
                              f'<mxGeometry relative="1" as="geometry">{geo}</mxGeometry></mxCell>')
            return cid
        style = EDGE + ("endArrow=open;endFill=0;dashed=1;dashPattern=7 5;" if reply else "endArrow=block;endFill=1;")
        style += "edgeStyle=none;verticalAlign=bottom;"
        geo = f'<mxPoint x="{x1}" y="{y}" as="sourcePoint"/><mxPoint x="{x2}" y="{y}" as="targetPoint"/>'
        self.cells.append(f'<mxCell id="{cid}" value="{_attr(label)}" style="{style}" edge="1" parent="1">'
                          f'<mxGeometry relative="1" as="geometry">{geo}</mxGeometry></mxCell>')
        return cid

    def lifeline(self, x, y, w, h, label):
        return self.vertex(x, y, w, h, label,
                           "shape=umlLifeline;perimeter=lifelinePerimeter;container=0;collapsible=0;"
                           f"size=60;fillColor={WHITE};fontSize=15;")

    def fragment(self, x, y, w, h, kind, guard="", second_guard_y=None, second_guard=""):
        self.vertex(x, y, w, h, kind, "shape=umlFrame;width=64;height=28;fillColor=none;swimlaneFillColor=none;"
                    "fontStyle=1;fontSize=14;align=left;verticalAlign=top;spacingLeft=10;spacingTop=2;")
        if guard:
            self.text(x + 78, y + 2, w - 90, 24, guard, size=13, align="left")
        if second_guard_y:
            self.vertex(x, second_guard_y, w, 1, "", "line;strokeWidth=1;dashed=1;dashPattern=6 4;fillColor=none;")
            self.text(x + 10, second_guard_y + 2, w - 20, 24, second_guard, size=13, align="left")

    # ------------------------------------------------------------------ output
    def xml(self) -> str:
        body = "".join(self.cells)
        return (
            f'<mxfile host="drawio-generator" compressed="false"><diagram id="{self.key}" name="{_attr(self.title or self.key)}">'
            f'<mxGraphModel dx="1000" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" '
            f'fold="1" page="1" pageScale="1" pageWidth="{self.width}" pageHeight="{self.height}" math="0" shadow="0">'
            f'<root><mxCell id="0"/><mxCell id="1" parent="0"/>{body}</root></mxGraphModel></diagram></mxfile>'
        )

    def save(self, directory) -> str:
        from pathlib import Path

        path = Path(directory) / f"{self.key}.drawio"
        path.write_text(self.xml(), encoding="utf-8")
        return str(path)
