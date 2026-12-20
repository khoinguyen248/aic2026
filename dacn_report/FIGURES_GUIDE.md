# Hướng dẫn làm hình cho báo cáo

Báo cáo dùng macro `\reportfig{Figures/<tên>.png}{...}{...}`. Chỉ cần lưu PNG **đúng tên** vào `dacn_report/Figures/`, khung placeholder sẽ tự được thay bằng ảnh, **không cần sửa file `.tex`**.

Các PNG cũ còn nội dung cuộc thi (DRES, "proposed") đã được chuyển sang `Figures/_outdated/`.

> **Cập nhật 29/11/2026 (lần 2):** Toàn bộ **sơ đồ** đã được Claude vẽ và xuất PNG (sinh bằng `report-assets/report-design/generate_diagrams.py`; sửa sơ đồ bằng cách sửa script hoặc mở file `.drawio`). Chỉ còn **14 ảnh chụp**: 10 ảnh giao diện (mục C3, gồm cả đăng nhập, Collections, Administration vì các màn này đã có thật, không cần wireframe nữa) và 4 ảnh sản phẩm thị trường (mục C5). Cách chạy demo để chụp: xem `DEMO_RUN.md` ở thư mục gốc.

---

## A. Công cụ cần cài (một lần)

| Công cụ | Dùng để | Cài |
|---|---|---|
| **draw.io Desktop** (khuyên dùng) | Mở/sửa `.drawio`, xuất PNG | https://github.com/jgraph/drawio-desktop/releases → tải `draw.io-xx.x.x-windows-installer.exe` |
| *hoặc* VS Code extension **Draw.io Integration** (hediet) | Sửa `.drawio` ngay trong VS Code | VS Code → Extensions → tìm "Draw.io Integration" → Install |
| **Snipping Tool** (có sẵn trên Windows) | Chụp giao diện | Phím `Win + Shift + S` |
| **Figma** (miễn phí) *hoặc* draw.io (thư viện Mockups) | Vẽ wireframe các màn chưa có | figma.com |
| **MiKTeX** *hoặc* Overleaf | Biên dịch LaTeX bằng **XeLaTeX** | https://miktex.org/download, hoặc upload thư mục `dacn_report` lên Overleaf (Menu → Compiler → XeLaTeX) |

> 💡 **Để Claude tự làm thay bạn:** nếu bạn cài **draw.io Desktop** và **MiKTeX**, Claude có thể tự chạy lệnh xuất PNG từ mọi file `.drawio` và tự biên dịch, đọc log lỗi LaTeX. Khi đó bạn chỉ còn phải chụp màn hình giao diện. Cài xong, báo lại cho Claude.

---

## B. Xuất PNG từ file `.drawio`

1. Mở `report-assets/report-design/diagrams/<file>.drawio` bằng draw.io Desktop.
2. Kiểm tra lại nội dung, sửa nếu cần (xem mục C).
3. **File → Export as → PNG…**
4. Thiết lập: **Zoom 200%**, **Border width 10**, bỏ chọn *Transparent background*, chọn *Selection only* = off.
5. **Export** → lưu vào `dacn_report/Figures/` với tên ở cột "Tên PNG" của bảng C.

---

## C. Danh sách hình

### C1. Sơ đồ đã có `.drawio`, chỉ cần xuất (Claude đã sửa phần chữ)

| Nguồn `.drawio` | Tên PNG | Ghi chú |
|---|---|---|
| `02_activity_search.drawio` | `02_activity_search.png` | Đã bỏ DRES. Nếu muốn, thêm nhánh "Access denied" |
| `03_sequence_visual.drawio` | `03_sequence_visual.png` | PNG đã có. Nên thêm lời gọi `PolicyEvaluator.permittedCollections()` trước bước Qdrant |
| `06_sequence_ordered_events.drawio` | `06_sequence_ordered_events.png` | Đã đổi tên TRAKE → Ordered-event |
| `07_sequence_inspection.drawio` | `07_sequence_inspection.png` | PNG đã có. Nên thêm bước authorize ở frame server |
| `12_sequence_authentication.drawio` | `12_sequence_authentication.png` | Đã bỏ chữ "proposed" |
| `13_sequence_authorization.drawio` | `13_sequence_authorization.png` | Đã bỏ chữ "proposed" |
| `17_capstone_plan_v2.drawio` | `17_capstone_plan.png` | Gantt kế hoạch 15 tuần ở Ch.8 §8.4 (Hình 8.1). PNG đã có. Nếu đổi lịch, sửa cả hình lẫn các bảng Task 1–9 |

### C2. Sơ đồ phải sửa nhiều hoặc vẽ mới
Claude có thể tạo sẵn file `.drawio` cho các hình này để bạn chỉ việc xuất PNG. Nếu muốn, hãy nói "tạo drawio".

