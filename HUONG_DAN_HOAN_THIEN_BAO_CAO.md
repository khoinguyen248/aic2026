# Hướng dẫn hoàn thiện báo cáo ĐACN – Multimodal Video Retrieval System

> Ngày lập: 29/11/2026 · Người dùng: Khôi, Thái
> **Quyết định đã chốt (29/11/2026):** (1) báo cáo viết bằng **tiếng Anh**; (2) RBAC/Auth: **báo cáo trình bày thiết kế, code phải có demo chạy được**; (3) **bỏ hoàn toàn** mọi thứ liên quan đến cuộc thi (DRES, nộp bài, KIS/QA, kết quả thi, tên BTC), kể cả trong phụ lục; (4) dùng bộ dữ liệu hiện có, chia theo phòng ban như §8. Phân tích tiền xử lý ở §7.
>
> Dựa trên: `dacn_report/` (LaTeX hiện tại), `DACN___HK241.pdf` (mẫu), `enhancemutimodel.pdf` (paper 2025, đã xuất bản), `SOICT_2026_Paper___MLIoT_Newbie.pdf` (bản nháp, chưa xuất bản), proposal gửi thầy Trương Tuấn Anh, và mã nguồn hiện có trong repo.

---

## 0. Đánh giá nhanh hiện trạng

| Chương (báo cáo của nhóm) | Tương ứng note GV | Mức hoàn thiện | Nhận xét chính |
|---|---|---|---|
| 1. Introduction | Chương 1 | ~70% | Nội dung đúng hướng, nhưng mục tiêu chưa khớp 7 mục tiêu của proposal; văn phong quá dè dặt. |
| 2. Technical Background | (phụ trợ) | ~40% | Viết như template ("candidate", "shall be specified"), thiếu hẳn các công nghệ AI cốt lõi (TransNetV2, KDE-GMM, YOLO, OCR stack, Gemini, RRF, FAISS/Qdrant). |
| 3. Survey of Existing Systems | Chương 2 | ~75% | 4 hệ thống ổn, nhưng thiếu hình chụp từng sản phẩm, thiếu bảng ✓/✗ có cột "hệ thống của nhóm", phần "rút ra hệ thống sẽ phát triển" còn yếu. |
| 4. Proposed System | Chương 3 (yêu cầu) | ~70% | Khung FR/NFR/use case tốt. Thiếu stakeholder, NFR chưa có chỉ tiêu cụ thể, use case chưa ở dạng bảng đặc tả như mẫu. |
| 5. Analysis and Design | Chương 3 + 4 | ~35% | **Toàn bộ hình đang là `\placeholderfigure`** dù đã có 13 PNG trong `Figures/`. Thiếu class diagram (note bắt buộc), thiếu thiết kế giao diện, ERD chưa có User/Role/Department. |
| 6. Implementation & Testing | Chương 5 | ~10% | Chỉ là khung. |
| 7. Evaluation | (mẫu có) | ~5% | Chỉ là khung, chưa có số liệu. |
| 8. Conclusion | (mẫu có) | ~10% | Chưa có kế hoạch giai đoạn ĐATN (mẫu có). |

**Kết luận:** Ch.1–4 chỉ cần sửa lại cho khớp; Ch.5 phải gắn hình và bổ sung nhiều; Ch.6–8 phải viết gần như từ đầu, nhưng **phần lớn tư liệu đã có sẵn** trong code và 2 paper.

---

## 1. Đối chiếu cấu trúc với mẫu DACN_241

Mẫu dày 147 trang: Ch.5 (Phân tích & Thiết kế) chiếm khoảng 74 trang (tr.44–118), Ch.6 (API + kiểm thử) khoảng 16 trang. Báo cáo của nhóm nên đặt mục tiêu khoảng **90–120 trang**.

| Mục trong mẫu | Cách mẫu trình bày | Báo cáo nhóm hiện tại | Việc cần làm |
|---|---|---|---|
| 1.x Giới thiệu đề tài | Bối cảnh, thực trạng ở VN, lợi ích, mục tiêu, phạm vi, cấu trúc | Có đủ | Thêm bối cảnh **đài truyền hình / kho lưu trữ tổ chức** (Sports, News, Weather…) như proposal |
| 2.x Công nghệ | Mỗi công nghệ 1–2 trang: là gì, kiến trúc (có hình), **vì sao chọn, dùng vào đâu** | Mô tả chung chung, nhiều placeholder | Viết lại (xem §3) |
| 3.x Sản phẩm liên quan | 4 sản phẩm, **mỗi sản phẩm có 1 hình chụp**, có mục "Nhận xét chung" với bảng so sánh tính năng | Có 4 sản phẩm, không có hình | Thêm hình và bảng ✓/✗ |
| 4.1 Mô tả hệ thống | Tổng quan, đối tượng sử dụng, **module + danh sách tính năng từng module** | Có, nhưng ngắn | Mở rộng module như mẫu |
| 4.2 FR / NFR / dữ liệu | FR theo module + nhóm người dùng; **NFR chia bảng theo hạng mục với chỉ số cụ thể** | NFR chỉ nói "sẽ đo" | Đặt chỉ tiêu số |
| 5.1.1 Mô hình hóa nghiệp vụ | BPMN/activity **cho từng quy trình** + giải thích từng bước | 2 placeholder | Vẽ 3–4 activity diagram |
| 5.1.2 Mô hình hóa tương tác | **Use case toàn hệ thống + use case từng module + bảng đặc tả mỗi use case** (Tên, Đối tượng, Mô tả, Điều kiện kích hoạt, Tiền/Hậu điều kiện, Luồng chính, Luồng thay thế, Luồng ngoại lệ) | Use case viết dạng đoạn văn | Chuyển sang bảng (template ở §4) |
| 5.2 Giải pháp công nghệ | Phân tích sâu **một vấn đề kỹ thuật trọng tâm** (Kafka realtime) kèm bảng so sánh | Có phần retrieval design | Đây là chỗ đặt **Cross-modal Temporal Event Retrieval** (trọng tâm nghiên cứu của proposal) |
| 5.3.1 Kiến trúc | Hình kiến trúc + giải thích từng tầng | Placeholder | Gắn hình D09 đã vẽ lại |
| 5.3.2 CSDL | EERD + giải thích thực thể | Placeholder | ERD đầy đủ (xem §2-D) |
| 5.3.3 Thiết kế chi tiết | **Class diagram + mô tả từng lớp** (thuộc tính, phương thức, quan hệ) | **Không có** | Bắt buộc bổ sung |
| 5.3.4 Thiết kế giao diện | **~40 ảnh giao diện** | Chỉ có 1 bảng | Chụp UI hiện có + wireframe màn mới |
| 6.1 Thiết kế API | Mỗi endpoint: URL, Method, Description, bảng Request body, Responses theo mã lỗi | Template 4 dòng | Viết đủ ~18 endpoint thật (danh sách ở §3) |
| 6.2 Kiểm thử | Mô tả, bảng dữ liệu liên quan, **bảng test case (ID, Testcase, Mô tả, Input, Kỳ vọng)** | Template | Viết 25–40 test case |
| 7 Đánh giá | Đo thật, có bảng số và **phân tích dưới mỗi bảng** | Template | Dùng số liệu thật (xem §3) |
| 8 Tổng kết | Kết quả, hướng phát triển, **kế hoạch giai đoạn 2 (ĐATN) theo tuần và theo thành viên** | Chưa có kế hoạch ĐATN | Đổi `five_week_plan` thành kế hoạch ĐATN |

