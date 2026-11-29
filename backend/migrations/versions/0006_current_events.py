"""Phase 8 - current events schema (section 19).

Revision ID: 0006
Revises: 0005
Create Date: 2026-10-26
"""

import sqlalchemy as sa
from alembic import op

revision = "0006"
down_revision = "0005"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "current_events",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("country_id", sa.Integer(), sa.ForeignKey("countries.id"), nullable=False),
        sa.Column("title", sa.String(300), nullable=False),
        sa.Column("event_date", sa.String(20)),
        sa.Column("published_date", sa.String(20)),
        sa.Column("category", sa.String(60)),
        sa.Column("description", sa.Text()),
        sa.Column("source_name", sa.String(200), nullable=False),
        sa.Column("source_url", sa.String(500)),
        sa.Column("retrieved_date", sa.String(20), nullable=False),
        sa.Column("reliability", sa.String(60), server_default="established news organization"),
    )
    op.create_index("ix_current_events_country_id", "current_events", ["country_id"])
    op.create_index("ix_current_events_category", "current_events", ["category"])


def downgrade() -> None:
    op.drop_table("current_events")
