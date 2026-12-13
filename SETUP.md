# Cài đặt và chạy hệ thống trên máy mới

Làm lần lượt từ bước 1 đến bước 7. Mỗi bước có mục **Xong khi** để tự kiểm tra trước khi sang bước sau. Mọi lệnh đều chạy trong **PowerShell**, tại thư mục gốc của repo, trừ khi bước đó ghi khác.

Hệ thống gồm 5 container, tất cả khởi động từ file `compose.yaml` ở thư mục gốc:

| Container | Vai trò | Địa chỉ trên máy |
|---|---|---|
| `frontend` | Giao diện web và cổng vào duy nhất (Nginx) | http://localhost:8088 |
| `backend-api` | API Flask: tìm kiếm, đăng nhập, phân quyền | http://localhost:5000 |
| `frame-server` | Trả ảnh keyframe | chỉ đi qua cổng 8088 |
| `mongodb` | OCR, ASR, người dùng, phòng ban, collection | localhost:27017 |
| `qdrant` | Vector của 3 model BEiT-3, Jina, PE | localhost:6333 |

## 1. Chuẩn bị máy

Cần có:
- Windows 10/11 và **Docker Desktop** dùng WSL 2 (Linux containers);
- **Git**;
- khoảng **70 GB ổ trống**, gồm: dữ liệu 29 GB, image backend 11 GB, model tải từ HuggingFace khoảng 19 GB, và MongoDB;
- nên có **16 GB RAM** trở lên, vì model chạy trên CPU;
- Internet ở lần chạy đầu, để tải PyTorch và các model.

Không cần cài Python hay Node.js: mọi thứ chạy trong container.

Mở Docker Desktop và đợi đến khi góc dưới báo *Engine running*.

**Xong khi** lệnh sau in ra phiên bản v2:

```powershell
docker compose version
```

## 2. Lấy code

Repo là `khoinguyen248/aic2026`, nhánh `feature/overral-trake-huy`. Nếu repo để private, nhờ Khôi thêm tài khoản GitHub của bạn làm collaborator trước.

```powershell
git clone -b feature/overral-trake-huy https://github.com/khoinguyen248/aic2026.git
```

```powershell
cd aic2026
```

**Xong khi** `git branch --show-current` in ra `feature/overral-trake-huy`.

## 3. Đặt dữ liệu vào `runtime-data/`

Dữ liệu không nằm trong git. Nhận thư mục `runtime-data` từ Khôi (qua Drive hoặc ổ cứng) và chép nguyên thư mục vào thư mục gốc của repo, sao cho có cấu trúc:

```text
aic2026/
  compose.yaml
  runtime-data/
    checkpoints/beit3_large_patch16_224.pth    1,3 GB
    keyframes/                                 22 GB, ảnh keyframe của L21–L30
    metadata/ocr/                              873 file JSON
    metadata/asr/                              873 file JSON
    qdrant_storage/collections/beit3, jina, pe 4,9 GB
    videos/                                    để trống
    packages/                                  để trống
```

Tạo hai thư mục trống nếu chưa có:

```powershell
New-Item -ItemType Directory -Force runtime-data\videos, runtime-data\packages | Out-Null
```

Không đổi tên, không chạy lệnh nào để build lại Qdrant. `qdrant_storage` phải là bản chép nguyên từ máy Khôi.

**Xong khi** lệnh sau in ra `True`, `873`, `873` và ba dòng `beit3`, `jina`, `pe`:

```powershell
Test-Path runtime-data\checkpoints\beit3_large_patch16_224.pth; (Get-ChildItem runtime-data\metadata\ocr).Count; (Get-ChildItem runtime-data\metadata\asr).Count; (Get-ChildItem runtime-data\qdrant_storage\collections).Name
```

## 4. Tạo file `.env`

```powershell
Copy-Item .env.example .env
```

```powershell
notepad .env
```

Sửa các dòng sau trong `.env` (giữ nguyên các dòng khác):