---

## 2. Các vấn đề xuyên suốt (sửa trước khi viết thêm)

### A. Văn phong đang giống một bản đặc tả chưa làm
Các chương 1, 2 và 5 dùng rất nhiều cụm như *"is proposed"*, *"candidate"*, *"shall be specified as [placeholder]"*, *"does not claim…"*. Hội đồng đọc sẽ hiểu là **nhóm chưa làm gì**, trong khi thực tế đã có hệ thống chạy được và đạt kết quả ở AI Challenge.

Quy tắc viết lại:
- **Đã có code** (CLIP/BEiT-3, Qdrant/FAISS, OCR, ASR, caption, object/traffic, hybrid filter, TRAKE, Gemini, frame server, Docker Compose): viết khẳng định ở thì hiện tại, ví dụ *"The backend uses Flask 3.x…"*, và ghi rõ phiên bản.
- **Chưa có code** (Auth, RBAC, department, admin, pipeline đưa video mới vào): gom về một nhãn duy nhất, ví dụ *"Designed in this phase; implemented in the capstone phase"*. Không rải từ "proposed" ở khắp nơi.
- Mỗi chương chỉ cần **một** câu nói rõ không claim SOTA, không lặp lại ở mọi mục.
- Bỏ các đoạn "meta" như *"This chapter does not claim the use of Swagger, OpenAPI, Prometheus…"*.

### B. Báo cáo đang lệch so với proposal đã gửi thầy
Proposal là văn bản thầy duyệt, nên báo cáo phải bám theo nó. Hiện có các chỗ lệch sau:

| Mục tiêu trong proposal | Báo cáo hiện tại | Code hiện tại | Đề xuất |
|---|---|---|---|
| 1. Pipeline tiền xử lý: tách cảnh, trích keyframe | Ghi "Outside the proposed scope: on-demand extraction" | Không có trong repo (chỉ có script import) | **Đưa vào core** theo mô hình 2 tầng ở **§7**: pipeline offline (thiết kế + tham chiếu paper 2025) và bước Import/Publish online do *Archive manager* thực hiện. |
| 2. CLIP **và BEiT3**, YOLO, OCR | BEiT-3 bị xếp "optional" | Qdrant có 3 collection: **BEiT-3 large, Jina-embeddings-v5-omni-small, PE-Core-bigG-14-448**; CLIP ViT-L-14 (LAION-2B) nằm ở luồng FAISS cũ | Đưa BEiT-3 vào core. Viết đúng 4 encoder thật; CLIP là baseline/legacy. Giải thích ngắn vì sao thêm Jina (hỗ trợ tiếng Việt native) và PE. |
| 2. Đặc trưng thị giác như **màu sắc** | Không nhắc | Chưa thấy API tìm theo màu | Mô tả color detection 11 màu, lưới 7×7 (paper 2025). Nếu chưa có API thì ghi là kế hoạch ĐATN. |
| 3. **Gemini** hiểu và mở rộng truy vấn | Bị xếp "optional" | Đã có (`helpers.py`, gemini-2.5-flash-lite, sinh câu đồng nghĩa) | Đưa vào core, có FR riêng |
| 4. **Cơ chế xếp hạng đa phương thức** | Chỉ có "filtering", nói rõ không fusion | Paper 2025 dùng **RRF** | Viết RRF vào 5.2 vì đây chính là "multimodal ranking" |
| 5. Cross-modal temporal | Có (thuật toán DP từ draft SOICT) | Có (`trake_service.py`) | Giữ. Thêm Algorithm 2 của paper 2025 làm baseline. |
| 6. Auth + RBAC theo phòng ban | Chỉ có thiết kế | **Chưa có** (`user_controller` là code thừa về "teachers") | Xem câu hỏi ở §6 |
| 7. Giao diện tìm kiếm, xem keyframe, nhảy timestamp | Có mô tả | Đã có (React, YoutubePlayer, TrakePanel…) | Chụp màn hình |

