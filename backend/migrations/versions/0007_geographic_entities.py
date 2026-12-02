"""Phase 11 - shared geographic entity foundation.

Revision ID: 0007
Revises: 0006
"""

import sqlalchemy as sa
from alembic import op

revision = "0007"
down_revision = "0006"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "geographic_entities",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("normalized_name", sa.String(250), nullable=False),
        sa.Column("entity_type", sa.String(40), nullable=False),
        sa.Column("description", sa.Text()),
        sa.Column("latitude", sa.Float()),
        sa.Column("longitude", sa.Float()),
        sa.Column("metadata", sa.JSON(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.CheckConstraint(
            "latitude IS NULL OR (latitude >= -90 AND latitude <= 90)",
            name="ck_geographic_entities_latitude",
        ),
        sa.CheckConstraint(
            "longitude IS NULL OR (longitude >= -180 AND longitude <= 180)",
            name="ck_geographic_entities_longitude",
        ),
        sa.CheckConstraint(
            "(latitude IS NULL) = (longitude IS NULL)",
            name="ck_geographic_entities_coordinate_pair",
        ),
    )
    op.create_index(
        "ix_geographic_entities_normalized_name",
        "geographic_entities",
        ["normalized_name"],
    )
    op.create_index(
        "ix_geographic_entities_entity_type",
        "geographic_entities",
        ["entity_type"],
    )
    op.create_index(
        "ix_geographic_entities_type_normalized_name",
        "geographic_entities",
        ["entity_type", "normalized_name"],
    )

    op.create_table(
        "geographic_entity_names",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "entity_id",
            sa.Integer(),
            sa.ForeignKey("geographic_entities.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("normalized_name", sa.String(250), nullable=False),
        sa.Column("language_code", sa.String(35)),
        sa.Column("name_type", sa.String(30), nullable=False),
        sa.Column("is_preferred", sa.Boolean(), nullable=False),
        sa.Column("source", sa.String(255)),
        sa.UniqueConstraint(
            "entity_id",
            "normalized_name",
            "language_code",
            "name_type",
            name="uq_geographic_entity_names_identity",
        ),
    )
    op.create_index(
        "ix_geographic_entity_names_entity_id",
        "geographic_entity_names",
        ["entity_id"],
    )
    op.create_index(
        "ix_geographic_entity_names_normalized_name",
        "geographic_entity_names",
        ["normalized_name"],
    )

    op.create_table(
        "geographic_entity_external_identifiers",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "entity_id",
            sa.Integer(),
            sa.ForeignKey("geographic_entities.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("authority", sa.String(60), nullable=False),
        sa.Column("identifier", sa.String(150), nullable=False),
        sa.Column("uri", sa.String(500)),
        sa.UniqueConstraint(
            "authority",
            "identifier",
            name="uq_geographic_entity_external_identifier",
        ),
    )
    op.create_index(
        "ix_geographic_entity_external_identifiers_entity_id",
        "geographic_entity_external_identifiers",
        ["entity_id"],
    )

    op.create_table(
        "geographic_entity_relationships",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "source_entity_id",
            sa.Integer(),
            sa.ForeignKey("geographic_entities.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "target_entity_id",
            sa.Integer(),
            sa.ForeignKey("geographic_entities.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("relationship_type", sa.String(40), nullable=False),
        sa.Column("description", sa.String(500)),
        sa.Column("attributes_json", sa.JSON(), nullable=False),
        sa.UniqueConstraint(
            "source_entity_id",
            "target_entity_id",
            "relationship_type",
            name="uq_geographic_entity_relationship",
        ),
        sa.CheckConstraint(
            "source_entity_id != target_entity_id",
            name="ck_geographic_entity_relationship_not_self",
        ),
    )
    op.create_index(
        "ix_geographic_entity_relationships_source_entity_id",
        "geographic_entity_relationships",
        ["source_entity_id"],
    )
    op.create_index(
        "ix_geographic_entity_relationships_target_entity_id",
        "geographic_entity_relationships",
        ["target_entity_id"],
    )
    op.create_index(
        "ix_geographic_entity_relationships_relationship_type",
        "geographic_entity_relationships",
        ["relationship_type"],
    )

    op.create_table(
        "geographic_entity_legacy_links",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "entity_id",
            sa.Integer(),
            sa.ForeignKey("geographic_entities.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("country_id", sa.Integer(), sa.ForeignKey("countries.id")),
        sa.Column(
            "administrative_region_id",
            sa.Integer(),
            sa.ForeignKey("country_regions.id"),
        ),
        sa.Column("city_id", sa.Integer(), sa.ForeignKey("cities.id")),
        sa.Column("mountain_id", sa.Integer(), sa.ForeignKey("country_mountains.id")),
        sa.Column("river_id", sa.Integer(), sa.ForeignKey("country_rivers.id")),
        sa.Column("lake_id", sa.Integer(), sa.ForeignKey("country_lakes.id")),
        sa.CheckConstraint(
            "(CASE WHEN country_id IS NULL THEN 0 ELSE 1 END + "
            "CASE WHEN administrative_region_id IS NULL THEN 0 ELSE 1 END + "
            "CASE WHEN city_id IS NULL THEN 0 ELSE 1 END + "
            "CASE WHEN mountain_id IS NULL THEN 0 ELSE 1 END + "
            "CASE WHEN river_id IS NULL THEN 0 ELSE 1 END + "
            "CASE WHEN lake_id IS NULL THEN 0 ELSE 1 END) = 1",
            name="ck_geographic_entity_legacy_link_single_target",
        ),
        sa.UniqueConstraint("country_id", name="uq_geographic_entity_legacy_country"),
        sa.UniqueConstraint(
            "administrative_region_id",
            name="uq_geographic_entity_legacy_region",
        ),
        sa.UniqueConstraint("city_id", name="uq_geographic_entity_legacy_city"),
        sa.UniqueConstraint("mountain_id", name="uq_geographic_entity_legacy_mountain"),
        sa.UniqueConstraint("river_id", name="uq_geographic_entity_legacy_river"),
        sa.UniqueConstraint("lake_id", name="uq_geographic_entity_legacy_lake"),
    )
    op.create_index(
        "ix_geographic_entity_legacy_links_entity_id",
        "geographic_entity_legacy_links",
        ["entity_id"],
    )


def downgrade() -> None:
    op.drop_table("geographic_entity_legacy_links")
    op.drop_table("geographic_entity_relationships")
    op.drop_table("geographic_entity_external_identifiers")
    op.drop_table("geographic_entity_names")
    op.drop_table("geographic_entities")
