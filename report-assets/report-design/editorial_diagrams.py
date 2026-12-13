"""Editorial redraws of report diagrams (diagram-design skill, report-matching skin).

Run:  python report-assets/report-design/editorial_diagrams.py [d09 d16 ...]
Writes self-contained HTML next to the draw.io sources in diagrams/.
"""
from __future__ import annotations

import html
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent / "diagrams"

# ---- report-matching skin tokens -------------------------------------------
PAPER = "#fcfcfd"
INK = "#233444"
MUTED = "#526779"
SOFT = "#5a6b7c"
ACCENT = "#b45f06"
ACCENT_TINT = "rgba(180,95,6,0.08)"
LINK = "#0b5394"
FILL = {
    "plain": "#ffffff",
    "backend": "#eaf1f8",
    "store": "#f4f6f8",
    "ext": "#fff4dc",
    "focal": ACCENT_TINT,
}
SANS = "Arial, 'Helvetica Neue', sans-serif"
MONO = "'DejaVu Sans Mono', Consolas, monospace"
SERIF = "'DejaVu Serif', Georgia, serif"

W, H = 1280, 720
WARN: list[str] = []


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def up4(v: float) -> int:
    return int(-(-v // 4) * 4)


def mono_w(text: str, size: float, track: float = 0.0) -> float:
    return len(text) * size * (0.62 + track)


class Svg:
    def __init__(self, slug: str, h: int = H):
        self.slug = slug
        self.h = h
        self.zones: list[str] = []
        self.wires: list[str] = []
        self.labels: list[str] = []
        self.nodes: list[str] = []
        self.extra: list[str] = []

    # -- zones ---------------------------------------------------------------
    def zone(self, x, y, w, h, label, dashed=False, lx=12):
        dash = ' stroke-dasharray="4,4"' if dashed else ""
        stroke = "rgba(35,52,68,0.20)" if dashed else "rgba(35,52,68,0.14)"
        lw = up4(mono_w(label, 8, 0.14) + 12)
        self.zones.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="rgba(35,52,68,0.025)" '
            f'stroke="{stroke}" stroke-width="0.8"{dash}/>\n'
            f'<rect x="{x + lx}" y="{y + 4}" width="{lw}" height="12" rx="2" fill="{PAPER}"/>\n'
            f'<text x="{x + lx + lw / 2:g}" y="{y + 13}" fill="{SOFT}" font-size="8" font-family="{MONO}" '
            f'text-anchor="middle" letter-spacing="0.14em">{esc(label)}</text>'
        )

    # -- nodes ---------------------------------------------------------------
    def node(self, x, y, w, h, name, subs=(), kind="plain", tag=None, dashed=False, shape=None):
        fill = FILL[kind]
        stroke = ACCENT if kind == "focal" else (MUTED if kind == "ext" else INK)
        dash = ' stroke-dasharray="4,3"' if dashed else ""
        parts = [
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>',
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1"{dash}/>',
        ]
        top = y
        if tag:
            tw = up4(mono_w(tag, 7, 0.08) + 8)
            tcol = ACCENT if kind == "focal" else SOFT
            parts.append(
                f'<rect x="{x + 8}" y="{y + 6}" width="{tw}" height="12" rx="2" fill="none" stroke="{tcol}" stroke-opacity="0.5" stroke-width="0.8"/>'
                f'<text x="{x + 8 + tw / 2:g}" y="{y + 15}" fill="{tcol}" font-size="7" font-family="{MONO}" text-anchor="middle" letter-spacing="0.08em">{esc(tag)}</text>'
            )
            top = y + 18
        n = len(subs)
        block = 12 + (15 + 11 * (n - 1) if n else 0)
        nb = top + ((y + h) - top - block) / 2 + 9
        cx = x + w / 2
        parts.append(
            f'<text x="{cx:g}" y="{nb:g}" fill="{INK}" font-size="12" font-weight="600" '
            f'font-family="{SANS}" text-anchor="middle">{esc(name)}</text>'
        )
        if 12 * 0.6 * len(name) + 16 > w:
            WARN.append(f"{self.slug}: name '{name}' too wide for {w}")
        for i, s in enumerate(subs):
            parts.append(
                f'<text x="{cx:g}" y="{nb + 15 + 11 * i:g}" fill="{MUTED}" font-size="9" '
                f'font-family="{MONO}" text-anchor="middle">{esc(s)}</text>'
            )
            if mono_w(s, 9) + 16 > w:
                WARN.append(f"{self.slug}: sub '{s}' too wide for {w}")
        self.nodes.append("\n".join(parts))

    # -- connectors ----------------------------------------------------------
    STYLE = {
        "solid": (MUTED, "1.2", "", "arrow"),
        "dashed": (MUTED, "1", ' stroke-dasharray="4,3"', "arrow"),
        "accent": (ACCENT, "1.4", "", "arrow-accent"),
        "link": (LINK, "1.2", "", "arrow-link"),
        "bus": (MUTED, "1.2", "", None),
        "line": (MUTED, "1", "", None),
        "accent-line": (ACCENT, "1.4", "", None),
    }

    @staticmethod
    def _d(pts, hops=()):
        def seg_to(a, b, out):
            # straight segment a->b with optional hops (horizontal, rightward only)
            if a[1] == b[1] and b[0] > a[0]:
                for hx in sorted(h for h in hops if a[0] + 8 < h < b[0] - 8):
                    out.append(f"L {hx - 8:g},{a[1]:g} a 8,8 0 0,1 16,0")
            out.append(f"L {b[0]:g},{b[1]:g}")

        out = [f"M {pts[0][0]:g},{pts[0][1]:g}"]
        cur = pts[0]
        for i in range(1, len(pts) - 1):
            p, c, nx = pts[i - 1], pts[i], pts[i + 1]
            din = ((c[0] > p[0]) - (c[0] < p[0]), (c[1] > p[1]) - (c[1] < p[1]))
            dout = ((nx[0] > c[0]) - (nx[0] < c[0]), (nx[1] > c[1]) - (nx[1] < c[1]))
            lin = abs(c[0] - p[0]) + abs(c[1] - p[1])
            lout = abs(nx[0] - c[0]) + abs(nx[1] - c[1])
            r = min(8, lin / 2, lout / 2)
            a = (c[0] - din[0] * r, c[1] - din[1] * r)
            b = (c[0] + dout[0] * r, c[1] + dout[1] * r)
            seg_to(cur, a, out)
            out.append(f"Q {c[0]:g},{c[1]:g} {b[0]:g},{b[1]:g}")
            cur = b
        seg_to(cur, pts[-1], out)
        return " ".join(out)

    def wire(self, pts, kind="solid", hops=()):
        stroke, sw, dash, marker = self.STYLE[kind]
        m = f' marker-end="url(#{marker})"' if marker else ""
        self.wires.append(
            f'<path d="{self._d(pts, hops)}" fill="none" stroke="{stroke}" stroke-width="{sw}"{dash}{m}/>'
        )

    def dot(self, x, y):
        self.wires.append(f'<circle cx="{x}" cy="{y}" r="2.5" fill="{MUTED}"/>')

    # -- labels --------------------------------------------------------------
    def _label(self, mx, my, w, text, color=SOFT):
        self.labels.append(
            f'<rect x="{mx:g}" y="{my:g}" width="{w}" height="12" rx="2" fill="{PAPER}"/>'
            f'<text x="{mx + w / 2:g}" y="{my + 9:g}" fill="{color}" font-size="8" font-family="{MONO}" '
            f'text-anchor="middle" letter-spacing="0.06em">{esc(text)}</text>'
        )

    def lab_h(self, cx, y, text, below=False, color=SOFT):
        assert len(text) <= 14, text
        w = up4(mono_w(text, 8, 0.06) + 8)
        self._label(cx - w / 2, y + 8 if below else y - 20, w, text, color)

    def lab_v(self, x, cy, text, side="right", color=SOFT):
        assert len(text) <= 14, text
        w = up4(mono_w(text, 8, 0.06) + 8)
        mx = x + 8 if side == "right" else x - 8 - w
        self._label(mx, cy - 6, w, text, color)

    # -- legend --------------------------------------------------------------
    def legend(self, items, y=684):
        parts = [f'<line x1="40" y1="652" x2="{W - 40}" y2="652" stroke="rgba(35,52,68,0.12)" stroke-width="0.8"/>',
                 f'<text x="40" y="{y + 3}" fill="{SOFT}" font-size="8" font-family="{MONO}" letter-spacing="0.14em">LEGEND</text>']
        x = 112
        for kind, text in items:
            if kind in ("solid", "dashed", "accent", "link"):
                stroke, sw, dash, marker = self.STYLE[kind]
                parts.append(f'<path d="M {x},{y} L {x + 28},{y}" fill="none" stroke="{stroke}" stroke-width="{sw}"{dash} marker-end="url(#{marker})"/>')
                x += 38
            elif kind == "bus":
                parts.append(f'<path d="M {x},{y} L {x + 28},{y}" fill="none" stroke="{MUTED}" stroke-width="1.2"/>'
                             f'<circle cx="{x + 14}" cy="{y}" r="2.5" fill="{MUTED}"/>')
                x += 38
            else:  # swatch: kind is a FILL key
                stroke = ACCENT if kind == "focal" else (MUTED if kind == "ext" else INK)
                dash = ' stroke-dasharray="3,2"' if kind == "ext" else ""
                parts.append(f'<rect x="{x}" y="{y - 6}" width="18" height="12" rx="2" fill="{FILL[kind]}" stroke="{stroke}" stroke-width="0.8"{dash}/>')
                x += 26
            parts.append(f'<text x="{x}" y="{y + 3}" fill="{MUTED}" font-size="8" font-family="{MONO}" letter-spacing="0.06em">{esc(text)}</text>')
            x += int(mono_w(text, 8, 0.06)) + 28
        if x > W - 40:
            WARN.append(f"{self.slug}: legend overflows ({x})")
        self.extra.append("\n".join(parts))

    def annotate(self, x, y, lines, anchor="start"):
        for i, t in enumerate(lines):
            self.extra.append(
                f'<text x="{x}" y="{y + 14 * i}" fill="{MUTED}" font-size="11" font-style="italic" '
                f'font-family="{SERIF}" text-anchor="{anchor}">{esc(t)}</text>'
            )

    # -- ER entities ---------------------------------------------------------
    def entity(self, x, y, w, name, fields, eyebrow="ENTITY", focal=False, stereo=None):
        h = 46 + 18 * len(fields)
        stroke = ACCENT if focal else INK
        body = ACCENT_TINT if focal else "#ffffff"
        head = "rgba(180,95,6,0.10)" if focal else "rgba(35,52,68,0.05)"
        rule = "rgba(180,95,6,0.40)" if focal else "rgba(35,52,68,0.22)"
        p = [
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>',
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{body}" stroke="{stroke}" stroke-width="1"/>',
            f'<rect x="{x + 0.5}" y="{y + 0.5}" width="{w - 1}" height="35.5" rx="6" fill="{head}"/>',
            f'<rect x="{x + 0.5}" y="{y + 28}" width="{w - 1}" height="8" fill="{head}"/>',
            f'<line x1="{x}" y1="{y + 36}" x2="{x + w}" y2="{y + 36}" stroke="{rule}" stroke-width="1"/>',
            f'<text x="{x + 12}" y="{y + 14}" fill="{ACCENT if focal else SOFT}" font-size="8" font-family="{MONO}" letter-spacing="0.14em">{esc(eyebrow)}</text>',
            f'<text x="{x + 12}" y="{y + 29}" fill="{INK}" font-size="13" font-weight="600" font-family="{SANS}">{esc(name)}</text>',
        ]
        for i, (fn, ft) in enumerate(fields):
            by = y + 52 + 18 * i
            p.append(f'<text x="{x + 12}" y="{by}" fill="{INK}" font-size="10" font-family="{MONO}">{esc(fn)}</text>')
            if ft:
                p.append(f'<text x="{x + w - 12}" y="{by}" fill="{MUTED}" font-size="10" font-family="{MONO}" text-anchor="end">{esc(ft)}</text>')
            if (len(fn) + len(ft)) * 6.2 + 36 > w:
                WARN.append(f"{self.slug}: field '{fn} {ft}' too wide for {w}")
        self.nodes.append("\n".join(p))
        return h

    def card(self, cx, cy, text):
        w = up4(len(text) * 9 * 0.62 + 6)
        self.labels.append(
            f'<rect x="{cx - w / 2:g}" y="{cy - 6}" width="{w}" height="12" rx="2" fill="{PAPER}"/>'
            f'<text x="{cx:g}" y="{cy + 3.5:g}" fill="{INK}" font-size="9" font-weight="600" font-family="{MONO}" text-anchor="middle">{esc(text)}</text>'
        )

    def rel_h(self, x1, x2, y, c1, c2, label, kind="line"):
        self.wire([(x1, y), (x2, y)], kind)
        self.card(x1 + 14, y - 12, c1)
        self.card(x2 - 14, y - 12, c2)
        self.lab_h((x1 + x2) / 2, y, label, below=True)

    def rel_v(self, x, y1, y2, c1, c2, label, kind="line", color=SOFT):
        self.wire([(x, y1), (x, y2)], kind)
        self.card(x + 18, y1 + 12, c1)
        self.card(x + 18, y2 - 12, c2)
        self.lab_v(x, (y1 + y2) / 2, label, side="left", color=color)

    def rel_path(self, pts, c1, c2, label, kind="line"):
        self.wire(pts, kind)
        (x0, y0), (x1, y1) = pts[0], pts[1]
        self.card(x0 + 14, y0 - 12, c1)
        (xe, ye) = pts[-1]
        self.card(xe + 24, ye - 12, c2)
        self.lab_h((x0 + x1) / 2 - 6, y0, label, below=True)

    # -- deployment nodes ----------------------------------------------------
    def dnode(self, x, y, w, h, tag, name, port, chips=(), subs=(), kind="plain"):
        fill = FILL[kind]
        stroke = ACCENT if kind == "focal" else INK
        tcol = ACCENT if kind == "focal" else SOFT
        tw = up4(mono_w(tag, 7, 0.08) + 8)
        p = [
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>',
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1"/>',
            f'<rect x="{x + 8}" y="{y + 8}" width="{tw}" height="12" rx="2" fill="none" stroke="{tcol}" stroke-opacity="0.5" stroke-width="0.8"/>',
            f'<text x="{x + 8 + tw / 2:g}" y="{y + 17}" fill="{tcol}" font-size="7" font-family="{MONO}" text-anchor="middle" letter-spacing="0.08em">{esc(tag)}</text>',
            f'<text x="{x + w - 10}" y="{y + 17}" fill="{MUTED}" font-size="9" font-family="{MONO}" text-anchor="end">{esc(port)}</text>',
            f'<text x="{x + 12}" y="{y + 38}" fill="{INK}" font-size="12" font-weight="600" font-family="{SANS}">{esc(name)}</text>',
        ]
        if tw + 16 + mono_w(port, 9) + 20 > w:
            WARN.append(f"{self.slug}: port '{port}' collides with tag in {w}")
        cy = y + 48
        for cname, ver in chips:
            p.append(f'<rect x="{x + 12}" y="{cy}" width="{w - 24}" height="24" rx="4" fill="rgba(35,52,68,0.05)" stroke="{MUTED}" stroke-width="0.8"/>')
            p.append(f'<text x="{x + 20}" y="{cy + 16}" fill="{INK}" font-size="11" font-family="{SANS}">{esc(cname)}</text>')
            p.append(f'<text x="{x + w - 20}" y="{cy + 15.5}" fill="{MUTED}" font-size="9" font-family="{MONO}" text-anchor="end">{esc(ver)}</text>')
            if len(cname) * 7.2 + mono_w(ver, 9) + 36 > w - 24:
                WARN.append(f"{self.slug}: chip '{cname}' too wide")
            cy += 32
        for i, s in enumerate(subs):
            p.append(f'<text x="{x + 12}" y="{cy + 8 + 12 * i}" fill="{MUTED}" font-size="9" font-family="{MONO}">{esc(s)}</text>')
        self.nodes.append("\n".join(p))

    # -- document ------------------------------------------------------------
    def page(self, eyebrow, title, desc):
        s = self.slug
        marker = lambda i, c: (f'<marker id="{i}" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">'
                               f'<polygon points="0 0, 8 3, 0 6" fill="{c}"/></marker>')
        body = "\n".join(
            ["<!-- zones -->", *self.zones, "<!-- connectors (drawn before nodes) -->", *self.wires,
             "<!-- arrow labels -->", *self.labels, "<!-- nodes -->", *self.nodes, "<!-- legend / notes -->", *self.extra]
        )
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{esc(title)}</title>
  <style>
    *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
    :root {{
      --color-paper: {PAPER};
      --color-ink: {INK};
      --color-muted: {MUTED};
      --color-accent: {ACCENT};
      --font-sans: {SANS};
      --font-serif: {SERIF};
      --font-mono: {MONO};
    }}
    body {{ font-family: var(--font-sans); background: var(--color-paper); color: var(--color-ink);
           margin: 0; padding: 0; }}
    .frame {{ max-width: 1280px; width: 100%; }}
    .diagram-container {{ width: 100%; overflow-x: auto; }}
    .eyebrow {{ font-family: var(--font-mono); font-size: 0.66rem; font-weight: 500; letter-spacing: 0.18em;
               text-transform: uppercase; color: var(--color-muted); margin-bottom: 0.5rem; }}
    h1 {{ font-family: var(--font-serif); font-size: clamp(1.5rem, 2.4vw + 0.75rem, 2rem); font-weight: 400;
         letter-spacing: -0.02em; line-height: 1.15; color: var(--color-ink); margin-bottom: 1.5rem; }}
    svg {{ width: 100%; min-width: 1280px; display: block; }}
    @media print {{
      .diagram-container {{ overflow-x: visible; }}
      svg {{ min-width: 0; }}
    }}
  </style>
</head>
<body>
  <div class="frame">
    <div class="diagram-container">
      <svg viewBox="0 0 {W} {self.h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="{s}-title {s}-desc">
        <title id="{s}-title">{esc(title)}</title>
        <desc id="{s}-desc">{esc(desc)}</desc>
        <defs>
          {marker("arrow", MUTED)}
          {marker("arrow-accent", ACCENT)}
          {marker("arrow-link", LINK)}
        </defs>
        <rect width="100%" height="100%" fill="{PAPER}"/>
{body}
      </svg>
    </div>
  </div>
</body>
</html>
"""


# ---------------------------------------------------------------------------
def d09() -> tuple[str, str]:
    g = new("d09-components", 664)
    g.zone(64, 64, 168, 384, "CLIENT · EDGE")
    g.zone(256, 64, 464, 536, "BACKEND · FLASK")
    g.zone(784, 64, 248, 536, "DATA · MEDIA")

    # client column -> backend
    g.wire([(148, 144), (148, 192)]); g.lab_v(148, 168, "HTTPS")
    g.wire([(148, 256), (148, 304)]); g.lab_v(148, 280, "SERVES")
    g.wire([(148, 424), (148, 488)], "dashed"); g.lab_v(148, 456, "EMBED")
    g.wire([(216, 224), (288, 224)]); g.lab_h(252, 224, "/API/*")
    g.wire([(368, 264), (368, 312)]); g.lab_v(368, 288, "EVALUATE")
    g.wire([(368, 376), (368, 416)]); g.lab_v(368, 396, "ROUTE")

    # dispatch bus: blueprints -> services
    rows = [96 + 72 * i for i in range(6)]
    g.wire([(448, 472), (472, 472)], "bus")
    g.wire([(472, 120), (472, 480)], "bus")
    g.dot(472, 472)
    for y in rows:
        g.wire([(472, y + 24), (504, y + 24)])
    g.lab_v(472, 140, "DISPATCH", side="left")

    # services -> stores / externals
    g.wire([(696, 120), (808, 120)], "accent"); g.lab_h(752, 120, "SCOPED QUERY", color=ACCENT)
    g.wire([(696, 192), (808, 192)]); g.lab_h(752, 192, "TEXT SEARCH")
    g.wire([(696, 264), (808, 264)]); g.lab_h(752, 264, "LOOKUP")
    g.wire([(696, 336), (808, 336)]); g.lab_h(752, 336, "IMPORT")
    g.wire([(1072, 336), (1008, 336)], "dashed"); g.lab_h(1040, 336, "PACKAGES")
    g.wire([(908, 448), (908, 368)]); g.lab_v(908, 408, "READ")
    # gateway -> frame server, routed round the left gutter and under the zones
    g.wire([(80, 224), (48, 224), (48, 624), (908, 624), (908, 512)]); g.lab_h(600, 624, "/FRAMES/*")

    # nodes
    g.node(80, 96, 136, 48, "Browser", ["user device"])
    g.node(80, 192, 136, 64, "Gateway", ["Nginx", "auth_request"])
    g.node(80, 304, 136, 120, "React SPA",
           ["Sign-in · Search", "Results · Inspector", "Ordered events", "Collections · Admin"])
    g.node(80, 488, 136, 56, "Video host", ["embedded player"], "ext", dashed=True)

    g.node(288, 184, 160, 80, "Auth middleware",
           ["JWT · cookie · status", "permission + scope", "response filter"], "focal")
    g.node(288, 312, 160, 64, "PolicyEvaluator", ["roles → permissions", "grants → collections"], "backend")
    g.node(288, 416, 160, 112, "Blueprints",
           ["/auth · /admin", "/collections", "/admin/collections", "/search/*"], "backend")

    services = [
        ("SemanticSearchService", ["BEiT-3 · Jina · PE · CLIP"]),
        ("EvidenceSearchService", ["OCR · ASR"]),
        ("MediaResolver", ["keyframe → media URL"]),
        ("CollectionService", ["import · validate · publish"]),
        ("HybridRanker", ["filter · RRF"]),
        ("OrderedEventService", ["DP · localization"]),
    ]
    for y, (name, subs) in zip(rows, services):
        g.node(504, y, 192, 48, name, subs, "backend")

    g.node(808, 96, 200, 56, "Qdrant", ["beit3 · jina · pe"], "store")
    g.node(808, 168, 200, 128, "MongoDB",
           ["Atlas Search", "metadata · users", "grants · departments", "collections"], "store")
    g.node(808, 304, 200, 64, "File storage", ["keyframes · checkpoints", "packages"], "store")
    g.node(808, 448, 200, 64, "Frame server", ["Express"], "backend")

    g.node(1072, 304, 168, 64, "Offline pipeline", ["preprocessing · GPU"], "ext", dashed=True)

    return "09_component_architecture.html", g.page(
        "Architecture · D09",
        "Component architecture",
        "Browser requests pass the Nginx gateway; the Flask auth middleware checks permissions and "
        "department scope before blueprints dispatch to search, ranking, ordered-event, media and "
        "collection services, which read Qdrant, MongoDB and file storage; frames are served by a "
        "separate frame server after gateway authorisation.",
    )


def d16() -> tuple[str, str]:
    g = new("d16-ordered-events", 560)
    cols = [256 + 198 * i for i in range(5)]
    nw, nh = 168, 72
    bands = [(40, "STAGE 1 · CANDIDATE VIDEOS"), (208, "STAGE 2 · EVENTS IN EACH VIDEO"), (376, "STAGE 3 · SEQUENCES")]
    for by, label in bands:
        g.zone(232, by, 1008, 128, label, lx=136)
    stages = [
        [("Top-M per event", ["visual events only", "scoped vector search", "grouped by video"], "backend"),
         ("DP over events", ["D_k(f) = s_k(f)", "+ max D_k-1(g)", "where t(g) < t(f)"], "focal"),
         ("OCR / ASR matches", ["text events", "→ extra videos"], "backend"),
         ("Top videos", ["DP ranking", "+ text-backed videos"], "backend")],
        [("Vector query", ["filter video_id = V", "frame > previous"], "backend"),
         ("Cross-modal boost", ["OCR within W frames", "or inside ASR segment", "score × (1 + β)"], "focal"),
         ("Inject OCR frames", ["for text-only events"], "backend"),
         ("Candidates per event", ["budget by N"], "backend")],
        [("NMS", ["≥ 15 frames apart"], "backend"),
         ("Softmax weights", ["p_i(f) per event"], "backend"),
         ("Enumerate", ["one frame per event", "t1 < … < tN", "gaps ≤ Δ"], "backend"),
         ("Rank", ["by ∏ p_i(f_i)", "sequences per video"], "backend"),
         ("Result", ["video + keyframe", "+ time per event"], "plain")],
    ]
    for (by, _), nodes in zip(bands, stages):
        ny = by + 32
        cy = ny + nh / 2
        for i in range(len(nodes) - 1):
            g.wire([(cols[i] + nw, cy), (cols[i + 1], cy)])
    # input -> stage 1, and stage-to-stage hand-offs through the band gaps
    g.wire([(208, 108), (256, 108)])
    c3 = cols[3] + nw / 2
    c0 = cols[0] + nw / 2
    g.wire([(c3, 144), (c3, 188), (c0, 188), (c0, 240)]); g.lab_h(637, 188, "PER VIDEO V")
    g.wire([(c3, 312), (c3, 356), (c0, 356), (c0, 408)]); g.lab_h(637, 356, "PER EVENT")

    g.node(40, 72, 168, 72, "Ordered query", ["E1 visual · E2 vis+OCR", "E3 ASR only … EN", "max gap Δ"])
    for (by, _), nodes in zip(bands, stages):
        for i, (name, subs, kind) in enumerate(nodes):
            g.node(cols[i], by + 32, nw, nh, name, subs, kind)
    g.annotate(232, 534, ["Every vector query carries the department scope filter (video_id in granted collections)."])
    return "16_temporal_pipeline.html", g.page(
        "Pipeline · D16", "Ordered-event retrieval pipeline",
        "An ordered query passes through three stages: candidate videos found by dynamic programming over "
        "visual events plus OCR/ASR matches, per-video event candidates boosted by cross-modal evidence, and "
        "sequence enumeration ranked by the product of per-event softmax weights.",
    )


def d15() -> tuple[str, str]:
    g = new("d15-preprocessing", 656)
    ca = [64, 300, 536, 772, 1008]
    cb = [64, 368, 672, 976]
    w = 208
    g.zone(40, 40, 1200, 376, "TIER A · OFFLINE · GPU BATCH")
    g.zone(40, 448, 1200, 168, "TIER B · ONLINE", lx=140)
    for i in range(3):
        g.wire([(ca[i] + w, 100), (ca[i + 1], 100)])
    centres = [c + w / 2 for c in ca[:3]]
    # fan-out bus from keyframes to the three extractors
    g.wire([(876, 128), (876, 160), (168, 160)], "bus")
    for cx in centres:
        g.wire([(cx, 160), (cx, 192)])
        g.wire([(cx, 256), (cx, 288)], "bus")
    g.wire([(168, 288), (640, 288)], "bus")
    g.dot(168, 288)
    g.wire([(168, 288), (168, 320)])
    g.wire([(168, 392), (168, 480)]); g.lab_v(168, 436, "PACKAGE FOLDER")
    g.wire([(272, 520), (368, 520)])
    g.wire([(576, 520), (672, 520)], "accent"); g.lab_h(624, 520, "VALID RECORDS", color=ACCENT)
    g.wire([(880, 520), (976, 520)])

    g.node(ca[0], 72, w, 56, "Raw videos", ["source footage"])
    g.node(ca[1], 72, w, 56, "Shot detection", ["TransNetV2 + KDE-GMM"], "backend")
    g.node(ca[2], 72, w, 56, "Keyframe selection", ["MobileNetV2 + K-Means", "K = 3 per shot"], "backend")
    g.node(ca[3], 72, w, 56, "Keyframes", ["+ timestamps"], "store", shape="box")
    extractors = [
        ("Embeddings", ["BEiT-3 · Jina · PE · CLIP"]),
        ("OCR", ["multi-stage OCR"]),
        ("ASR segments", ["Whisper family"]),
    ]
    for i, (name, subs) in enumerate(extractors):
        g.node(ca[i], 192, w, 64, name, subs, "backend")
    g.node(ca[0], 320, w, 72, "Collection package", ["collection.json", "keyframes/ ocr/ asr/", "vectors/"], "store", shape="box")

    g.node(cb[0], 480, w, 80, "Import", ["archive manager", "state: Preparing"], "backend")
    g.node(cb[1], 480, w, 80, "Validate", ["references · timestamps", "images · vector size", "→ Ready / Failed"], "focal")
    g.node(cb[2], 480, w, 80, "MongoDB · Qdrant", ["keyframe storage", "valid records only"], "store")
    g.node(cb[3], 480, w, 80, "Publish to department", ["state: Published", "→ searchable"], "backend")
    g.annotate(368, 594, ["A failed validation leaves the currently published version untouched."])
    return "15_preprocessing_pipeline.html", g.page(
        "Pipeline · D15", "Preprocessing and collection publishing",
        "Offline, raw videos are cut into shots, keyframes are selected and three extractors produce a "
        "collection package; online, an archive manager imports, validates and loads the valid records, "
        "then publishes the collection to a department.",
    )


def d11() -> tuple[str, str]:
    g = new("d11-data-model", 680)
    g.zone(40, 40, 1200, 208, "ACCESS CONTROL · MONGODB")
    g.zone(40, 272, 1200, 368, "MEDIA INDEX · MONGODB + QDRANT", lx=200)

    g.rel_h(264, 352, 112, "1", "N", "SCOPE OF")
    g.rel_h(592, 680, 112, "N", "1", "HELD BY")
    g.rel_h(920, 1008, 112, "N", "1", "HAS ROLE")
    g.rel_v(164, 172, 304, "1", "N", "OWNS", kind="accent-line", color=ACCENT)
    g.rel_h(264, 352, 344, "1", "N", "CONTAINS")
    g.rel_h(552, 640, 344, "1", "N", "HAS")
    g.rel_h(880, 968, 344, "1", "N", "EMBEDDED AS")
    g.rel_v(452, 422, 462, "1", "N", "TRANSCRIPT")

    g.entity(64, 72, 200, "Department", [("# id", "string"), ("name", "string"), ("description", "text")])
    g.entity(352, 72, 240, "DepartmentGrant", [("# username", "→ User"), ("# department_id", "→ Dept"),
                                                ("granted_by", "username"), ("granted_at", "datetime")])
    g.entity(680, 72, 240, "User", [("# username", "string"), ("password_hash", "bcrypt"), ("display_name", "string"),
                                     ("→ role", "enum"), ("status", "enum"), ("last_login_at", "datetime")])
    g.entity(1008, 72, 208, "Role", [("# name", "enum"), ("permissions", "string[]"), ("· department_user", ""),
                                      ("· archive_manager", ""), ("· administrator", "")], stereo="code")
    g.entity(64, 304, 200, "Collection", [("# id", "e.g. L21"), ("→ department_id", "string"), ("state", "enum (5)"),
                                           ("version", "int"), ("modes", "string[]"), ("models", "string[]"),
                                           ("video_ids", "string[]"), ("published_at", "datetime")],
             eyebrow="ENTITY · SCOPE UNIT", focal=True)
    g.entity(352, 304, 200, "Video", [("# video_id", "string"), ("→ collection", "id prefix"), ("fps", "float"),
                                       ("video_url", "string")], eyebrow="ENTITY · LOGICAL")
    g.entity(640, 304, 240, "Keyframe", [("# video_id", "string"), ("# frame_id", "int"), ("keyframe_order", "int"),
                                          ("frame_stamp", "seconds"), ("path", "string"), ("ocr_text", "text"),
                                          ("collection_id", "string")],
             eyebrow="ENTITY · OCR_METADATA")
    g.entity(968, 304, 248, "VectorPoint", [("# id", "global index"), ("collection", "beit3|jina|pe"),
                                             ("vector", "float[d]"), ("payload.video_id", "string"),
                                             ("payload.frame_id", "int"), ("payload.path", "string")],
             eyebrow="QDRANT POINT")
    g.entity(352, 462, 200, "ASRSegment", [("# id", "string"), ("→ video_id", "string"), ("t_start · t_end", "sec"),
                                            ("frame_start · end", "int"), ("text", "text")])
    g.annotate(640, 534, ["Joins across stores use (video_id, frame_id),",
                          "never the Qdrant index; a collection is the",
                          "video_id prefix (L21_V001 → L21)."])
    return "11_data_model.html", g.page(
        "Data model · D11", "Data model",
        "Users hold one role and department grants; departments own collections, collections contain "
        "videos, videos have keyframes and ASR segments, and each keyframe has one vector point per model.",
    )


def d10() -> tuple[str, str]:
    g = new("d10-deployment", 624)
    g.zone(40, 40, 200, 168, "CLIENT", dashed=True)
    g.zone(280, 40, 640, 544, "DOCKER COMPOSE · HOST", dashed=True)
    g.zone(960, 40, 280, 544, "HOST FILESYSTEM", dashed=True)

    g.wire([(216, 140), (304, 140)], "link"); g.lab_h(260, 140, "HTTP :8088")
    g.wire([(432, 184), (432, 256)]); g.lab_v(432, 220, "/API/ :5000")
    g.wire([(560, 140), (640, 140)]); g.lab_h(600, 140, "/FRAMES/")
    g.wire([(896, 140), (984, 140)], "link"); g.lab_h(940, 140, "KEYFRAMES")
    g.wire([(560, 272), (984, 272)], "link"); g.lab_h(600, 272, "READ-ONLY")
    g.wire([(560, 348), (640, 348)]); g.lab_h(600, 348, "VECTORS")
    g.wire([(432, 376), (432, 508), (640, 508)]); g.lab_h(536, 508, "METADATA", below=True)
    g.wire([(896, 348), (984, 348)], "link"); g.lab_h(940, 348, "VECTORS")
    g.wire([(896, 508), (984, 508)], "link"); g.lab_h(940, 508, "METADATA")

    g.dnode(64, 108, 152, 64, "CLIENT", "User device", "", subs=["web browser"])
    g.dnode(304, 96, 256, 88, "CONTAINER", "frontend", ":8088 → 80", [("Nginx + React", "local")], kind="focal")
    g.dnode(640, 96, 256, 88, "CONTAINER", "frame-server", "127.0.0.1:8081", [("Express", "local")])
    g.dnode(304, 256, 256, 120, "CONTAINER", "backend-api", "127.0.0.1:5000", [("Flask API", "local")],
            ["encoders · ordered events", "metadata controllers"])
    g.dnode(640, 304, 256, 88, "CONTAINER", "qdrant", ":6333 · :6334", [("qdrant/qdrant", "latest")])
    g.dnode(640, 464, 256, 88, "CONTAINER", "mongodb", ":27017", [("Atlas Local", "preview")])

    g.node(984, 96, 232, 192, "Runtime bind mounts",
           ["checkpoints · metadata", "keyframes · videos", "packages", "mounted read-only"], "store", tag="BIND")
    g.node(984, 304, 232, 88, "Qdrant storage", ["runtime-data/", "qdrant_storage"], "store", tag="BIND")
    g.node(984, 464, 232, 88, "Mongo named volumes", ["data · config · mongot"], "store", tag="VOLUME")
    return "10_deployment.html", g.page(
        "Deployment · D10", "Docker Compose deployment",
        "A browser reaches the Nginx frontend container on port 8088; Nginx proxies /api/ to backend-api "
        "and /frames/ to frame-server, which bind-mount runtime assets read-only, while qdrant and mongodb "
        "persist to a host bind mount and named volumes.",
    )


BACKEND = "html"


def new(slug: str, h: int):
    if BACKEND == "drawio":
        from editorial_drawio import Dio
        return Dio(slug, h)
    return Svg(slug, h)


BUILDERS = {"d09": d09, "d16": d16, "d15": d15, "d11": d11, "d10": d10}

if __name__ == "__main__":
    args = sys.argv[1:]
    if "--drawio" in args:
        args.remove("--drawio")
        BACKEND = "drawio"
    for k in args or list(BUILDERS):
        name, text = BUILDERS[k]()
        if BACKEND == "drawio":
            name = name.replace(".html", "_v2.drawio")
        (OUT / name).write_text(text, encoding="utf-8")
        print("wrote", OUT / name)
    for w in WARN:
        print("WARN", w)