Cần cập nhật lại `REPORT_SCOPE_DECISIONS.md`: chuyển Gemini và BEiT-3 từ "Optional extensions" lên "Core".

### C. Chưa khai thác các đóng góp đã xuất bản
Paper 2025 (Khôi là đồng tác giả thứ nhất) có nhiều nội dung mà báo cáo hiện không nhắc tới:
- **KDE-GMM thresholding** (Algorithm 1) để chọn ngưỡng cắt cảnh cho TransNetV2 hoặc SliTraNet.
- **K-Means (K=3) trên đặc trưng MobileNetV2** để chọn keyframe đại diện.
- **Pipeline OCR nhiều tầng**: CRAFT → ViT phân loại kiểu chữ → EasyOCR/Tesseract/PaddleOCR/SFR → LayoutLMv3.
- **Object**: YOLOv11 (COCO) và YOLOv8 (OpenImagesV7), mã hóa vị trí bằng lưới 7×7 (`codloc`/`codclass`).
- **Color**: 11 màu, lưới 7×7.
- **Gemini query augmentation** và **RRF** (k = 60).
- **Cross-modal temporal (Algorithm 2)** dùng cửa sổ thời gian `wd = 10`.

Những nội dung này đặt vào **Ch.2** (nền tảng), **Ch.5.2** (giải pháp) và **Ch.6** (hiện thực tiền xử lý). Trích dẫn `vo2025enhanced` cho mỗi nội dung.

Draft SOICT 2026 (EVISTA / TEMPO-P) **không được gọi là paper**. Hãy trình bày như *"phương pháp nội bộ của nhóm phát triển trong hệ thống"*. Ch.5 hiện đang làm đúng việc này.

### D. Sơ đồ: đã vẽ nhưng chưa gắn, và đang mang góc nhìn của cuộc thi
- Ch.5 dùng `\placeholderfigure` cho mọi hình, trong khi `dacn_report/Figures/01…13.png` đã có. Cần thay bằng `\includegraphics[width=\linewidth]{Figures/09_component_architecture.png}`.
- **D01 (use case)** vẫn còn actor *Competition operator*, *DRES*, use case *Submit KIS/QA/TRAKE*, *Connect to DRES*. **Xóa hẳn.** Actor đổi thành **Department user, Archive manager, Administrator**, và thêm use case *Import & publish collection*, *Expand query with Gemini*, *Search by color*. Actor phụ: *Video host (YouTube)*, *Gemini API*.
- **D08 (sequence DRES)**: **xóa hẳn**, kể cả file `.drawio`/`.png` khỏi thư mục báo cáo.
- Trong code, khi làm demo, cũng nên gỡ `dresApi.js` và `SubmissionModal` khỏi giao diện để ảnh chụp không còn nút "Submit".
- **D11 (data model)** thiếu các thực thể `User`, `Role`, `Permission`, `Department`, `Collection`, `ResourceGrant` và quan hệ `Video → Department`. Phải bổ sung vì đây là điểm khác biệt "organizational" của đề tài.
- **Thiếu hẳn:** class diagram, use case theo từng module, activity cho quy trình ingest và quy trình quản trị, sequence cho Gemini expansion.

Danh sách hình cần có cho Ch.5 (khoảng 20 hình):

| ID | Hình | Trạng thái |
|---|---|---|
| D01 | Use case toàn hệ thống | Vẽ lại (bỏ DRES, đổi actor) |
| D01a–d | Use case theo module: Search, Inspect/Playback, Ingest/Archive, Admin/RBAC | **Mới** |
| D02 | Activity: tìm kiếm và xem kết quả | Có, cần cập nhật |
| D02b | Activity: ingest video (tách cảnh → keyframe → trích đặc trưng → index → publish) | **Mới** |
| D02c | Activity: cấp quyền theo phòng ban | **Mới** |
| D03–D07 | Sequence: visual, metadata, hybrid, TRAKE, inspection | Có, rà lại để bỏ chi tiết của cuộc thi |
| D07b | Sequence: Gemini query expansion + RRF | **Mới** |
| D09 | Kiến trúc thành phần | Có, thêm Auth/Policy |
| D10 | Deployment | Có |
| D11 | ERD/logical data (Mongo collections + Qdrant payload + bảng User/Role/Dept) | Vẽ lại |
| D12–D13 | Auth, authorization | Có (proposed) |
| D14 | **Class diagram** (backend: Controller/Service/Repository + domain: Video, Keyframe, Event, TrakeQuery, User, Role, Department…) | **Mới, bắt buộc** |
| D15 | Pipeline tiền xử lý (theo Fig.1 paper 2025) | **Mới** |
| D16 | Sơ đồ thuật toán TEMPO-P / temporal alignment | **Mới** |

---

## 3. Hướng dẫn chi tiết từng chương

### Chương 1 – Introduction
- Giữ phần 1.2 (static vs temporal evidence) vì viết tốt.
- Thêm **1.x Bối cảnh tổ chức**: kho video của đài truyền hình chia theo phòng ban (Sports, News, Weather, Entertainment), lấy đúng ví dụ trong proposal. Ví dụ biên tập viên News cần tìm lại cảnh "phóng viên đứng trước tòa nhà, sau đó xuất hiện biển chữ X".
- **Mục tiêu (1.4)**: thay 6 mục hiện tại bằng **đúng 7 mục tiêu của proposal**, giữ nguyên thứ tự, rồi cập nhật bảng traceability cho khớp.
- Thêm mục **"Đóng góp của đồ án"** dạng gạch đầu dòng: (1) tích hợp pipeline đã công bố ở paper 2025 thành sản phẩm; (2) mở rộng ASR và hybrid filter; (3) temporal retrieval đa phương thức; (4) thiết kế RBAC theo phòng ban.
- Phần "Report organization": giữ bảng, ghi chú chương nào ứng với mục nào trong note của GV.

