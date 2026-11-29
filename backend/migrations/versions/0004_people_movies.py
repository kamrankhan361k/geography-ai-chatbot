"""Phase 5 - famous people and movies schema.

Revision ID: 0004
Revises: 0003
Create Date: 2026-09-26
"""

import sqlalchemy as sa
from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "people",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("country_id", sa.Integer(), sa.ForeignKey("countries.id"), nullable=False),
        sa.Column("name", sa.String(150), nullable=False),
        sa.Column("profession", sa.String(150)),
        sa.Column("category", sa.String(60), nullable=False),
        sa.Column("birth_date", sa.String(30)),
        sa.Column("death_date", sa.String(30)),
        sa.Column("short_bio", sa.Text()),
        sa.Column("achievements", sa.Text()),
        sa.Column("known_for", sa.String(300)),
        sa.Column("photo_url", sa.String(500)),
        sa.Column("source_id", sa.Integer(), sa.ForeignKey("sources.id")),
        sa.Column("retrieved_at", sa.DateTime(), server_default=sa.func.now()),
    )
    op.create_index("ix_people_country_id", "people", ["country_id"])
    op.create_index("ix_people_category", "people", ["category"])

    op.create_table(
        "movies",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("country_id", sa.Integer(), sa.ForeignKey("countries.id"), nullable=False),
        sa.Column("title", sa.String(250), nullable=False),
        sa.Column("release_year", sa.Integer()),
        sa.Column("genre", sa.String(120)),
        sa.Column("director", sa.String(150)),
        sa.Column("actors", sa.JSON()),
        sa.Column("description", sa.Text()),
        sa.Column("awards", sa.JSON()),
        sa.Column("rating", sa.String(20)),
        sa.Column("source_id", sa.Integer(), sa.ForeignKey("sources.id")),
    )
    op.create_index("ix_movies_country_id", "movies", ["country_id"])
    op.create_index("ix_movies_release_year", "movies", ["release_year"])

    op.create_table(
        "tv_shows",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("country_id", sa.Integer(), sa.ForeignKey("countries.id"), nullable=False),
        sa.Column("title", sa.String(250), nullable=False),
        sa.Column("years", sa.String(30)),
        sa.Column("genre", sa.String(120)),
        sa.Column("description", sa.Text()),
        sa.Column("source_id", sa.Integer(), sa.ForeignKey("sources.id")),
    )
    op.create_index("ix_tv_shows_country_id", "tv_shows", ["country_id"])

    op.create_table(
        "film_industries",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("country_id", sa.Integer(), sa.ForeignKey("countries.id"), nullable=False, unique=True),
        sa.Column("name", sa.String(150), nullable=False),
        sa.Column("hub_city", sa.String(120)),
        sa.Column("description", sa.Text()),
        sa.Column("source_id", sa.Integer(), sa.ForeignKey("sources.id")),
    )


def downgrade() -> None:
    for table in ("film_industries", "tv_shows", "movies", "people"):
        op.drop_table(table)
