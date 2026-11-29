"""Phase 3 - history and culture schema.

Revision ID: 0002
Revises: 0001
Create Date: 2026-09-25
"""

import sqlalchemy as sa
from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "independence",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("country_id", sa.Integer(), sa.ForeignKey("countries.id"), nullable=False, unique=True),
        sa.Column("independence_year", sa.Integer()),
        sa.Column("independence_date", sa.String(30)),
        sa.Column("independence_from", sa.String(200)),
        sa.Column("national_day", sa.String(120)),
        sa.Column("national_day_date", sa.String(30)),
        sa.Column("colonial_history", sa.Text()),
        sa.Column("notes", sa.String(400)),
        sa.Column("source_id", sa.Integer(), sa.ForeignKey("sources.id")),
        sa.Column("reference_year", sa.Integer()),
        sa.Column("retrieved_at", sa.DateTime()),
    )

    op.create_table(
        "historical_periods",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("country_id", sa.Integer(), sa.ForeignKey("countries.id"), nullable=False),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("start_year", sa.Integer()),
        sa.Column("end_year", sa.Integer()),
        sa.Column("description", sa.Text()),
        sa.Column("source_id", sa.Integer(), sa.ForeignKey("sources.id")),
    )
    op.create_index("ix_historical_periods_country_id", "historical_periods", ["country_id"])

    op.create_table(
        "historical_events",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("country_id", sa.Integer(), sa.ForeignKey("countries.id"), nullable=False),
        sa.Column("sort_year", sa.Integer()),
        sa.Column("year_label", sa.String(40), nullable=False),
        sa.Column("event_date", sa.String(40)),
        sa.Column("title", sa.String(250), nullable=False),
        sa.Column("description", sa.Text()),
        sa.Column("category", sa.String(60), server_default="political"),
        sa.Column("source_id", sa.Integer(), sa.ForeignKey("sources.id")),
    )
    op.create_index("ix_historical_events_country_id", "historical_events", ["country_id"])
    op.create_index("ix_historical_events_sort_year", "historical_events", ["sort_year"])

    op.create_table(
        "foods",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("country_id", sa.Integer(), sa.ForeignKey("countries.id"), nullable=False),
        sa.Column("name", sa.String(150), nullable=False),
        sa.Column("description", sa.Text()),
        sa.Column("category", sa.String(60), server_default="traditional"),
        sa.Column("region", sa.String(120)),
        sa.Column("popularity", sa.Integer()),
        sa.Column("source_id", sa.Integer(), sa.ForeignKey("sources.id")),
        sa.Column("source_url", sa.String(500)),
    )
    op.create_index("ix_foods_country_id", "foods", ["country_id"])

    op.create_table(
        "festivals",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("country_id", sa.Integer(), sa.ForeignKey("countries.id"), nullable=False),
        sa.Column("name", sa.String(150), nullable=False),
        sa.Column("festival_type", sa.String(60), server_default="cultural"),
        sa.Column("date_or_season", sa.String(80)),
        sa.Column("description", sa.Text()),
        sa.Column("source_id", sa.Integer(), sa.ForeignKey("sources.id")),
    )
    op.create_index("ix_festivals_country_id", "festivals", ["country_id"])

    op.create_table(
        "traditions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("country_id", sa.Integer(), sa.ForeignKey("countries.id"), nullable=False),
        sa.Column("name", sa.String(150), nullable=False),
        sa.Column("category", sa.String(60), server_default="custom"),
        sa.Column("description", sa.Text()),
        sa.Column("source_id", sa.Integer(), sa.ForeignKey("sources.id")),
    )
    op.create_index("ix_traditions_country_id", "traditions", ["country_id"])

    op.create_table(
        "landmarks",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("country_id", sa.Integer(), sa.ForeignKey("countries.id"), nullable=False),
        sa.Column("name", sa.String(150), nullable=False),
        sa.Column("landmark_type", sa.String(60), server_default="historical"),
        sa.Column("location", sa.String(150)),
        sa.Column("description", sa.Text()),
        sa.Column("unesco", sa.Integer(), server_default="0"),
        sa.Column("year_built", sa.String(40)),
        sa.Column("source_id", sa.Integer(), sa.ForeignKey("sources.id")),
    )
    op.create_index("ix_landmarks_country_id", "landmarks", ["country_id"])


def downgrade() -> None:
    for table in ("landmarks", "traditions", "festivals", "foods",
                  "historical_events", "historical_periods", "independence"):
        op.drop_table(table)