### Chương 2 – Technical Background (viết lại phần lớn)
Theo mẫu, mỗi công nghệ cần: **khái niệm → kiến trúc hoặc hình minh họa → ưu, nhược → vì sao nhóm chọn → dùng ở module nào → phiên bản**. Cấu trúc đề xuất:

1. **Tiền xử lý video**: TransNetV2 (shot boundary), KDE-GMM (ngưỡng thích nghi, có công thức và Algorithm 1), K-Means + MobileNetV2 (chọn keyframe).
2. **Mô hình thị giác–ngôn ngữ**: CLIP, BEiT-3 (có hình kiến trúc, so sánh ngắn).
3. **Vector search**: FAISS và Qdrant (code dùng cả hai). Viết rõ distance, dimension, HNSW. Encoder thật đang dùng: BEiT-3 large (`beit3_large_patch16_224.pth`), `jinaai/jina-embeddings-v5-omni-small`, `timm/PE-Core-bigG-14-448`, và CLIP ViT-L-14 (LAION-2B) làm baseline.
4. **Object detection**: YOLOv8/YOLOv11, mã hóa lưới 7×7.
5. **OCR**: pipeline nhiều tầng. **ASR** và **caption**: source **không chứa** bước sinh ASR/caption, chỉ nạp JSON có sẵn (xem §7.3). Trình bày ASR ở mức Whisper-family (PhoWhisper/Whisper-v3 là lựa chọn ghi trong `AIC2026_IMPROVEMENT_SPEC`) và nói rõ transcript được sinh offline.
6. **LLM**: Gemini 2.5 Flash-Lite cho query expansion (prompt, chi phí, độ trễ, quota).
7. **Xếp hạng đa phương thức**: RRF (công thức).
8. **Ứng dụng**: Python, Flask (blueprint), React + Vite, Node.js/Express (frame server), MongoDB (Atlas Search / fuzzy), Docker Compose, Jenkins (repo có `Jenkinsfile`).
9. **Bảo mật**: JWT/session, bcrypt, RBAC (NIST). Viết ngắn gọn.
10. Bảng tổng hợp "Công nghệ – vai trò – phiên bản".

Lấy phiên bản từ `backendAIC2025/requirements*.txt`, `frontend-final/vite-project/package.json`, `backend-framesAIC2025/package.json` và `compose.yaml`.

### Chương 3 – Survey (≈ chương 2 trong note của GV)
- Mỗi sản phẩm: thêm **1 hình chụp** (trang demo hoặc tài liệu chính thức, ghi nguồn), thêm đoạn **Ưu điểm / Hạn chế** ở cuối.
- Bảng **so sánh ✓/✗** có thêm cột **"Hệ thống của nhóm"**, với các tiêu chí: text query, image query, OCR, ASR, object, color, LLM expansion, ordered multi-event, timestamp navigation, self-hosted, RBAC theo phòng ban, chi phí.
- Tùy chọn **3.5 Hệ thống nghiên cứu**: VISIONE, vitrivr, lifeXplore (VBS), hệ thống của paper 2025. Mục này giúp làm rõ phần temporal.
- **3.6 Nhận xét chung → Hệ thống sẽ phát triển**: mỗi khoảng trống tìm được ghi thành một yêu cầu, ví dụ "Gap G1 → FR-xx". Đây chính là ý "Rút ra được hệ thống sẽ phát triển" trong note của GV.

### Chương 4 – Proposed System (≈ chương 3 trong note: yêu cầu)
- Thêm **4.1.x Stakeholders** (note có nêu): bảng gồm Stakeholder, Vai trò, Mối quan tâm, Mức ảnh hưởng. Danh sách: Department user (phóng viên, biên tập viên), Archive manager, Administrator, IT/DevOps, Ban lãnh đạo tổ chức, GVHD.
- **Roles** nên khớp proposal: *Department user*, *Archive manager* (truy cập nhiều phòng ban, quản lý collection, chạy ingest), *Administrator*. Hiện báo cáo dùng "Department manager". Cần thống nhất tên trong toàn bộ báo cáo.
- **Modules (4.1.3)** viết theo kiểu mẫu, mỗi module có danh sách tính năng: (1) Ingest & Indexing, (2) Semantic Search, (3) Metadata Search (OCR/ASR/Object/Color), (4) Query Understanding (Gemini), (5) Multimodal Ranking & Hybrid, (6) Temporal Event Retrieval, (7) Inspection & Playback, (8) Identity & Access (RBAC), (9) Administration.
- **FR bổ sung**: FR ingest video, FR Gemini expansion (bật/tắt, hiển thị câu mở rộng để người dùng chọn), FR color search, FR RRF fusion.
- **NFR**: làm theo mẫu, mỗi hạng mục một bảng con với chỉ tiêu cụ thể. Ví dụ: *semantic search p95 ≤ 2 s trên N ≈ X keyframe*; *TRAKE 3–4 sự kiện p95 ≤ 10 s*; *100% request media ngoài phạm vi bị từ chối (403)*; *khởi động toàn hệ thống bằng 1 lệnh `docker compose up`*. Đây là **mục tiêu**; Ch.7 sẽ ghi kết quả đạt hay không.

