"""${message}

Revision ID: ${up_revision}
Revises: ${down_revision | comma,n}
Create Date: ${create_date}
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = ${repr(up_revision)}
down_revision: str | Sequence[str] | None = ${repr(down_revision)}
branch_labels: str | Sequence[str] | None = ${repr(branch_labels)}
depends_on: str | Sequence[str] | None = ${repr(depends_on)}


def upgrade() -> None:
    """Áp dụng thay đổi lược đồ cơ sở dữ liệu."""
    ${upgrades if upgrades else "pass"}


def downgrade() -> None:
    """Hoàn tác thay đổi lược đồ cơ sở dữ liệu."""
    ${downgrades if downgrades else "pass"}
