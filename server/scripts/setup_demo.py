"""Khởi tạo database local, chạy Alembic migration và nạp dữ liệu demo idempotent."""

import argparse
from datetime import date
from decimal import Decimal
from pathlib import Path

from alembic.config import Config
from sqlalchemy import create_engine, func, select, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from alembic import command
from app.core.config import get_settings
from app.core.security import hash_password, verify_password
from app.models import (
    Classroom,
    Enrollment,
    Grade,
    Rule,
    SchoolYear,
    Student,
    Subject,
    TeachingAssignment,
    User,
)

SERVER_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = SERVER_DIR.parent

DEMO_MANAGER_USER = "quanly"
DEMO_MANAGER_PASS = "QuanLy@2026"
DEMO_TEACHER_USER = "giaovien"
DEMO_TEACHER_PASS = "GiaoVien@2026"

DEMO_SUBJECTS = (
    "Toán",
    "Lý",
    "Hóa",
    "Sinh",
    "Sử",
    "Địa",
    "Văn",
    "Đạo Đức",
    "Thể Dục",
)

DEMO_STUDENTS = (
    ("Nguyễn Minh Anh", "Nữ", date(2011, 2, 14), "128 Nguyễn Trãi, Q.5, TP.HCM"),
    ("Trần Hoàng Bảo", "Nam", date(2011, 4, 22), "45 Lê Lợi, Q.1, TP.HCM"),
    ("Lê Ngọc Châu", "Nữ", date(2011, 6, 10), "210 Võ Văn Tần, Q.3, TP.HCM"),
    ("Phạm Gia Huy", "Nam", date(2011, 8, 5), "74 Lý Thường Kiệt, Q.10, TP.HCM"),
    ("Võ Khánh Linh", "Nữ", date(2011, 1, 19), "33 Phan Đăng Lưu, Bình Thạnh, TP.HCM"),
    (
        "Đặng Tuấn Kiệt",
        "Nam",
        date(2011, 3, 27),
        "156 Hoàng Văn Thụ, Phú Nhuận, TP.HCM",
    ),
    ("Bùi Thanh Mai", "Nữ", date(2011, 5, 12), "92 Cộng Hòa, Tân Bình, TP.HCM"),
    ("Đỗ Minh Quân", "Nam", date(2011, 7, 30), "18 Nguyễn Thị Thập, Q.7, TP.HCM"),
    ("Hồ Phương Thảo", "Nữ", date(2011, 2, 28), "64 Quang Trung, Gò Vấp, TP.HCM"),
    ("Ngô Đức Thành", "Nam", date(2011, 4, 15), "205 Võ Văn Ngân, TP. Thủ Đức, TP.HCM"),
    ("Dương Hà Vy", "Nữ", date(2011, 6, 21), "89 Lũy Bán Bích, Tân Phú, TP.HCM"),
    ("Lý Quốc Việt", "Nam", date(2010, 11, 8), "41 Kinh Dương Vương, Bình Tân, TP.HCM"),
    ("Huỳnh Bảo Ngọc", "Nữ", date(2011, 1, 25), "112 Pasteur, Q.1, TP.HCM"),
    ("Phan Anh Khoa", "Nam", date(2011, 3, 14), "57 Sư Vạn Hạnh, Q.10, TP.HCM"),
    (
        "Vũ Thảo Nhi",
        "Nữ",
        date(2011, 5, 29),
        "190 Xô Viết Nghệ Tĩnh, Bình Thạnh, TP.HCM",
    ),
    ("Trương Minh Khang", "Nam", date(2010, 12, 3), "28 An Dương Vương, Q.5, TP.HCM"),
    ("Nguyễn Ngọc Hân", "Nữ", date(2010, 2, 11), "77 Hai Bà Trưng, Q.1, TP.HCM"),
    ("Lê Quang Vinh", "Nam", date(2010, 4, 6), "143 Cách Mạng Tháng 8, Q.3, TP.HCM"),
    (
        "Trần Thùy Dương",
        "Nữ",
        date(2010, 6, 18),
        "52 Nguyễn Văn Trỗi, Phú Nhuận, TP.HCM",
    ),
    (
        "Phạm Nhật Minh",
        "Nam",
        date(2010, 8, 24),
        "309 Lê Văn Việt, TP. Thủ Đức, TP.HCM",
    ),
    ("Đinh Gia Hân", "Nữ", date(2010, 1, 30), "19 Trường Chinh, Tân Bình, TP.HCM"),
    ("Mai Trọng Nghĩa", "Nam", date(2010, 3, 17), "84 Nguyễn Hữu Thọ, Q.7, TP.HCM"),
    ("Tô Minh Thư", "Nữ", date(2010, 5, 9), "167 Phan Văn Trị, Gò Vấp, TP.HCM"),
    ("Bạch Hoàng Long", "Nam", date(2010, 7, 21), "48 Hậu Giang, Q.6, TP.HCM"),
    ("Cao Mỹ Duyên", "Nữ", date(2010, 2, 5), "235 Tân Hương, Tân Phú, TP.HCM"),
    ("Lâm Thiên Ân", "Nam", date(2010, 4, 28), "91 Hùng Vương, Q.5, TP.HCM"),
    ("Châu Tường Vy", "Nữ", date(2010, 6, 14), "118 Nguyễn Oanh, Gò Vấp, TP.HCM"),
    ("Đoàn Hải Đăng", "Nam", date(2009, 10, 19), "66 Tên Lửa, Bình Tân, TP.HCM"),
    (
        "Nguyễn Quỳnh Như",
        "Nữ",
        date(2009, 1, 16),
        "134 Điện Biên Phủ, Bình Thạnh, TP.HCM",
    ),
    ("Trần Gia Bảo", "Nam", date(2009, 3, 23), "72 Nguyễn Đình Chiểu, Q.3, TP.HCM"),
    ("Lê Cát Tường", "Nữ", date(2009, 5, 7), "49 Lê Văn Sỹ, Phú Nhuận, TP.HCM"),
    ("Võ Thành Đạt", "Nam", date(2008, 6, 12), "180 Đỗ Xuân Hợp, TP. Thủ Đức, TP.HCM"),
    ("Phạm Khánh Vy", "Nữ", date(2009, 2, 20), "95 Nguyễn Thị Minh Khai, Q.1, TP.HCM"),
    ("Đặng Hữu Phước", "Nam", date(2009, 4, 11), "61 Ba Tháng Hai, Q.10, TP.HCM"),
    ("Hồ Ngọc Diệp", "Nữ", date(2009, 7, 15), "248 Âu Cơ, Tân Bình, TP.HCM"),
    ("Ngô Tấn Phát", "Nam", date(2008, 8, 26), "37 Huỳnh Tấn Phát, Q.7, TP.HCM"),
)


