"""promo: флажок «только для спонсоров» (участники спонсорского чата BTF)

Revision ID: e3f4a5b6c7d8
Revises: d7e3a9b1c5f2
Create Date: 2026-12-10
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "e3f4a5b6c7d8"
down_revision: Union[str, None] = "d7e3a9b1c5f2"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("promo_codes", sa.Column("sponsor_only", sa.Boolean(), nullable=False, server_default="false"))


def downgrade() -> None:
    op.drop_column("promo_codes", "sponsor_only")