| Tên PNG | Loại | Nội dung chính |
|---|---|---|
| `01_use_case.png` | Use case tổng | Actor: Department user, Archive manager (kế thừa Department user), Administrator; external: Video host. **Bỏ** DRES, Competition operator |
| `01a_uc_search.png` | Use case | UC-03…UC-09; UC-04 «extend» UC-03 và UC-09; UC-08 «include» UC-03 |
| `01b_uc_inspection.png` | Use case | UC-10, UC-11, "View neighbouring keyframes" «extend» UC-10 |
| `01c_uc_collection.png` | Use case | UC-12, UC-13, "Assign department" «include» UC-13 |
| `01d_uc_access.png` | Use case | UC-01, UC-02, UC-14 |
| `02b_activity_collection.png` | Activity (swimlane) | Offline pipeline → Import → Validate → Ready/Failed → Assign dept → Publish |
| `02c_activity_access_admin.png` | Activity | Admin tạo/sửa user → chọn role, department → validate → save |
| `09_component_architecture.png` | Component | Sửa file cũ: **bỏ DRES**, thêm Auth/PolicyEvaluator, CollectionService |
| `11_data_model.png` | ERD | Thêm Department, Collection, User, Role, DepartmentGrant (xem Ch.5 §Database design) |
| `14_class_diagram.png` | Class | Các lớp ở Ch.5 §Detailed class design |
| `15_preprocessing_pipeline.png` | Flow | Video → TransNetV2+KDE-GMM → shots → MobileNetV2+K-Means → keyframes → encoders/OCR/ASR/YOLO → package → import |
| `16_temporal_pipeline.png` | Flow | Stage 1 chọn video → Stage 2 định vị event → Stage 3 dựng chuỗi |

### C3. Ảnh chụp giao diện (chụp lại ngày 12/12/2026, sau khi giao diện được làm lại)

**Cách chụp đã dùng:**
1. Chạy hệ thống bằng `docker compose up -d` ở thư mục gốc repo. Mở frontend qua gateway tại http://localhost:8088. Phải chụp qua gateway, vì chỉ ở đó ảnh keyframe mới được cấp quyền hiển thị.
2. Cửa sổ trình duyệt 1440 × 900 (CSS px), device scale 2, nên ảnh rộng 2880 px.
3. Đăng nhập bằng tài khoản demo trong `backend/scripts/demo_accounts.local.json`. Đây là file bị git bỏ qua; không chép mật khẩu ra ngoài.
4. Lần tìm kiếm đầu tiên sau khi đổi model mất 13–53 giây để nạp model. Cứ chờ, không phải lỗi.

| Tên PNG | Tài khoản | Trạng thái chụp |
|---|---|---|
| `ui_01_login.png` | — | Trang đăng nhập sau một lần sai mật khẩu, có dòng "Invalid username or password." (cắt sát khung đăng nhập) |
| `ui_02_search_home.png` | news.editor | Trang tìm kiếm trước khi tìm: header, thanh query có nút ảnh và Advanced, 4 chip, bảng hướng dẫn các chế độ |
| `ui_03_results_grid.png` | news.editor | Visual "a news anchor in the studio". Có dòng đếm và tóm tắt, thanh công cụ, các hàng thẻ; rê chuột lên một thẻ để hiện 2 nút tròn |
| `ui_04_inspector.png` | news.editor | Visual "a reporter standing on a flooded street", mở thẻ L22 · V018 frame 6280. Bảng chi tiết hiện cả OCR lẫn ASR |
| `ui_05_hybrid_ocr.png` | news.editor | Cùng truy vấn trên, chip OCR → Hybrid filter → "ngập" → Apply. Ảnh ghép 2 phần: bên trái là trang có chip "OCR · filter", tag bộ lọc và 2 kết quả; bên phải là popover mở lại ở Hybrid filter. Phải ghép vì popover che mất tag |
| `ui_07_ordered_events.png` | news.editor | 3 sự kiện: "people gathered at night behind a barrier"; "a male news anchor in a blue shirt standing in the studio"; "police at a night traffic accident with a truck and a fallen motorbike" kèm OCR "va chạm xe tải". Max gap 60 s, model BEiT-3. Ảnh hiện form và chuỗi #1 trong L21 · V001 |
| `ui_08_neighbours_player.png` | news.editor | Ảnh ghép từ kết quả L22 · V018 frame 6280: dải ±10 keyframe (khung đỏ ở frame được chọn) bên trái, player mở ở 3:29 bên phải. Lúc chụp, player được tắt tự phát vì Edge headless không hiển thị được video đang chạy |
| `ui_09_collections.png` | archive.manager | Bảng collection; nút Reassign và Withdraw bị khóa ở L24–L26. Không có hộp thoại báo cáo kiểm tra, vì muốn có thì phải import thật vào database đang chạy |
| `ui_10_admin_users.png` | admin | Trang Administration, tab Users, mở hộp thoại Edit của news.editor. Đóng bằng Cancel, không lưu gì |

### C4. Wireframe

Không còn wireframe nào. Cả `ui_01`, `ui_09` và `ui_10` giờ đều là ảnh chụp thật, xem C3.

### C5. Ảnh sản phẩm thị trường (Ch.3)

Chụp từ trang demo hoặc tài liệu chính thức. Ghi nguồn trong caption nếu thầy yêu cầu.

| Tên PNG | Nguồn gợi ý |
|---|---|
| `market_google_vi.png` | cloud.google.com/video-intelligence → mục demo "Try it" |
| `market_azure_vi.png` | Ảnh portal Video Indexer trong learn.microsoft.com (Insights pane + player) |
| `market_aws_rekognition.png` | Ảnh console Rekognition Video trong tài liệu AWS |
| `market_twelvelabs.png` | playground.twelvelabs.io, hoặc ảnh trong docs.twelvelabs.io |

---

## D. Kiểm tra sau khi thêm hình

Biên dịch bằng **XeLaTeX** 2 lần (lần thứ hai để cập nhật mục lục và số tham chiếu). Hình nào còn khung "Placeholder:" nghĩa là sai tên file hoặc chưa đặt vào `Figures/`.
