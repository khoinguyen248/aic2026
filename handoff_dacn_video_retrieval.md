# Handoff — Specialized-project report + product demo (Multimodal Video Retrieval)

Repo (git worktree, branch `feature/overral-trake-huy`):
`C:\Users\nguye\Downloads\AIC-2025-main\aic2026-fix-asr`
Platform: Windows 11, PowerShell + Git Bash. User writes in Vietnamese; the report is written in **English**.

## 1. Goal

The repo was built for a video-retrieval competition. It is being turned into a university
**specialized project (CO4029, two students)**: a product for searching organizational video
archives, with department-based RBAC. Two deliverables:
1. LaTeX report in `dacn_report/` (8 chapters, structure modelled on the reference report `DACN___HK241.pdf`).
2. A working demo of the product (code in `backendAIC2025/`, `frontend-final/vite-project/`, `backend-framesAIC2025/`).

## 2. Decisions already made (read these, do not re-ask)

- `REPORT_SCOPE_DECISIONS.md` (top section "Decisions of 2026-11-29") — English report; RBAC is a
  design in the report and a working demo in code; **remove everything competition-related**
  (DRES, submission, KIS/QA, contest results, organizer names; "TRAKE" → "ordered-event retrieval");
  Gemini + BEiT-3 are core; two-tier ingestion (offline pipeline + online import/publish); dataset split into departments.
- `HUONG_DAN_HOAN_THIEN_BAO_CAO.md` — gap analysis vs. the reference report, §7 (preprocessing/ingestion
  analysis), §8 (dataset statistics + department mapping + demo accounts + query-set plan).
- Foundation paper is published: SOICT 2025, Springer CCIS vol. 2912, pp. 166–177 (already in
  `dacn_report/references.bib`, key `vo2025enhanced`). `SOICT_2026_Paper___MLIoT_Newbie.pdf` is an
  **unpublished** draft — describe its method as the team's internal method, never as a publication.

## 3. Current state (nothing is committed)

### Report — `dacn_report/`
- All 8 chapters rewritten; compiles with XeLaTeX to `main.pdf` (154 pages, 0 errors, 0 undefined refs).
- All diagrams exist as PNG in `dacn_report/Figures/` (generated, see §5). Outdated competition PNGs moved to `Figures/_outdated/`.
- **Still placeholders** (render as framed boxes via the `\reportfig` macro until the PNG exists):
  - 10 UI screenshots `Figures/ui_01…ui_10*.png` and 4 market screenshots `Figures/market_*.png`
    — exact list and what to capture: `dacn_report/FIGURES_GUIDE.md` (§C3, §C5).
  - Chapter 7 tables of measured results (`\placeholder{v}`): single-moment R@K/MRR, 20-query
    ordered-event results, end-to-end latency, usability. Hardware row in the setup table.
  - Admin info: class code, semester (footer currently `\placeholder{261}`), submission month,
    declaration date; dataset source citation (Ch.1, Ch.4); S01 keyframe count/hours; L24 genre.
- Original report backed up at `dacn_report_backup_20261129/` (outside the report folder).

### Code (uncommitted, see `git status`)
- New access layer `backendAIC2025/app/auth/` (JWT + bcrypt, roles, department grants, middleware with
  scope pre-filter for Qdrant, explicit-reference check, response filter, `/auth/media` for the Nginx
  `auth_request`). Routes: `app/routes/{auth,admin,collection}_routes.py`. Import/validate/publish:
  `app/services/collection_service.py`. Gemini expansion wired into `/search/collection`:
  `app/services/query_expansion.py` + `app/controllers/qdrant_controller.py`.
- Seed script `backendAIC2025/scripts/seed_access.py` (departments, collections, 4 demo accounts;
  passwords go to the git-ignored `backendAIC2025/scripts/demo_accounts.local.json`).
- Eval scripts: `backendAIC2025/app/eval/eval_single.py` (+ `queries_single.template.json`),
  existing `app/eval/eval_trake.py`, `backendAIC2025/scripts/benchmark_http.py` (latency + access matrix via gateway).
- Frontend: competition UI removed (SubmissionModal, dresApi, Ansbox*), new `Login.jsx`,
  `CollectionsPage.jsx`, `AdminPage.jsx`, `App.jsx` shell, labels in English. `nginx.conf` has the
  media `auth_request`. `compose.yaml` binds backend/frame-server to 127.0.0.1 and passes auth env vars.
- Tests: `backendAIC2025/tests/` — 60 tests, 59 pass, 1 skipped (needs `qdrant_client`).
  `tests/conftest.py` pins env flags so the local `.env` does not leak into tests.
