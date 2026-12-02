from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.models.geographic_entity import (
    GeographicEntity,
    GeographicEntityExternalIdentifier,
    GeographicEntityName,
    GeographicEntityRelationship,
)


ENTITY_DETAILS = (
    selectinload(GeographicEntity.names),
    selectinload(GeographicEntity.external_identifiers),
    selectinload(GeographicEntity.legacy_links),
)


class GeographicEntityRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, entity_id: int) -> GeographicEntity | None:
        stmt = (
            select(GeographicEntity)
            .options(*ENTITY_DETAILS)
            .where(GeographicEntity.id == entity_id)
        )
        return self.db.scalar(stmt)

    def get_by_external_identifier(
        self,
        authority: str,
        identifier: str,
    ) -> GeographicEntity | None:
        stmt = (
            select(GeographicEntity)
            .join(GeographicEntityExternalIdentifier)
            .options(*ENTITY_DETAILS)
            .where(
                GeographicEntityExternalIdentifier.authority == authority,
                GeographicEntityExternalIdentifier.identifier == identifier,
            )
        )
        return self.db.scalar(stmt)

    def search(
        self,
        normalized_query: str,
        entity_type: str | None,
        limit: int,
        offset: int,
    ) -> tuple[list[GeographicEntity], int]:
        filters = [
            or_(
                GeographicEntity.normalized_name.contains(normalized_query),
                GeographicEntityName.normalized_name.contains(normalized_query),
            )
        ]
        if entity_type is not None:
            filters.append(GeographicEntity.entity_type == entity_type)

        base = (
            select(GeographicEntity.id)
            .outerjoin(GeographicEntity.names)
            .where(*filters)
            .distinct()
        )
        total = self.db.scalar(
            select(func.count()).select_from(base.subquery())
        ) or 0
        stmt = (
            select(GeographicEntity)
            .outerjoin(GeographicEntity.names)
            .options(*ENTITY_DETAILS)
            .where(*filters)
            .distinct()
            .order_by(GeographicEntity.name, GeographicEntity.id)
            .limit(limit)
            .offset(offset)
        )
        return list(self.db.scalars(stmt).unique().all()), total

    def possible_duplicates(
        self,
        normalized_name: str,
        entity_type: str,
    ) -> list[GeographicEntity]:
        stmt = (
            select(GeographicEntity)
            .outerjoin(GeographicEntity.names)
            .options(*ENTITY_DETAILS)
            .where(
                GeographicEntity.entity_type == entity_type,
                or_(
                    GeographicEntity.normalized_name == normalized_name,
                    GeographicEntityName.normalized_name == normalized_name,
                ),
            )
            .distinct()
            .order_by(GeographicEntity.name, GeographicEntity.id)
        )
        return list(self.db.scalars(stmt).unique().all())

    def relationship_by_id(self, relationship_id: int):
        return self.db.get(GeographicEntityRelationship, relationship_id)

    def relationships_for(self, entity_id: int):
        outgoing = (
            select(GeographicEntityRelationship, GeographicEntity)
            .join(
                GeographicEntity,
                GeographicEntity.id == GeographicEntityRelationship.target_entity_id,
            )
            .where(GeographicEntityRelationship.source_entity_id == entity_id)
        )
        incoming = (
            select(GeographicEntityRelationship, GeographicEntity)
            .join(
                GeographicEntity,
                GeographicEntity.id == GeographicEntityRelationship.source_entity_id,
            )
            .where(GeographicEntityRelationship.target_entity_id == entity_id)
        )
        results = []
        for relation, entity in self.db.execute(outgoing).all():
            results.append((relation, "outgoing", entity))
        for relation, entity in self.db.execute(incoming).all():
            results.append((relation, "incoming", entity))
        return results

    def relationship_exists(
        self,
        source_id: int,
        target_id: int,
        relationship_type: str,
    ) -> GeographicEntityRelationship | None:
        stmt = select(GeographicEntityRelationship).where(
            GeographicEntityRelationship.source_entity_id == source_id,
            GeographicEntityRelationship.target_entity_id == target_id,
            GeographicEntityRelationship.relationship_type == relationship_type,
        )
        return self.db.scalar(stmt)
