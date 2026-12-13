# Report update brief: the redesigned frontend

You are bringing the university report in `dacn_report/` back in line with the frontend, which was redesigned on 2026-12-12. The report's UI screenshots are now **stale figures**, and some of its sentences about the UI are **stale statements**. Your job is to replace the first and correct the second. The user is Khôi; the team is Khôi and Thái. Reply to the user in Vietnamese; the report itself stays in English.

## What you inherit

- **Where the work is.** The redesign lives in `frontend-final/vite-project/`, uncommitted, on branch `feature/overral-trake-huy` in the git worktree `aic2026-fix-asr`. The worktree also holds earlier uncommitted work (report, backend, frontend). Edit only `dacn_report/`, keep each file's line endings, and commit only when the user asks.
- **Where it runs.** The built frontend runs behind the Nginx gateway at http://localhost:8088 (Docker service `frontend`; `docker compose ps` shows its state). Screenshots come from there, because keyframe images are authorised only behind the gateway.
- **Background.** The original task and its rules are in `FRONTEND_AGENT_BRIEF.md`.

### What the UI now does

These facts ground every text edit. They were checked in the browser with all four demo accounts.

**Look**
- Dark theme: near-black background, red for the primary action and the current selection.
- One header on every page: brand mark, page switcher (by permission), user pop-over (departments by name, searchable collections), sign-out.

**Search page** (`Jobs.jsx`, with `ResultCard.jsx`, `Inspector.jsx`, `Shell.jsx`, `format.js`)
- *Query bar.* One query bar. An image button inside the bar (or drag and drop) switches it to image search: the bar shows the image's thumbnail and file name.
- *Advanced popover.* Holds only the model (BEiT-3, Jina, PE) and the number of results (top-K).
- *Mode chips.* Visual, ASR, OCR, Ordered events. A chip is disabled when no permitted collection offers that mode.
  - Clicking OCR or ASR opens a popover with two choices: **OCR only / ASR only**, which searches that index using the text in the query bar, and **Hybrid filter**, which takes its own filter text.
  - An active Hybrid filter turns the chip label into "OCR · filter" or "ASR · filter", and shows a removable tag under the chips: `OCR filter "ngập" ×`.
  - The filter keeps the visual top-K order. The toolbar reports what was filtered, for example "2 frames … of 100 returned". Removing the filter restores the full result.
- *Search states.* The page has a loading skeleton; after 4 s it adds a note that loading a newly selected model can take up to a minute. It also has an error state with Try again, a "no frames matched" state, and, for an account with no collections, "No collections are shared with your account".
- *Result cards.* A card shows the keyframe, a score badge, the time, and "L21 · V028 frame 7464". OCR searches also show the matched on-screen text with the match highlighted. Cards carry no modality tags. Hovering a card, or giving it keyboard focus, reveals two round buttons: ±10 keyframes and Play.
- *Toolbar.* Two rows: the count and a summary line, then Sort (relevance, or video then time), Collection, Video, Exclude, and "Keep for next search".
- *ASR results.* One row per speech segment: video, time range, transcript with the match highlighted, and a horizontal strip of that segment's keyframes.
- *Inspector drawer.* Large frame; title and frame/time/fps; Play and ±10 buttons; the score; "Matched by"; the OCR text; the ASR text.
  - Score: a "Similarity (cosine)" bar for visual and image results; a "Text match score" without a bar for OCR results.
  - "Matched by" lists only what selected the frame: the visual description, the image, OCR, speech, and any active Hybrid filters.
  - When a frame has no OCR or ASR record, that section stays visible and says so ("No on-screen text recorded for this frame.").
- *±10 strip and player.* Both are standard dialogs, and Esc closes only the top one.
  - The strip toggles between ±10 keyframes and the whole video. The selected keyframe is outlined in red.
  - The player is a 16:9 YouTube embed that starts at the timestamp.
- *Removed.* The hamburger drawer is gone, together with its duplicate ASR/OCR panels and the frame calculator.

