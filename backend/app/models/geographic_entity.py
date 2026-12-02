from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


class GeographicEntity(Base):
    __tablename__ = "geographic_entities"
    __table_args__ = (
        CheckConstraint(
            "latitude IS NULL OR (latitude >= -90 AND latitude <= 90)",
            name="ck_geographic_entities_latitude",
        ),
        CheckConstraint(
            "longitude IS NULL OR (longitude >= -180 AND longitude <= 180)",
            name="ck_geographic_entities_longitude",
        ),
        CheckConstraint(
            "(latitude IS NULL) = (longitude IS NULL)",
            name="ck_geographic_entities_coordinate_pair",
        ),
        Index(
            "ix_geographic_entities_type_normalized_name",
            "entity_type",
            "normalized_name",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    normalized_name: Mapped[str] = mapped_column(String(250), nullable=False, index=True)
    entity_type: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text)
    latitude: Mapped[float | None] = mapped_column(Float)
    longitude: Mapped[float | None] = mapped_column(Float)
    metadata_json: Mapped[dict] = mapped_column("metadata", JSON, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    names = relationship(
        "GeographicEntityName",
        back_populates="entity",
        cascade="all, delete-orphan",
        order_by="GeographicEntityName.id",
    )
    external_identifiers = relationship(
        "GeographicEntityExternalIdentifier",
        back_populates="entity",
        cascade="all, delete-orphan",
        order_by="GeographicEntityExternalIdentifier.id",
    )
    outgoing_relationships = relationship(
        "GeographicEntityRelationship",
        foreign_keys="GeographicEntityRelationship.source_entity_id",
        back_populates="source",
        cascade="all, delete-orphan",
    )
    incoming_relationships = relationship(
        "GeographicEntityRelationship",
        foreign_keys="GeographicEntityRelationship.target_entity_id",
        back_populates="target",
        cascade="all, delete-orphan",
    )
    legacy_links = relationship(
        "GeographicEntityLegacyLink",
        back_populates="entity",
        cascade="all, delete-orphan",
    )


class GeographicEntityName(Base):
    __tablename__ = "geographic_entity_names"
    __table_args__ = (
        UniqueConstraint(
            "entity_id",
            "normalized_name",
            "language_code",
            "name_type",
            name="uq_geographic_entity_names_identity",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    entity_id: Mapped[int] = mapped_column(
        ForeignKey("geographic_entities.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    normalized_name: Mapped[str] = mapped_column(String(250), nullable=False, index=True)
    language_code: Mapped[str | None] = mapped_column(String(35))
    name_type: Mapped[str] = mapped_column(String(30), nullable=False, default="alternate")
    is_preferred: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    source: Mapped[str | None] = mapped_column(String(255))

    entity = relationship("GeographicEntity", back_populates="names")


class GeographicEntityExternalIdentifier(Base):
    __tablename__ = "geographic_entity_external_identifiers"
    __table_args__ = (
        UniqueConstraint(
            "authority",
            "identifier",
            name="uq_geographic_entity_external_identifier",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    entity_id: Mapped[int] = mapped_column(
        ForeignKey("geographic_entities.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    authority: Mapped[str] = mapped_column(String(60), nullable=False)
    identifier: Mapped[str] = mapped_column(String(150), nullable=False)
    uri: Mapped[str | None] = mapped_column(String(500))

    entity = relationship("GeographicEntity", back_populates="external_identifiers")


class GeographicEntityRelationship(Base):
    __tablename__ = "geographic_entity_relationships"
    __table_args__ = (
        UniqueConstraint(
            "source_entity_id",
            "target_entity_id",
            "relationship_type",
            name="uq_geographic_entity_relationship",
        ),
        CheckConstraint(
            "source_entity_id != target_entity_id",
            name="ck_geographic_entity_relationship_not_self",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    source_entity_id: Mapped[int] = mapped_column(
        ForeignKey("geographic_entities.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    target_entity_id: Mapped[int] = mapped_column(
        ForeignKey("geographic_entities.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    relationship_type: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(String(500))
    attributes_json: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)

    source = relationship(
        "GeographicEntity",
        foreign_keys=[source_entity_id],
        back_populates="outgoing_relationships",
    )
    target = relationship(
        "GeographicEntity",
        foreign_keys=[target_entity_id],
        back_populates="incoming_relationships",
    )


class GeographicEntityLegacyLink(Base):
    __tablename__ = "geographic_entity_legacy_links"
    __table_args__ = (
        CheckConstraint(
            "(CASE WHEN country_id IS NULL THEN 0 ELSE 1 END + "
            "CASE WHEN administrative_region_id IS NULL THEN 0 ELSE 1 END + "
            "CASE WHEN city_id IS NULL THEN 0 ELSE 1 END + "
            "CASE WHEN mountain_id IS NULL THEN 0 ELSE 1 END + "
            "CASE WHEN river_id IS NULL THEN 0 ELSE 1 END + "
            "CASE WHEN lake_id IS NULL THEN 0 ELSE 1 END) = 1",
            name="ck_geographic_entity_legacy_link_single_target",
        ),
        UniqueConstraint("country_id", name="uq_geographic_entity_legacy_country"),
        UniqueConstraint(
            "administrative_region_id",
            name="uq_geographic_entity_legacy_region",
        ),
        UniqueConstraint("city_id", name="uq_geographic_entity_legacy_city"),
        UniqueConstraint("mountain_id", name="uq_geographic_entity_legacy_mountain"),
        UniqueConstraint("river_id", name="uq_geographic_entity_legacy_river"),
        UniqueConstraint("lake_id", name="uq_geographic_entity_legacy_lake"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    entity_id: Mapped[int] = mapped_column(
        ForeignKey("geographic_entities.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    country_id: Mapped[int | None] = mapped_column(ForeignKey("countries.id"))
    administrative_region_id: Mapped[int | None] = mapped_column(
        ForeignKey("country_regions.id")
    )
    city_id: Mapped[int | None] = mapped_column(ForeignKey("cities.id"))
    mountain_id: Mapped[int | None] = mapped_column(ForeignKey("country_mountains.id"))
    river_id: Mapped[int | None] = mapped_column(ForeignKey("country_rivers.id"))
    lake_id: Mapped[int | None] = mapped_column(ForeignKey("country_lakes.id"))

    entity = relationship("GeographicEntity", back_populates="legacy_links")
