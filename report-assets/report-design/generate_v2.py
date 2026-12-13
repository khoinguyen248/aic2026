"""Second-generation report diagrams: skill-style layouts in the house draw.io style.

    python report-assets/report-design/generate_v2.py [key ...]

Writes diagrams/<name>_v2.drawio. Rules followed (diagram-design skill):
orthogonal connectors with explicit corner points, no connector crossing a box it does
not connect, fanned ports, actors aligned with what they use, no page title.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from drawio_lib import AMBER, BLUE, GREEN, GREY, RED, Diagram, _attr  # noqa: E402

OUT = Path(__file__).parent / "diagrams"


def E(d, s, t, kind="arrow", label="", pts=None, ex=None, en=None):
    return d.edge(s, t, label, kind, points=pts, exit=ex, entry=en, extra="edgeStyle=none;")


def mult(d, edge_id, text, at_end=True, dx=0, dy=-12):
    """Multiplicity label pinned just outside one end of an association."""
    cid = d._id()
    d.cells.append(
        f'<mxCell id="{cid}" value="{_attr(text)}" style="edgeLabel;html=1;resizable=0;fontFamily=Arial;'
        f'fontSize=14;fontColor=#233444;labelBackgroundColor=none;" vertex="1" connectable="0" parent="{edge_id}">'
        f'<mxGeometry x="{1 if at_end else -1}" relative="1" as="geometry"><mxPoint x="{dx}" y="{dy}" as="offset"/>'
        f'</mxGeometry></mxCell>')


def cls_h(attrs, methods=(), stereo=""):
    rows = len(attrs) + len(methods) + (1 if stereo else 0) + 1
    return 30 + rows * 21 + (8 if methods else 0)


def lane(d, x, w, h, name):
    d.frame(x, 20, w, h, name, fill=GREY, title_h=40)


# =========================================================================== use cases
def uc_overall():
    d = Diagram("01_use_case_v2", "", 1760, 960)
    d.frame(300, 40, 1240, 860, "Multimodal Video Retrieval System", fill=BLUE)
    xs = [370, 660, 950, 1240]
    W = 240
    acc = d.frame(340, 100, 1160, 150, "Access and administration", fill=GREY, title_h=34, size=16)
    d.usecase(xs[0], 152, W, 70, "UC-01 Sign in")
    d.usecase(xs[1], 152, W, 70, "UC-02 Sign out")
    uc14 = d.usecase(xs[2], 152, W, 70, "UC-12 Manage users,\nroles, and grants")
    deps = d.usecase(xs[3], 152, W, 70, "Manage departments")
    E(d, deps, uc14, "extend", ex=(0, 0.5), en=(1, 0.5))

    srch = d.frame(340, 280, 1160, 250, "Search", fill=GREY, title_h=34, size=16)
    uc08 = d.usecase(xs[0], 330, W, 70, "UC-06 Filter semantic\nresults by evidence")
    uc03 = d.usecase(xs[1], 330, W, 70, "UC-03 Search by visual\ndescription")
    d.usecase(xs[0], 430, W, 70, "UC-04 Search on-screen\ntext (OCR)")
    d.usecase(xs[1], 430, W, 70, "UC-05 Search speech\n(ASR)")
    uc09 = d.usecase(xs[3], 430, W, 70, "UC-07 Retrieve ordered\nevents")
    E(d, uc08, uc03, "include", ex=(1, 0.5), en=(0, 0.5))

    insp = d.frame(340, 560, 1160, 140, "Inspection and playback", fill=GREY, title_h=34, size=16)
    d.usecase(xs[0], 612, W, 70, "UC-08 Inspect a result\nand its neighbours")
    uc11 = d.usecase(xs[3], 612, W, 70, "UC-09 Play the video\nat the timestamp")

    coll = d.frame(340, 730, 1160, 140, "Collection management", fill=GREY, title_h=34, size=16)
    d.usecase(xs[0], 782, W, 70, "UC-10 Import and validate\na collection")
    d.usecase(xs[1], 782, W, 70, "UC-11 Publish or withdraw\na collection")

    ad = d.actor(90, 135, "Administrator")
    du = d.actor(90, 365, "Department user")
    am = d.actor(90, 760, "Archive manager")
    vh = d.actor(1620, 607, "«system»\nVideo host")
    E(d, ad, acc, "assoc", ex=(1, 0.5), en=(0, 0.5))
    E(d, du, acc, "assoc", pts=[(230, 389), (230, 230)], ex=(1, 0.3), en=(0, 130 / 150))
    E(d, du, srch, "assoc", ex=(1, 0.5), en=(0, 0.5))
    E(d, du, insp, "assoc", pts=[(260, 425), (260, 630)], ex=(1, 0.75), en=(0, 0.5))
    E(d, am, coll, "assoc", ex=(1, 0.5), en=(0, 0.5))
    E(d, am, du, "gen", pts=[(30, 800), (30, 405)], ex=(0, 0.5), en=(0, 0.5))
    E(d, vh, uc11, "assoc", ex=(0, 0.5), en=(1, 0.5))
    d.text(30, 915, 1500, 30, "An association to a package applies to every use case in it. Every use case except UC-01 "
           "requires an authenticated user; an archive manager inherits all department-user use cases.",
           size=14, align="left", italic=True)
    return d


def uc_search():
    d = Diagram("01a_uc_search_v2", "", 1400, 780)
    d.frame(280, 40, 900, 700, "Search module", fill=BLUE)
    r = [100 + 100 * i for i in range(7)]
    c1, c2, W = 340, 760, 300
    img = d.usecase(c1, r[0], W, 70, "Search by example image")
    uc03 = d.usecase(c1, r[1], W, 70, "UC-03 Search by visual\ndescription")
    uc08 = d.usecase(c1, r[2], W, 70, "UC-06 Filter semantic results\nby evidence")
    uc05 = d.usecase(c1, r[3], W, 70, "UC-04 Search on-screen text")
    uc06 = d.usecase(c1, r[4], W, 70, "UC-05 Search speech")
    uc09 = d.usecase(c1, r[5], W, 70, "UC-07 Retrieve ordered\nevents")
    rrf = d.usecase(c2, r[2], W, 70, "Fuse ranked lists (RRF)")
    E(d, img, uc03, "extend", ex=(0.5, 1), en=(0.5, 0))
    E(d, uc08, uc03, "include", ex=(0.5, 0), en=(0.5, 1))
    E(d, rrf, uc08, "extend", ex=(0, 0.5), en=(1, 0.5))
    du = d.actor(90, 445, "Department user")
    for uc, yc in ((uc03, 235), (uc08, 335), (uc05, 435), (uc06, 535), (uc09, 635)):
        E(d, du, uc, "assoc", pts=[(220, 485), (220, yc)], ex=(1, 0.5), en=(0, 0.5))
    return d


def uc_inspection():
    d = Diagram("01b_uc_inspection_v2", "", 1180, 700)
    d.frame(260, 40, 880, 460, "Inspection and playback", fill=BLUE)
    nb = d.usecase(320, 100, 320, 70, "View neighbouring keyframes")
    uc10 = d.usecase(320, 220, 320, 80, "UC-08 Inspect a result\nand its evidence")
    uc11 = d.usecase(320, 360, 320, 80, "UC-09 Play the video\nat the timestamp")
    auth = d.usecase(760, 225, 320, 70, "Authorize resource\n(department scope)", fill=GREY)
    E(d, nb, uc10, "extend", ex=(0.5, 1), en=(0.5, 0))
    E(d, uc10, auth, "include", ex=(1, 0.5), en=(0, 0.5))
    E(d, uc11, auth, "include", pts=[(920, 400)], ex=(1, 0.5), en=(0.5, 1))
    du = d.actor(90, 290, "Department user")
    E(d, du, uc10, "assoc", pts=[(210, 314), (210, 260)], ex=(1, 0.3), en=(0, 0.5))
    E(d, du, uc11, "assoc", pts=[(210, 346), (210, 400)], ex=(1, 0.7), en=(0, 0.5))
    vh = d.actor(458, 540, "«system»\nVideo host")
    E(d, vh, uc11, "assoc", ex=(0.5, 0), en=(0.5, 1))
    return d


def uc_collection():
    d = Diagram("01c_uc_collection_v2", "", 1360, 540)
    d.frame(260, 40, 860, 440, "Collection management", fill=BLUE)
    uc12 = d.usecase(320, 100, 330, 80, "UC-10 Import and validate\na collection")
    val = d.usecase(760, 105, 300, 70, "Validate package records", fill=GREY)
    uc13 = d.usecase(320, 230, 330, 80, "UC-11 Publish or withdraw\na collection")
    dep = d.usecase(760, 235, 300, 70, "Assign department", fill=GREY)
    lst = d.usecase(320, 360, 330, 75, "View collections and\nsearch modes")
    E(d, uc12, val, "include", ex=(1, 0.5), en=(0, 0.5))
    E(d, uc13, dep, "include", ex=(1, 0.5), en=(0, 0.5))
    am = d.actor(90, 230, "Archive manager")
    E(d, am, uc12, "assoc", pts=[(210, 250), (210, 140)], ex=(1, 0.25), en=(0, 0.5))
    E(d, am, uc13, "assoc", ex=(1, 0.5), en=(0, 0.5))
    E(d, am, lst, "assoc", pts=[(210, 290), (210, 397)], ex=(1, 0.75), en=(0, 0.5))
    off = d.actor(1220, 100, "«system»\nOffline pipeline")
    E(d, off, val, "dep", "produces package", ex=(0, 0.5), en=(1, 0.5))
    return d


def uc_access():
    d = Diagram("01d_uc_access_v2", "", 1200, 640)
    d.frame(260, 40, 900, 560, "Access and administration", fill=BLUE)
    uc01 = d.usecase(320, 100, 300, 70, "UC-01 Sign in")
    uc02 = d.usecase(320, 210, 300, 70, "UC-02 Sign out")
    uc14 = d.usecase(320, 360, 300, 80, "UC-12 Manage users,\nroles, and grants")
    dep = d.usecase(780, 365, 300, 70, "Manage departments")
    dis = d.usecase(780, 480, 300, 70, "Disable an account")
    E(d, dep, uc14, "extend", ex=(0, 0.5), en=(1, 0.5))
    E(d, dis, uc14, "extend", pts=[(470, 515)], ex=(0, 0.5), en=(0.5, 1))
    user = d.actor(90, 150, "User")
    ad = d.actor(90, 360, "Administrator")
    E(d, user, uc01, "assoc", pts=[(210, 174), (210, 135)], ex=(1, 0.3), en=(0, 0.5))
    E(d, user, uc02, "assoc", pts=[(210, 206), (210, 245)], ex=(1, 0.7), en=(0, 0.5))
    E(d, ad, uc14, "assoc", ex=(1, 0.5), en=(0, 0.5))
    E(d, ad, user, "gen", pts=[(40, 400), (40, 190)], ex=(0, 0.5), en=(0, 0.5))
    d.text(720, 100, 420, 150, "«User» stands for any signed-in account:\nDepartment user, Archive manager,\n"
           "or Administrator. Only the Administrator\nholds the user.manage permission.", size=14, align="left", italic=True)
    return d


# =========================================================================== activities
def act_search():
    d = Diagram("02_activity_search_v2", "", 1440, 1280)
    for x, w, name in [(20, 320, "Department user"), (340, 380, "React interface"),
                       (720, 380, "API / retrieval"), (1100, 320, "Media")]:
        lane(d, x, w, 1240, name)
    s = d.start(165, 90)
    a = d.box(40, 150, 280, 80, "Choose a mode and\nenter query / constraints")
    q1 = d.decision(455, 270, "Input valid?")
    fb = d.box(390, 420, 280, 70, "Show input feedback", fill=AMBER)
    disp = d.box(760, 410, 300, 90, "Dispatch selected search\nVisual · OCR · ASR ·\nordered events")
    rec = d.box(390, 550, 280, 80, "Receive frames, segments\nor ordered-event combinations")
    q2 = d.decision(455, 680, "Hybrid\nfilter?")
    flt = d.box(760, 820, 300, 80, "Filter current candidates\nPreserve semantic order")
    ren = d.box(390, 940, 280, 80, "Render results and evidence\nShow explicit empty/error states")
    ch = d.box(40, 1070, 280, 80, "Choose a result\nand inspect its context")
    ld = d.box(1120, 1070, 280, 80, "Load frame / open video\nat the stored timestamp", fill=GREEN)
    e = d.end(1243, 1190)
    E(d, s, a, ex=(0.5, 1), en=(0.5, 0))
    E(d, a, q1, pts=[(530, 190)], ex=(1, 0.5), en=(0.5, 0))
    E(d, q1, fb, label="No", ex=(0.5, 1), en=(0.5, 0))
    E(d, q1, disp, label="Yes", pts=[(910, 310)], ex=(1, 0.5), en=(0.5, 0))
    E(d, fb, a, label="Correct input", pts=[(180, 455)], ex=(0, 0.5), en=(0.5, 1))
    E(d, disp, rec, pts=[(910, 590)], ex=(0.5, 1), en=(1, 0.5))
    E(d, rec, q2, ex=(0.5, 1), en=(0.5, 0))
    E(d, q2, flt, label="Yes", pts=[(910, 720)], ex=(1, 0.5), en=(0.5, 0))
    E(d, q2, ren, label="No", ex=(0.5, 1), en=(0.5, 0))
    E(d, flt, ren, pts=[(910, 980)], ex=(0.5, 1), en=(1, 0.5))
    E(d, ren, ch, pts=[(180, 980)], ex=(0, 0.5), en=(0.5, 0))
    E(d, ch, ld, ex=(1, 0.5), en=(0, 0.5))
    E(d, ld, e, ex=(0.5, 1), en=(0.5, 0))
    return d


def act_collection():
    d = Diagram("02b_activity_collection_v2", "", 1520, 1400)
    for x, w, name in [(20, 420, "Offline preprocessing pipeline"), (440, 420, "Archive manager"), (860, 640, "System")]:
        lane(d, x, w, 1350, name)
    s = d.start(215, 80)
    a1 = d.box(70, 130, 320, 70, "Detect shots\n(TransNetV2 + KDE-GMM threshold)")
    a2 = d.box(70, 240, 320, 70, "Select keyframes\n(MobileNetV2 features + K-Means)")
    a3 = d.box(70, 350, 320, 80, "Extract embeddings, OCR text,\nand speech segments")
    a4 = d.box(70, 470, 320, 70, "Write collection package", fill=GREEN)
    b1 = d.box(490, 470, 320, 70, "Import package\n(collection ID, package folder)")
    c1 = d.box(1020, 470, 320, 70, "Create collection: state Preparing")
    c2 = d.box(1020, 580, 320, 90, "Load records; validate references,\ntimestamps, images, vector size\n(state Validating)")
    q1 = d.decision(1105, 710, "Valid?")
    c3 = d.box(890, 840, 240, 90, "State Failed;\nkeep previous data;\nreport errors", fill=RED)
    c4 = d.box(1230, 840, 240, 90, "Replace collection\nrecords; state Ready", fill=GREEN)
    b2 = d.box(490, 850, 320, 70, "Review validation report")
    e1 = d.end(633, 960)
    b3 = d.box(490, 1070, 320, 70, "Choose department\nand publish")
    q2 = d.decision(1095, 1060, "Grant for this\ndepartment?", w=170, h=90)
    c5 = d.box(890, 1200, 240, 60, "Deny (403)", fill=RED)
    c6 = d.box(1230, 1195, 240, 80, "State Published;\nsearchable by the department", fill=GREEN)
    e3 = d.end(993, 1300)
    e2 = d.end(1333, 1305)
    for x, y in [(s, a1), (a1, a2), (a2, a3), (a3, a4), (c1, c2), (c2, q1), (b2, e1), (c5, e3), (c6, e2)]:
        E(d, x, y, ex=(0.5, 1), en=(0.5, 0))
    E(d, a4, b1, ex=(1, 0.5), en=(0, 0.5))
    E(d, b1, c1, ex=(1, 0.5), en=(0, 0.5))
    E(d, q1, c3, label="No", pts=[(1010, 750)], ex=(0, 0.5), en=(0.5, 0))
    E(d, q1, c4, label="Yes", pts=[(1350, 750)], ex=(1, 0.5), en=(0.5, 0))
    E(d, c3, b2, ex=(0, 0.5), en=(1, 0.5))
    E(d, c4, b3, pts=[(1350, 1030), (650, 1030)], ex=(0.5, 1), en=(0.5, 0))
    E(d, b3, q2, ex=(1, 0.5), en=(0, 0.5))
    E(d, q2, c5, label="No", pts=[(1010, 1105)], ex=(0, 0.5), en=(0.5, 0))
    E(d, q2, c6, label="Yes", pts=[(1350, 1105)], ex=(1, 0.5), en=(0.5, 0))
    return d


def act_access_admin():
    d = Diagram("02c_activity_access_admin_v2", "", 1160, 1100)
    lane(d, 20, 520, 1050, "Administrator")
    lane(d, 540, 600, 1050, "System")
    s = d.start(265, 80)
    a1 = d.box(120, 130, 320, 60, "Open Administration")
    a2 = d.box(120, 230, 320, 60, "Create or select a user")
    a3 = d.box(120, 330, 320, 80, "Set role, status, department\ngrants, optional new password")
    b1 = d.box(680, 330, 320, 80, "Validate username, role,\ndepartments, password length")
    q1 = d.decision(765, 460, "Valid?")
    b2 = d.box(120, 465, 320, 70, "Read the validation message", fill=AMBER)
    q2 = d.decision(750, 600, "Removes own or last\nadministrator?", w=180, h=100)
    b3 = d.box(120, 615, 320, 70, "Change refused", fill=RED)
    e2 = d.end(263, 730)
    b4 = d.box(670, 760, 340, 90, "Hash password with bcrypt;\nsave user and grants;\nrecord who changed what")
    b5 = d.box(670, 890, 340, 70, "Policy applies on the user's\nnext request", fill=GREEN)
    e = d.end(823, 1000)
    for x, y in [(s, a1), (a1, a2), (a2, a3), (b1, q1), (b4, b5), (b5, e), (b3, e2)]:
        E(d, x, y, ex=(0.5, 1), en=(0.5, 0))
    E(d, a3, b1, ex=(1, 0.5), en=(0, 0.5))
    E(d, q1, b2, label="No", ex=(0, 0.5), en=(1, 0.5))
    E(d, b2, a3, pts=[(70, 500), (70, 370)], ex=(0, 0.5), en=(0, 0.5))
    E(d, q1, q2, label="Yes", ex=(0.5, 1), en=(0.5, 0))
    E(d, q2, b3, label="Yes", ex=(0, 0.5), en=(1, 0.5))
    E(d, q2, b4, label="No", ex=(0.5, 1), en=(0.5, 0))
    return d


# =========================================================================== classes
def class_domain():
    d = Diagram("14_class_diagram_v2", "", 1920, 1080)

    def C(x, y, w, name, attrs, methods=(), stereo=""):
        return d.uml_class(x, y, w, name, attrs, methods, stereotype=stereo)

    u_a = ["- username : String", "- passwordHash : String", "- displayName : String",
           "- status : AccountStatus", "- lastLoginAt : DateTime"]
    u_m = ["+ checkPassword(plain) : Boolean", "+ isActive() : Boolean"]
    u = C(40, 40, 380, "User", u_a, u_m)
    g_a = ["- grantedBy : String", "- grantedAt : DateTime"]
    g = C(500, 40, 400, "DepartmentGrant", g_a)
    dp_a = ["- id : String", "- name : String", "- description : String"]
    dep = C(980, 40, 380, "Department", dp_a)
    c_a = ["- id : String", "- state : CollectionState", "- version : Integer", "- modes : Set<SearchMode>",
           "- models : Set<String>"]
    c_m = ["+ validate() : ValidationReport", "+ publish(dept : Department)", "+ withdraw()", "+ supports(mode) : Boolean"]
    col = C(1440, 40, 420, "Collection", c_a, c_m)
    r = C(40, 320, 380, "Role", ["- name : String", "- permissions : Set<Permission>"], ["+ allows(action) : Boolean"])
    p = C(500, 320, 400, "Principal", ["- username : String", "- role : String", "- departments : Set<String>",
                                       "- collections : Set<String>", "- videoIds : Set<String>"],
          ["+ can(permission) : Boolean", "+ mayAccessVideo(videoId) : Boolean"], "value object")
    v = C(1440, 370, 420, "Video", ["- videoId : String", "- fps : Float", "- videoUrl : String"])
    k = C(980, 640, 380, "Keyframe", ["- frameId : Integer", "- order : Integer", "- timestamp : Float",
                                      "- imagePath : String"], ["+ key() : KeyframeKey"])
    a = C(1440, 640, 420, "AsrSegment", ["- tStart, tEnd : Float", "- frameStart, frameEnd : Integer", "- text : String"],
          ["+ contains(frameId) : Boolean"])
    o = C(500, 640, 400, "OcrRecord", ["- text : String"])
    C(40, 520, 380, "SearchQuery", ["- text : String", "- image : Image", "- model : String", "- topK : Integer",
                                    "- filters : List<EvidenceFilter>"])
    C(40, 780, 380, "EventQuery", ["- events : List<EventCue>", "- maxGapSeconds : Float"], ["+ validate() : Boolean"])
    sr = C(980, 900, 380, "SearchResult", ["- keyframe : Keyframe", "- score : Float", "- matchedModes : Set<SearchMode>"])
    es = C(1440, 900, 420, "EventSequence", ["- video : Video", "- frames : List<Keyframe>", "- score : Float"],
           ["+ isValid(maxGap) : Boolean"])
    hu, hg, hd, hc = cls_h(u_a, u_m), cls_h(g_a), cls_h(dp_a), cls_h(c_a, c_m)
    e = E(d, u, g, "assoc", ex=(1, 60 / hu), en=(0, 60 / hg)); mult(d, e, "1", False, 14); mult(d, e, "0..*", True, -22)
    e = E(d, g, dep, "assoc", ex=(1, 60 / hg), en=(0, 60 / hd)); mult(d, e, "0..*", False, 22); mult(d, e, "1", True, -12)
    e = E(d, dep, col, "assoc", ex=(1, 60 / hd), en=(0, 60 / hc)); mult(d, e, "1", False, 14); mult(d, e, "0..*", True, -22)
    e = E(d, u, r, "open", "role", ex=(0.5, 1), en=(0.5, 0)); mult(d, e, "1", True, 14, -16)
    E(d, u, p, "dep", "«create»", pts=[(700, 215)], ex=(1, (215 - 40) / hu), en=(0.5, 0))
    e = E(d, col, v, "comp", ex=(0.5, 1), en=(0.5, 0)); mult(d, e, "1..*", True, 24, -16)
    hv = cls_h(["a", "b", "c"])
    e = E(d, v, k, "comp", pts=[(1170, 370 + hv / 2)], ex=(0, 0.5), en=(0.5, 0)); mult(d, e, "1..*", True, 24, -16)
    e = E(d, v, a, "comp", ex=(0.5, 1), en=(0.5, 0)); mult(d, e, "0..*", True, 24, -16)
    hk = cls_h(["a"] * 4, ["m"])
    ho = cls_h(["a"])
    e = E(d, k, o, "assoc", ex=(0, (ho / 2) / hk), en=(1, 0.5)); mult(d, e, "0..1", True, 22, -12)
    E(d, sr, k, "open", ex=(0.5, 0), en=(0.5, 1))
    hes = cls_h(["a", "b", "c"], ["m"])
    E(d, es, v, "open", pts=[(1890, 900 + hes / 2), (1890, 370 + hv / 2)], ex=(1, 0.5), en=(1, 0.5))
    return d


def class_services():
    d = Diagram("14b_class_services_v2", "", 1680, 1020)

    def C(x, y, name, attrs, methods, stereo="service"):
        return d.uml_class(x, y, 470, name, attrs, methods, stereotype=stereo)

    mw = C(40, 40, "AuthMiddleware", [], ["+ authenticate(request)", "+ checkPermission(path, principal)",
                                          "+ filterResponse(response, principal)"], "component")
    pol = C(600, 40, "PolicyEvaluator", ["- store : PolicyStore"],
            ["+ principalOf(token) : Principal", "+ permittedCollections(user) : Set<String>",
             "+ authorize(user, action, resource) : Decision"])
    med = C(1160, 40, "MediaResolver", [], ["+ frameDetail(key, user)", "+ neighbours(key, radius, user)",
                                            "+ authorizeMedia(uri, user) : Boolean"])
    colsvc = C(600, 300, "CollectionService", [], ["+ importPackage(id, folder) : ValidationReport",
                                                   "+ validate(records) : ValidationReport",
                                                   "+ publish(collection, department)", "+ withdraw(collection)"])
    sem = C(40, 560, "SemanticSearchService", ["- registry : ModelRegistry", "- qdrant : QdrantClient"],
            ["+ search(query, scope) : List<SearchResult>", "+ searchImage(image, scope) : List<SearchResult>"])
    ordd = C(600, 560, "OrderedEventService", ["- topM, topVideos, maxCombos", "- boost β, window W"],
             ["+ selectVideos(eventQuery, scope)", "+ localizeEvents(video, eventQuery)",
              "+ buildSequences(candidates, maxGap)"])
    evi = C(1160, 560, "EvidenceSearchService", ["- db : MongoDatabase"],
            ["+ searchOcr(text, scope)", "+ searchAsr(text, scope)"])
    reg = C(40, 860, "ModelRegistry", ["- models : Map<String, Encoder>"],
            ["+ encodeText(text, model) : Vector", "+ encodeImage(image, model) : Vector"], "")
    hyb = C(1160, 860, "HybridRanker", [], ["+ filter(candidates, filters) : List<SearchResult>",
                                            "+ fuse(lists, k = 60) : List<SearchResult>"])
    h_mw, h_pol = cls_h([], ["a"] * 3, "c"), cls_h(["a"], ["m"] * 3, "s")
    E(d, mw, pol, "dep", ex=(1, 80 / h_mw), en=(0, 80 / h_pol))
    E(d, med, pol, "dep", ex=(0, 80 / h_mw), en=(1, 80 / h_pol))
    E(d, colsvc, pol, "dep", ex=(0.5, 0), en=(0.5, 1))
    h_sem, h_ord, h_evi = cls_h(["a"] * 2, ["m"] * 2, "s"), cls_h(["a"] * 2, ["m"] * 3, "s"), cls_h(["a"], ["m"] * 2, "s")
    E(d, ordd, sem, "dep", ex=(0, 74 / h_ord), en=(1, 74 / h_sem))
    E(d, ordd, evi, "dep", ex=(1, 74 / h_ord), en=(0, 74 / h_evi))
    E(d, sem, reg, "dep", ex=(0.35, 1), en=(0.35, 0))
    E(d, hyb, evi, "dep", ex=(0.5, 0), en=(0.5, 1))
    return d


BUILDERS = {
    "01": uc_overall, "01a": uc_search, "01b": uc_inspection, "01c": uc_collection, "01d": uc_access,
    "02": act_search, "02b": act_collection, "02c": act_access_admin,
    "14": class_domain, "14b": class_services,
}

if __name__ == "__main__":
    for key in sys.argv[1:] or list(BUILDERS):
        print("wrote", BUILDERS[key]().save(OUT))
