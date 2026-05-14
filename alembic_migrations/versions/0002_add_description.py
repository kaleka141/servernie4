"""add description to products

Revision ID: 0002_add_description
Revises: 0001_create_products
Create Date: 2025-05-01 11:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "0002_add_description"
down_revision: Union[str, None] = "0001_create_products"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # SQLite не поддерживает NOT NULL без DEFAULT при ALTER TABLE,
    # поэтому сначала добавляем с дефолтом, затем обновляем существующие строки.
    with op.batch_alter_table("products") as batch_op:
        batch_op.add_column(
            sa.Column("description", sa.String(), nullable=False, server_default="")
        )


def downgrade() -> None:
    with op.batch_alter_table("products") as batch_op:
        batch_op.drop_column("description")
