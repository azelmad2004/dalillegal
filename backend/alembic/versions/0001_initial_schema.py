"""Initial Dalil Legal schema.

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-12-02
"""
from alembic import op
import sqlalchemy as sa

revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector;")
    # Tables are managed by SQLAlchemy metadata; run Base.metadata.create_all or alembic autogenerate.


def downgrade() -> None:
    pass
