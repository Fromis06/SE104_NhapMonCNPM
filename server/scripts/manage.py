"""CLI quản trị cục bộ: cấp tài khoản, phân công giảng dạy và thêm năm học."""

import argparse
from datetime import date
from getpass import getpass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.db.session import get_engine
from app.models import Classroom, SchoolYear, Subject, TeachingAssignment, User


def main() -> None:
    """Thực thi thao tác quản trị chủ động; không in hoặc ghi log mật khẩu."""
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    account = commands.add_parser("user", help="Cấp tài khoản mới")
    account.add_argument("username")
    account.add_argument("name")
    account.add_argument("role", choices=["manager", "teacher"])

    assignment = commands.add_parser(
        "assign", help="Phân công lớp và môn cho giáo viên"
    )
    assignment.add_argument("username")
    assignment.add_argument("classroom_id", type=int)
    assignment.add_argument("subject_id", type=int)

    year = commands.add_parser("year", help="Thêm năm học mới")
    year.add_argument("name")
    year.add_argument("admission_date", type=date.fromisoformat)

    args = parser.parse_args()
    with Session(get_engine()) as db:
        if args.command == "user":
            password = getpass("Mật khẩu mới (8–72 byte): ")
            hashed = hash_password(password)
            db.add(User.provision(args.username, args.name, args.role, hashed))
        elif args.command == "assign":
            user = db.scalar(select(User).where(User.username == args.username))
            if user is None or user.role != "teacher":
                raise ValueError("Cần tài khoản giáo viên hợp lệ.")
            if (
                db.get(Classroom, args.classroom_id) is None
                or db.get(Subject, args.subject_id) is None
            ):
                raise ValueError("Lớp hoặc môn học không tồn tại.")
            db.add(
                TeachingAssignment(
                    user_id=user.id,
                    classroom_id=args.classroom_id,
                    subject_id=args.subject_id,
                )
            )
        else:
            db.add(SchoolYear(name=args.name, admission_date=args.admission_date))
        db.commit()
    print("Đã hoàn tất thao tác quản trị.")


if __name__ == "__main__":
    main()