### Chương 5 – Analysis & Design (chương nặng nhất)
1. **5.1.1 Nghiệp vụ**: 3–4 activity diagram (ingest, search và inspect, TRAKE, cấp quyền), mỗi hình kèm giải thích từng bước như mẫu.
2. **5.1.2 Tương tác**: use case tổng + use case theo module + **bảng đặc tả cho mỗi use case**, khoảng 12–15 bảng. Template LaTeX ở §4.
3. **Sequence diagram**: D03–D07, D07b, D12, D13. Mỗi hình có 1 đoạn giải thích.
4. **5.2 Giải pháp công nghệ** (trọng tâm, tương ứng mục "Xử lý thời gian thực/Kafka" của mẫu):
   - 5.2.1 Tiền xử lý: KDE-GMM và chọn keyframe.
   - 5.2.2 Multimodal ranking: RRF so với filter giữ thứ tự (giữ phần hybrid hiện có).
   - 5.2.3 **Cross-modal Temporal Event Retrieval**: (a) baseline Algorithm 2 (pivot + window) của paper 2025; (b) phương pháp hiện tại (candidate-video discovery → DP → localization → ranking), giữ phần công thức đang có; (c) **bảng so sánh hai cách**.
5. **5.3.1 Kiến trúc**: hình và giải thích theo tầng (Presentation / API & Orchestration / Retrieval services / Storage / Media / Auth).
6. **5.3.2 CSDL**: ERD và **bảng mô tả từng collection** (tên trường, kiểu, ý nghĩa, index). Lấy trường thật từ `AIC_DATABASE_MONGODB/` và `scripts/import_ocr_asr.py`, `import_detseg.py`. Thêm schema cho User/Role/Department/Collection/Grant.
7. **5.3.3 Class diagram** và mô tả từng lớp theo đúng format mẫu (Thuộc tính, Phương thức, Quan hệ).
8. **5.3.4 Giao diện**: chụp các màn đang có (tìm kiếm text, kết quả, inspector/neighbor frames, YouTube player nhảy timestamp, TrakePanel, ASR results, image search). Màn **chưa có** (Login, chọn collection theo phòng ban, Admin users/roles, Ingest status) thì vẽ **wireframe Figma** và ghi rõ là wireframe. Nhắm khoảng 15–25 hình.

### Chương 6 – Implementation & Testing (≈ chương 5 trong note: hiện thực)
**6.1 Stack**: bảng phiên bản thật.

**6.2 API**: mỗi endpoint viết theo format mẫu (URL, Method, Description, bảng Request body gồm Khóa/Kiểu/Mô tả/Bắt buộc, Responses theo 200/400/404/500). Danh sách endpoint hiện có trong code:

| Nhóm | Endpoint |
|---|---|
| Health | `GET /health/app`, `GET /health/db1`, `GET /health/db2`, `GET /search/health` |
| Semantic | `POST /search/collection` (Qdrant text), `POST /search/image` |
| Metadata | `POST /search/ocr`, `POST /search/asr`, `POST /search/caption`, `POST /search/traffic` (object/detseg) |
| Hybrid | `POST /search/ocr_filter`, `POST /search/asr_filter` |
| Temporal | `POST /search/trake` |
| Inspection/Media | `POST /search/frame_detail`, `GET /search/frame`, `POST /search/infoframes`, `POST /search/framerange`, frame server (Express) |
| Auth/RBAC (thiết kế) | `POST /api/auth/login`, `POST /api/auth/logout`, `GET /api/me`, `GET/POST /api/admin/users`, `…/roles`, `…/departments`, `…/grants` – ghi rõ là "designed" |
| Collection/Import (mới, demo) | `GET /api/collections` (chỉ trả collection trong phạm vi phòng ban), `POST /api/admin/collections/import`, `POST /api/admin/collections/{id}/publish` |
| Cần bỏ | `/user/teachers`, `/user/teacher-positions` (code thừa); DRES (`dresApi.js`, `SubmissionModal`) **xóa hẳn**, không đưa vào báo cáo |

**6.3 Hiện thực module AI**: tiền xử lý, encode, index, import OCR/ASR/detseg, Gemini, TRAKE. Mỗi phần **1 listing code ngắn lấy từ repo thật**, thay listing giả `parse_query…` hiện có.

**6.4 Frontend**: mô tả các component (`App.jsx`, `TrakePanel.jsx`, `AsrResults.jsx`, `YoutubePlayer.jsx`, `FrameCalc.jsx`…) và cách quản lý state.

**6.5 Triển khai**: `compose.yaml` (services, volumes, healthcheck), Jenkins CI. Không đưa secret vào báo cáo.

**6.6 Kiểm thử** theo format mẫu:
- Mô tả: unit (pytest có sẵn: `test_health.py`, `test_mongo_search_controller.py`, `test_qdrant_controller.py`), API (Postman/pytest), E2E thủ công.
- Bảng dữ liệu liên quan: các collection Mongo và Qdrant dùng trong test.
- Bảng test case (ID, Testcase, Mô tả, Input, Kỳ vọng, Kết quả), khoảng 25–40 case chia nhóm: S (semantic), M (metadata), H (hybrid), T (TRAKE), I (inspection), A (auth, nếu có).

