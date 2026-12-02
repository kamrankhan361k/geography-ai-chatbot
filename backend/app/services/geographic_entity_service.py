from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.geographic_entity import (
    GeographicEntity,
    GeographicEntityExternalIdentifier,
    GeographicEntityName,
    GeographicEntityRelationship,
)
from app.repositories.geographic_entity import GeographicEntityRepository
from app.schemas.geographic_entity import (
    GeographicDuplicateCandidate,
    GeographicEntityCreate,
    GeographicEntityNameCreate,
    GeographicEntityNameOut,
    GeographicEntityOut,
    GeographicEntityRelationshipOut,
    GeographicEntitySearchResult,
    GeographicEntitySummary,
    GeographicEntityUpdate,
    GeographicExternalIdentifierCreate,
    GeographicExternalIdentifierOut,
    GeographicRelationshipCreate,
)
from app.validators.geographic_entity import (
    normalize_authority,
    normalize_geographic_name,
    validate_external_identifier,
)


class GeographicEntityService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = GeographicEntityRepository(db)

    def create(self, payload: GeographicEntityCreate) -> GeographicEntityOut:
        normalized_name = normalize_geographic_name(payload.name)
        if not normalized_name:
            raise HTTPException(status_code=422, detail="Entity name must not be blank.")

        seen_identifiers: set[tuple[str, str]] = set()
        for identifier in payload.external_identifiers:
            key = (identifier.authority, identifier.identifier)
            if key in seen_identifiers:
                raise HTTPException(
                    status_code=422,
                    detail=f"Duplicate external identifier in request: {key[0]}:{key[1]}",
                )
            seen_identifiers.add(key)
            existing = self.repo.get_by_external_identifier(*key)
            if existing is not None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail={
                        "message": "External identifier is already assigned.",
                        "entity_id": existing.id,
                    },
                )

        for relation in payload.relationships:
            if relation.target_entity_id == 0:
                raise HTTPException(status_code=422, detail="An entity cannot relate to itself.")
            if self.repo.get(relation.target_entity_id) is None:
                raise HTTPException(
                    status_code=404,
                    detail=f"Related entity {relation.target_entity_id} was not found.",
                )

        candidates = self.repo.possible_duplicates(
            normalized_name,
            payload.entity_type.value,
        )
        if candidates:
            requested_parents = {
                (relation.target_entity_id, relation.relationship_type.value)
                for relation in payload.relationships
                if relation.relationship_type.value in {"part_of", "located_in"}
            }
            matching_parent = any(
                (existing.target_entity_id, existing.relationship_type) in requested_parents
                for candidate in candidates
                for existing in candidate.outgoing_relationships
            )
            if matching_parent or (
                not requested_parents and not payload.external_identifiers
            ):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail={
                        "message": (
                            "A possible duplicate exists. Include a parent relationship "
                            "or a unique external identifier to distinguish this entity."
                        ),
                        "candidate_entity_ids": [candidate.id for candidate in candidates],
                    },
                )

        entity = GeographicEntity(
            name=payload.name,
            normalized_name=normalized_name,
            entity_type=payload.entity_type.value,
            description=payload.description,
            latitude=payload.latitude,
            longitude=payload.longitude,
            metadata_json=payload.metadata,
        )
        self.db.add(entity)
        self.db.flush()
        self._add_name(
            entity,
            GeographicEntityNameCreate(
                name=payload.name,
                name_type="official",
                is_preferred=True,
            ),
        )
        for name in payload.names:
            self._add_name(entity, name)
        for identifier in payload.external_identifiers:
            self.db.add(
                GeographicEntityExternalIdentifier(
                    entity_id=entity.id,
                    authority=identifier.authority,
                    identifier=identifier.identifier,
                    uri=str(identifier.uri) if identifier.uri else None,
                )
            )
        for relation in payload.relationships:
            self.db.add(
                GeographicEntityRelationship(
                    source_entity_id=entity.id,
                    target_entity_id=relation.target_entity_id,
                    relationship_type=relation.relationship_type.value,
                    description=relation.description,
                    attributes_json=relation.attributes,
                )
            )
        self.db.commit()
        result = self.repo.get(entity.id)
        if result is None:
            raise HTTPException(status_code=500, detail="Created entity could not be reloaded.")
        return GeographicEntityOut.model_validate(result)

    def get(self, entity_id: int) -> GeographicEntityOut:
        entity = self.repo.get(entity_id)
        if entity is None:
            raise HTTPException(status_code=404, detail="Geographic entity not found.")
        return GeographicEntityOut.model_validate(entity)

    def get_by_identifier(self, authority: str, identifier: str) -> GeographicEntityOut:
        normalized_authority = normalize_authority(authority)
        try:
            normalized_identifier = validate_external_identifier(
                normalized_authority,
                identifier,
            )
        except ValueError as error:
            raise HTTPException(status_code=422, detail=str(error)) from error
        entity = self.repo.get_by_external_identifier(
            normalized_authority,
            normalized_identifier,
        )
        if entity is None:
            raise HTTPException(status_code=404, detail="External identifier not found.")
        return GeographicEntityOut.model_validate(entity)

    def update(
        self,
        entity_id: int,
        payload: GeographicEntityUpdate,
    ) -> GeographicEntityOut:
        entity = self.repo.get(entity_id)
        if entity is None:
            raise HTTPException(status_code=404, detail="Geographic entity not found.")
        changes = payload.model_dump(exclude_unset=True)
        if not changes:
            raise HTTPException(status_code=422, detail="At least one field must be provided.")
        if "name" in changes:
            new_name = changes.pop("name")
            if new_name is None:
                raise HTTPException(status_code=422, detail="Entity name cannot be null.")
            if normalize_geographic_name(new_name) != entity.normalized_name:
                self._add_name(
                    entity,
                    GeographicEntityNameCreate(
                        name=entity.name,
                        name_type="historical",
                    ),
                )
                entity.name = new_name
                entity.normalized_name = normalize_geographic_name(new_name)
                self._add_name(
                    entity,
                    GeographicEntityNameCreate(
                        name=new_name,
                        name_type="official",
                        is_preferred=True,
                    ),
                )
        if "entity_type" in changes:
            entity_type = changes.pop("entity_type")
            if entity_type is None:
                raise HTTPException(status_code=422, detail="Entity type cannot be null.")
            entity.entity_type = entity_type.value
        if "metadata" in changes:
            metadata = changes.pop("metadata")
            entity.metadata_json = metadata if metadata is not None else {}
        for field, value in changes.items():
            setattr(entity, field, value)
        self.db.commit()
        result = self.repo.get(entity_id)
        if result is None:
            raise HTTPException(status_code=500, detail="Updated entity could not be reloaded.")
        return GeographicEntityOut.model_validate(result)

    def search(
        self,
        query: str,
        entity_type: str | None,
        limit: int,
        offset: int,
    ) -> GeographicEntitySearchResult:
        normalized_query = normalize_geographic_name(query)
        if not normalized_query:
            raise HTTPException(status_code=422, detail="Search query must not be blank.")
        entities, total = self.repo.search(
            normalized_query,
            entity_type,
            limit,
            offset,
        )
        return GeographicEntitySearchResult(
            items=[GeographicEntitySummary.model_validate(entity) for entity in entities],
            total=total,
            limit=limit,
            offset=offset,
        )

    def possible_duplicates(
        self,
        name: str,
        entity_type: str,
    ) -> list[GeographicDuplicateCandidate]:
        normalized = normalize_geographic_name(name)
        if not normalized:
            raise HTTPException(status_code=422, detail="Name must not be blank.")
        entities = self.repo.possible_duplicates(normalized, entity_type)
        return [
            GeographicDuplicateCandidate(
                id=entity.id,
                name=entity.name,
                entity_type=entity.entity_type,
                latitude=entity.latitude,
                longitude=entity.longitude,
                matched_name=next(
                    (
                        item.name
                        for item in entity.names
                        if normalize_geographic_name(item.name) == normalized
                    ),
                    entity.name,
                ),
            )
            for entity in entities
        ]

    def names(self, entity_id: int) -> list[GeographicEntityNameOut]:
        entity = self.repo.get(entity_id)
        if entity is None:
            raise HTTPException(status_code=404, detail="Geographic entity not found.")
        return [GeographicEntityNameOut.model_validate(item) for item in entity.names]

    def add_name(
        self,
        entity_id: int,
        payload: GeographicEntityNameCreate,
    ) -> GeographicEntityNameOut:
        entity = self.repo.get(entity_id)
        if entity is None:
            raise HTTPException(status_code=404, detail="Geographic entity not found.")
        name = self._add_name(entity, payload)
        self.db.commit()
        self.db.refresh(name)
        return GeographicEntityNameOut.model_validate(name)

    def identifiers(
        self,
        entity_id: int,
    ) -> list[GeographicExternalIdentifierOut]:
        entity = self.repo.get(entity_id)
        if entity is None:
            raise HTTPException(status_code=404, detail="Geographic entity not found.")
        return [
            GeographicExternalIdentifierOut.model_validate(item)
            for item in entity.external_identifiers
        ]

    def add_identifier(
        self,
        entity_id: int,
        payload: GeographicExternalIdentifierCreate,
    ) -> GeographicExternalIdentifierOut:
        entity = self.repo.get(entity_id)
        if entity is None:
            raise HTTPException(status_code=404, detail="Geographic entity not found.")
        existing = self.repo.get_by_external_identifier(
            payload.authority,
            payload.identifier,
        )
        if existing is not None:
            if existing.id != entity_id:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail={
                        "message": "External identifier is already assigned.",
                        "entity_id": existing.id,
                    },
                )
            identifier = next(
                item
                for item in existing.external_identifiers
                if item.authority == payload.authority
                and item.identifier == payload.identifier
            )
            return GeographicExternalIdentifierOut.model_validate(identifier)
        identifier = GeographicEntityExternalIdentifier(
            entity_id=entity_id,
            authority=payload.authority,
            identifier=payload.identifier,
            uri=str(payload.uri) if payload.uri else None,
        )
        self.db.add(identifier)
        self.db.commit()
        self.db.refresh(identifier)
        return GeographicExternalIdentifierOut.model_validate(identifier)

    def relationships(
        self,
        entity_id: int,
    ) -> list[GeographicEntityRelationshipOut]:
        if self.repo.get(entity_id) is None:
            raise HTTPException(status_code=404, detail="Geographic entity not found.")
        return [
            GeographicEntityRelationshipOut(
                id=relation.id,
                relationship_type=relation.relationship_type,
                description=relation.description,
                attributes=relation.attributes_json,
                direction=direction,
                related_entity=GeographicEntitySummary.model_validate(related),
            )
            for relation, direction, related in self.repo.relationships_for(entity_id)
        ]

    def add_relationship(
        self,
        entity_id: int,
        payload: GeographicRelationshipCreate,
    ) -> GeographicEntityRelationshipOut:
        if self.repo.get(entity_id) is None:
            raise HTTPException(status_code=404, detail="Geographic entity not found.")
        if entity_id == payload.target_entity_id:
            raise HTTPException(status_code=422, detail="An entity cannot relate to itself.")
        related = self.repo.get(payload.target_entity_id)
        if related is None:
            raise HTTPException(status_code=404, detail="Related entity not found.")
        relationship_type = payload.relationship_type.value
        existing = self.repo.relationship_exists(
            entity_id,
            payload.target_entity_id,
            relationship_type,
        )
        if existing is not None:
            return GeographicEntityRelationshipOut(
                id=existing.id,
                relationship_type=existing.relationship_type,
                description=existing.description,
                attributes=existing.attributes_json,
                direction="outgoing",
                related_entity=GeographicEntitySummary.model_validate(related),
            )
        relationship = GeographicEntityRelationship(
            source_entity_id=entity_id,
            target_entity_id=payload.target_entity_id,
            relationship_type=relationship_type,
            description=payload.description,
            attributes_json=payload.attributes,
        )
        self.db.add(relationship)
        self.db.commit()
        self.db.refresh(relationship)
        return GeographicEntityRelationshipOut(
            id=relationship.id,
            relationship_type=relationship.relationship_type,
            description=relationship.description,
            attributes=relationship.attributes_json,
            direction="outgoing",
            related_entity=GeographicEntitySummary.model_validate(related),
        )

    def _add_name(
        self,
        entity: GeographicEntity,
        payload: GeographicEntityNameCreate,
    ) -> GeographicEntityName:
        normalized_name = normalize_geographic_name(payload.name)
        for existing in entity.names:
            if (
                existing.normalized_name == normalized_name
                and existing.language_code == payload.language_code
                and existing.name_type == payload.name_type.value
            ):
                if payload.is_preferred and not existing.is_preferred:
                    existing.is_preferred = True
                return existing
        name = GeographicEntityName(
            entity_id=entity.id,
            name=payload.name,
            normalized_name=normalized_name,
            language_code=payload.language_code,
            name_type=payload.name_type.value,
            is_preferred=payload.is_preferred,
            source=payload.source,
        )
        self.db.add(name)
        return name
