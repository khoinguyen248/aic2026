"""Generate the report diagrams that are not drawn by hand.

    python report-assets/report-design/generate_diagrams.py

Writes ``diagrams/<name>.drawio``. Open them in draw.io to edit, or export with
``draw.io -x -f png -s 2 -b 10 -o dacn_report/Figures/<name>.png <file>``.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from drawio_lib import AMBER, BLUE, GREEN, GREY, RED, WHITE, Diagram  # noqa: E402

OUT = Path(__file__).parent / "diagrams"


# =========================================================================== use cases
def uc_overall():
    d = Diagram("01_use_case", "D01  Use-case diagram of the whole system", 1840, 1180)
    d.frame(300, 90, 1220, 1000, "Multimodal Video Retrieval System", fill=BLUE)
    search = d.frame(340, 150, 640, 470, "Search", fill=GREY, title_h=34, size=16)
    uc03 = d.usecase(360, 200, 280, 70, "UC-03 Search by visual\ndescription")
    uc04 = d.usecase(680, 200, 280, 70, "UC-04 Expand query\nwith Gemini")
    uc08 = d.usecase(360, 300, 280, 70, "UC-08 Filter semantic results\nby evidence")
    uc09 = d.usecase(680, 300, 280, 70, "UC-09 Retrieve ordered\nevents")
    d.usecase(360, 400, 280, 70, "UC-05 Search on-screen\ntext (OCR)")
    d.usecase(680, 400, 280, 70, "UC-06 Search speech\n(ASR)")
    d.usecase(360, 500, 280, 70, "UC-07 Search objects")
    d.straight(uc04, uc03, kind="extend")
    d.straight(uc04, uc09, kind="extend")
    d.straight(uc08, uc03, kind="include")
    insp = d.frame(1020, 150, 460, 230, "Inspection and playback", fill=GREY, title_h=34, size=16)
    d.usecase(1060, 195, 380, 70, "UC-10 Inspect a result and its neighbours")
    uc11 = d.usecase(1060, 290, 380, 70, "UC-11 Play the video at the timestamp")
    coll = d.frame(1020, 410, 460, 210, "Collection management", fill=GREY, title_h=34, size=16)
    d.usecase(1060, 455, 380, 65, "UC-12 Import and validate a collection")
    d.usecase(1060, 540, 380, 65, "UC-13 Publish or withdraw a collection")
    d.frame(340, 680, 1140, 380, "Access and administration", fill=GREY, title_h=34, size=16)
    uc01 = d.usecase(380, 740, 280, 70, "UC-01 Sign in")
    uc02 = d.usecase(380, 860, 280, 70, "UC-02 Sign out")
    uc14 = d.usecase(860, 800, 330, 80, "UC-14 Manage users,\nroles, and grants")
    deps = d.usecase(860, 950, 330, 70, "Manage departments")
    d.straight(deps, uc14, kind="extend")
    du = d.actor(110, 330, "Department user")
    am = d.actor(110, 610, "Archive manager")
    ad = d.actor(110, 800, "Administrator")
    gem = d.actor(1650, 625, "«system»\nGemini API")
    vh = d.actor(1650, 290, "«system»\nVideo host")
    d.edge(am, du, kind="gen", exit=(0.5, 0), entry=(0, 0.5), points=[(132, 520), (70, 520), (70, 370)])
    d.edge(du, search, kind="assoc", exit=(1, 0.4), entry=(0, 0.4))
    d.edge(du, insp, kind="assoc", exit=(0.5, 0), entry=(0.5, 0), points=[(132, 75), (1250, 75)])
    d.edge(du, uc01, kind="assoc", exit=(1, 0.8), entry=(0, 0.5), points=[(250, 394), (250, 775)])
    d.edge(du, uc02, kind="assoc", exit=(1, 0.9), entry=(0, 0.5), points=[(270, 402), (270, 895)])
    d.edge(am, coll, kind="assoc", exit=(1, 0.5), entry=(0.5, 1), points=[(1250, 650)])
    d.straight(ad, uc14, kind="assoc")
    d.edge(gem, uc04, kind="assoc", exit=(0, 0.5), entry=(0.5, 0), points=[(1000, 665), (1000, 188), (820, 188)])
    d.straight(vh, uc11, kind="assoc")
    d.text(30, 1110, 1400, 30, "Associations to a package apply to every use case in it. Every use case except UC-01 "
           "requires an authenticated user; archive managers inherit all search and inspection use cases.",
           size=13, align="left", italic=True)
    return d


def uc_search():
    d = Diagram("01a_uc_search", "D01a  Use cases of the search module", 1500, 860)
    d.frame(260, 80, 1000, 760, "Search module", fill=BLUE)
    uc03 = d.usecase(300, 140, 300, 80, "UC-03 Search by visual\ndescription")
    uc08 = d.usecase(300, 250, 300, 80, "UC-08 Filter semantic results\nby evidence")
    uc05 = d.usecase(300, 360, 300, 70, "UC-05 Search on-screen text")
    uc06 = d.usecase(300, 460, 300, 70, "UC-06 Search speech")
    uc07 = d.usecase(300, 560, 300, 70, "UC-07 Search objects")
    uc09 = d.usecase(300, 680, 300, 80, "UC-09 Retrieve ordered\nevents")
    uc04 = d.usecase(760, 140, 300, 80, "UC-04 Expand query\nwith Gemini")
    img = d.usecase(760, 260, 300, 70, "Search by example image")
    rrf = d.usecase(760, 380, 300, 70, "Fuse ranked lists (RRF)")
    d.straight(uc04, uc03, kind="extend")
    d.straight(img, uc03, kind="extend")
    d.straight(rrf, uc08, kind="extend")
    d.straight(uc08, uc03, kind="include")
    d.edge(uc04, uc09, kind="extend", exit=(1, 0.5), entry=(1, 0.5), points=[(1120, 180), (1120, 720)])
    du = d.actor(110, 400, "Department user")
    gem = d.actor(1350, 140, "«system»\nGemini API")
    for uc in (uc03, uc08, uc05, uc06, uc07, uc09):
        d.straight(du, uc, kind="assoc")
    d.straight(gem, uc04, kind="assoc")
    return d


def uc_inspection():
    d = Diagram("01b_uc_inspection", "D01b  Use cases of inspection and playback", 1300, 760)
    d.frame(260, 80, 900, 480, "Inspection and playback", fill=BLUE)
    uc10 = d.usecase(320, 150, 320, 85, "UC-10 Inspect a result\nand its evidence")
    nb = d.usecase(780, 150, 320, 75, "View neighbouring keyframes")
    uc11 = d.usecase(320, 380, 320, 85, "UC-11 Play the video\nat the timestamp")
    auth = d.usecase(780, 385, 320, 75, "Authorize resource\n(department scope)", fill=GREY)
    d.straight(nb, uc10, kind="extend")
    d.straight(uc11, auth, kind="include")
    d.straight(uc10, auth, kind="include")
    du = d.actor(110, 260, "Department user")
    vh = d.actor(458, 610, "«system»\nVideo host")
    d.straight(du, uc10, kind="assoc")
    d.straight(du, uc11, kind="assoc")
    d.straight(vh, uc11, kind="assoc")
    return d


def uc_collection():
    d = Diagram("01c_uc_collection", "D01c  Use cases of collection management", 1400, 640)
    d.frame(260, 80, 860, 520, "Collection management", fill=BLUE)
    uc12 = d.usecase(320, 140, 330, 85, "UC-12 Import and validate\na collection")
    val = d.usecase(760, 140, 300, 75, "Validate package records", fill=GREY)
    uc13 = d.usecase(320, 300, 330, 85, "UC-13 Publish or withdraw\na collection")
    dep = d.usecase(760, 300, 300, 75, "Assign department", fill=GREY)
    lst = d.usecase(320, 460, 330, 75, "View collections and\nsearch modes")
    d.edge(uc12, val, kind="include")
    d.edge(uc13, dep, kind="include")
    am = d.actor(110, 280, "Archive manager")
    for uc in (uc12, uc13, lst):
        d.straight(am, uc, kind="assoc")
    off = d.actor(1240, 140, "«system»\nOffline pipeline")
    d.edge(off, val, label="produces package", kind="dep", exit=(0, 0.5), entry=(1, 0.5))
    return d


def uc_access():
    d = Diagram("01d_uc_access", "D01d  Use cases of access and administration", 1200, 700)
    d.frame(260, 80, 900, 580, "Access and administration", fill=BLUE)
    uc01 = d.usecase(320, 140, 300, 75, "UC-01 Sign in")
    uc02 = d.usecase(320, 260, 300, 75, "UC-02 Sign out")
    uc14 = d.usecase(320, 420, 330, 85, "UC-14 Manage users,\nroles, and grants")
    dep = d.usecase(780, 420, 300, 75, "Manage departments")
    dis = d.usecase(780, 550, 300, 75, "Disable an account")
    d.straight(dep, uc14, kind="extend")
    d.straight(dis, uc14, kind="extend")
    user = d.actor(130, 180, "User")
    ad = d.actor(130, 440, "Administrator")
    d.edge(ad, user, kind="gen", exit=(0, 0.5), entry=(0, 0.5), points=[(80, 480), (80, 220)])
    d.straight(user, uc01, kind="assoc")
    d.straight(user, uc02, kind="assoc")
    d.straight(ad, uc14, kind="assoc")
    d.text(720, 150, 420, 200, "«User» stands for any signed-in account:\nDepartment user, Archive manager,\n"
           "or Administrator. Only the Administrator\nholds the user.manage permission.", size=14, align="left", italic=True)
    return d


# =========================================================================== activities
def act_collection():
    d = Diagram("02b_activity_collection", "D02b  Collection preparation and publication", 1700, 1480)
    for name, x, w in [("Offline preprocessing pipeline", 30, 480), ("Archive manager", 510, 520), ("System", 1030, 640)]:
        d.frame(x, 80, w, 1370, name, fill=GREY)
    s = d.start(255, 150)
    a1 = d.box(110, 210, 320, 70, "Detect shots\n(TransNetV2 + KDE-GMM threshold)")
    a2 = d.box(110, 320, 320, 70, "Select keyframes\n(MobileNetV2 features + K-Means)")
    a3 = d.box(110, 430, 320, 80, "Extract embeddings, OCR text,\nspeech segments, captions, objects")
    a4 = d.box(110, 550, 320, 60, "Write collection package", fill=GREEN)
    b1 = d.box(600, 545, 340, 70, "Import package\n(collection ID, package folder)")
    c1 = d.box(1180, 550, 340, 60, "Create collection: state Preparing")
    c2 = d.box(1180, 660, 340, 80, "Load records; validate references,\ntimestamps, images, vector size\n(state Validating)")
    q1 = d.decision(1275, 790, "Valid?")
    c3 = d.box(1080, 920, 260, 80, "State Failed;\nkeep previous data;\nreport errors", fill=RED)
    c4 = d.box(1380, 920, 250, 80, "Replace collection\nrecords; state Ready", fill=GREEN)
    b2 = d.box(600, 925, 340, 70, "Review validation report")
    e1 = d.end(753, 1030)
    b3 = d.box(600, 1120, 340, 70, "Choose department\nand publish")
    q2 = d.decision(1265, 1110, "Grant for this\ndepartment?", w=170, h=90)
    c5 = d.box(1080, 1250, 260, 60, "Deny (403)", fill=RED)
    c6 = d.box(1380, 1250, 250, 80, "State Published;\nsearchable by the department", fill=GREEN)
    e2 = d.end(1488, 1380)
    e3 = d.end(1193, 1360)
    for a, b in [(s, a1), (a1, a2), (a2, a3), (a3, a4), (c1, c2), (c2, q1), (c5, e3), (c6, e2), (b2, e1)]:
        d.straight(a, b)
    d.edge(a4, b1, exit=(1, 0.5), entry=(0, 0.5))
    d.edge(b1, c1, exit=(1, 0.5), entry=(0, 0.5))
    d.edge(q1, c3, "No", exit=(0, 0.5), entry=(0.5, 0))
    d.edge(q1, c4, "Yes", exit=(1, 0.5), entry=(0.5, 0))
    d.edge(c3, b2, exit=(0, 0.5), entry=(1, 0.5))
    d.edge(c4, b3, exit=(0.5, 1), entry=(0.5, 0), points=[(1505, 1070), (770, 1070)])
    d.edge(b3, q2, exit=(1, 0.5), entry=(0, 0.5))
    d.edge(q2, c5, "No", exit=(0, 0.5), entry=(0.5, 0), points=[(1210, 1155)])
    d.edge(q2, c6, "Yes", exit=(1, 0.5), entry=(0.5, 0), points=[(1505, 1155)])
    return d


def act_access_admin():
    d = Diagram("02c_activity_access_admin", "D02c  Access administration", 1300, 1240)
    d.frame(30, 80, 560, 1130, "Administrator", fill=GREY)
    d.frame(590, 80, 680, 1130, "System", fill=GREY)
    s = d.start(295, 140)
    a1 = d.box(150, 200, 320, 60, "Open Administration")
    a2 = d.box(150, 300, 320, 60, "Create or select a user")
    a3 = d.box(150, 400, 320, 80, "Set role, status, department\ngrants, optional new password")
    b1 = d.box(760, 400, 340, 80, "Validate username, role,\ndepartments, password length")
    q1 = d.decision(855, 530, "Valid?")
    b2 = d.box(150, 540, 320, 60, "Read the validation message", fill=AMBER)
    q2 = d.decision(840, 680, "Removes own or last\nadministrator?", w=180, h=100)
    b3 = d.box(150, 700, 320, 60, "Change refused", fill=RED)
    b4 = d.box(760, 840, 340, 90, "Hash password with bcrypt;\nsave user and grants;\nrecord who changed what")
    b5 = d.box(760, 980, 340, 70, "Policy applies on the user's\nnext request", fill=GREEN)
    e = d.end(913, 1100)
    e2 = d.end(293, 800)
    for x, y in [(s, a1), (a1, a2), (a2, a3), (b1, q1), (b4, b5), (b5, e), (b3, e2)]:
        d.straight(x, y)
    d.edge(a3, b1, exit=(1, 0.5), entry=(0, 0.5))
    d.edge(q1, b2, "No", exit=(0, 0.5), entry=(1, 0.5))
    d.edge(b2, a3, exit=(0, 0.5), entry=(0, 0.5), points=[(110, 570), (110, 440)])
    d.edge(q1, q2, "Yes")
    d.edge(q2, b3, "Yes", exit=(0, 0.5), entry=(1, 0.5))
    d.edge(q2, b4, "No")
    return d


# =========================================================================== sequence
def seq_expansion():
    d = Diagram("07b_sequence_query_expansion", "D07b  Query expansion with Gemini (UC-04)", 1700, 1260)
    names = ["«boundary»\nSearch page", "«control»\nSearch controller", "«control»\nQueryExpander",
             "«external»\nGemini API", "«control»\nModel registry", "«entity»\nQdrant"]
    xs = [60, 330, 600, 870, 1140, 1410]
    for x, n in zip(xs, names):
        d.lifeline(x, 90, 220, 1130, n)
    c = [x + 110 for x in xs]
    y = 200
    d.message(c[0], c[1], y, "POST /search/collection (query, model, expand=true)")
    d.message(c[1], c[1], y + 30, "permittedCollections(user)", self_call=True)
    d.message(c[1], c[2], y + 110, "expand(query, n)")
    d.message(c[2], c[3], y + 160, "generate_content(prompt, n variants)")
    d.fragment(310, y + 190, 840, 210, "alt", "[response received]", y + 300, "[error, quota, or timeout]")
    d.message(c[3], c[2], y + 250, "variants q1 … qn", reply=True)
    d.message(c[2], c[1], y + 280, "[q, q1 … qn]", reply=True)
    d.message(c[2], c[1], y + 370, "[q]  (expansion skipped)", reply=True)
    d.fragment(310, y + 430, 1360, 300, "loop", "[for each query qi]")
    d.message(c[1], c[4], y + 490, "encode_text(qi, model)")
    d.message(c[4], c[1], y + 540, "query vector", reply=True)
    d.message(c[1], c[5], y + 600, "query_points(vector, top-K, scope filter)")
    d.message(c[5], c[1], y + 650, "ranked keyframes", reply=True)
    d.message(c[1], c[1], y + 760, "merge: keep max score per keyframe; take top-K", self_call=True)
    d.message(c[1], c[0], y + 860, "results + variants used", reply=True)
    return d


# =========================================================================== architecture
def architecture():
    d = Diagram("09_component_architecture", "D09  System architecture", 1900, 1300)
    d.frame(30, 80, 1580, 230, "Presentation layer", fill=BLUE, align="left")
    br = d.box(60, 140, 240, 130, "Browser", fill=WHITE)
    gw = d.box(360, 130, 420, 150, "Gateway (Nginx)\nserves the React build;\nauth_request before /frames/", fill=WHITE)
    spa = d.box(880, 130, 700, 150, "React single-page application\nSign-in · Search modes · Result grid · Inspector\n"
                "Ordered-event panel · Collections · Administration", fill=WHITE)
    d.frame(30, 340, 1580, 240, "API and access layer (Flask)", fill=GREEN, align="left")
    mw = d.box(60, 400, 400, 150, "Auth middleware\nJWT / cookie · account status\npermission and scope checks\n"
               "response scope filter", fill=AMBER)
    pe = d.box(500, 400, 310, 150, "PolicyEvaluator\nroles → permissions\ngrants → collections")
    bp = d.box(880, 400, 700, 150, "Blueprints\n/auth  /admin  /collections  /admin/collections\n/search: collection · image · ocr · asr · "
               "caption · traffic\nocr_filter · asr_filter · trake · frame_detail · infoframes")
    svc = d.frame(30, 610, 1580, 310, "Retrieval and application services", fill=GREY, align="left")
    s1 = d.box(60, 670, 320, 100, "SemanticSearchService\nBEiT-3 · Jina · PE · CLIP")
    s2 = d.box(410, 670, 320, 100, "EvidenceSearchService\nOCR · ASR · caption · objects")
    s3 = d.box(880, 670, 220, 100, "HybridRanker\nfilter · RRF")
    s5 = d.box(1120, 670, 280, 100, "OrderedEventService\nDP · localization")
    s4 = d.box(1420, 670, 170, 100, "QueryExpander\n(Gemini client)", size=15)
    s7 = d.box(880, 795, 220, 95, "MediaResolver\nframe detail ·\nneighbours", size=15)
    s6 = d.box(1120, 795, 280, 95, "CollectionService\nimport · validate · publish", size=15)
    d.frame(30, 950, 1580, 280, "Data and media layer", fill=BLUE, align="left")
    qd = d.database(60, 1010, 320, 190, "Qdrant\nbeit3 · jina · pe\npayload: video_id, frame_id")
    mg = d.database(410, 1010, 390, 190, "MongoDB (Atlas Search)\nocr · asr · detseg metadata\nusers · grants · departments\ncollections")
    fr = d.box(890, 1040, 290, 130, "Frame server (Express)\nkeyframe images", fill=WHITE)
    fs = d.database(1220, 1010, 370, 190, "File storage\nkeyframes · checkpoints\ncollection packages")
    vh = d.box(1660, 150, 210, 110, "Video host\n(external)", fill=AMBER, dashed=True)
    gem = d.box(1660, 665, 210, 110, "Gemini API\n(external)", fill=AMBER, dashed=True)
    off = d.box(1660, 1040, 210, 130, "Offline\npreprocessing\npipeline (GPU)", fill=AMBER, dashed=True)
    d.straight(br, gw, "HTTPS")
    d.straight(gw, spa)
    d.straight(spa, vh, "embedded player", extra="dashed=1;")
    d.edge(gw, mw, "/api/*, /auth/media", exit=(0.5, 1), entry=(0.5, 0), points=[(570, 325), (260, 325)])
    d.straight(mw, pe)
    d.straight(pe, bp)
    d.edge(bp, svc, "calls", exit=(0.5, 1), entry=(0.75, 0), points=[(1230, 595), (1215, 595)])
    d.straight(s1, qd, "scoped vector query")
    d.straight(s2, mg)
    d.edge(s7, mg, exit=(0.5, 1), entry=(0.85, 0), points=[(990, 930), (742, 930)])
    d.edge(s6, fs, exit=(0.5, 1), entry=(0.3, 0), points=[(1260, 935), (1331, 935)])
    d.straight(s4, gem, extra="dashed=1;")
    d.edge(gw, fr, "/frames/* (after auth)", exit=(1, 0.85), entry=(0.5, 0),
           points=[(845, 257), (845, 940), (1035, 940)])
    d.straight(fr, fs)
    d.straight(off, fs, "packages", extra="dashed=1;")
    return d


# =========================================================================== data model
def data_model():
    d = Diagram("11_data_model", "D11  Logical data model", 2000, 1380)

    def ent(x, y, name, fields, w=360, fill=WHITE, store=""):
        return d.uml_class(x, y, w, name, fields, stereotype=store, fill=fill)
    usr = ent(60, 100, "User", ["PK username : string", "password_hash : bcrypt", "display_name : string",
                                "FK role", "status : active | disabled", "last_login_at"], store="MongoDB")
    role = ent(560, 100, "Role", ["PK id : department_user |", "   archive_manager | administrator", "permissions[ ]"],
               w=380, store="code")
    grant = ent(60, 420, "DepartmentGrant", ["PK (username, department_id)", "granted_by : string",
                                              "granted_at : datetime"], store="MongoDB")
    dep = ent(60, 680, "Department", ["PK id : string", "name : string", "description : string"], store="MongoDB")
    col = ent(560, 640, "Collection", ["PK id : string  (e.g. L21)", "FK department_id", "state : preparing | validating |",
                                       "        ready | failed | published", "version : int", "modes[ ] · models[ ]",
                                       "video_ids[ ] · published_at"], w=380, store="MongoDB")
    vid = ent(1060, 660, "Video (logical)", ["PK video_id : string", "FK collection (id prefix)", "fps : float",
                                             "video_url : string"], w=360, fill=GREY)
    kf = ent(1540, 620, "Keyframe  (ocr_metadata)", ["PK (video_id, frame_id)", "keyframe_order : int",
                                                       "frame_stamp : float (s)", "path : string", "ocr_text : string",
                                                       "caption : string", "collection_id : string"], w=400, store="MongoDB")
    vec = ent(1540, 230, "VectorPoint", ["id : int (global index)", "collection : beit3 | jina | pe", "vector : float[d]",
                                         "payload: video_id, frame_id, path"], w=400, store="Qdrant")
    asr = ent(1040, 1020, "ASRSegment  (asr_metadata)", ["PK id", "FK video_id", "t_start, t_end : float",
                                                         "frame_start, frame_end : int", "text : string"], w=400,
              store="MongoDB")
    det = ent(1540, 1020, "DetectionRecord  (detseg_metadata)", ["PK (video_id, frame_id)", "counts : {class: n}",
                                                                 "dets[ ] : {class, x, y}", "vehicle_count : int"], w=400,
              store="MongoDB")
    d.edge(usr, role, "has", kind="many_one", exit=(1, 0.4), entry=(0, 0.5))
    d.edge(usr, grant, "holds", kind="one_many", exit=(0.5, 1), entry=(0.5, 0))
    d.edge(dep, grant, "granted in", kind="one_many", exit=(0.5, 0), entry=(0.5, 1))
    d.edge(dep, col, "owns", kind="one_many", exit=(1, 0.5), entry=(0, 0.5))
    d.edge(col, vid, "contains", kind="one_many", exit=(1, 0.35), entry=(0, 0.45))
    d.edge(vid, kf, "has", kind="one_many", exit=(1, 0.45), entry=(0, 0.45))
    d.edge(vid, asr, "has", kind="one_many", exit=(0.5, 1), entry=(0.5, 0))
    d.edge(kf, det, "described by", kind="one_zeroone", exit=(0.5, 1), entry=(0.5, 0))
    d.edge(kf, vec, "embedded as (one per model)", kind="one_many", exit=(0.5, 0), entry=(0.5, 1))
    d.text(60, 1040, 900, 120, "Cross-store joins use the keyframe key (video_id, frame_id); the Qdrant point id\n"
           "and the MongoDB idx are numbered differently and are never used to join.\n"
           "A video's collection is the prefix of its identifier (L21_V001 → L21).", size=14, align="left", italic=True)
    return d


# =========================================================================== classes
def class_domain():
    d = Diagram("14_class_diagram", "D14  Class diagram: domain and access control", 1900, 1300)
    u = d.uml_class(60, 100, 360, "User", ["- username : String", "- passwordHash : String", "- displayName : String",
                                            "- status : AccountStatus", "- lastLoginAt : DateTime"],
                    ["+ checkPassword(plain) : Boolean", "+ isActive() : Boolean"])
    r = d.uml_class(60, 440, 360, "Role", ["- name : String", "- permissions : Set<Permission>"],
                    ["+ allows(action) : Boolean"])
    g = d.uml_class(520, 100, 360, "DepartmentGrant", ["- grantedBy : String", "- grantedAt : DateTime"])
    dep = d.uml_class(980, 100, 330, "Department", ["- id : String", "- name : String", "- description : String"])
    p = d.uml_class(520, 380, 400, "Principal", ["- username : String", "- role : String", "- departments : Set<String>",
                                                  "- collections : Set<String>", "- videoIds : Set<String>"],
                    ["+ can(permission) : Boolean", "+ mayAccessVideo(videoId) : Boolean"], stereotype="value object")
    col = d.uml_class(1420, 100, 420, "Collection", ["- id : String", "- state : CollectionState", "- version : Integer",
                                                     "- modes : Set<SearchMode>", "- models : Set<String>"],
                      ["+ validate() : ValidationReport", "+ publish(dept : Department)", "+ withdraw()",
                       "+ supports(mode) : Boolean"])
    v = d.uml_class(1420, 480, 420, "Video", ["- videoId : String", "- fps : Float", "- videoUrl : String"])
    k = d.uml_class(1000, 700, 380, "Keyframe", ["- frameId : Integer", "- order : Integer", "- timestamp : Float",
                                                 "- imagePath : String"], ["+ key() : KeyframeKey"])
    a = d.uml_class(1460, 760, 380, "AsrSegment", ["- tStart, tEnd : Float", "- frameStart, frameEnd : Integer",
                                                   "- text : String"], ["+ contains(frameId) : Boolean"])
    o = d.uml_class(560, 760, 340, "OcrRecord", ["- text : String", "- caption : String"])
    det = d.uml_class(560, 960, 340, "DetectionRecord", ["- counts : Map<String, Integer>", "- detections : List<Detection>"],
                      ["+ satisfies(conditions) : Boolean"])
    sq = d.uml_class(60, 700, 380, "SearchQuery", ["- text : String", "- image : Image", "- model : String", "- topK : Integer",
                                                   "- expand : Boolean", "- filters : List<EvidenceFilter>"])
    eq = d.uml_class(60, 1010, 380, "EventQuery", ["- events : List<EventCue>", "- maxGapSeconds : Float"],
                     ["+ validate() : Boolean"])
    sr = d.uml_class(1000, 1000, 380, "SearchResult", ["- keyframe : Keyframe", "- score : Float",
                                                       "- matchedModes : Set<SearchMode>"])
    es = d.uml_class(1460, 1000, 380, "EventSequence", ["- video : Video", "- frames : List<Keyframe>", "- score : Float"],
                     ["+ isValid(maxGap) : Boolean"])
    d.edge(u, r, "role  1", kind="open", exit=(0.5, 1), entry=(0.5, 0))
    d.edge(u, g, "1     0..*", kind="assoc")
    d.edge(g, dep, "0..*     1", kind="assoc")
    d.edge(dep, col, "1     0..*", kind="assoc")
    d.edge(col, v, "1..*", kind="comp", exit=(0.5, 1), entry=(0.5, 0))
    d.edge(v, k, "1..*", kind="comp", exit=(0.3, 1), entry=(0.5, 0), points=[(1546, 640), (1190, 640)])
    d.edge(v, a, "0..*", kind="comp", exit=(0.7, 1), entry=(0.5, 0))
    d.edge(k, o, "0..1", kind="assoc", exit=(0, 0.4), entry=(1, 0.5))
    d.edge(k, det, "0..1", kind="assoc", exit=(0, 0.8), entry=(1, 0.5))
    d.edge(sr, k, kind="open", exit=(0.5, 0), entry=(0.5, 1))
    d.edge(es, v, kind="open", exit=(1, 0.5), entry=(1, 0.5), points=[(1870, 1060), (1870, 530)])
    d.edge(u, p, "builds «create»", kind="dep", exit=(1, 0.7), entry=(0, 0.3))
    return d


def class_services():
    d = Diagram("14b_class_services", "D14b  Class diagram: services", 1800, 1280)
    mw = d.uml_class(60, 100, 470, "AuthMiddleware", [], ["+ authenticate(request)", "+ checkPermission(path, principal)",
                                                          "+ filterResponse(response, principal)"], stereotype="component")
    pol = d.uml_class(660, 100, 470, "PolicyEvaluator", ["- store : PolicyStore"],
                      ["+ principalOf(token) : Principal", "+ permittedCollections(user) : Set<String>",
                       "+ authorize(user, action, resource) : Decision"], stereotype="service")
    med = d.uml_class(1260, 100, 470, "MediaResolver", [], ["+ frameDetail(key, user)", "+ neighbours(key, radius, user)",
                                                            "+ authorizeMedia(uri, user) : Boolean"], stereotype="service")
    colsvc = d.uml_class(660, 400, 470, "CollectionService", [], ["+ importPackage(id, folder) : ValidationReport",
                                                                   "+ validate(records) : ValidationReport",
                                                                   "+ publish(collection, department)",
                                                                   "+ withdraw(collection)"], stereotype="service")
    sem = d.uml_class(60, 700, 470, "SemanticSearchService", ["- registry : ModelRegistry", "- qdrant : QdrantClient"],
                      ["+ search(query, scope) : List<SearchResult>", "+ searchImage(image, scope) : List<SearchResult>"],
                      stereotype="service")
    ordd = d.uml_class(660, 700, 470, "OrderedEventService", ["- topM, topVideos, maxCombos", "- boost β, window W"],
                       ["+ selectVideos(eventQuery, scope)", "+ localizeEvents(video, eventQuery)",
                        "+ buildSequences(candidates, maxGap)"], stereotype="service")
    evi = d.uml_class(1260, 700, 470, "EvidenceSearchService", ["- db : MongoDatabase"],
                      ["+ searchOcr(text, scope)", "+ searchAsr(text, scope)", "+ searchCaption(text, scope)",
                       "+ searchObjects(conditions, scope)"], stereotype="service")
    reg = d.uml_class(60, 1020, 470, "ModelRegistry", ["- models : Map<String, Encoder>"],
                      ["+ encodeText(text, model) : Vector", "+ encodeImage(image, model) : Vector"])
    exp = d.uml_class(660, 1020, 470, "QueryExpander", ["- client : GeminiClient"], ["+ expand(text, n) : List<String>"],
                      stereotype="service")
    hyb = d.uml_class(1260, 1020, 470, "HybridRanker", [], ["+ filter(candidates, filters) : List<SearchResult>",
                                                            "+ fuse(lists, k = 60) : List<SearchResult>"],
                      stereotype="service")
    d.straight(mw, pol, kind="dep")
    d.straight(med, pol, kind="dep")
    d.straight(colsvc, pol, kind="dep")
    d.straight(ordd, sem, kind="dep")
    d.straight(ordd, evi, kind="dep")
    d.straight(sem, reg, kind="dep")
    d.edge(sem, exp, kind="dep", exit=(0.75, 1), entry=(0.5, 0), points=[(412, 990), (895, 990)])
    d.straight(hyb, evi, kind="dep")
    return d


# =========================================================================== pipelines
def preprocessing():
    d = Diagram("15_preprocessing_pipeline", "D15  Two-tier ingestion: offline preprocessing and online publication",
                2000, 860)
    d.frame(30, 80, 1940, 420, "Tier A — offline preprocessing (GPU, batch)", fill=AMBER, dashed=True)
    v = d.box(60, 240, 170, 90, "Raw videos", fill=WHITE)
    a = d.box(280, 210, 260, 150, "Shot detection\nTransNetV2 scores\n+ KDE-GMM\nadaptive threshold")
    b = d.box(590, 210, 260, 150, "Keyframe selection\nMobileNetV2 features\n+ K-Means (K = 3)\nper shot")
    kf = d.box(900, 240, 170, 90, "Keyframes\n+ timestamps", fill=WHITE)
    e1 = d.box(1120, 140, 300, 55, "Embeddings: BEiT-3, Jina, PE, CLIP", size=14)
    e2 = d.box(1120, 205, 300, 55, "OCR (multi-stage) · captions", size=14)
    e3 = d.box(1120, 270, 300, 55, "Object detection (YOLO)", size=14)
    e4 = d.box(1120, 335, 300, 55, "ASR segments (Whisper family)", size=14)
    e5 = d.box(1120, 400, 300, 55, "Colours (11 terms, 7×7 grid)", size=14, dashed=True)
    pk = d.box(1520, 210, 400, 170, "Collection package\ncollection.json\nkeyframes/  ocr/  asr/\ndetseg/  vectors/", fill=GREEN)
    d.frame(30, 540, 1940, 290, "Tier B — online import and publication (web application)", fill=BLUE)
    i1 = d.box(1520, 610, 400, 90, "Import (archive manager)\nstate Preparing")
    i2 = d.box(1060, 610, 400, 90, "Validate references, timestamps,\nimages, vector size → Ready / Failed")
    st = d.database(560, 600, 440, 190, "MongoDB  ·  Qdrant  ·  keyframe storage")
    i3 = d.box(70, 610, 430, 90, "Publish to a department\nstate Published → searchable")
    for x, y in [(v, a), (a, b), (b, kf)]:
        d.straight(x, y)
    for e in (e1, e2, e3, e4, e5):
        d.edge(kf, e, exit=(1, 0.5), entry=(0, 0.5))
        d.edge(e, pk, exit=(1, 0.5), entry=(0, 0.5))
    d.straight(pk, i1, "package folder")
    d.straight(i1, i2)
    d.straight(i2, st, "valid records")
    d.straight(st, i3)
    d.text(70, 730, 430, 80, "Failed validation leaves the previously\npublished data untouched.", size=13, align="left",
           italic=True)
    return d


def temporal():
    d = Diagram("16_temporal_pipeline", "D16  Cross-modal ordered-event retrieval", 2000, 900)
    q = d.box(40, 120, 300, 300, "Ordered query\n\nE1: visual\nE2: visual + OCR\nE3: ASR only\n…  EN\n\nmax gap Δ (s)",
              fill=WHITE)
    d.frame(380, 80, 500, 560, "Stage 1 — candidate videos", fill=BLUE)
    s1a = d.box(410, 140, 440, 120, "Per visual event: top-M keyframes\n(scoped vector search)\ngroup by video")
    s1b = d.box(410, 290, 440, 120, "DP over visual events per video\nD_k(f) = s_k(f) + max D_{k-1}(g),\nt(g) < t(f)")
    s1c = d.box(410, 440, 440, 80, "OCR / ASR matches → extra videos")
    s1d = d.box(410, 550, 440, 60, "Top videos (+ text-backed videos)", fill=GREEN)
    d.frame(920, 80, 500, 560, "Stage 2 — events inside each video", fill=BLUE)
    s2a = d.box(950, 140, 440, 120, "Vector query filtered by\nvideo_id = V and frame > previous")
    s2b = d.box(950, 290, 440, 120, "OCR match within W frames\nor frame inside ASR segment\n→ score × (1 + β)")
    s2c = d.box(950, 440, 440, 80, "Inject OCR frames for text-only events")
    s2d = d.box(950, 550, 440, 60, "Candidates per event (budget by N)", fill=GREEN)
    d.frame(1460, 80, 500, 560, "Stage 3 — sequences", fill=BLUE)
    s3a = d.box(1490, 140, 440, 90, "Non-maximum suppression\n(≥ 15 frames apart)")
    s3b = d.box(1490, 260, 440, 90, "Softmax weights p_i(f) per event")
    s3c = d.box(1490, 380, 440, 110, "Enumerate one frame per event;\nkeep t1 < t2 < … < tN\nand gaps ≤ Δ")
    s3d = d.box(1490, 520, 440, 90, "Rank by ∏ p_i(f_i)\n→ sequences per video", fill=GREEN)
    out = d.box(1490, 700, 440, 120, "Result: video + one keyframe\nand timestamp per event", fill=WHITE)
    for a, b in [(s1a, s1b), (s1b, s1c), (s1c, s1d), (s2a, s2b), (s2b, s2c), (s2c, s2d), (s3a, s3b), (s3b, s3c),
                 (s3c, s3d), (s3d, out)]:
        d.straight(a, b)
    d.edge(q, s1a, exit=(1, 0.3), entry=(0, 0.5))
    d.edge(s1d, s2a, exit=(1, 0.5), entry=(0, 0.5), points=[(900, 580), (900, 200)])
    d.edge(s2d, s3a, exit=(1, 0.5), entry=(0, 0.5), points=[(1440, 580), (1440, 185)])
    d.text(40, 700, 1380, 120, "All vector queries carry the department-scope filter, so videos outside the user's "
           "departments are never candidates.\nTextual evidence both proposes videos (stage 1) and re-weights or "
           "supplies frames (stage 2).", size=15, align="left", italic=True)
    return d


ALL = [uc_overall, uc_search, uc_inspection, uc_collection, uc_access, act_collection, act_access_admin,
       seq_expansion, architecture, data_model, class_domain, class_services, preprocessing, temporal]


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    wanted = set(sys.argv[1:])
    for build in ALL:
        diagram = build()
        if wanted and diagram.key not in wanted:
            continue
        print(diagram.save(OUT))