### Chương 7 – Evaluation
Không cần chờ code mới, vì đã có nguồn số liệu thật:
- **Retrieval**: dùng framework `backendAIC2025/app/eval/eval_trake.py` (đã có các chỉ số R@K, MRR, MATE, Kendall τ, latency breakdown). `TRAKE_EVAL_RESULTS.md` hiện mới có **3 truy vấn có ground truth**, quá ít. Nhóm cần **tự soạn bộ truy vấn nội bộ** theo §8.3 và gọi là *"internal benchmark"*, không dùng tên hay truy vấn của BTC.
- **Single-event**: tự soạn khoảng 40 truy vấn có ground truth, rải đều các phòng ban. Đo R@1/R@5/R@10/MRR cho BEiT-3, Jina, PE, CLIP (baseline), +Gemini expansion, +RRF.
- **Hiệu năng**: script gọi mỗi endpoint 50–100 lần, ghi p50/p95, cold và warm, cấu hình máy. `TRAKE_EVAL_RESULTS.md` đã có mẫu bảng latency theo tầng (encode/tier1/tier2) để tái dùng.
- **RBAC (demo)**: ma trận allow/deny chạy thật trên code demo, xem §8.2.
- Theo mẫu, **dưới mỗi bảng có 3–4 gạch đầu dòng phân tích** và một câu kết luận "=> …".
- Security và usability: nếu chưa làm RBAC thì chỉ trình bày **kế hoạch đánh giá** và chuyển phần này sang ĐATN.

### Chương 8 – Conclusion
- 8.1 Kết quả đạt được: bảng 7 mục tiêu với cột Achieved / Partial / Planned và tham chiếu chương.
- 8.2 Hạn chế (dựa trên Ch.7).
- 8.3 Hướng phát triển.
- **8.4 Kế hoạch ĐATN (giai đoạn 2)**: bảng Task / Tuần / Thành viên phụ trách như mẫu (tr.141). Chuyển nội dung `appendices/five_week_plan.tex` sang đây và mở rộng ra khoảng 14–15 tuần: RBAC, ingest pipeline trên UI, color search, đánh giá security và usability.

### Phần đầu và phụ lục
- Footer: mẫu ghi *"Báo cáo Đồ án Chuyên Ngành (CO4029) – Năm học 2024–2025 – Học kỳ 241"*. Hãy sửa thành học kỳ đúng của nhóm (nếu là HK1 năm học 2026–2027 thì **HK261**).
- Abstract: viết lại sau khi xong Ch.7, có 1–2 con số thật.
- Bỏ `\nocite{*}` để mục tài liệu tham khảo chỉ chứa nguồn có trích dẫn.
- Phụ lục: (A) Collection package contract (§7.2), (B) kế hoạch, (C) phân công, (D) bộ truy vấn đánh giá. **Không có** phụ lục về cuộc thi.
- Thuật ngữ: đổi "TRAKE" thành **"Ordered-event retrieval"** (hoặc "Cross-modal Temporal Event Retrieval" như proposal) trong toàn báo cáo; "KIS" thành "single-moment search". Tên batch `L21…L30` chỉ xuất hiện như mã collection nội bộ, không giải thích nguồn gốc cuộc thi.
- **Nguồn dữ liệu**: các video là chương trình truyền hình/báo chí đã công khai (HTV "60 Giây", Báo Thanh Niên, kênh YouTube…). Để trung thực về dữ liệu và bản quyền, mục Dataset cần **một câu ghi nguồn gốc bộ dữ liệu**, ví dụ "a public Vietnamese broadcast video corpus", kèm trích dẫn. Đây là ghi nguồn, không phải tính năng cuộc thi.

---

## 4. Template LaTeX cho bảng đặc tả use case (theo mẫu)

```latex
\begin{table}[H]
\centering
\reporttableformat
\caption{Use-case specification: UC-05 Ordered-event retrieval}
\label{tab:uc05}
\begin{tabularx}{\linewidth}{P{0.24\linewidth}X}
\toprule
\textbf{Use case} & Ordered-event retrieval (TRAKE)\\
\textbf{Actor} & Department user, Archive manager\\
\textbf{Description} & The user describes 2--4 events in chronological order; the system returns one video and one keyframe per event.\\
\textbf{Trigger} & The user opens the ``Temporal search'' panel.\\
\textbf{Preconditions} & The user is signed in; the selected collection is \texttt{Ready} and within the user's department scope.\\
\textbf{Postconditions} & Ranked sequences are displayed; each sequence links to the video timestamp of every event.\\
\textbf{Main flow} &
1. The user enters event 1..N (text and/or OCR/ASR cue).\newline
2. The user optionally sets the maximum gap $\Delta$.\newline
3. The system validates the events.\newline
4. The system discovers candidate videos and aligns events.\newline
5. The system displays sequences ordered by score.\\
\textbf{Alternative flow} & 1a. The user enables Gemini expansion for an event; the system shows the expanded queries before searching.\\
\textbf{Exception flow} & 3a. Fewer than two valid events: the system shows a validation message.\newline
4a. No feasible sequence: the system shows a ``no match'' state.\newline
4b. A dependency fails: the system shows an error and keeps the query.\\
\bottomrule
\end{tabularx}
\end{table}
```

---

## 5. Thứ tự làm việc đề xuất (khoảng 3 tuần, chỉ làm báo cáo)

| Tuần | Khôi | Thái |
|---|---|---|
| 1 | Viết lại Ch.2 phần AI; Ch.5.2 (KDE-GMM, RRF, temporal so với baseline); chốt danh sách mô hình và phiên bản | Ch.3 (hình, bảng ✓/✗); Ch.4 (stakeholder, roles, NFR có chỉ tiêu); vẽ lại D01, D11, class diagram |
| 2 | Ch.6.3 (hiện thực AI, listing thật); chạy `eval_trake.py` và bộ single-event để có số cho Ch.7 | Bảng đặc tả 12–15 use case; activity mới; chụp UI và wireframe Figma; Ch.6.2 API |
| 3 | Ch.7 retrieval; Ch.8.4 kế hoạch ĐATN phần AI | Ch.6.6 test case; Ch.7 latency; Ch.8; rà soát chéo, build sạch, bỏ toàn bộ `[TODO]`/`[KHOI]`/`[THAI]` |

---

## 6. Câu hỏi còn mở

