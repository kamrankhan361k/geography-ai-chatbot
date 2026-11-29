"""Phase 2 - country database schema.

Revision ID: 0001
Revises:
Create Date: 2026-09-14
"""

import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "sources",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False, unique=True),
        sa.Column("url", sa.String(500)),
        sa.Column("tier", sa.String(50), nullable=False, server_default="reference dataset"),
        sa.Column("notes", sa.String(500)),
    )
    op.create_table(
        "countries",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(100), nullable=False, unique=True),
        sa.Column("official_name", sa.String(200)),
        sa.Column("iso_alpha2", sa.String(2), unique=True),
        sa.Column("iso_alpha3", sa.String(3), unique=True),
        sa.Column("numeric_code", sa.String(3)),
        sa.Column("capital", sa.String(100)),
        sa.Column("continent", sa.String(50)),
        sa.Column("region", sa.String(100)),
        sa.Column("subregion", sa.String(100)),
        sa.Column("latitude", sa.Float()),
        sa.Column("longitude", sa.Float()),
        sa.Column("timezones", sa.JSON()),
        sa.Column("internet_domain", sa.String(10)),
        sa.Column("calling_code", sa.String(10)),
        sa.Column("flag_url", sa.String(500)),
        sa.Column("area_km2", sa.Float()),
        sa.Column("land_area_km2", sa.Float()),
        sa.Column("water_area_km2", sa.Float()),
        sa.Column("coastline_km", sa.Float()),
        sa.Column("highest_elevation_m", sa.Float()),
        sa.Column("lowest_elevation_m", sa.Float()),
        sa.Column("landlocked", sa.Boolean(), server_default="0"),
        sa.Column("equator_crossed", sa.Boolean(), server_default="0"),
        sa.Column("geo_source_id", sa.Integer(), sa.ForeignKey("sources.id")),
        sa.Column("geo_reference_year", sa.Integer()),
        sa.Column("geo_retrieved_at", sa.DateTime()),
        sa.Column("created_at", sa.DateTime()),
        sa.Column("updated_at", sa.DateTime()),
    )
    op.create_index("ix_countries_name", "countries", ["name"])
    op.create_index("ix_countries_iso_alpha2", "countries", ["iso_alpha2"])
    op.create_index("ix_countries_iso_alpha3", "countries", ["iso_alpha3"])
    op.create_index("ix_countries_capital", "countries", ["capital"])
    op.create_index("ix_countries_region", "countries", ["region"])
    op.create_index("ix_countries_continent", "countries", ["continent"])

    op.create_table(
        "country_borders",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("country_id", sa.Integer(), sa.ForeignKey("countries.id"), nullable=False),
        sa.Column("neighbor_id", sa.Integer(), sa.ForeignKey("countries.id"), nullable=False),
        sa.Column("border_length_km", sa.Float()),
        sa.Column("note", sa.String(300)),
        sa.UniqueConstraint("country_id", "neighbor_id"),
    )
    op.create_index("ix_country_borders_country_id", "country_borders", ["country_id"])

    op.create_table(
        "country_regions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("country_id", sa.Integer(), sa.ForeignKey("countries.id"), nullable=False),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("region_type", sa.String(50), nullable=False, server_default="province"),
        sa.Column("capital", sa.String(120)),
    )
    op.create_index("ix_country_regions_country_id", "country_regions", ["country_id"])

    op.create_table(
        "country_mountains",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("country_id", sa.Integer(), sa.ForeignKey("countries.id"), nullable=False),
        sa.Column("name", sa.String(150), nullable=False),
        sa.Column("elevation_m", sa.Float()),
        sa.Column("mountain_range", sa.String(150)),
        sa.Column("is_highest", sa.Boolean(), server_default="0"),
    )
    op.create_index("ix_country_mountains_country_id", "country_mountains", ["country_id"])

    op.create_table(
        "country_rivers",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("country_id", sa.Integer(), sa.ForeignKey("countries.id"), nullable=False),
        sa.Column("name", sa.String(150), nullable=False),
        sa.Column("length_km", sa.Float()),
        sa.Column("note", sa.String(300)),
    )
    op.create_index("ix_country_rivers_country_id", "country_rivers", ["country_id"])

    op.create_table(
        "country_lakes",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("country_id", sa.Integer(), sa.ForeignKey("countries.id"), nullable=False),
        sa.Column("name", sa.String(150), nullable=False),
        sa.Column("area_km2", sa.Float()),
        sa.Column("note", sa.String(300)),
    )
    op.create_index("ix_country_lakes_country_id", "country_lakes", ["country_id"])

    op.create_table(
        "populations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("country_id", sa.Integer(), sa.ForeignKey("countries.id"), nullable=False),
        sa.Column("year", sa.Integer(), nullable=False),
        sa.Column("total", sa.Float(), nullable=False),
        sa.Column("density", sa.Float()),
        sa.Column("growth_rate", sa.Float()),
        sa.Column("birth_rate", sa.Float()),
        sa.Column("death_rate", sa.Float()),
        sa.Column("fertility_rate", sa.Float()),
        sa.Column("median_age", sa.Float()),
        sa.Column("life_expectancy", sa.Float()),
        sa.Column("male_life_expectancy", sa.Float()),
        sa.Column("female_life_expectancy", sa.Float()),
        sa.Column("urban_pct", sa.Float()),
        sa.Column("rural_pct", sa.Float()),
        sa.Column("literacy_rate", sa.Float()),
        sa.Column("male_literacy", sa.Float()),
        sa.Column("female_literacy", sa.Float()),
        sa.Column("largest_city", sa.String(120)),
        sa.Column("source_id", sa.Integer(), sa.ForeignKey("sources.id")),
        sa.Column("source_url", sa.String(500)),
        sa.Column("retrieved_at", sa.DateTime()),
        sa.UniqueConstraint("country_id", "year"),
    )
    op.create_index("ix_populations_country_id", "populations", ["country_id"])

    op.create_table(
        "cities",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("country_id", sa.Integer(), sa.ForeignKey("countries.id"), nullable=False),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("population", sa.Float()),
        sa.Column("year", sa.Integer()),
        sa.Column("is_largest", sa.Integer(), server_default="0"),
    )
    op.create_index("ix_cities_country_id", "cities", ["country_id"])

    op.create_table(
        "languages",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(100), nullable=False, unique=True),
    )
    op.create_table(
        "country_languages",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("country_id", sa.Integer(), sa.ForeignKey("countries.id"), nullable=False),
        sa.Column("language_id", sa.Integer(), sa.ForeignKey("languages.id"), nullable=False),
        sa.Column("category", sa.String(50), nullable=False, server_default="other"),
        sa.Column("percent_speakers", sa.Float()),
    )
    op.create_index("ix_country_languages_country_id", "country_languages", ["country_id"])

    op.create_table(
        "climates",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("country_id", sa.Integer(), sa.ForeignKey("countries.id"), nullable=False, unique=True),
        sa.Column("classification", sa.String(100)),
        sa.Column("avg_annual_temp_c", sa.Float()),
        sa.Column("avg_summer_temp_c", sa.Float()),
        sa.Column("avg_winter_temp_c", sa.Float()),
        sa.Column("avg_annual_rainfall_mm", sa.Float()),
        sa.Column("rainy_season", sa.String(150)),
        sa.Column("dry_season", sa.String(150)),
        sa.Column("hottest_region", sa.String(150)),
        sa.Column("coldest_region", sa.String(150)),
        sa.Column("wettest_region", sa.String(150)),
        sa.Column("driest_region", sa.String(150)),
        sa.Column("snowfall", sa.String(300)),
        sa.Column("natural_hazards", sa.JSON()),
        sa.Column("source_id", sa.Integer(), sa.ForeignKey("sources.id")),
        sa.Column("reference_year", sa.Integer()),
        sa.Column("retrieved_at", sa.DateTime()),
        sa.Column("notes", sa.String(300)),
    )

    op.create_table(
        "data_updates",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("table_name", sa.String(100), nullable=False),
        sa.Column("record_id", sa.Integer(), nullable=False),
        sa.Column("action", sa.String(50), nullable=False, server_default="upsert"),
        sa.Column("note", sa.String(500)),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now()),
    )


def downgrade() -> None:
    for table in (
        "data_updates", "climates", "country_languages", "languages", "cities",
        "populations", "country_lakes", "country_rivers", "country_mountains",
        "country_regions", "country_borders", "countries", "sources",
    ):
        op.drop_table(table)