**Ordered events** (`TrakePanel.jsx`)
- *The bar's place.* The query bar is hidden in this mode; the panel has its own Search sequence button.
- *Each event.* A visual description, plus optional OCR and ASR cues.
- *Panel settings.* Max gap between events (seconds; empty means no limit), Candidate videos (default 2), Model, and "Translate Vietnamese descriptions to English".
- *Results.* A summary line (sequence and video counts, and how many frames the OCR/ASR cues matched), then sequences grouped by video. Each sequence is a row of event frames with the similarity under each frame.
- *Nudging.* Each event frame moves by −10, −5, −1, +1, +5 or +10 **frames**, not keyframes. This server has no source video files, so it cannot decode the moved frame. The tile keeps showing the original keyframe, labelled "Keyframe 36053", with the note "Moved from 36053; no preview of this exact frame on this server." and a Reset button.

**Collections** (`CollectionsPage.jsx`)
- Reassign and Withdraw are disabled, with a tooltip, on collections owned by departments the user holds no grant for (for archive.manager: L24–L26).
- The import dialog describes the package as `ocr/` (keyframe records), with `asr/` and `keyframes/` optional.

**Administration** (`AdminPage.jsx`): same function as before, restyled.

### What the system does not do

The report must describe the behaviour below as it is:

- **Translation.** Visual and image search do not translate the query; the backend ignores `language` on `/search/collection`. Translation exists only for ordered events.
- **Reassign.** The backend checks only the *target* department, so an archive manager could move a collection out of a department they hold no grant for. The UI blocks this; the backend does not yet. Whether to fix the backend is the user's decision.
- **Nudging.** There is no preview of a nudged frame on this deployment (see above).

## Steps

### 1. Retake the stale figures

All nine `dacn_report/Figures/ui_*.png` files are stale. There is no `ui_06`.

**Setup**
- Match the current files: a 1440 × 900 CSS-pixel viewport at device scale 2, giving a 2880 px wide PNG.
- Sign in with the demo accounts in `backendAIC2025/scripts/demo_accounts.local.json`. Use the credentials only to sign in: never print them, paste them into chat, write them into a file, or commit them.
- The first search after switching model takes 13–53 s while the backend loads it; wait for the results.

**Each figure.** The instruction text in the `\reportfig{…}{…}{SCREENSHOT: …}` call of each figure (Chapter 5, §Interface design) names what the picture must show. Step 2 updates two of those texts; capture what the updated text says.

| File | Account | State to capture |
|---|---|---|
| `ui_01_login.png` | none | Sign-in page after a wrong password, so "Invalid username or password." shows. |
| `ui_02_search_home.png` | news.editor | Search page before any query: header, intro, query bar with image and Advanced buttons, four chips, the mode guide. |
| `ui_03_results_grid.png` | news.editor | Visual query "a news anchor in the studio": count and summary line, toolbar, at least two rows of cards. Hover one card so its round buttons show. |
| `ui_04_inspector.png` | news.editor | Visual query "a reporter standing on a flooded street". Open a card whose inspector shows both OCR and ASR text; L22 · V018 frame 6280 does. |
| `ui_05_hybrid_ocr.png` | news.editor | The same visual query, then the OCR chip, Hybrid filter, text "ngập", Apply. Capture the chip "OCR · filter", the filter tag and the 2-frame result, with the OCR popover reopened on Hybrid filter. |
| `ui_07_ordered_events.png` | news.editor | Three events: "people gathered at night behind a barrier"; "a male news anchor in a blue shirt standing in the studio"; "police at a night traffic accident with a truck and a fallen motorbike" with OCR "va chạm xe tải". Max gap 60 s. Show the form and at least the first sequence (L21 · V001). |
| `ui_08_neighbours_player.png` | news.editor | Two captures composed side by side into one PNG, as the current 3538 × 1400 file is: the ±10 strip opened from a result, and the player opened at that result's timestamp. |
| `ui_09_collections.png` | archive.manager | Collections table, including the disabled actions on L24–L26. |
| `ui_10_admin_users.png` | admin | Administration, Users tab, with the Edit dialog of news.editor open. Close it with Cancel. |

