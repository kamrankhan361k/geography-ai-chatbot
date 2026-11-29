"""Phase 4 - economy and infrastructure schema.

Revision ID: 0003
Revises: 0002
Create Date: 2026-09-25
"""

import sqlalchemy as sa
from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "economies",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("country_id", sa.Integer(), sa.ForeignKey("countries.id"), nullable=False),
        sa.Column("year", sa.Integer(), nullable=False),
        sa.Column("gdp_usd", sa.Float()),
        sa.Column("gdp_per_capita_usd", sa.Float()),
        sa.Column("gdp_ppp_usd", sa.Float()),
        sa.Column("gdp_ppp_per_capita", sa.Float()),
        sa.Column("gdp_growth_pct", sa.Float()),
        sa.Column("inflation_pct", sa.Float()),
        sa.Column("unemployment_pct", sa.Float()),
        sa.Column("services_pct", sa.Float()),
        sa.Column("industry_pct", sa.Float()),
        sa.Column("agriculture_pct", sa.Float()),
        sa.Column("main_industries", sa.JSON()),
        sa.Column("natural_resources", sa.JSON()),
        sa.Column("source_id", sa.Integer(), sa.ForeignKey("sources.id")),
        sa.Column("source_url", sa.String(500)),
        sa.Column("retrieved_at", sa.DateTime()),
        sa.Column("notes", sa.Text()),
        sa.UniqueConstraint("country_id", "year"),
    )
    op.create_index("ix_economies_country_id", "economies", ["country_id"])

    op.create_table(
        "currencies",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("country_id", sa.Integer(), sa.ForeignKey("countries.id"), nullable=False, unique=True),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("code", sa.String(10), nullable=False),
        sa.Column("symbol", sa.String(10)),
        sa.Column("central_bank", sa.String(200)),
        sa.Column("exchange_rate", sa.Float()),
        sa.Column("exchange_rate_date", sa.String(20)),
        sa.Column("historical_note", sa.String(400)),
        sa.Column("source_id", sa.Integer(), sa.ForeignKey("sources.id")),
        sa.Column("retrieved_at", sa.DateTime()),
        sa.Column("notes", sa.String(400)),
    )

    op.create_table(
        "trade_items",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("country_id", sa.Integer(), sa.ForeignKey("countries.id"), nullable=False),
        sa.Column("direction", sa.String(10), nullable=False),
        sa.Column("name", sa.String(150), nullable=False),
        sa.Column("category", sa.String(100)),
        sa.Column("value_usd", sa.Float()),
        sa.Column("share_pct", sa.Float()),
        sa.Column("year", sa.Integer()),
    )
    op.create_index("ix_trade_items_country_id", "trade_items", ["country_id"])

    op.create_table(
        "trade_partners",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("country_id", sa.Integer(), sa.ForeignKey("countries.id"), nullable=False),
        sa.Column("direction", sa.String(10), nullable=False),
        sa.Column("partner_name", sa.String(150), nullable=False),
        sa.Column("share_pct", sa.Float()),
        sa.Column("year", sa.Integer()),
        sa.Column("note", sa.String(300)),
    )
    op.create_index("ix_trade_partners_country_id", "trade_partners", ["country_id"])

    op.create_table(
        "airports",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("country_id", sa.Integer(), sa.ForeignKey("countries.id"), nullable=False),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("iata", sa.String(3)),
        sa.Column("icao", sa.String(4)),
        sa.Column("city", sa.String(120)),
        sa.Column("region", sa.String(120)),
        sa.Column("is_international", sa.Integer(), server_default="1"),
        sa.Column("note", sa.String(300)),
    )
    op.create_index("ix_airports_country_id", "airports", ["country_id"])

    op.create_table(
        "railways",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("country_id", sa.Integer(), sa.ForeignKey("countries.id"), nullable=False, unique=True),
        sa.Column("total_length_km", sa.Float()),
        sa.Column("high_speed_km", sa.Float()),
        sa.Column("main_systems", sa.JSON()),
        sa.Column("metro_systems", sa.JSON()),
        sa.Column("note", sa.Text()),
        sa.Column("source_id", sa.Integer(), sa.ForeignKey("sources.id")),
        sa.Column("reference_year", sa.Integer()),
    )

    op.create_table(
        "roads",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("country_id", sa.Integer(), sa.ForeignKey("countries.id"), nullable=False, unique=True),
        sa.Column("total_length_km", sa.Float()),
        sa.Column("highways_note", sa.String(400)),
        sa.Column("expressways_km", sa.Float()),
        sa.Column("note", sa.Text()),
        sa.Column("source_id", sa.Integer(), sa.ForeignKey("sources.id")),
        sa.Column("reference_year", sa.Integer()),
    )

    op.create_table(
        "ports",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("country_id", sa.Integer(), sa.ForeignKey("countries.id"), nullable=False),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("city", sa.String(120)),
        sa.Column("port_type", sa.String(60), server_default="seaport"),
        sa.Column("importance", sa.String(300)),
        sa.Column("note", sa.String(300)),
    )
    op.create_index("ix_ports_country_id", "ports", ["country_id"])

    op.create_table(
        "universities",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("country_id", sa.Integer(), sa.ForeignKey("countries.id"), nullable=False),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("city", sa.String(120)),
        sa.Column("public_private", sa.String(20), server_default="public"),
        sa.Column("founded", sa.Integer()),
        sa.Column("is_major", sa.Integer(), server_default="1"),
        sa.Column("note", sa.String(300)),
    )
    op.create_index("ix_universities_country_id", "universities", ["country_id"])

    op.create_table(
        "internet_stats",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("country_id", sa.Integer(), sa.ForeignKey("countries.id"), nullable=False),
        sa.Column("year", sa.Integer(), nullable=False),
        sa.Column("internet_penetration_pct", sa.Float()),
        sa.Column("mobile_penetration_pct", sa.Float()),
        sa.Column("internet_users", sa.Float()),
        sa.Column("mobile_subscriptions", sa.Float()),
        sa.Column("avg_download_speed_mbps", sa.Float()),
        sa.Column("note", sa.String(400)),
        sa.Column("source_id", sa.Integer(), sa.ForeignKey("sources.id")),
        sa.UniqueConstraint("country_id", "year"),
    )
    op.create_index("ix_internet_stats_country_id", "internet_stats", ["country_id"])


def downgrade() -> None:
    for table in ("internet_stats", "universities", "ports", "roads", "railways",
                  "airports", "trade_partners", "trade_items",
                  "currencies", "economies"):
        op.drop_table(table)