| Biến | Giá trị |
|---|---|
| `SECRET_KEY` | một chuỗi ngẫu nhiên (xem lệnh bên dưới) |
| `SEARCH_ENABLED` | `true` |
| `AUTH_ENABLED` | `true` |
| `JWT_SECRET` | một chuỗi ngẫu nhiên khác |
| `BACKEND_BUILD_TARGET` | `search` |
| `BEIT3_CHECKPOINT_PATH` | `/models/beit3_large_patch16_224.pth` |
| `MONGO_SEARCH_ENABLED` | `true` |
| `MONGO_ROOT_PASSWORD` | mật khẩu MongoDB do bạn tự đặt, chỉ dùng trên máy bạn |

`BACKEND_BUILD_TARGET=search` là bắt buộc: giá trị mặc định `production` không cài thư viện model nên không tìm kiếm được. Tên file checkpoint trong `.env.example` (`beit3_large_itc_...`) không khớp với file thật, nên phải sửa như bảng trên.

Lệnh sinh chuỗi ngẫu nhiên, chạy hai lần để lấy hai chuỗi khác nhau cho `SECRET_KEY` và `JWT_SECRET`:

```powershell
$b = New-Object byte[] 48; [Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($b); [Convert]::ToBase64String($b)
```

File `.env` đã nằm trong `.gitignore`. Đừng commit nó và đừng gửi nó cho ai.

**Xong khi** lệnh sau in ra đủ 7 dòng với giá trị như bảng trên:

```powershell
Select-String -Path .env -Pattern '^(SEARCH_ENABLED|AUTH_ENABLED|BACKEND_BUILD_TARGET|BEIT3_CHECKPOINT_PATH|MONGO_SEARCH_ENABLED)=', '^JWT_SECRET=.+', '^MONGO_ROOT_PASSWORD=.+'
```

Không được để `MONGO_ROOT_PASSWORD` là `change-this-local-password`.

## 5. Build và khởi động

```powershell
docker compose up -d --build
```

Lần đầu mất khá lâu: image backend nặng khoảng 11 GB vì có PyTorch. MongoDB cũng cần vài phút để khởi tạo lần đầu.

Xem trạng thái:

```powershell
docker compose ps
```

Nếu một container báo lỗi, xem log của nó, ví dụ:

```powershell
docker compose logs --tail 100 backend-api
```

**Xong khi** `docker compose ps` cho thấy `backend-api`, `frame-server`, `frontend`, `mongodb` đều `healthy`, `qdrant` đang `Up`, và hai lệnh sau trả về `200`:

```powershell
(Invoke-WebRequest http://localhost:5000/health/app -UseBasicParsing).StatusCode; (Invoke-WebRequest http://localhost:8088/health -UseBasicParsing).StatusCode
```

## 6. Nạp OCR/ASR vào MongoDB (chỉ làm một lần)

Lệnh này chạy bên trong container backend và đọc `runtime-data/metadata`:

```powershell
docker compose exec backend-api python scripts/import_ocr_asr.py /data/metadata/ocr /data/metadata/asr
```

Script xóa dữ liệu OCR/ASR cũ rồi nạp lại, nên chạy lại cũng không sao.

**Xong khi** cuối output có `ocr_metadata: 317961` và `asr_metadata: 25168`. Nếu có dòng `KHÔNG tạo được ocr_search`, hệ thống vẫn chạy được, chỉ có tìm OCR/ASR là chậm hơn. Khi đó đợi MongoDB `healthy` hẳn rồi chạy lại lệnh.

## 7. Tạo phòng ban, collection và tài khoản

```powershell
docker compose exec backend-api python scripts/seed_access.py
```

Script này:
- tạo 5 phòng ban: News, Sports, Education, Lifestyle & Entertainment, Documentary;
- đăng ký 10 collection L21–L30 và gán mỗi collection cho một phòng ban;
- tạo 4 tài khoản demo `admin`, `archive.manager`, `news.editor`, `sports.editor` với mật khẩu ngẫu nhiên.