def create_database(url: str) -> None:
    """Chỉ tạo database khi chưa tồn tại, không xóa dữ liệu đang có."""
    parsed = make_url(url)
    admin = create_engine(parsed.set(database="postgres"), isolation_level="AUTOCOMMIT")
    try:
        with admin.connect() as connection:
            exists = connection.exec_driver_sql(
                "SELECT 1 FROM pg_database WHERE datname = %s", (parsed.database,)
            ).scalar()
            if not exists and parsed.database:
                quoted = admin.dialect.identifier_preparer.quote(parsed.database)
                connection.exec_driver_sql(f"CREATE DATABASE {quoted}")
    finally:
        admin.dispose()


def _write_accounts_file(
    manager_password: str,
    teacher_password: str,
    base_dir: Path | None = None,
) -> None:
    """Ghi tài khoản thử nghiệm vào thư mục .local/ đã bị bỏ qua bởi Git."""
    root = base_dir if base_dir is not None else PROJECT_ROOT
    accounts_path = root / ".local" / "demo-accounts.txt"
    accounts_path.parent.mkdir(parents=True, exist_ok=True)
    content = (
        "Dữ liệu giả lập, chỉ sử dụng local.\n"
        f"{DEMO_MANAGER_USER}: {manager_password}\n"
        f"{DEMO_TEACHER_USER}: {teacher_password}\n"
    )
    if not accounts_path.exists() or accounts_path.read_text("utf-8") != content:
        accounts_path.write_text(content, encoding="utf-8")


