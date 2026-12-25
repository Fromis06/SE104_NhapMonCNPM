"""Pydantic schema cho nghiệp vụ xếp lớp / chuyển lớp (UC02)."""

from pydantic import Field

from app.schemas.common import InputBase, ResponseBase


class EnrollmentCreate(InputBase):
    """Dữ liệu xếp hoặc chuyển học sinh vào một lớp học cụ thể."""

    student_id: int = Field(ge=1)
    classroom_id: int = Field(ge=1)


class EnrollmentResponse(ResponseBase):
    """Kết quả sau khi xếp hoặc chuyển lớp thành công."""

    id: int
    student_id: int
    school_year_id: int
    classroom_id: int
    message: str