| # | Câu hỏi | Trạng thái |
|---|---|---|
| 1 | Ngôn ngữ | ✅ Tiếng Anh |
| 2 | RBAC/Auth | ✅ Báo cáo là thiết kế; code có demo chạy được |
| 3 | Tiền xử lý | ✅ Đã phân tích ở §7. Hệ thống chạy trên dữ liệu đã chuẩn bị sẵn |
| 4 | ASR/caption model | ⚠️ Source **không có** (xem §7.3). Cần hỏi người đã sinh JSON. Nếu không xác định được thì viết "Whisper-family, generated offline" |
| 5 | Dữ liệu demo | ✅ Bộ hiện có; kế hoạch ở §8 |
| 6 | Color search | ❓ Chưa trả lời. Backend hiện **không có** API màu. Đề xuất: ghi là *designed / capstone phase* (Ch.5 có thiết kế, Ch.8 có trong kế hoạch) |
| 7 | Hành chính (mã lớp, học kỳ, tháng nộp) | ❓ Chưa trả lời. Cần trước khi build bản cuối |
| 8 | Kết quả cuộc thi | ✅ Không dùng |
| 9 | **Mới:** Keyframe trong `runtime-data/keyframes` do ai sinh, bằng pipeline nào? | ❓ Tên frame không đều (`000000, 000020, 000040, 000067, 000238, 000410, 000411…`), trông giống keyframe theo shot. Nếu do pipeline KDE-GMM của nhóm sinh ra thì Ch.6 được viết "đã chạy"; nếu không thì viết "pipeline designed; demo uses pre-extracted keyframes" |
| 10 | **Mới:** Nội dung batch L24 thuộc thể loại gì? | ❓ ASR/OCR khó đọc ("Chợ Lớn", "Thần Tài", Tết). Nhóm xem vài video rồi xếp vào Culture hoặc Entertainment |

---

## 7. Phân tích tiền xử lý: hệ thống nên ingest dữ liệu thế nào

### 7.1 Hiện trạng thực tế trong repo
| Bước | Có trong source? | Bằng chứng |
|---|---|---|
| Tách cảnh (TransNetV2 + KDE-GMM) | ❌ | Không có file nào nhắc tới TransNet/KDE/GMM |
| Chọn keyframe (K-Means + MobileNetV2) | ❌ | Chỉ có kết quả: `runtime-data/keyframes/<video>/<frame_id>.webp` (881 thư mục) |
| Trích embedding | ⚠️ một phần | Có code encode **query** (`search_engine/`); vector keyframe đã nằm sẵn trong Qdrant (`beit3`, `jina`, `pe`) |
| OCR / ASR | ❌ (chỉ nạp) | `scripts/import_ocr_asr.py` nạp `metadata/ocr/*.json`, `metadata/asr/*.json` vào Mongo và tạo Atlas Search index |
| Object / detseg | ❌ (chỉ nạp) | `scripts/import_detseg.py` nạp parquet vào `detseg_metadata` |
| Caption | ❌ (chỉ đọc) | `caption_controller.py` đọc trường `caption` trong Mongo |
| Video gốc | ❌ | `runtime-data/videos` rỗng; phát lại bằng `video_url` YouTube và timestamp |

**Kết luận:** sản phẩm hiện tại là **hệ thống tìm kiếm trên dữ liệu đã chuẩn bị sẵn**. Như vậy là hợp lý và phù hợp với quyết định "chỉ chạy dữ liệu đã chuẩn bị sẵn". Báo cáo cần trình bày trung thực bằng **mô hình 2 tầng**.

### 7.2 Mô hình 2 tầng để viết vào báo cáo
**Tầng A – Offline preprocessing pipeline** (thiết kế và phương pháp, nằm ở Ch.2, Ch.5.2.1, Ch.6.3)
```
Video → TransNetV2 + KDE-GMM threshold → shots
      → MobileNetV2 features + K-Means (K=3)/shot → keyframes (.webp, frame_id, timestamp)
      → Encoders (BEiT-3 / Jina / PE / CLIP) → vectors
      → OCR (multi-stage) · ASR (Whisper-family) · YOLO detection · (color)
      → "Collection package"
```
- Chạy trên GPU (Colab/Kaggle), **không** chạy trong web app vì quá nặng. Đây là lý do kỹ thuật chính đáng: tính trên kho này khoảng 318 nghìn keyframe, 131 giờ video.
- Phương pháp lấy từ paper 2025 (trích `vo2025enhanced`) và có Algorithm 1 (KDE-GMM).

**Tầng B – Online import & publish** (tính năng của sản phẩm, có demo)
- Actor: **Archive manager**.
- Luồng: chọn package → hệ thống **validate** (tham chiếu `video_id/frame_id`, keyframe tồn tại, timestamp hợp lệ, số chiều vector khớp collection Qdrant) → import vào Mongo/Qdrant (tái dùng `import_ocr_asr.py`, `import_detseg.py`) → gán **department** cho collection → trạng thái `Preparing → Validating → Ready/Failed` (Ch.5 đã thiết kế) → publish.
- Demo tối thiểu: một lệnh CLI hoặc endpoint admin nhận đường dẫn package và gán department. UI chỉ cần hiển thị trạng thái collection.

**Collection package contract** (đưa vào Phụ lục A, lấy từ format JSON thật):

