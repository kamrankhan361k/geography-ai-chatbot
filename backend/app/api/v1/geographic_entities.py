from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.geographic_entity import (
    GeographicDuplicateCandidate,
    GeographicEntityCreate,
    GeographicEntityNameCreate,
    GeographicEntityNameOut,
    GeographicEntityOut,
    GeographicEntityRelationshipOut,
    GeographicEntitySearchResult,
    GeographicEntityUpdate,
    GeographicExternalIdentifierCreate,
    GeographicExternalIdentifierOut,
    GeographicRelationshipCreate,
)
from app.services.geographic_entity_service import GeographicEntityService
from app.validators.geographic_entity import GeographicEntityType

router = APIRouter(prefix="/geographic-entities", tags=["geographic entities"])


@router.get("/search", response_model=GeographicEntitySearchResult)
def search_entities(
    q: str = Query(min_length=1, max_length=200),
    entity_type: GeographicEntityType | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> GeographicEntitySearchResult:
    return GeographicEntityService(db).search(
        q,
        entity_type.value if entity_type else None,
        limit,
        offset,
    )


@router.get("/types")
def list_entity_types() -> list[dict[str, str]]:
    return [
        {"value": entity_type.value, "label": entity_type.value.replace("_", " ").title()}
        for entity_type in GeographicEntityType
    ]


@router.get("/duplicates", response_model=list[GeographicDuplicateCandidate])
def find_possible_duplicates(
    name: str = Query(min_length=1, max_length=200),
    entity_type: GeographicEntityType = Query(),
    db: Session = Depends(get_db),
) -> list[GeographicDuplicateCandidate]:
    return GeographicEntityService(db).possible_duplicates(name, entity_type.value)


@router.get(
    "/by-identifier/{authority}/{identifier}",
    response_model=GeographicEntityOut,
)
def get_entity_by_identifier(
    authority: str,
    identifier: str,
    db: Session = Depends(get_db),
) -> GeographicEntityOut:
    return GeographicEntityService(db).get_by_identifier(authority, identifier)


@router.post(
    "",
    response_model=GeographicEntityOut,
    status_code=status.HTTP_201_CREATED,
)
def create_entity(
    payload: GeographicEntityCreate,
    db: Session = Depends(get_db),
) -> GeographicEntityOut:
    return GeographicEntityService(db).create(payload)


@router.get("/{entity_id}", response_model=GeographicEntityOut)
def get_entity(
    entity_id: int,
    db: Session = Depends(get_db),
) -> GeographicEntityOut:
    return GeographicEntityService(db).get(entity_id)


@router.patch("/{entity_id}", response_model=GeographicEntityOut)
def update_entity(
    entity_id: int,
    payload: GeographicEntityUpdate,
    db: Session = Depends(get_db),
) -> GeographicEntityOut:
    return GeographicEntityService(db).update(entity_id, payload)


@router.get("/{entity_id}/names", response_model=list[GeographicEntityNameOut])
def list_entity_names(
    entity_id: int,
    db: Session = Depends(get_db),
) -> list[GeographicEntityNameOut]:
    return GeographicEntityService(db).names(entity_id)


@router.post(
    "/{entity_id}/names",
    response_model=GeographicEntityNameOut,
    status_code=status.HTTP_201_CREATED,
)
def add_entity_name(
    entity_id: int,
    payload: GeographicEntityNameCreate,
    db: Session = Depends(get_db),
) -> GeographicEntityNameOut:
    return GeographicEntityService(db).add_name(entity_id, payload)


@router.get(
    "/{entity_id}/identifiers",
    response_model=list[GeographicExternalIdentifierOut],
)
def list_entity_identifiers(
    entity_id: int,
    db: Session = Depends(get_db),
) -> list[GeographicExternalIdentifierOut]:
    return GeographicEntityService(db).identifiers(entity_id)


@router.post(
    "/{entity_id}/identifiers",
    response_model=GeographicExternalIdentifierOut,
    status_code=status.HTTP_201_CREATED,
)
def add_entity_identifier(
    entity_id: int,
    payload: GeographicExternalIdentifierCreate,
    db: Session = Depends(get_db),
) -> GeographicExternalIdentifierOut:
    return GeographicEntityService(db).add_identifier(entity_id, payload)


@router.get(
    "/{entity_id}/relationships",
    response_model=list[GeographicEntityRelationshipOut],
)
def list_entity_relationships(
    entity_id: int,
    db: Session = Depends(get_db),
) -> list[GeographicEntityRelationshipOut]:
    return GeographicEntityService(db).relationships(entity_id)


@router.post(
    "/{entity_id}/relationships",
    response_model=GeographicEntityRelationshipOut,
    status_code=status.HTTP_201_CREATED,
)
def add_entity_relationship(
    entity_id: int,
    payload: GeographicRelationshipCreate,
    db: Session = Depends(get_db),
) -> GeographicEntityRelationshipOut:
    return GeographicEntityService(db).add_relationship(entity_id, payload)
