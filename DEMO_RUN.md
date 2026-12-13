# Chạy demo sản phẩm (có đăng nhập, phân quyền theo phòng ban)

## 1. Chuẩn bị (một lần)

1. Bật **Docker Desktop**, đợi trạng thái "Engine running".
2. File `.env` ở thư mục gốc đã có sẵn `AUTH_ENABLED=true` và một `JWT_SECRET` ngẫu nhiên (Claude đã thêm; file này nằm trong `.gitignore`). Cần kiểm tra thêm:
   - `MONGO_ROOT_PASSWORD` đã đặt;
   - `MONGO_SEARCH_ENABLED=true` và `SEARCH_ENABLED=true`;

## 2. Khởi động

```powershell
docker compose up -d --build
```

Lệnh này build cả frontend (Vite). Nếu có lỗi cú pháp JSX, nó sẽ hiện ở bước này: máy chưa cài Node.js nên frontend chưa được build thử trước.

## 3. Nạp dữ liệu và tạo tài khoản demo

Bỏ qua bước nạp metadata nếu Mongo và Qdrant đã có dữ liệu từ trước. Sau đó chạy seed:

```powershell
$env:MONGO_SEARCH_URI="mongodb://aicadmin:<MẬT_KHẨU>@localhost:27017/?authSource=admin&directConnection=true"
python backendAIC2025/scripts/seed_access.py
```

Script seed sẽ:
- tạo 5 phòng ban: News, Sports, Education, Lifestyle & Entertainment, Documentary;
- đăng ký các collection L21…L30 và publish chúng vào đúng phòng ban;
- tạo 4 tài khoản demo: `admin`, `archive.manager`, `news.editor`, `sports.editor`.

Mật khẩu được sinh ngẫu nhiên và ghi vào `backendAIC2025/scripts/demo_accounts.local.json` (file này **không được commit**).

## 4. Dùng thử

Mở http://localhost:8088 và đăng nhập bằng từng tài khoản để kiểm tra:

| Tài khoản | Thấy gì |
|---|---|
| `news.editor` | Chỉ có kết quả của L21, L22, L30. Ảnh keyframe của L23 bị chặn (403) |
| `archive.manager` | Có thêm trang **Collections** (import, publish, withdraw) |
| `admin` | Trang **Administration** (user, role, grant). Tìm kiếm không ra gì vì admin không được cấp phòng ban nào. Đây là hành vi đúng theo thiết kế |

## 5. Đo cho Chương 7

```powershell
# Độ trễ và ma trận phân quyền qua gateway -> bench_out/latency.md, access.md
python backendAIC2025/scripts/benchmark_http.py --accounts backendAIC2025/scripts/demo_accounts.local.json

# Truy vấn một khoảnh khắc (sau khi soạn app/eval/queries_single.json từ file template)
docker compose exec backend-api python -m app.eval.eval_single --queries app/eval/queries_single.json --expand

# Truy vấn chuỗi sự kiện (sau khi soạn app/eval/queries_gt.json)
docker compose exec backend-api python -m app.eval.eval_trake --queries app/eval/queries_gt.json --runs run1_greedy,run2_dp,run3_mm
```

Gửi các file kết quả cho Claude để điền vào các bảng `\placeholder{v}` trong Chương 7.

## 6. Chụp ảnh giao diện

Xem `dacn_report/FIGURES_GUIDE.md`, mục C3. Ba màn hình đăng nhập, Collections và Administration giờ là màn hình thật, chụp ảnh luôn, không cần vẽ wireframe.

## 7. Chạy test backend (không cần Docker)

```powershell
cd backendAIC2025
pip install -r requirements-test.txt flask flask-cors flask-pymongo pymongo python-dotenv PyJWT bcrypt
python -m pytest -q tests
```

Kết quả hiện tại: **60 test, 59 pass, 1 skip** (test bị skip cần `qdrant_client`).