- The local git-ignored `.env` already has `AUTH_ENABLED=true` and a generated `JWT_SECRET`
  (never print or commit it). `GEMINI_API_KEY` is empty.
- How to run the demo end to end: `DEMO_RUN.md` (repo root).

### Docker (where work stopped)
- Docker Desktop running. `mongodb`, `qdrant`, `frame-server` containers are up (data volumes
  `aic2026_mongodb_*` exist; Qdrant has collections `beit3`, `jina`, `pe`).
- `docker compose build frontend` **succeeds** (one JSX bug was fixed in `Jobs.jsx`).
- `docker compose build backend-api` **failed**: changing `requirements-core.txt` (added PyJWT, bcrypt)
  forces a full pip reinstall that pulls multi-GB CUDA torch wheels; the build died with
  `rpc error ... EOF`. `.env` uses `BACKEND_BUILD_TARGET=search`.
- **Recommended next step ("quick layer")**: build a thin image `FROM aic2026-backend:local` that only
  runs `pip install PyJWT==2.9.0 bcrypt==4.2.0` and copies the app, tag it as the backend image (or
  set `BACKEND_IMAGE`), then `docker compose up -d`. The existing 11 GB image `aic2026-backend:local`
  is still present. Then: run `seed_access.py` (needs `MONGO_SEARCH_URI` built from `.env`
  `MONGO_ROOT_USER`/`MONGO_ROOT_PASSWORD`, host `localhost:27017`), sign in at http://localhost:8088
  with each demo account, verify scope filtering / blocked keyframes / admin pages, run
  `benchmark_http.py`, and fill Chapter 7. Ask the user before a full rebuild.

## 4. Open questions for the user
- Proceed with the quick backend layer (recommended) or full rebuild later?
- Dataset source citation; S01 statistics; L24 genre; who generated the keyframes/ASR/captions (Whisper?) — affects Ch.6 wording.
- Class code, semester, month, dates; whether the footer total page count should be 154 (currently "Page x/<arabic last page>").
- Who annotates the internal query sets (40 single-moment + 20 ordered-event; plan in `HUONG_DAN…` §8.3).

## 5. Tooling notes and gotchas
- **XeLaTeX** (MiKTeX): `C:\Users\nguye\AppData\Local\Programs\MiKTeX\miktex\bin\x64\xelatex.exe`.
  Build in `dacn_report/`: xelatex → bibtex main → xelatex ×2. Package `dejavu` was installed via
  `miktex packages install dejavu` (the preamble uses DejaVu fonts). The use-case table environment
  uses `environ` (`\NewEnviron`) — do not revert to `\newenvironment`+tabularx (it breaks).
- **draw.io** is the Microsoft Store build: `(Get-AppxPackage draw.io.draw.ioDiagrams).InstallLocation + "\app\draw.io.exe"`;
  export: `draw.io.exe -x -f png -s 2 -b 10 -o dacn_report\Figures\<name>.png report-assets\report-design\diagrams\<name>.drawio`.
- New diagrams are generated by `report-assets/report-design/generate_diagrams.py` (uses `drawio_lib.py`);
  edit layouts there, regenerate, then export. Hand-made ones (02–07, 10, 12, 13) were only text-edited.
- **No Node.js on host**; the frontend is only buildable inside Docker.
- Frontend `.jsx` files use **CRLF**; multi-line edits must normalise line endings.
- Bash heredocs mangle backslashes in Python/LaTeX snippets on this machine — write scripts to a file
  and run them instead.
- A test virtualenv existed in the previous session's scratchpad (may be gone); recreate with
  `pip install flask==3.0.3 flask-cors flask-pymongo pymongo python-dotenv PyJWT bcrypt mongomock pytest`.
- Static checker idea: confirm every `\cite` key is in `references.bib`, every `\ref` has a `\label`,
  and list `\reportfig` paths that do not exist yet (listing labels are given in `label=` options).

## 6. Suggested skills (call via the Skill tool)
- `dev-tools:app-docs` — once the stack runs, capture the 10 UI screenshots into `dacn_report/Figures/ui_*.png`.
- `frontend:design-review` and/or `dev-tools:ux-audit` — polish the Login/Collections/Admin/search screens before screenshots; ux-audit findings can feed the Ch.7 usability section.
- `diagram-design:import-drawio` / `diagram-design:diagram-design` — optional editorial redraw of the report diagrams.
- `mattpocock-skills:code-review` or `security-review` — review the uncommitted auth/RBAC changes before committing.
- `mattpocock-skills:diagnosing-bugs` — if the backend image or E2E flow misbehaves.
- `anthropic-skills:pptx` — later, for the defence slides.
- Commit only when the user asks (they have not yet).
