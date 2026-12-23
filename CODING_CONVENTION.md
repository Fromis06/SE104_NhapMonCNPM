# Coding Convention — Hệ thống Quản lý Học sinh (SE104)

Tài liệu quy định tiêu chuẩn lập trình, kiến trúc và quy trình phát triển cho toàn bộ mã nguồn của hệ thống Quản lý Học sinh (SE104).

**Quy ước mức độ bắt buộc (theo RFC 2119):**
- **MUST (Bắt buộc):** Yêu cầu tuyệt đối; mọi mã nguồn vi phạm không được phép merge.
- **SHOULD (Khuyến nghị):** Nên tuân thủ trong hầu hết trường hợp; chỉ được ngoại lệ khi có lý do kỹ thuật rõ ràng trong Pull Request.
- **FORBIDDEN (Cấm):** Nghiêm cấm sử dụng trong mã nguồn.

---

## Mục lục

1. [Môi trường và Công nghệ chuẩn](#1-môi-trường-và-công-nghệ-chuẩn)
2. [Cấu trúc thư mục và Kiến trúc hệ thống](#2-cấu-trúc-thư-mục-và-kiến-trúc-hệ-thống)
   - [2.1. Bố cục thư mục](#21-bố-cục-thư-mục)
   - [2.2. Kiến trúc phân lớp Backend](#22-kiến-trúc-phân-lớp-backend)
3. [Quy ước Ngôn ngữ và Đặt tên](#3-quy-ước-ngôn-ngữ-và-đặt-tên)
   - [3.1. Quy ước ngôn ngữ](#31-quy-ước-ngôn-ngữ)
   - [3.2. Python và FastAPI](#32-python-và-fastapi)
   - [3.3. PostgreSQL và Alembic](#33-postgresql-và-alembic)
4. [Chuẩn mã nguồn Python](#4-chuẩn-mã-nguồn-python)
   - [4.1. Định dạng và Import](#41-định-dạng-và-import)
   - [4.2. Type Hints và Kiểm tra kiểu tĩnh](#42-type-hints-và-kiểm-tra-kiểu-tĩnh)
   - [4.3. Docstring và Comment](#43-docstring-và-comment)
   - [4.4. Cấu hình công cụ chuẩn](#44-cấu-hình-công-cụ-chuẩn)
5. [Quy ước FastAPI và Hợp đồng API](#5-quy-ước-fastapi-và-hợp-đồng-api)
   - [5.1. Mô hình thực thi đồng bộ (Sync)](#51-mô-hình-thực-thi-đồng-bộ-sync)
   - [5.2. Router, Dependency Injection và OpenAPI](#52-router-dependency-injection-và-openapi)
   - [5.3. Định dạng Request, Response và Phân trang](#53-định-dạng-request-response-và-phân-trang)
   - [5.4. Xử lý lỗi và Mã trạng thái HTTP](#54-xử-lý-lỗi-và-mã-trạng-thái-http)
6. [Cơ sở dữ liệu và Migration](#6-cơ-sở-dữ-liệu-và-migration)
   - [6.1. SQLAlchemy 2.1, Base và Mixins](#61-sqlalchemy-21-base-và-mixins)
   - [6.2. Khóa chính và Chính sách xóa dữ liệu](#62-khóa-chính-và-chính-sách-xóa-dữ-liệu)
   - [6.3. Kết nối, Transaction và Hiệu năng truy vấn](#63-kết-nối-transaction-và-hiệu-năng-truy-vấn)
   - [6.4. Quản trị Migration với Alembic](#64-quản-trị-migration-với-alembic)
7. [Toàn vẹn nghiệp vụ, Đồng thời và Audit Log](#7-toàn-vẹn-nghiệp-vụ-đồng-thời-và-audit-log)
   - [7.1. Số thập phân, làm tròn và giá trị NULL](#71-số-thập-phân-làm-tròn-và-giá-trị-null)
   - [7.2. Khóa giao dịch và Kiểm soát đồng thời](#72-khóa-giao-dịch-và-kiểm-soát-đồng-thời)
   - [7.3. Audit Log nguyên tử](#73-audit-log-nguyên-tử)
8. [Validation và Quản lý cấu hình](#8-validation-và-quản-lý-cấu-hình)
   - [8.1. Pydantic v2](#81-pydantic-v2)
   - [8.2. Biến môi trường và Settings](#82-biến-môi-trường-và-settings)
9. [Bảo mật, Xác thực và Phân quyền](#9-bảo-mật-xác-thực-và-phân-quyền)
   - [9.1. Mật khẩu](#91-mật-khẩu)
   - [9.2. Phiên đăng nhập, JWT, CSRF và CORS](#92-phiên-đăng-nhập-jwt-csrf-và-cors)
   - [9.3. Phân quyền truy cập](#93-phân-quyền-truy-cập)
   - [9.4. Bảo vệ dữ liệu nhạy cảm](#94-bảo-vệ-dữ-liệu-nhạy-cảm)
10. [Quy ước Frontend](#10-quy-ước-frontend)
    - [10.1. Nguyên tắc chung](#101-nguyên-tắc-chung)
    - [10.2. Chuẩn HTML5, CSS3 và Vanilla JavaScript](#102-chuẩn-html5-css3-và-vanilla-javascript)
    - [10.3. Tiêu chuẩn khi mở rộng sang Framework SPA](#103-tiêu-chuẩn-khi-mở-rộng-sang-framework-spa)
11. [Logging, Healthcheck, Kiểm thử và Quy trình Git](#11-logging-healthcheck-kiểm-thử-và-quy-trình-git)
    - [11.1. Logging và Request Correlation](#111-logging-và-request-correlation)
    - [11.2. Healthcheck](#112-healthcheck)
    - [11.3. Kiểm thử tự động](#113-kiểm-thử-tự-động)
    - [11.4. Scripts vận hành và Vệ sinh Repository](#114-scripts-vận-hành-và-vệ-sinh-repository)
    - [11.5. Git Workflow, Pull Request và CI](#115-git-workflow-pull-request-và-ci)

---

## 1. Môi trường và Công nghệ chuẩn

Mọi môi trường phát triển và CI **MUST** sử dụng đúng phiên bản nền tảng và thư viện sau:

| Thành phần | Phiên bản / Quy chuẩn |
| --- | --- |
| Hệ điều hành phát triển | Windows 64-bit (line-ending chuẩn hóa `LF` qua `.gitattributes` và `.editorconfig`) |
| Python | `3.13` (`>=3.13,<3.14`) |
| Quản lý dependency (Backend) | `server/pyproject.toml` kèm lockfile commit lên Git (`uv.lock` hoặc `requirements-lock.txt`) |
| Cơ sở dữ liệu | PostgreSQL `18` (`127.0.0.1:5544` local hoặc container qua `compose.yaml`) |
| Web Framework và ASGI | FastAPI `0.162.0`, Uvicorn `0.54.0` |
| ORM, Driver và Migration | SQLAlchemy `2.1.6`, `psycopg[binary]` `3.3.6` (Sync), Alembic `1.20.1` |
| Validation, Config và Auth | Pydantic `2.14.2`, `pydantic-settings` `2.16.2`, `bcrypt` `5.0.0`, `PyJWT` `2.15.1` |
| Chất lượng mã và Kiểm thử (Backend) | Ruff `0.17.3`, Mypy (plugin `pydantic.mypy`), Pytest `9.2.0`, `httpx` `0.28.1` |
| Frontend (`client/`) | HTML5, CSS3, JavaScript (ES Modules), ESLint, Prettier (tách biệt độc lập khỏi Backend) |

- **MUST:** Khai báo tập trung mọi dependency của Backend trong `server/pyproject.toml`, phân nhóm rõ runtime và `dev`; luôn cập nhật lockfile khi thay đổi thư viện.
- **FORBIDDEN:** Không trộn lẫn dependency công cụ phụ trợ/tạo báo cáo vào danh sách dependency runtime của `server/`.

---

## 2. Cấu trúc thư mục và Kiến trúc hệ thống

### 2.1. Bố cục thư mục

Hệ thống tách biệt hoàn toàn **Backend (`server/`)** và **Frontend (`client/`)**, giao tiếp duy nhất qua REST API `/api/v1`. Tài liệu kỹ thuật đặt tại `docs/`; tài liệu báo cáo học thuật không đặt trong cây mã nguồn ứng dụng.

```text
project-root/
├── .github/
│   └── workflows/
│       └── ci.yml                   # Pipeline CI (Ruff, Mypy, Alembic, Pytest, Frontend lint)
├── compose.yaml                     # Docker Compose (PostgreSQL 18, server, client)
├── .env.example                     # Mẫu biến môi trường (commit lên Git)
├── .env                             # Biến môi trường cục bộ (không commit)
├── .gitignore                       # Loại trừ file tạm, bí mật, môi trường ảo
├── .editorconfig                    # Chuẩn indent, UTF-8, LF
├── .gitattributes                   # Ép line-ending LF trên Windows
├── CODING_CONVENTION.md
├── README.md
├── docs/
│   └── openapi.json                 # Đặc tả OpenAPI xuất từ FastAPI
├── client/                          # Mã nguồn Frontend độc lập
│   ├── package.json                 # Cấu hình ESLint, Prettier, scripts
│   ├── index.html
│   └── src/
│       ├── main.js                  # Điểm khởi chạy và điều hướng giao diện
│       ├── config.js                # Cấu hình API base URL
│       ├── api/                     # API client wrapper (cookie, CSRF, xử lý lỗi)
│       ├── state/                   # Quản lý trạng thái phiên và danh mục
│       ├── components/              # Component tái sử dụng (table, form, toast, pager)
│       ├── views/                   # 1 màn hình = 1 module
│       └── styles/                  # tokens.css, base.css, layout.css, components.css, print.css
└── server/                          # Mã nguồn FastAPI Backend
    ├── pyproject.toml               # Dependencies và cấu hình Ruff, Mypy, Pytest
    ├── uv.lock                      # Lockfile (hoặc requirements-lock.txt)
    ├── alembic.ini                  # Cấu hình Alembic
    ├── alembic/
    │   ├── env.py
    │   └── versions/                # File migration
    ├── scripts/                     # CLI quản trị và seed cục bộ (manage.py, setup_demo.py)
    ├── app/
    │   ├── __init__.py
    │   ├── main.py                  # Khởi tạo FastAPI, lifespan, middleware, /health, router
    │   ├── core/                    # Cấu hình và tiện ích dùng chung
    │   │   ├── config.py            # BaseSettings (pydantic-settings)
    │   │   ├── security.py          # bcrypt, PyJWT, CSRF token
    │   │   ├── logging.py           # stdlib logging, JSON formatter, X-Request-ID
    │   │   └── exceptions.py        # Domain exceptions và global exception handlers
    │   ├── db/                      # Kết nối và Base SQLAlchemy
    │   │   ├── base.py              # DeclarativeBase, naming_convention, Mixins
    │   │   └── session.py           # Engine, Session, get_db dependency
    │   ├── models/                  # ORM Models (1 thực thể/domain = 1 file)
    │   │   ├── __init__.py          # Import toàn bộ model cho Alembic autogenerate
    │   │   ├── school_year.py
    │   │   ├── classroom.py
    │   │   ├── student.py
    │   │   ├── enrollment.py
    │   │   ├── subject.py
    │   │   ├── grade.py
    │   │   ├── rule.py
    │   │   ├── user.py
    │   │   ├── teaching_assignment.py
    │   │   └── audit_log.py
    │   ├── schemas/                 # Pydantic DTO (Request và Response theo domain)
    │   │   ├── common.py            # InputBase, ResponseBase, PaginatedResponse, ErrorResponse
    │   │   ├── auth.py
    │   │   ├── student.py
    │   │   ├── classroom.py
    │   │   ├── enrollment.py
    │   │   ├── subject.py
    │   │   ├── grade.py
    │   │   ├── report.py
    │   │   └── rule.py
    │   ├── repositories/            # Tầng truy vấn DB (chỉ chứa SQLAlchemy query)
    │   │   ├── student_repository.py
    │   │   ├── classroom_repository.py
    │   │   ├── enrollment_repository.py
    │   │   ├── grade_repository.py
    │   │   ├── rule_repository.py
    │   │   ├── subject_repository.py
    │   │   ├── user_repository.py
    │   │   └── audit_log_repository.py
    │   ├── services/                # Tầng nghiệp vụ (orchestration, authz, khóa, transaction)
    │   │   ├── auth_service.py
    │   │   ├── student_service.py
    │   │   ├── classroom_service.py
    │   │   ├── enrollment_service.py
    │   │   ├── grade_service.py
    │   │   ├── report_service.py
    │   │   ├── rule_service.py
    │   │   ├── subject_service.py
    │   │   └── audit_service.py
    │   └── api/                     # Tầng HTTP Interface
    │       ├── deps.py              # Shared dependencies (DbSession, CurrentUser, ManagerUser)
    │       └── v1/
    │           ├── router.py        # Tổng hợp toàn bộ route v1
    │           └── routes/          # Endpoint tách theo tài nguyên
    │               ├── auth.py
    │               ├── catalog.py
    │               ├── students.py
    │               ├── classes.py
    │               ├── enrollments.py
    │               ├── grades.py
    │               ├── reports.py
    │               ├── rules.py
    │               └── subjects.py
    └── tests/                       # Phản chiếu cấu trúc app/
        ├── conftest.py              # Fixtures DB test, TestClient, helper đăng nhập
        ├── unit/                    # Kiểm thử đơn vị (không phụ thuộc DB)
        ├── integration/             # Kiểm thử tích hợp trên PostgreSQL (rollback mỗi test)
        └── concurrency/             # Kiểm thử đồng thời đa luồng (commit thật + TRUNCATE)
```

### 2.2. Kiến trúc phân lớp Backend

Luồng phụ thuộc **MUST** đi theo một chiều duy nhất:

```text
api/routes  ──►  services  ──►  repositories  ──►  models / db
```

| Tầng | Trách nhiệm bắt buộc (MUST) | Hành vi bị cấm (FORBIDDEN) |
| --- | --- | --- |
| `api/routes` | Nhận request, giải dependencies, gọi Service, trả Response schema, thiết lập HTTP cookie tại nhóm route auth. | Viết truy vấn SQLAlchemy, gọi `bcrypt`/`jwt` trực tiếp, gọi `db.commit()`/`db.rollback()`. |
| `services` | Điều phối nghiệp vụ, kiểm tra phân quyền và phạm vi dữ liệu, xác lập thứ tự khóa, ghi `audit_logs`, quản lý ranh giới transaction (`commit`/`rollback`). | Import `Request`, `Response`, `JSONResponse`, `HTTPException` của FastAPI; viết câu SQL phức tạp trực tiếp thay vì qua Repository. |
| `repositories` | Đóng gói mọi truy vấn SQLAlchemy (`select`, `add`, `flush`, `delete`, `.with_for_update()`). | Chứa logic HTTP, kiểm tra vai trò người dùng, tự gọi `db.commit()`. |
| `models` | Định nghĩa bảng, ràng buộc DB và các bất biến đơn thực thể thuần túy (ví dụ: `Grade.replace_scores()`, `Grade.average`, `User.provision()`). | Tham chiếu `Session`, truy vấn bảng khác, gọi Service hoặc tầng HTTP. |

> Khi số lượng domain độc lập vượt quá `15`, kiến trúc có thể chuyển sang mô hình Domain-Driven (`app/domains/<domain>/{router,schemas,models,service,repository}.py`) với cùng nguyên tắc phụ thuộc một chiều.

---

## 3. Quy ước Ngôn ngữ và Đặt tên

### 3.1. Quy ước ngôn ngữ

| Thành phần | Ngôn ngữ bắt buộc | Ví dụ |
| --- | --- | --- |
| Mã nguồn (thư mục, file, class, hàm, biến, tham số) | Tiếng Anh | `StudentService`, `calculate_semester_average()` |
| Cơ sở dữ liệu (bảng, cột, constraint, index) | Tiếng Anh | `school_years`, `birth_date`, `uq_students_code` |
| API (endpoint, query param, JSON key, error `code`) | Tiếng Anh | `/api/v1/students`, `page_size`, `CLASS_CAPACITY_EXCEEDED` |
| Log kỹ thuật (tên sự kiện, tên trường structured log) | Tiếng Anh | `{"event": "grade_saved", "request_id": "..."}` |
| Thông báo người dùng cuối (API `message`, nhãn UI) | Tiếng Việt | `"Tuổi tiếp nhận phải từ 15 đến 20."` |
| Docstring và Comment | Tiếng Việt | `"""Tính tuổi tròn tại ngày tiếp nhận của năm học."""` |

### 3.2. Python và FastAPI

| Đối tượng | Quy ước | Ví dụ đúng | Ví dụ sai |
| --- | --- | --- | --- |
| Thư mục / File (module) | `snake_case` | `student_service.py`, `auth.py` | `StudentService.py`, `student-service.py` |
| Class / Exception / Schema / Model | `PascalCase` | `StudentCreate`, `NotFoundError` | `student_create`, `Student_Model` |
| Biến / Hàm / Method / Tham số | `snake_case` | `get_student_by_code()`, `access_token` | `getStudentByCode()`, `AccessToken` |
| Biến / Thuộc tính boolean | Tiền tố `is_`, `has_`, `can_`, `should_` | `is_active`, `has_grades` | `active`, `grade_flag` |
| Hằng số (Constant) | `UPPER_SNAKE_CASE` | `ACCESS_TOKEN_EXPIRE_MINUTES` | `accessTokenExpire` |
| Helper nội bộ / Cột đóng gói | Tiền tố `_` | `_verify_csrf()`, `_password_hash` | `verifyCsrfPrivate()` |
| Pydantic Request Schema | `<Entity><Action>` | `StudentCreate`, `RuleUpdate`, `LoginRequest` | `StudentInput`, `CreateStudentDTO` |
| Pydantic Response Schema | `<Entity><View>Response` | `StudentResponse`, `GradebookRowResponse` | `dict`, `StudentOut` |
| REST API Endpoint | `kebab-case`, danh từ số nhiều, path param rõ nghĩa | `PUT /api/v1/classes/{classroom_id}` | `PUT /api/v1/classes/{key}`, `/getStudent` |
| Query params / JSON fields | `snake_case` đồng nhất | `?school_year_id=1&page=1&page_size=20` | Trộn lẫn `pageSize` và `year_id` |

### 3.3. PostgreSQL và Alembic

- **Tên bảng:** `snake_case` dạng **số nhiều** thống nhất toàn hệ thống (`school_years`, `classrooms`, `students`, `enrollments`, `subjects`, `grades`, `rules`, `users`, `teaching_assignments`, `audit_logs`).
- **Tên cột:** `snake_case`.
- **Khóa chính:** `id` kiểu `BIGINT GENERATED BY DEFAULT AS IDENTITY`; riêng bảng cấu hình singleton như `rules` dùng `id INTEGER PRIMARY KEY CHECK (id = 1)`.
- **Khóa ngoại:** `<tên_bảng_tham_chiếu_số_ít>_id` (ví dụ: `student_id`, `school_year_id`, `classroom_id`, `subject_id`, `enrollment_id`, `user_id`).
- **Mốc thời gian (`TIMESTAMPTZ`, lưu UTC):** hậu tố `_at` (`created_at`, `deleted_at`), chỉ khai báo trên các bảng có nhu cầu theo dõi thời điểm phát sinh như `audit_logs` hoặc bảng áp dụng xóa mềm.
- **Ngày (`DATE`):** hậu tố `_date` (`birth_date`, `admission_date`).
- **Boolean:** tiền tố `is_` (`is_active`).
- **Constraint và Index:** Sinh tự động theo `POSTGRES_NAMING_CONVENTION` tại `app/db/base.py`.
- **Tên file Migration Alembic:** Đặt `file_template` trong `server/alembic.ini`:
  ```ini
  [alembic]
  script_location = alembic
  prepend_sys_path = .
  file_template = %%(year)d_%%(month).2d_%%(day).2d_%%(hour).2d%%(minute).2d-%%(rev)s_%%(slug)s
  ```

---

## 4. Chuẩn mã nguồn Python

### 4.1. Định dạng và Import

- **MUST:** Tuân thủ PEP 8, kiểm soát tự động bằng **Ruff** (`ruff check` và `ruff format`).
- **Định dạng:** Độ dài dòng tối đa `88` ký tự, thụt lề `4` spaces, mã hóa `UTF-8`, line-ending `LF` (`\n`), có đúng 1 dòng trống cuối file, dấu nháy kép `"..."`.
- **Thứ tự import (Ruff rule `I`):**
  1. Standard library (`datetime`, `decimal`, `typing`)
  2. Third-party (`fastapi`, `sqlalchemy`, `pydantic`, `jwt`, `bcrypt`)
  3. First-party (`from app.core.config import get_settings`)
- **MUST:** Sử dụng absolute import (`from app.models.student import Student`).
- **FORBIDDEN:** Cấm relative import vượt quá 1 cấp (`from ...models import ...`) và cấm wildcard import (`from x import *`).

### 4.2. Type Hints và Kiểm tra kiểu tĩnh

- **MUST:** Mọi hàm, phương thức, tham số và giá trị trả về đều có type hint tường minh (bao gồm `-> None`).
- **MUST:** Dùng cú pháp chuẩn Python 3.10+: `list[str]`, `dict[str, Any]`, `Decimal | None`, `collections.abc.Iterator`, `collections.abc.Sequence`.
- **FORBIDDEN:** Cấm `typing.List`, `typing.Dict`, `typing.Optional`, `typing.Tuple`, `typing.Set`.
- **FORBIDDEN:** Cấm dùng `-> dict` hoặc `-> list[dict]` cho route handler và phương thức công khai của Service; sử dụng Pydantic Schema, `dataclass` hoặc `TypedDict`.
- **MUST:** Toàn bộ mã nguồn trong `server/app/` phải pass `mypy app` ở chế độ `strict = true` với plugin `pydantic.mypy`.

### 4.3. Docstring và Comment

- **MUST:** Viết docstring theo chuẩn **Google-style** (kiểm soát bằng Ruff rule `D`) cho mọi public class, service method, repository method và hàm tiện ích phức tạp (miễn trừ trong `tests/**` và `alembic/**`).
- **SHOULD:** Comment tập trung giải thích nguyên nhân thiết kế, quy định nghiệp vụ hoặc điều kiện biên; tránh diễn giải lại logic hiển nhiên của câu lệnh.

### 4.4. Cấu hình công cụ chuẩn

**`server/pyproject.toml`:**

```toml
[project]
name = "school-se104-server"
version = "1.0.0"
requires-python = ">=3.13,<3.14"
dependencies = [
    "fastapi==0.162.0",
    "uvicorn==0.54.0",
    "SQLAlchemy==2.1.6",
    "psycopg[binary]==3.3.6",
    "pydantic==2.14.2",
    "pydantic-settings==2.16.2",
    "PyJWT==2.15.1",
    "bcrypt==5.0.0",
    "alembic==1.20.1",
]

[dependency-groups]
dev = [
    "pytest==9.2.0",
    "httpx==0.28.1",
    "ruff==0.17.3",
    "mypy>=1.14.0",
]

[tool.ruff]
target-version = "py313"
line-length = 88
exclude = ["alembic/versions"]

[tool.ruff.lint]
select = ["E", "F", "I", "UP", "B", "SIM", "N", "S", "D"]
ignore = ["D100", "D104", "D203", "D213"]

[tool.ruff.lint.pydocstyle]
convention = "google"

[tool.ruff.lint.per-file-ignores]
"tests/**" = ["D", "S101", "S105", "S106"]
"alembic/**" = ["D"]
"scripts/**" = ["S105", "S106"]

[tool.ruff.format]
quote-style = "double"
indent-style = "space"
line-ending = "lf"

[tool.mypy]
python_version = "3.13"
plugins = ["pydantic.mypy"]
strict = true
warn_unused_ignores = true
disallow_untyped_defs = true
exclude = ["alembic/versions"]

[[tool.mypy.overrides]]
module = ["tests.*"]
disallow_untyped_defs = false

[tool.pytest.ini_options]
testpaths = ["tests"]
markers = [
    "unit: kiểm thử đơn vị không phụ thuộc PostgreSQL",
    "integration: kiểm thử tích hợp trên TEST_DATABASE_URL PostgreSQL riêng",
    "concurrency: kiểm thử đồng thời đa luồng trên PostgreSQL",
]
```

**`.gitattributes`:**

```gitattributes
* text=auto eol=lf
*.bat text eol=crlf
*.ps1 text eol=crlf
*.png binary
*.jpg binary
*.pdf binary
*.docx binary
```

**`.editorconfig`:**

```ini
root = true

[*]
charset = utf-8
end_of_line = lf
insert_final_newline = true
trim_trailing_whitespace = true
indent_style = space
indent_size = 2

[*.py]
indent_size = 4
max_line_length = 88

[*.{bat,ps1}]
end_of_line = crlf
```

---

## 5. Quy ước FastAPI và Hợp đồng API

### 5.1. Mô hình thực thi đồng bộ (Sync)

Backend vận hành thống nhất theo mô hình **đồng bộ (Sync)** với `sqlalchemy.orm.Session` và driver `psycopg` 3 đồng bộ.

- **MUST:** Khai báo bằng `def` đối với toàn bộ route handler và dependency có truy vấn DB hoặc thực thi tác vụ CPU-bound (`bcrypt`). FastAPI tự chạy các hàm `def` trong threadpool nên không chặn event loop và tương thích hoàn toàn với Windows 64-bit.
- **Chỉ sử dụng `async def`** cho `lifespan`, ASGI middleware và các `exception_handler` của FastAPI (không thực hiện I/O đồng bộ hoặc `bcrypt` bên trong).
- **FORBIDDEN:** Cấm gọi `Session` đồng bộ hoặc `bcrypt` trực tiếp bên trong hàm `async def`.

### 5.2. Router, Dependency Injection và OpenAPI

- **MUST:** Mọi API nghiệp vụ đặt dưới tiền tố phiên bản `/api/v1/...` (ngoại lệ duy nhất là `GET /health` đặt ở gốc).
- **MUST:** 100% endpoint khai báo tường minh `response_model` (hoặc return type là Pydantic Schema), `status_code` và `tags` để đặc tả `docs/openapi.json` luôn đầy đủ.
- **MUST:** Gom dependency dùng chung bằng `Annotated` tại `app/api/deps.py`:

```python
# server/app/api/deps.py
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User

DbSession = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_user)]
ManagerUser = Annotated[User, Depends(require_manager)]
```

```python
# server/app/api/v1/routes/students.py
from fastapi import APIRouter, status

from app.api.deps import DbSession, ManagerUser
from app.schemas.student import StudentCreate, StudentCreateResponse
from app.services.student_service import StudentService

router = APIRouter(prefix="/students", tags=["Students"])


@router.post(
    "",
    response_model=StudentCreateResponse,
    status_code=status.HTTP_201_CREATED,
)
def admit_student(
    payload: StudentCreate,
    db: DbSession,
    actor: ManagerUser,
) -> StudentCreateResponse:
    """Tiếp nhận hồ sơ học sinh mới theo quy định tuổi hiện hành."""
    return StudentService(db, actor).admit(payload)
```

### 5.3. Định dạng Request, Response và Phân trang

- **JSON và Query Casing:** **MUST** dùng `snake_case` thống nhất trên toàn bộ request body, response body và query parameters.
- **Response thành công:** Trả trực tiếp đối tượng (`{...}`) hoặc mảng (`[...]`) cho các tài nguyên đơn lẻ và danh mục cố định; không bọc thêm envelope thừa (`{"data": ...}`).
- **Phân trang (Offset-based):**
  - Query params chuẩn: `page: int = Query(1, ge=1)` và `page_size: int = Query(20, ge=1, le=100)`.
  - Response dùng generic schema `PaginatedResponse[T]` trong `app/schemas/common.py`:
    ```json
    {
      "items": [],
      "total": 36,
      "page": 1,
      "page_size": 20
    }
    ```
  - Cursor-based pagination chỉ áp dụng cho các endpoint nhật ký/dòng sự kiện có khối lượng dữ liệu rất lớn khi có nhu cầu cụ thể.

### 5.4. Xử lý lỗi và Mã trạng thái HTTP

Service ném domain exception kế thừa từ `AppError` (`app/core/exceptions.py`). Toàn bộ 5 nguồn lỗi (`AppError`, `RequestValidationError`, `StarletteHTTPException`, `IntegrityError`, `Exception`) **MUST** được ánh xạ qua Global Exception Handlers trong `app/main.py` về một cấu trúc JSON duy nhất:

```json
{
  "error": {
    "code": "STUDENT_AGE_OUT_OF_RANGE",
    "message": "Tuổi tiếp nhận phải từ 15 đến 20.",
    "details": null
  }
}
```

- Lỗi validate `422` (`RequestValidationError`): trả `code = "VALIDATION_ERROR"`, `message` tiếng Việt ngắn gọn, `details` chứa danh sách lỗi theo từng trường (`[{"field": "email", "message": "..."}]`).
- Lỗi ràng buộc DB `409` (`IntegrityError`): trả `code = "DATA_CONFLICT"`, `message = "Dữ liệu trùng hoặc đang được sử dụng."`, `details = null`.
- Lỗi không dự kiến `500` (`Exception`): trả `code = "INTERNAL_SERVER_ERROR"`, ghi đầy đủ traceback vào log máy chủ kèm `request_id`.
- **FORBIDDEN:** Cấm trả raw traceback, câu lệnh SQL, tên constraint nội bộ hoặc thông tin cấu trúc DB trong response API.

| HTTP Status | Exception | Phạm vi áp dụng |
| --- | --- | --- |
| `200 OK` | — | Truy vấn, cập nhật, xếp/chuyển lớp, đăng nhập/đăng xuất |
| `201 Created` | — | Tạo mới tài nguyên (học sinh, lớp học, môn học) |
| `204 No Content` | — | Xóa tài nguyên không cần body phản hồi |
| `400 Bad Request` | `BadRequestError` | Vi phạm quy tắc nghiệp vụ (ngoài độ tuổi, môn ngừng dùng, đổi khối/năm học) |
| `401 Unauthorized` | `UnauthorizedError` | Chưa xác thực, token hết hạn/không hợp lệ, tài khoản bị khóa |
| `403 Forbidden` | `ForbiddenError` | Thiếu quyền vai trò (RBAC), ngoài phạm vi phân công, thiếu/sai `X-CSRF-Token` |
| `404 Not Found` | `NotFoundError` | Không tìm thấy bản ghi theo khóa định danh |
| `409 Conflict` | `ConflictError` | Trùng khóa duy nhất, vượt sĩ số, chuyển lớp khi đã có điểm, lệch `version`, xóa thực thể đang được tham chiếu |
| `422 Unprocessable Entity` | `RequestValidationError` | Sai kiểu/miền dữ liệu Pydantic (điểm ngoài `[0, 10]`, `NaN`, trường thừa, mật khẩu `> 72` byte) |
| `500` / `503` | `Exception` / `/health` | Lỗi nội bộ máy chủ / Cơ sở dữ liệu không khả dụng |

---

## 6. Cơ sở dữ liệu và Migration

### 6.1. SQLAlchemy 2.1, Base và Mixins

- **MUST:** Sử dụng cú pháp SQLAlchemy 2.0+: `DeclarativeBase`, `Mapped[...]`, `mapped_column(...)`, `select(...)` cùng `session.scalars(...)` / `session.execute(...)`.
- **FORBIDDEN:** Cấm cú pháp 1.x (`session.query(...)`, `Column(...)`, `declarative_base()`).
- **MUST:** Khai báo tập trung `POSTGRES_NAMING_CONVENTION`, `Base` và `SoftDeleteMixin` (dùng khi bảng cần xóa mềm) tại `app/db/base.py`. Không bắt buộc thêm `created_at`/`updated_at` lên các bảng thực thể thông thường vì lịch sử thay đổi đã được ghi nhận tập trung tại `audit_logs.created_at`.

```python
# server/app/db/base.py
from datetime import datetime

from sqlalchemy import DateTime, MetaData
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

POSTGRES_NAMING_CONVENTION: dict[str, str] = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    """Lớp nền dùng chung cho toàn bộ ORM model và metadata Alembic."""

    metadata = MetaData(naming_convention=POSTGRES_NAMING_CONVENTION)


class SoftDeleteMixin:
    """Hỗ trợ xóa mềm có khả năng khôi phục cho bảng hồ sơ khi cần thiết."""

    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), default=None, nullable=True
    )
```

### 6.2. Khóa chính và Chính sách xóa dữ liệu

- **Khóa chính:** Dùng `BIGINT GENERATED BY DEFAULT AS IDENTITY` (`BigInteger`, `Identity()`) cho các bảng thực thể; bảng cấu hình singleton (`rules`) dùng `id = 1` kèm `CheckConstraint("id = 1", name="singleton")`.
- **Chính sách xóa phân loại theo tính chất dữ liệu:**
  1. **Ngừng kích hoạt (`is_active = False`):** Áp dụng cho danh mục và tài khoản (`subjects`, `users`) nhằm bảo toàn toàn vẹn lịch sử điểm và nhật ký.
  2. **Xóa cứng có kiểm soát:** Chỉ áp dụng cho thực thể cấu trúc chưa có liên kết phụ thuộc (ví dụ: lớp rỗng chưa có đăng ký và phân công); khóa dòng trước khi kiểm tra và trả `409 Conflict` nếu đang bị tham chiếu.
  3. **Xóa mềm (`deleted_at TIMESTAMPTZ`):** Áp dụng cho hồ sơ nghiệp vụ cần khôi phục hoặc đối soát. Mọi ràng buộc `UNIQUE` trên bảng có `deleted_at` **MUST** dùng PostgreSQL partial unique index (`WHERE deleted_at IS NULL`).

### 6.3. Kết nối, Transaction và Hiệu năng truy vấn

- **Connection URI:** Luôn chỉ định tường minh driver psycopg 3:
  `postgresql+psycopg://<user>:<password>@<host>:<port>/<db_name>`
- **Pool và vòng đời Engine:** Bật `pool_pre_ping=True` khi gọi `create_engine(...)` và gọi `engine.dispose()` trong `lifespan` khi dừng ứng dụng.
- **Ranh giới Transaction:**
  - `Repository` chỉ gọi `db.add()`, `db.flush()`, `db.delete()`, `db.scalars()`, `db.execute()`; **FORBIDDEN** tự gọi `db.commit()`.
  - `Service` chịu trách nhiệm gọi `db.commit()` / `db.rollback()`, đảm bảo toàn bộ thay đổi nghiệp vụ và `audit_logs` nằm trong cùng một transaction nguyên tử.
- **SQL-first và Chống N+1 Query:**
  - **MUST:** Thực hiện lọc, `JOIN`, tổng hợp (`COUNT`, `AVG`, `GROUP BY`, `CTE`) tại PostgreSQL thay vì kéo toàn bộ bảng về Python xử lý.
  - **FORBIDDEN:** Cấm thực thi truy vấn `SELECT` bên trong vòng lặp `for` duyệt danh sách bản ghi; sử dụng truy vấn lô, `selectinload()` hoặc `joinedload()`.
- **An toàn truy vấn tìm kiếm `LIKE`/`ILIKE`:**
  - **MUST:** Escape các ký tự đại diện `\`, `%`, `_` của chuỗi tìm kiếm từ người dùng qua helper dùng chung `escape_like()` và truyền `escape="\\"` vào `.ilike(...)`.
- **Múi giờ:** Mọi cột thời gian **MUST** dùng `TIMESTAMPTZ` và lưu theo UTC.

### 6.4. Quản trị Migration với Alembic

- **MUST:** Mọi thay đổi schema DB đi qua Alembic; **FORBIDDEN** sửa cấu trúc bảng thủ công trên bất kỳ môi trường nào.
- **MUST:** Viết migration bằng các thao tác chuẩn của Alembic (`op.create_table`, `op.add_column`, `op.create_index`...); chỉ dùng `op.execute()` cho thành phần đặc thù của PostgreSQL mà Alembic không hỗ trợ trực tiếp (ví dụ: function, trigger).
- **MUST:** Kiểm tra kỹ cả `upgrade()` và `downgrade()` sau khi chạy `alembic revision --autogenerate -m "..."`.
- **FORBIDDEN:** Cấm chỉnh sửa các file migration đã được merge vào nhánh `main`/`develop`.

---

## 7. Toàn vẹn nghiệp vụ, Đồng thời và Audit Log

### 7.1. Số thập phân, làm tròn và giá trị NULL

- **FORBIDDEN:** Cấm dùng kiểu `float` ở DB, Python hoặc Pydantic cho điểm số, điểm trung bình và ngưỡng điểm đạt (`short_score`, `long_score`, `pass_score`, `average`).
- **MUST:** Lưu điểm bằng `NUMERIC(4, 2)` trong PostgreSQL và xử lý bằng `decimal.Decimal` trong Python.
- **MUST:** Làm tròn điểm trung bình tường minh bằng `Decimal.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)`; **FORBIDDEN** dùng hàm `round()` mặc định của Python cho phép tính điểm.
- **MUST:** Từ chối giá trị phi hữu hạn (`NaN`, `Infinity`, `-Infinity`) ở cả Pydantic (`allow_inf_nan=False`) và Model (`value.is_finite()`).
- **MUST (`NULL != 0`):** Điểm chưa nhập biểu diễn bằng `NULL` (`None`), **FORBIDDEN** quy đổi ngầm thành `0`. Trung bình học kỳ trả `None` khi thiếu bất kỳ môn bắt buộc nào; tỷ lệ đạt của lớp trả `None` khi chưa đủ 100% học sinh có điểm.

### 7.2. Khóa giao dịch và Kiểm soát đồng thời

- **Pessimistic Locking (`SELECT ... FOR UPDATE`):** **MUST** sử dụng `.with_for_update()` trong cùng transaction cho các nghiệp vụ kiểm tra điều kiện rồi ghi có nguy cơ tranh chấp đồng thời (xếp/chuyển lớp theo sĩ số tối đa, xóa lớp rỗng, cập nhật bảng điểm).
- **Thứ tự khóa cố định chống Deadlock (MUST):** Khi một transaction khóa từ 2 bảng trở lên, bắt buộc khóa theo đúng thứ tự phân cấp:
  ```text
  rules  ──►  classrooms  ──►  enrollments  ──►  grades
  ```
- **Optimistic Locking:** Bảng cấu hình dùng chung (`rules`) **MUST** có cột `version` tăng `+1` sau mỗi lần cập nhật. Request cập nhật bắt buộc gửi `version`; nếu `payload.version != current.version`, trả ngay `409 Conflict`.

### 7.3. Audit Log nguyên tử

- **MUST:** Mọi thao tác ghi nhạy cảm (tiếp nhận học sinh, xếp/chuyển lớp, lưu điểm, thay đổi quy định, thêm/sửa/xóa lớp và môn học) phải ghi bản ghi `audit_logs` trong **cùng một transaction** với thao tác nghiệp vụ (thông qua `db.add()`, tuyệt đối không `commit` riêng).
- **Cấu trúc bản ghi chuẩn:**
  - `user_id`: ID tài khoản thực hiện thao tác.
  - `action`: Tên hành động dạng `snake_case` (`admit_student`, `place_student`, `save_grade`, `change_rules`, `save_class`, `delete_class`, `save_subject`).
  - `detail`: Chuỗi JSON hợp lệ (`ensure_ascii=False`), chứa snapshot `{"before": ..., "after": ...}` đối với thao tác cập nhật; **FORBIDDEN** ghi mật khẩu, token hoặc dữ liệu bí mật vào `detail`.

---

## 8. Validation và Quản lý cấu hình

### 8.1. Pydantic v2

- **MUST:** Dùng chuẩn Pydantic v2: `model_config = ConfigDict(...)`, `model_dump(exclude_unset=True)`, `model_validate(...)`.
- **FORBIDDEN:** Cấm cú pháp Pydantic v1 (`class Config`, `orm_mode = True`, `.from_orm()`, `.dict()`).
- **MUST:** Mọi Request Schema kế thừa từ `InputBase` và mọi Response Schema ánh xạ từ ORM kế thừa từ `ResponseBase` trong `app/schemas/common.py`:

```python
# server/app/schemas/common.py
from pydantic import BaseModel, ConfigDict


class InputBase(BaseModel):
    """Schema nền cho toàn bộ request body; chặn trường thừa và chuẩn hóa khoảng trắng."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class ResponseBase(BaseModel):
    """Schema nền cho response chuyển đổi từ ORM model."""

    model_config = ConfigDict(from_attributes=True)
```

- **MUST:** Khai báo tường minh giới hạn độ dài, miền giá trị (`Field(ge=..., le=..., min_length=..., max_length=...)`) và tách biệt hoàn toàn ORM Model với Request/Response Schema.

### 8.2. Biến môi trường và Settings

- **MUST:** Đọc toàn bộ cấu hình (`DATABASE_URL`, `TEST_DATABASE_URL`, `JWT_SECRET`, `JWT_ALGORITHM`, `COOKIE_SECURE`, `CORS_ORIGINS`, `APP_ENV`...) qua `BaseSettings` của `pydantic-settings` trong `app/core/config.py` với `SettingsConfigDict(env_file=".env", extra="ignore", frozen=True)`.
- **MUST:** Khởi tạo cấu hình lười bằng `@lru_cache def get_settings() -> Settings:` để không kết nối DB khi import module, đồng thời validate ràng buộc bắt buộc (như `JWT_SECRET` tối thiểu `32` ký tự) nhằm fail-fast ngay khi khởi chạy.
- **MUST:** Cập nhật `.env.example` đồng bộ mỗi khi thêm, đổi tên hoặc loại bỏ biến môi trường; không lưu biến môi trường không sử dụng.

---

## 9. Bảo mật, Xác thực và Phân quyền

### 9.1. Mật khẩu

- **MUST:** Băm và kiểm tra mật khẩu trực tiếp bằng `bcrypt` (`bcrypt.hashpw` / `bcrypt.checkpw`), đóng gói tập trung trong `app/core/security.py`.
- **MUST:** Kiểm tra giới hạn tối đa **`72` bytes UTF-8** ngay tại tầng Pydantic Schema cho mọi đầu vào mật khẩu (kể cả chuỗi Unicode có dấu).
- **MUST:** Yêu cầu độ dài tối thiểu **`8` bytes** khi cấp mới hoặc đổi mật khẩu.

### 9.2. Phiên đăng nhập, JWT, CSRF và CORS

- **Lưu trữ Token bằng HttpOnly Cookie:**
  - **Access Token (`school_access_token`):** Thời hạn **`15–30` phút**, `HttpOnly=True`, `SameSite=Lax` (hoặc `Strict`), `Secure=settings.COOKIE_SECURE`, `path="/api"`.
  - **Refresh Token (`school_refresh_token`):** Thời hạn **`7` ngày**, `HttpOnly=True`, `SameSite=Strict`, `Secure=settings.COOKIE_SECURE`, giới hạn `path="/api/v1/auth"`.
  - Endpoint `POST /api/v1/auth/refresh` phát hành cặp Access + Refresh mới (**token rotation**); `POST /api/v1/auth/logout` xóa cả hai cookie.
- **Chuẩn JWT (`PyJWT`):**
  - **MUST:** Truyền tường minh `algorithms=[settings.JWT_ALGORITHM]` khi gọi `jwt.decode(...)`; **FORBIDDEN** bỏ trống `algorithms` hoặc chấp nhận `none`.
  - **Payload bắt buộc:**
    - Access token: `sub`, `exp`, `iat`, `type="access"`, `csrf`, `jti`.
    - Refresh token: `sub`, `exp`, `iat`, `type="refresh"`, `jti`.
- **Bảo vệ CSRF:**
  - **MUST:** Mọi yêu cầu thay đổi trạng thái (`POST`, `PUT`, `PATCH`, `DELETE`, trừ `/api/v1/auth/login`) phải xác thực header `X-CSRF-Token` khớp claim `csrf` trong Access Token bằng `secrets.compare_digest()`.
- **Cấu hình CORS:**
  - **MUST:** Khai báo tường minh danh sách origin được phép qua `settings.CORS_ORIGINS` kèm `allow_credentials=True` và chỉ mở đúng các header/method cần thiết (`Content-Type`, `X-CSRF-Token`).
  - **FORBIDDEN:** Cấm cấu hình `allow_origins=["*"]` khi bật `allow_credentials=True`.

### 9.3. Phân quyền truy cập

- **RBAC:** Kiểm tra vai trò (`manager`, `teacher`) bằng FastAPI Dependency (`ManagerUser`) cho mọi thao tác quản trị.
- **Resource-level Scoping:** Giáo viên (`teacher`) chỉ được đọc và ghi đúng lớp, môn thuộc `teaching_assignments` của mình. Kiểm tra phạm vi **MUST** được thực thi tại tầng Service/Repository trên cả API đọc lẫn API ghi.

### 9.4. Bảo vệ dữ liệu nhạy cảm

- **FORBIDDEN:** Không ghi vào log: mật khẩu, cookie, JWT, `X-CSRF-Token`, `Authorization` header, `JWT_SECRET` hoặc chuỗi kết nối DB chứa mật khẩu.
- **FORBIDDEN:** Không bật `echo=True` trên SQLAlchemy Engine ở môi trường production.
- **FORBIDDEN:** Không hardcode mật khẩu production hoặc secret trong mã nguồn.

---

## 10. Quy ước Frontend

Mã nguồn Frontend đặt độc lập trong thư mục `client/`, tuân thủ các nguyên tắc chung dưới đây kết hợp quy chuẩn cụ thể theo ngôn ngữ/framework đang sử dụng.

### 10.1. Nguyên tắc chung

- **Tách cấu hình môi trường:** **FORBIDDEN** hardcode host/URL Backend trong các màn hình; tập trung cấu hình tại `client/src/config.js` (hoặc biến môi trường `VITE_API_BASE_URL` khi dùng bundler).
- **API Client tập trung:** Mọi lệnh gọi HTTP **MUST** đi qua module `client/src/api/` chịu trách nhiệm gửi `credentials: "include"`, đính kèm header `X-CSRF-Token`, xử lý làm mới phiên qua `/api/v1/auth/refresh` khi nhận `401` và đọc lỗi thống nhất theo cấu trúc `error.code` / `error.message`.
- **Đồng bộ OpenAPI:** `docs/openapi.json` là hợp đồng duy nhất giữa Backend và Frontend; không tự suy đoán trường dữ liệu ngoài đặc tả.
- **Phòng chống XSS:** **FORBIDDEN** gán dữ liệu từ API hoặc người dùng vào `innerHTML`, `outerHTML`, `document.write`; luôn sử dụng `textContent`, `document.createElement(...)` hoặc cơ chế auto-escape của framework.
- **Phân quyền hiển thị:** Việc ẩn/hiện nút chức năng theo vai trò chỉ phục vụ trải nghiệm người dùng, không thay thế kiểm soát truy cập ở Backend.

### 10.2. Chuẩn HTML5, CSS3 và Vanilla JavaScript

- **Tổ chức module:** Sử dụng ES Modules (`<script type="module" src="/src/main.js">`). Tách mã theo cấu trúc `api/`, `state/`, `components/`, `views/` (1 màn hình = 1 file, **SHOULD** giữ mỗi file dưới `250` dòng).
- **JavaScript Style (ESLint + Prettier):**
  - Thụt lề `2` spaces, line-ending `LF`, dấu nháy kép `"..."`, kết thúc câu lệnh bằng `;`.
  - **MUST:** Dùng `const` mặc định, `let` khi gán lại; **FORBIDDEN** dùng `var`.
  - **MUST:** Dùng so sánh nghiêm ngặt `===` và `!==`; **FORBIDDEN** dùng `==` và `!=`.
  - Đặt tên biến và hàm JS theo `camelCase`, hằng số `UPPER_SNAKE_CASE`; giữ nguyên key `snake_case` của payload JSON khi trao đổi với API.
  - Mọi form submit bất đồng bộ **MUST** vô hiệu hóa nút gửi trong lúc chờ phản hồi và xử lý lỗi tường minh.
- **HTML5 và CSS3:**
  - Dùng thẻ HTML ngữ nghĩa (`<header>`, `<aside>`, `<nav>`, `<main>`, `<section>`), gắn đầy đủ `<label>`, thuộc tính `aria-label` cho ô nhập trong bảng và `role="status"` cho vùng thông báo.
  - Khai báo bảng màu, font, khoảng cách bằng CSS Custom Properties (`:root { --color-primary: ...; }`) trong `styles/tokens.css`, đặt tên class `kebab-case`, tách quy tắc in ấn `@media print` vào `styles/print.css`.

### 10.3. Tiêu chuẩn khi mở rộng sang Framework SPA

Khi nâng cấp `client/` sang framework (React, Vue...) sử dụng TypeScript:
- **MUST:** Bật `strict: true` trong `tsconfig.json` (cấm `any` ngầm định).
- **MUST:** Sinh tự động kiểu dữ liệu / API client từ `docs/openapi.json` (ví dụ `openapi-typescript` hoặc `orval`).
- **MUST:** Bổ sung file `client/CODING_CONVENTION.md` quy định chuẩn đặc thù của framework đó (component, state, routing, testing) và kế thừa toàn bộ [Mục 10.1](#101-nguyên-tắc-chung).

---

## 11. Logging, Healthcheck, Kiểm thử và Quy trình Git

### 11.1. Logging và Request Correlation

- **MUST:** Cấu hình logging tập trung tại `server/app/core/logging.py` bằng module **`logging` chuẩn của Python (stdlib)**:
  - `APP_ENV=production`: xuất **JSON một dòng** ra `stdout` gồm tối thiểu `timestamp`, `level`, `logger`, `request_id`, `message`.
  - `APP_ENV=development`: xuất văn bản dễ đọc kèm `[request_id]`.
- **MUST:** Cài đặt HTTP Middleware đọc `X-Request-ID` từ request header (hoặc sinh mới UUID4), lưu vào `contextvars.ContextVar` để gắn tự động vào mọi bản ghi log và trả lại header `X-Request-ID` trong response.
- **FORBIDDEN:** Cấm dùng `print()` trong `server/app/` (chỉ cho phép `print()` ở CLI trong `server/scripts/`).

### 11.2. Healthcheck

- **MUST:** Cung cấp endpoint `GET /health` tại đường dẫn gốc (không yêu cầu đăng nhập):
  - Thực thi truy vấn nhẹ `SELECT 1` trên PostgreSQL.
  - Thành công: trả `200 OK` với `{"status": "ok", "database": "ok"}`.
  - Lỗi kết nối DB: ghi log lỗi và trả `503 Service Unavailable` với `{"status": "error", "database": "unavailable"}`.

### 11.3. Kiểm thử tự động

- **FORBIDDEN:** Cấm sử dụng SQLite thay thế PostgreSQL trong bất kỳ bộ test nào nhằm bảo đảm đúng hành vi kiểu `NUMERIC`, `CHECK`, `TIMESTAMPTZ`, `ILIKE` và khóa `FOR UPDATE` của PostgreSQL 18.
- **MUST (Chốt chặn DB test):** Fixture kết nối DB test phải xác nhận `TEST_DATABASE_URL` tồn tại, khác `DATABASE_URL` và tên database kết thúc bằng `_test`.
- **Quy ước đặt tên:** File `test_<module>.py`, hàm `test_<hành_vi>_<kết_quả_kỳ_vọng>` (ví dụ: `test_admit_student_under_min_age_returns_400`).
- **Phân loại và cô lập dữ liệu test:**
  1. `tests/unit/` (`@pytest.mark.unit`): Kiểm thử hàm thuần, bất biến Model, Pydantic schema — không mở kết nối DB.
  2. `tests/integration/` (`@pytest.mark.integration`): Kiểm thử API và Service trên PostgreSQL test; cô lập bằng **transaction / `SAVEPOINT` rollback** sau mỗi test case.
  3. `tests/concurrency/` (`@pytest.mark.concurrency`): Kiểm thử tranh chấp đa luồng (`ThreadPoolExecutor`, `Barrier`); sử dụng commit thật để các luồng quan sát trạng thái khóa và dọn dữ liệu bằng `TRUNCATE ... RESTART IDENTITY CASCADE` ở bước teardown.

### 11.4. Scripts vận hành và Vệ sinh Repository

- **FORBIDDEN:** Cấm hardcode đường dẫn tuyệt đối theo máy cá nhân trong mọi script khởi chạy hoặc tiện ích; luôn xác định đường dẫn tương đối theo `Path(__file__)`, biến môi trường hoặc `PATH`.
- **MUST (Script seed):** Mọi script tạo dữ liệu mẫu (`server/scripts/setup_demo.py`) phải **idempotent** (chạy lặp lại không nhân đôi dữ liệu), chặn thực thi khi `APP_ENV == "production"`, và chỉ ghi thông tin tài khoản thử nghiệm vào thư mục bị bỏ qua bởi Git (`.local/`).
- **MUST (Đồng bộ OpenAPI):** Mọi Pull Request thay đổi route hoặc Pydantic schema phải cập nhật tương ứng file `docs/openapi.json`.
- **MUST (`.gitignore`):** Loại trừ `.env`, `.local/`, `.venv/`, `__pycache__/`, `.mypy_cache/`, `.pytest_cache/`, `.ruff_cache/`, `node_modules/`, file build tạm và kết quả test phát sinh cục bộ.

### 11.5. Git Workflow, Pull Request và CI

- **Đặt tên nhánh:** `<type>/<short-kebab-description>`
  - Ví dụ: `feat/refresh-token-auth`, `fix/gradebook-query`, `refactor/student-repository`, `db/add-timestamps`.
- **Commit Message (Conventional Commits):** `<type>(<scope>): <mô tả ngắn>`
  - Các `type` hợp lệ: `feat`, `fix`, `refactor`, `docs`, `test`, `chore`, `perf`, `db`, `ci`.
  - Ví dụ: `feat(auth): bổ sung cơ chế refresh token rotation`.
- **GitHub Actions CI (`.github/workflows/ci.yml`):**
  - Chạy tự động trên mọi `pull_request` và `push` vào nhánh `main`, `develop`.
  - **Backend job** (Python `3.13` + service `postgres:18`):
    1. `ruff check .`
    2. `ruff format --check .`
    3. `mypy app`
    4. `alembic upgrade head`
    5. `pytest -v`
  - **Frontend job** (Node LTS):
    1. `npm run lint`
    2. `npm run format:check`
- **Checklist bắt buộc trước khi mở Pull Request:**
  - [ ] `ruff check .` và `ruff format --check .` không có lỗi.
  - [ ] `mypy app` không có lỗi.
  - [ ] Toàn bộ `pytest` (`unit`, `integration`, `concurrency`) pass trên PostgreSQL test.
  - [ ] Đã tạo và kiểm tra cả `upgrade()` lẫn `downgrade()` nếu thay đổi `server/app/models/`.
  - [ ] Đã cập nhật `.env.example` nếu thay đổi biến môi trường.
  - [ ] Đã cập nhật `docs/openapi.json` nếu thay đổi endpoint hoặc schema.
  - [ ] Đã pass ESLint và Prettier nếu có thay đổi trong `client/`.
