# Report scope decisions

Last updated: 2026-11-29

## Decisions of 2026-11-29 (override the sections below where they conflict)

- The report is written in English.
- RBAC and authentication are presented as a design in the report; the code provides a working demo.
- All competition material is removed completely: DRES, submission, KIS/QA, competition results, and organizer names. It does not appear in an appendix either. "TRAKE" is renamed "ordered-event retrieval".
- BEiT-3 moves from optional to core. Ranking is described with RRF.
- Gemini query expansion was removed from the system and the report on 2026-12-01 (no measurable gain). The proposal is not yet submitted, so the objective list drops it entirely: six objectives O1–O6, and Gemini is not mentioned anywhere.
- Ingestion follows a two-tier model: an offline preprocessing pipeline (design, based on the 2025 paper) and an online import-and-publish step run by the Archive manager (demo). The demo runs on prepared data.
- The demo dataset (873 videos, 317,961 keyframes, collections L21-L30) is split into five departments: News, Sports, Education, Lifestyle & Entertainment, and Documentary.
- Object search (YOLO detections, spatial relations), caption search, colour search, the Traffic department and collection S01 were removed from the system and the report on 2026-12-01: the archive has no detection, caption or colour data. O2 now reads semantic retrieval plus OCR/ASR text retrieval. See HUONG_DAN_HOAN_THIEN_BAO_CAO.md §8.

## Project identity

This repository is being prepared as a specialized software project based on the project proposal. The current codebase was previously used for a video-retrieval competition, so the report must describe it as a product for organizational video archives rather than as a research paper.

## Source priority

1. project-proposal.pdf defines the required project scope.
2. enhancemutimodel.pdf is the main technical foundation from 2025.
3. SOICT_2026_Paper___MLIoT_Newbie.pdf is an unpublished draft and may be used only to explain internal extensions or design ideas.
4. DACN___HK241.pdf defines the report organization and visual style.
5. dacn (1).zip provides the LaTeX file organization.

## Product-first framing

The report must prioritize:

- A usable video archive and keyframe retrieval workflow.
- Semantic search, OCR and ASR search, multimodal filtering, and temporal event retrieval.
- Timestamp navigation and result inspection.
- Authentication, RBAC, and department-based access control.
- Frontend, backend, API, database, deployment, testing, and maintainability.

Retrieval metrics such as Precision@K, Recall@K, MRR, or temporal accuracy support the product evaluation. They must not become the only definition of success.

## Feature priority

### Core product

- Video/keyframe archive and indexing.
- Semantic retrieval.
- OCR retrieval.
- Multimodal or hybrid filtering.
- Cross-modal temporal event retrieval.
- Timestamp navigation and result inspection.
- Authentication, RBAC, department scope, API, frontend, backend, and deployment.

### Optional extensions

- ASR retrieval.
- Gemini query interpretation or expansion.
- BEiT-3 or multiple embedding models.
- Image search.

These features may remain in the code and report, but they must be labeled as additional capabilities and evaluated only if stable.

### Competition-only utilities

- DRES submission.
- Challenge-specific batch names, collection names, and dataset assumptions.
- Competition-specific ranking or submission logic that is not required by the organizational product.

These features should be mentioned briefly or moved to an appendix. The report must not define the product around them.

## Report structure

The LaTeX report uses eight chapters:

1. Introduction.
2. Technical Background.
3. Survey of Existing Systems.
4. Proposed System.
5. Analysis and Design.
6. Implementation and Testing.
7. System Evaluation.
8. Conclusion.

The report also contains declaration, abstract, lists of figures and tables, references, a work plan, and a detailed task assignment.

## Team assignment

- Khoi leads problem formulation, the 2025 foundation, semantic/OCR/ASR retrieval, temporal retrieval, and AI evaluation.
- Thai leads stakeholders, frontend/backend/API, database, authentication/RBAC, UI/UX, testing, and system evaluation.
- Both students review integration, screenshots, measured results, conclusions, and the final consistency between code and report.

## Current state

- Only the report source has been changed for the product-first framing.
- Application code has not been changed.
- The LaTeX source is under the dacn_video_retrieval_latex folder.
- All numerical results, screenshots, supervisor information, and final model/version details remain placeholders until verified.
- Do not claim a novel state-of-the-art algorithm or an accepted SOICT 2026 publication.