| File | Trường chính (thật) | Đích |
|---|---|---|
| `keyframes/<video_id>/<frame_id>.webp` | — | Frame server |
| `ocr/<video_id>.json` | `idx, video_id, keyframe_order, frame_id, fps, frame_stamp, path, video_url, objects, detection, ocr_text` | Mongo `ocr_metadata` |
| `asr/<video_id>.json` | `id, video_id, t_start, t_end, frame_start, frame_end, text` | Mongo `asr_metadata` |
| `detseg/*.parquet` | `video_id, frame_id, counts, dets{class,x,y}, vehicle_count, seg_vehicle_ratio` | Mongo `detseg_metadata` |
| vectors (theo model) | point id = `idx`, payload `video_id, frame_id, path` | Qdrant `beit3` / `jina` / `pe` |
| `collection.json` (**mới**) | `collection_id, department_id, models[], modes_available[], version` | Mongo `collections` |

### 7.3 Về ASR và caption (câu hỏi 4)
Source **không có** code sinh ASR hay caption, chỉ có code nạp và tìm kiếm. Dấu hiệu từ dữ liệu: transcript viết thường, không dấu câu, có câu "ảo giác" lặp lại ("đây là một trong những trường hợp quan trọng nhất…") ở đoạn nhạc nền. Đây là đặc trưng điển hình của **họ Whisper**. Cách viết trong báo cáo:
- Ch.2: giới thiệu ASR (Whisper/PhoWhisper) ở mức nền tảng.
- Ch.6: *"ASR transcripts are generated offline (Whisper-family model) and imported as segment records"*. Nêu đúng model nếu hỏi được người đã sinh.
- Ch.7 (phần hạn chế): các lỗi ASR như ảo giác, sai dấu ảnh hưởng đến ASR filter. Đây là error analysis có giá trị.

---

## 8. Kế hoạch dữ liệu demo và phòng ban

### 8.1 Thống kê bộ dữ liệu hiện có (đếm từ `runtime-data/metadata/ocr`)
| Mã | Nội dung (suy ra từ ASR/OCR) | Video | Keyframe | Giờ |
|---|---|---|---|---|
| L21 | Bản tin "60 Giây" buổi sáng (HTV) | 29 | 26,565 | 8.9 |
| L22 | Bản tin "60 Giây" chiều/tối (HTV) | 31 | 32,358 | 10.2 |
| L23 | Bình luận đua xe đạp | 25 | 2,847 | 2.7 |
| L24 | Văn hóa/Tết/sân khấu (**cần xác nhận**) | 43 | 7,738 | 6.1 |
| L25 | Ôn thi THPT (sử, tiếng Anh – Báo Thanh Niên) | 88 | 35,217 | 36.2 |
| L26 | Ẩm thực "Món ngon mỗi ngày" | 498 | 158,580 | 43.8 |
| L27 | Thiên nhiên, du lịch Việt Nam | 16 | 8,778 | 2.6 |
| L28 | Phóng sự về sông, miền đất | 24 | 16,359 | 7.6 |
| L29 | Mê Kông, đời sống sông nước | 23 | 15,900 | 6.8 |
| L30 | Phóng sự ngắn, tin xã hội | 96 | 13,619 | 5.7 |
| S01 | Video giao thông (chỉ có detseg, không OCR/ASR) | 8 | — | — |
| **Tổng** | | **881** | **~318k** | **~131** |

### 8.2 Đề xuất chia phòng ban (khớp ví dụ của proposal)
| Department | Collections | Ghi chú demo |
|---|---|---|
| **News** | L21, L22, L30 | Có đủ OCR + ASR, phù hợp demo hybrid và ordered-event |
| **Sports** | L23 | Bình luận thể thao, phù hợp demo ASR |
| **Education** | L25 | Nhiều chữ trên slide, phù hợp demo OCR |
| **Lifestyle & Entertainment** | L26, L24 | Nhiều bước nấu ăn, phù hợp demo ordered-event (quy trình nấu) |
| **Documentary** | L27, L28, L29 | Cảnh thiên nhiên, phù hợp demo semantic search |
| **Traffic** (tùy chọn) | S01 | Demo object/count search |

**Tài khoản demo** (seed, mật khẩu đặt trong file seed, không đưa vào báo cáo):

| User | Role | Phạm vi | Dùng để chứng minh |
|---|---|---|---|
| `news.editor` | Department user | News | Chỉ thấy L21/L22/L30; truy cập frame L23 bị 403 |
| `sports.editor` | Department user | Sports | Cô lập phòng ban |
| `archive.manager` | Archive manager | News + Sports + Documentary | Đa phòng ban, import/publish |
| `admin` | Administrator | Quản trị user/role/grant, **không** tự có quyền xem media (đúng thiết kế FR-03) | Tách quyền quản trị khỏi quyền xem nội dung |

Ma trận allow/deny này chính là bảng Security evaluation ở Ch.7 (đã có template trong `chapter7_evaluation.tex`).

### 8.3 Bộ truy vấn đánh giá nội bộ (thay cho truy vấn của BTC)
- **Single-moment**: 40 truy vấn = 8 phòng ban × 5. Mỗi truy vấn ghi `video_id`, khoảng `frame_id` đúng, loại bằng chứng (visual / OCR / ASR / object).
- **Ordered-event**: 20 truy vấn, mỗi truy vấn 2–4 sự kiện. Ưu tiên L26 (các bước nấu ăn), L21/L22 (chuỗi tin), L25 (chuỗi slide). Trong đó **ít nhất 8 truy vấn có sự kiện chỉ mô tả được bằng chữ hoặc lời nói**, để chứng minh giá trị của cross-modal.
- Format: tái dùng `app/eval/queries_gt.template.json`.
- Phân công: mỗi người soạn một nửa rồi kiểm tra chéo ground truth. Ước tính 1–1.5 ngày công.
- Nếu máy không tải nổi toàn bộ 318 nghìn keyframe cho demo: **subset demo** gồm News + Sports + Documentary (khoảng 81 nghìn keyframe) vẫn đủ minh họa RBAC; báo cáo ghi rõ quy mô của subset.