def _is_current_demo(
    database: Session, manager_password: str, teacher_password: str
) -> bool:
    """Kiểm tra database đã có đủ bộ dữ liệu demo chuẩn chưa."""
    if not database.scalar(select(Rule.id)):
        return False
    student_count = database.scalar(select(func.count()).select_from(Student)) or 0
    class_count = database.scalar(select(func.count()).select_from(Classroom)) or 0
    subject_count = database.scalar(select(func.count()).select_from(Subject)) or 0
    if student_count < 36 or class_count < 9 or subject_count < 9:
        return False
    manager = database.scalar(select(User).where(User.username == DEMO_MANAGER_USER))
    teacher = database.scalar(select(User).where(User.username == DEMO_TEACHER_USER))
    if manager is None or teacher is None:
        return False
    if not verify_password(manager_password, manager.password_hash):
        return False
    if not verify_password(teacher_password, teacher.password_hash):
        return False
    assign_count = (
        database.scalar(
            select(func.count())
            .select_from(TeachingAssignment)
            .where(TeachingAssignment.user_id == teacher.id)
        )
        or 0
    )
    return assign_count >= 2


def _clear_tables(database: Session) -> None:
    """Dọn sạch dữ liệu bảng hiện có trước khi nạp lại bộ demo sạch."""
    database.execute(
        text(
            "TRUNCATE grades, audit_logs, teaching_assignments, enrollments, "
            "classrooms, students, subjects, users, rules, school_years "
            "RESTART IDENTITY CASCADE"
        )
    )
    database.flush()


def _score_pair(
    class_idx: int, pos: int, subject_idx: int, semester: int
) -> tuple[Decimal, Decimal]:
    """Sinh cặp điểm 15 phút và 1 tiết đa dạng mức độ."""
    if pos == 0:
        base = Decimal("8.5") + Decimal(str(((class_idx + subject_idx) % 3) * 0.25))
        delta = Decimal("0.5")
    elif pos == 1:
        base = Decimal("7.0") + Decimal(str(((class_idx + subject_idx) % 4) * 0.25))
        delta = Decimal("0.5")
    elif pos == 2:
        if class_idx in {2, 6}:
            base = Decimal("4.0") + Decimal(str((subject_idx % 3) * 0.25))
            if semester == 2 and class_idx == 2 and subject_idx >= 2:
                base += Decimal("1.25")
            elif semester == 2 and subject_idx >= 5:
                base += Decimal("1.0")
            delta = Decimal("0.25")
        else:
            base = Decimal("5.5") + Decimal(str(((class_idx + subject_idx) % 4) * 0.25))
            delta = Decimal("0.5")
    else:
        if class_idx in {1, 4, 7}:
            base = Decimal("5.25") + Decimal(str(((subject_idx + semester) % 3) * 0.5))
            if class_idx == 7 and subject_idx == 2 and semester == 1:
                base = Decimal("4.25")
            delta = Decimal("0.5")
        else:
            base = Decimal("3.5") + Decimal(str((subject_idx % 4) * 0.25))
            if semester == 2 and subject_idx in {7, 8}:
                base += Decimal("1.25")
            delta = Decimal("0.5")
    if semester == 2 and pos in {0, 1}:
        base = min(Decimal("9.5"), base + Decimal("0.25"))
    short = min(Decimal("10.0"), max(Decimal("0.0"), base))
    long_score = min(Decimal("10.0"), max(Decimal("0.0"), base + delta))
    return short, long_score


