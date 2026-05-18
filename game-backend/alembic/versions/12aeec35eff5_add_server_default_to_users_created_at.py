"""add server default to users.created_at

Revision ID: 12aeec35eff5
Revises: c8f29f2bd6ab
Create Date: 2026-05-16 22:54:03.931365

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '12aeec35eff5'
down_revision: Union[str, Sequence[str], None] = 'c8f29f2bd6ab'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.alter_column(
        "users",
        "created_at",
        server_default=sa.func.now(),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.alter_column(
        "users",
        "created_at",
        server_default=None,
    )