**Constraints**
- `ui_09`: the caption asks for the validation-report dialog "if possible". That dialog appears only after an import, and an import writes to the live database. Capture the table without the dialog unless the user approves an import.
- `ui_10`: leave every user as you found them; save nothing.

**Done when** all nine files are replaced, each opened once, and each shows every element its instruction text names.

### 2. Correct the stale statements

Line numbers drift as the files change; find each one by its quoted text.

| File and text | What is true now |
|---|---|
| `chapter5_analysis_design.tex`, UC main flow, "5. The system translates the query if the model requires English" | Visual search encodes the query as typed. Drop the translation clause, or state that translation applies only to ordered events. |
| `chapter4_proposed_system.tex`, semantic search module, "Optionally translates Vietnamese queries for English-only encoders." | Same fact: translation belongs to ordered-event retrieval. Move or reword the bullet. The same list names "CLIP"; the UI offers BEiT-3, Jina and PE, and the backend maps `clip` to `pe`. |
| `chapter5_analysis_design.tex`, ordered-events UC step 6, "move the selected keyframe of an event to a neighbouring keyframe" | The user moves an event's frame by ±1, ±5 or ±10 frames. |
| `chapter5_analysis_design.tex`, inspection UC exception 3a, "that section is hidden" | The section stays and states that no OCR text or speech is recorded for the frame. |
| `chapter5_analysis_design.tex`, "The \emph{Advanced} popover contains the embedding model, the number of results, and translation." | The Advanced popover holds the model and the number of results. Translation sits in the ordered-event panel, beside max gap, candidate videos and model. |
| `chapter5_analysis_design.tex`, `ui_03` instruction text, "frame, modality tags; toolbar with count, filters, sort; pagination." | Cards show keyframe, score badge, time, video and frame; the toolbar shows count and summary, sort, collection, video and exclude filters; pagination. |
| `chapter5_analysis_design.tex`, "score, timestamp, and modality tags; hovering a card reveals quick actions" | Cards carry no modality tags; hover or keyboard focus reveals the quick actions. The modes that matched are listed in the inspector's "Matched by". |
| `chapter5_analysis_design.tex`, `ui_05` instruction text, "chip labelled ``OCR · Hybrid''" | The chip reads "OCR · filter", and the active filter appears as a tag under the chips. In Hybrid mode the matched OCR text is highlighted in the inspector, not on the cards. |
| `chapter5_analysis_design.tex`, "every event can be nudged to a neighbouring keyframe" | Every event can be nudged by ±1, ±5 or ±10 frames. |

Also check, and edit only if it now reads wrong: "\emph{one search bar for all modes}" in §Interface design. Ordered events uses its own panel in place of the query bar, as it did before the redesign.

**Done when** every row is edited, or left unchanged with a reason you report to the user.

### 3. Update `dacn_report/FIGURES_GUIDE.md`

In sections C3 and C4:
- Remove the preparation step about hiding competition elements; the code no longer has them.
- Replace the suggested queries with the ones from step 1.
- Move `ui_01`, `ui_09` and `ui_10` from "wireframes" (C4) to real screenshots.

**Done when** C3 and C4 describe how the nine screenshots of step 1 were taken.

### 4. Offer the Chapter 6 component rows

`chapter6_implementation_testing.tex`, table "Main frontend components", lists the main components; its rows are still true. The redesign added `Shell` (shared header and user pop-over), `ResultCard` (one result card), `Inspector` (result inspector drawer) and `format.js` (shared labels and formatting). Ask the user whether to add rows for them.

**Done when** the user has answered, and their answer is applied.

### 5. Compile

XeLaTeX is installed (MiKTeX). From `dacn_report/`, run `xelatex main.tex` twice.

**Done when** the PDF builds with no new errors, no `Placeholder:` box remains for a `ui_*` figure, and the nine figures appear in Chapter 5.

### 6. Report to the user, in Vietnamese

List:
- the figures replaced;
- the statements edited, and any left with their reason;
- whether the Chapter 6 rows were added;
- the open decisions on the Reassign backend check and on translation for visual search, from "What the system does not do".