def seed(
    database: Session,
    *,
    reset: bool = False,
    base_dir: Path | None = None,
) -> None:
    """Nạp 1 năm học, 9 lớp, 9 môn, 36 học sinh, 648 điểm và 2 tài khoản demo."""
    if not reset and _is_current_demo(database, DEMO_MANAGER_PASS, DEMO_TEACHER_PASS):
        _write_accounts_file(DEMO_MANAGER_PASS, DEMO_TEACHER_PASS, base_dir=base_dir)
        return

    _clear_tables(database)
    database.add(Rule(id=1))
    year = SchoolYear(name="2026-2027", admission_date=date(2026, 9, 1))
    database.add(year)
    database.flush()

    users = [
        User.provision(
            DEMO_MANAGER_USER,
            "Ban quản lý nhà trường",
            "manager",
            hash_password(DEMO_MANAGER_PASS),
        ),
        User.provision(
            DEMO_TEACHER_USER,
            "Giáo viên Nguyễn Minh An",
            "teacher",
            hash_password(DEMO_TEACHER_PASS),
        ),
    ]
    database.add_all(users)
    classrooms = [
        Classroom(school_year_id=year.id, name=f"{level}A{idx}", level=level)
        for level, count in ((10, 4), (11, 3), (12, 2))
        for idx in range(1, count + 1)
    ]
    subjects = [Subject(name=name) for name in DEMO_SUBJECTS]
    database.add_all(classrooms + subjects)
    database.flush()

    for classroom in classrooms[:2]:
        database.add(
            TeachingAssignment(
                user_id=users[1].id,
                classroom_id=classroom.id,
                subject_id=subjects[0].id,
            )
        )

    for idx, (name, gender, birth_date, address) in enumerate(DEMO_STUDENTS):
        code = f"HS{idx + 1:04d}"
        student = Student(
            code=code,
            name=name,
            gender=gender,
            birth_date=birth_date,
            address=address,
            email=f"{code.lower()}@truongthpt.edu.vn",
        )
        database.add(student)
        database.flush()
        class_idx = idx // 4
        pos = idx % 4
        enrollment = Enrollment(
            student_id=student.id,
            school_year_id=year.id,
            classroom_id=classrooms[class_idx].id,
        )
        database.add(enrollment)
        database.flush()
        for subject_idx, subject in enumerate(subjects):
            for semester in (1, 2):
                grade = Grade(
                    enrollment_id=enrollment.id,
                    subject_id=subject.id,
                    semester=semester,
                )
                short, long_score = _score_pair(class_idx, pos, subject_idx, semester)
                grade.replace_scores(short, long_score)
                database.add(grade)

    database.commit()
    _write_accounts_file(DEMO_MANAGER_PASS, DEMO_TEACHER_PASS, base_dir=base_dir)


def main() -> None:
    """Chạy migration và nạp dữ liệu mẫu (bị chặn trên môi trường production)."""
    settings = get_settings()
    if settings.app_env.lower() == "production":
        raise RuntimeError(
            "Không được phép chạy setup_demo trên môi trường production."
        )

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Làm sạch và nạp lại toàn bộ dữ liệu demo.",
    )
    args = parser.parse_args()

    for url in (settings.database_url, settings.test_database_url):
        if url:
            create_database(url)

    alembic_cfg = Config(str(SERVER_DIR / "alembic.ini"))
    alembic_cfg.set_main_option("script_location", str(SERVER_DIR / "alembic"))
    alembic_cfg.set_main_option("sqlalchemy.url", settings.database_url)
    command.upgrade(alembic_cfg, "head")

    db_engine = create_engine(settings.database_url, pool_pre_ping=True)
    try:
        with Session(db_engine) as database:
            seed(database, reset=args.reset)
    finally:
        db_engine.dispose()

    print(
        "Đã chuẩn bị database và dữ liệu demo (36 học sinh, 9 lớp, 9 môn); "
        "tài khoản nằm tại .local/demo-accounts.txt"
    )


if __name__ == "__main__":
    main()
