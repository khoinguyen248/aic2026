# Frontend improvement brief

You are improving the React frontend of a **video-archive search demo**. It is the product described in a university project report (`dacn_report/`). The user is Khôi, and the team is Khôi and Thái. Reply to the user in Vietnamese.

The goal is a frontend that is **polished, consistent and honest**:
- **Polished:** a clear layout, clear empty, loading and error states, and no dead controls.
- **Consistent:** one visual language and one way of styling.
- **Honest:** it offers only what the backend and the data actually support.

## Steps

1. **Baseline.** Start the stack (see *Running*), sign in as each demo account, and walk every flow in *Scope*. Write an issue list covering each page. Group issues under UX, visual, accessibility, code and bugs. Cite a file and line, or a screen, for each issue.
   - **Done when:** every flow below has been exercised by at least one role, and every page has at least one line in the list, even if that line is "no issues".
2. **Plan with the user.** Show the issue list and a proposed order of work. Any redesign of layout or interaction is the user's call, so wait for a yes before you build it. Purely technical cleanup can go ahead.
   - **Done when:** the user has approved a list of changes.
3. **Implement in slices.** Make one coherent change at a time. After each slice, run `npm run lint`, run `npm run build`, and check the affected flow in the browser with the browser console open.
   - **Done when:** every approved item is implemented. Lint and build are clean, and the browser console shows no new errors or warnings.
4. **Final pass.** Re-walk every flow in *Scope* with all four demo accounts. Then report three things:
   - what changed;
   - what is left;
   - the **stale-figure list**, described under *Report coupling*.
   - **Done when:** all four accounts have been checked and the report is sent to the user.

## Scope

**Pages and flows.** Treat these as the source of truth for what the product does. Check each one on every walk.

- **Sign-in** (`Login.jsx`). A wrong password shows one generic message.
- **Search** (`Jobs.jsx`, the main page):
  - query bar;
  - mode chips: **Visual**, **ASR**, **OCR**, **Ordered events**;
  - **Advanced** popover: model, top-K and translate;
  - image search.
- **Hybrid filters.** The OCR and ASR chips have two modes, *only* and *Hybrid*. Hybrid filters the visual top-K results and keeps their order.
- **Results.** A card grid with sort, collection and video filters, and pagination. A card opens the **inspector** drawer, which shows the frame, similarity, matched-by, OCR text and ASR text. The inspector also links to the **±10 keyframe strip** and the **video player** at the timestamp.
- **Ordered events** (`TrakePanel.jsx`). Each event takes a visual description plus optional OCR and ASR cues; the panel also has a max-gap setting. Returned sequences can each be nudged by ±1, ±5 or ±10 frames.
- **Collections** (`CollectionsPage.jsx`, archive manager). Table, import dialog, reassign, withdraw.
- **Administration** (`AdminPage.jsx`, admin). Users, roles, department grants, departments.
- **Header.** Page switcher (by permission), user popover with departments and collections, sign-out.

**Rules the UI must keep**

- **Department scope is enforced by the backend.** The UI shows only what the API returns.
  - A mode chip is disabled when none of the user's collections offers that mode. The list comes from `myCollections()` via `availableModes` in `Jobs.jsx`.
  - Keep that gate wherever chips move.
- **A 401 means the session has ended.** `api.js` dispatches `auth:expired`, and `App.jsx` returns to sign-in. Keep this path.
- **Product language is "ordered events".** The code identifiers `trake`/`TRAKE` are internal. User-visible text says "Ordered events".
- **The product scope is closed.** The data holds only visual embeddings, OCR and ASR. The following features were removed on purpose, and the report no longer describes them:
  - query expansion (Gemini);
  - caption search;
  - object/detection search (including traffic);
  - colour search;
  - anything for competition submission.

  Build only on the features listed in *Scope*. If an idea needs new data or a new endpoint, bring it to the user rather than stubbing it in the UI.
- **The backend contract lives in `src/api.js`.** Frontend work stays in `frontend-final/vite-project/`. If a fix truly needs a backend change, describe it to the user first.

**Known rough edges.** These are a starting point, not a complete list.
- `Jobs.jsx` is about 1,170 lines. Styling mixes inline style objects, `App.css` and `theme.js`.
- Some comments are in Vietnamese and some are leftovers.
- The hamburger drawer still holds older standalone tools: image search, ASR/OCR panels and a frame calculator. These overlap the chip workflow.

## Running

The full stack runs in Docker. From the repo root:
- `docker compose up -d` starts mongodb, qdrant, frame-server, backend-api and frontend.
- The backend needs about one minute to become healthy. Check with `docker compose ps`.

There are two ways to view the frontend:
- **Dev server (fast loop).** Use the launch configuration `frontend-dev` in `.claude/launch.json`. It serves Vite on port 5173 and proxies `/api` to `localhost:5000` and `/frames` to `localhost:8081`, so the Docker backend and frame-server must be running.
- **Production build, behind the Nginx gateway.** Run `docker compose build frontend` and then `docker compose up -d frontend`. The app is at http://localhost:8088.
  - Check the final result here. Media authorization (`/frames/*` → `auth_request`) only exists behind the gateway.

**Demo accounts** are in `backendAIC2025/scripts/demo_accounts.local.json`. The file is git-ignored.
- **Credentials:** use them to sign in, but never print them, paste them into chat, or commit them.
- **Accounts:**
  - `admin`: administrator, no departments;
  - `archive.manager`: News, Sports and Documentary;
  - `news.editor`: department user, News only;
  - `sports.editor`: department user, Sports only.
- **Data:** 873 videos in collections L21–L30, split across five departments.
- **Good test queries for `news.editor`:**
  - visual: "a news anchor in the studio";
  - hybrid: "a reporter standing on a flooded street" with the OCR Hybrid filter "ngập";
  - ordered events, three events in L21_V001: "people gathered at night behind a barrier", then "a male news anchor in a blue shirt standing in the studio", then "police at a night traffic accident with a truck and a fallen motorbike" with OCR "va chạm xe tải", max gap 60 s.

**Gotcha:** the backend keeps only one embedding model in memory. The first query after switching model takes 13–53 s. That is not a frontend hang.

## Report coupling

The report shows screenshots of this UI, and its text describes the UI.

- **Screenshots:** `dacn_report/Figures/ui_01_login.png` … `ui_10_admin_users.png`, used in Chapter 5 §Interface design. There is no `ui_06`. `ui_08` is a composite of the ±10 strip and the player.
- **Text:**
  - Chapter 5 describes the chips, the Advanced popover and the inspector;
  - Chapter 6 lists the components in its *User interface* table (`Jobs`, `TrakePanel`, `CollectionsPage`, `AdminPage`).

Do not edit the report or replace the figures. Instead, finish with a **stale-figure list**:
- each `ui_*.png` whose screen you changed visibly, with what changed;
- each report statement about the UI that is no longer true, with its file and the statement.

## Working in this repo

- **Uncommitted work.** You are in git worktree `aic2026-fix-asr`, on branch `feature/overral-trake-huy`. It holds a large amount of uncommitted work from earlier sessions: the report, the backend and the frontend.
  - Edit only what your task needs.
  - Leave every other file and change as you find it.
  - Commit only when the user asks.
- **Line endings.** Some frontend files use CRLF. Keep each file's line endings when you edit it.
- **Running commands.** Run shell commands from the repo root, and use `npm --prefix frontend-final/vite-project …` for the frontend scripts.
