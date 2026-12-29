# Hệ thống Quản lý Học sinh Phổ thông — SE104

Ứng dụng web Quản lý học sinh phổ thông xây dựng cho đồ án môn **Nhập môn Công nghệ phần mềm (SE104)** tại Trường Đại học Công nghệ Thông tin – ĐHQG TP.HCM (UIT), triển khai đầy đủ 6 nghiệp vụ (`UC01`–`UC06`), 6 quy định (`QĐ1`–`QĐ6`) và các biểu mẫu (`BM1`–`BM5.2`) theo kiến trúc tách biệt **Backend (`server/`)** và **Frontend (`client/`)**.

- **Quy chuẩn mã nguồn:** [CODING_CONVENTION.md](CODING_CONVENTION.md)

## 1. Công nghệ chuẩn

- **Backend (`server/`)**: Python `3.13`, FastAPI `0.162.0`, Uvicorn `0.54.0`, SQLAlchemy `2.1.6` (Sync) + `psycopg` `3.3.6`, Alembic `1.20.1`, Pydantic `2.14.2`, `pydantic-settings`, `bcrypt` `5.0.0`, `PyJWT` `2.15.1`.
- **Database**: PostgreSQL `18` (10 bảng nghiệp vụ chuẩn hóa 3NF/BCNF + `alembic_version`).
- **Frontend (`client/`)**: HTML5 ngữ nghĩa, CSS3 Custom Properties, Vanilla JavaScript ES Modules, chạy cục bộ bằng Node.js (`client/dev-server.mjs`), kiểm soát chất lượng bằng ESLint và Prettier.
- **Bảo mật**: Access Token (`30` phút) + Refresh Token (`7` ngày, token rotation qua `POST /api/v1/auth/refresh`) lưu trong HttpOnly Cookie, bảo vệ thao tác ghi bằng `X-CSRF-Token`, CORS tường minh theo `CORS_ORIGINS`.

## 2. Cấu trúc thư mục

```text
.
├── .github/workflows/ci.yml   # GitHub Actions CI (Ruff, Mypy, Alembic, Pytest, ESLint, Prettier)
├── client/                    # Frontend độc lập (ES Modules, CSS tokens, dev-server.mjs, ESLint, Prettier)
├── server/                    # Backend FastAPI phân tầng (api -> services -> repositories -> models)
│   ├── alembic/               # Migration lịch sử schema PostgreSQL 18
│   ├── app/                   # Mã nguồn ứng dụng
│   ├── scripts/               # CLI quản trị (manage.py), seed demo (setup_demo.py), export OpenAPI
│   └── tests/                 # Unit, Integration (SAVEPOINT rollback) & Concurrency tests
├── CODING_CONVENTION.md       # Bộ quy chuẩn lập trình chính thức của dự án
├── compose.yaml               # Docker Compose cho PostgreSQL 18 (127.0.0.1:5544)
├── .env.example               # Mẫu biến môi trường
├── run_app.bat                # Khởi chạy 1-click (tự nhận diện Docker hoặc tự chuyển PostgreSQL cục bộ)
├── run_app_no_docker.bat      # Khởi chạy 1-click cho máy KHÔNG cài Docker (dùng PostgreSQL cài sẵn)
└── run_app.ps1                # Kịch bản PowerShell lõi hỗ trợ -NoDocker, -ResetDemo, -PrepareOnly, -NoBrowser
```

## 3. Cài đặt và Khởi chạy nhanh

### Yêu cầu tối thiểu trên Windows

- **Python 3.13** (bật `Add python.exe to PATH`) và **Node.js** (để chạy máy chủ phát triển Frontend).
- **Cơ sở dữ liệu (chọn 1 trong 2):**
  - **Không dùng Docker:** Cài trực tiếp **PostgreSQL 18** cho Windows (không cần tạo database thủ công, không cần quyền Administrator khi chạy).
  - **Dùng Docker:** Cài và bật **Docker Desktop**.

### Cách 1: Khởi chạy 1-click (Khuyến nghị)

- **Máy không có Docker:** Nhấp đúp **`run_app_no_docker.bat`** (hoặc chạy `.\run_app.ps1 -NoDocker`).
- **Máy có Docker (hoặc muốn tự nhận diện):** Nhấp đúp **`run_app.bat`** (hoặc chạy `.\run_app.ps1`; nếu Docker chưa bật, script tự chuyển sang PostgreSQL cài sẵn trên máy).

Script tự động thực hiện toàn bộ quy trình: tạo `.env` từ `.env.example`, tạo `server\.venv` + cài thư viện từ `requirements-lock.txt`, khởi động PostgreSQL cổng `5544` (Docker hoặc cục bộ trong `.local\pgdata`), chạy migration + nạp dữ liệu demo, rồi mở song song Frontend (`http://127.0.0.1:5173`) và Backend (`http://127.0.0.1:8104/docs`).

*(Các cờ mở rộng của `run_app.ps1`: `-NoDocker`, `-ResetDemo`, `-PrepareOnly`, `-NoBrowser`.)*

### Cách 2: Cài đặt thủ công từng bước

1. Sao chép `.env.example` thành `.env` và điền `DATABASE_URL`, `TEST_DATABASE_URL`, `POSTGRES_PASSWORD`, `JWT_SECRET` (tối thiểu `32` ký tự).
2. Khởi chạy PostgreSQL 18 trên cổng `5544` (`docker compose up -d db` nếu dùng Docker, hoặc khởi động PostgreSQL cục bộ).
3. Cài đặt môi trường Backend và khởi chạy:
   ```powershell
   cd server
   python -m venv .venv
   .\.venv\Scripts\pip install -r requirements-lock.txt
   .\.venv\Scripts\alembic upgrade head
   .\.venv\Scripts\python -m scripts.setup_demo
   .\.venv\Scripts\python -m uvicorn app.main:app --host 127.0.0.1 --port 8104
   ```
4. Mở cửa sổ terminal thứ hai để chạy Frontend:
   ```powershell
   cd client
   node dev-server.mjs
   ```

### Địa chỉ truy cập và Tài khoản demo

- **Frontend Web**: http://127.0.0.1:5173
- **Backend API & Swagger**: http://127.0.0.1:8104/docs
- **Healthcheck**: http://127.0.0.1:8104/health
- **Tài khoản demo** (ghi cục bộ tại `.local/demo-accounts.txt`, không commit lên Git):
  - Ban quản lý: `quanly` / `QuanLy@2026`
  - Giáo viên (phân công môn Toán lớp `10A1`, `10A2`): `giaovien` / `GiaoVien@2026`

## 4. Kiểm tra chất lượng và CLI quản trị

### Backend (`server/`)

```powershell
cd server
.\.venv\Scripts\ruff check .
.\.venv\Scripts\ruff format --check .
.\.venv\Scripts\mypy app
.\.venv\Scripts\alembic upgrade head
.\.venv\Scripts\pytest -v
```

CLI quản trị (tạo tài khoản, gán phân công giảng dạy, tạo năm học mới):

```powershell
.\.venv\Scripts\python -m scripts.manage user <username> "<họ_tên>" <manager|teacher>
.\.venv\Scripts\python -m scripts.manage assign <username> <classroom_id> <subject_id>
.\.venv\Scripts\python -m scripts.manage year "<tên_năm_học>" <YYYY-MM-DD>
```

### Frontend (`client/`)

```powershell
cd client
npm ci
npm run lint
npm run format:check
```