Mật khẩu chỉ được ghi trong container. Chép file ra máy rồi mở xem:

```powershell
docker compose cp backend-api:/app/scripts/demo_accounts.local.json backendAIC2025/scripts/demo_accounts.local.json
```

```powershell
notepad backendAIC2025\scripts\demo_accounts.local.json
```

File này nằm trong `.gitignore`. Mật khẩu trên máy bạn khác mật khẩu trên máy Khôi.

**Xong khi** output có 10 dòng `[collection] L21 … L30` và bạn đăng nhập được bằng `admin` ở bước sau.

## 8. Dùng thử

Mở http://localhost:8088 và đăng nhập:

| Tài khoản | Kết quả đúng |
|---|---|
| `news.editor` | Tìm "a news anchor in the studio" ra kết quả, chỉ trong L21, L22, L30 |
| `archive.manager` | Có thêm trang **Collections** |
| `admin` | Có trang **Administration**. Tìm kiếm không ra gì, vì admin không được cấp phòng ban nào. Đây là hành vi đúng |

Lần tìm đầu tiên với mỗi model chậm (vài chục giây đến vài phút): model được nạp vào RAM, và với Jina, PE thì còn phải tải từ HuggingFace về volume `aic2026_huggingface_cache`. Những lần sau nhanh hơn nhiều.

Tạo tài khoản riêng cho mình: đăng nhập `admin` → **Administration** → **Users** → **New user**. Ô *Username* chỉ nhận chữ thường không dấu, số và `. _ -` (ví dụ `thaib`); ô *Display name* có dấu được (ví dụ "Thái Bùi"). Chọn *Role* và tích các phòng ban được phép tìm.

## Các lần chạy sau

Không cần làm lại bước 3, 6, 7. Bật Docker Desktop rồi chạy:

```powershell
docker compose up -d
```

Sau khi `git pull` có thay đổi code, build lại:

```powershell
docker compose up -d --build
```

Dừng hệ thống, giữ nguyên dữ liệu:

```powershell
docker compose stop
```

## Lưu ý tránh mất dữ liệu

- **Không chạy `docker compose down -v`.** Cờ `-v` xóa volume MongoDB, mất hết OCR/ASR, tài khoản và phòng ban; khi đó phải làm lại bước 6 và 7.
- Không xóa `runtime-data/qdrant_storage`. Nếu lỡ xóa, chép lại từ máy Khôi.
- Không commit `.env`, `runtime-data/` và `*.local.json`. Cả ba đã nằm trong `.gitignore`.

## Khi gặp lỗi

| Triệu chứng | Cách xử lý |
|---|---|
| `backend-api` không `healthy` | `docker compose logs --tail 100 backend-api`. Thường là do sai `BEIT3_CHECKPOINT_PATH` hoặc thiếu file trong `runtime-data/checkpoints` |
| `mongodb` mãi chưa `healthy` | Lần đầu cần vài phút. Xem `docker compose logs --tail 100 mongodb` |
| Đăng nhập báo sai mật khẩu | Lấy lại file mật khẩu ở bước 7. Nếu chưa chạy seed thì chưa có tài khoản nào |
| Tìm kiếm báo lỗi hoặc trống với mọi tài khoản | Kiểm tra `SEARCH_ENABLED=true`, `BACKEND_BUILD_TARGET=search`, rồi `docker compose up -d --build backend-api` |
| Có kết quả nhưng ảnh keyframe không hiện | Phải mở qua http://localhost:8088, không mở qua cổng 5000. Kiểm tra `runtime-data/keyframes` có dữ liệu |
| Tìm OCR/ASR không ra gì | Chạy lại bước 6 |
| Cổng 8088, 5000, 27017 hoặc 6333 đã bị chiếm | Đóng chương trình đang dùng cổng đó, hoặc đặt `FRONTEND_PORT`, `BACKEND_PORT`, `MONGO_PORT`, `QDRANT_HTTP_PORT` khác trong `.env` |
