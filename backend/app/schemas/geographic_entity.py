from typing import Any

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
    ValidationInfo,
    field_validator,
    model_validator,
)

from app.validators.geographic_entity import (
    GeographicEntityType,
    GeographicNameType,
    GeographicRelationshipType,
    normalize_authority,
    normalize_language_code,
    validate_external_identifier,
)


class GeographicEntityNameCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    language_code: str | None = Field(default=None, max_length=35)
    name_type: GeographicNameType = GeographicNameType.ALTERNATE
    is_preferred: bool = False
    source: str | None = Field(default=None, max_length=255)

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("name must not be blank")
        return cleaned

    @field_validator("language_code")
    @classmethod
    def valid_language_code(cls, value: str | None) -> str | None:
        return normalize_language_code(value)


class GeographicExternalIdentifierCreate(BaseModel):
    authority: str = Field(min_length=1, max_length=60)
    identifier: str = Field(min_length=1, max_length=150)
    uri: HttpUrl | None = None

    @field_validator("authority")
    @classmethod
    def clean_authority(cls, value: str) -> str:
        cleaned = normalize_authority(value)
        if not cleaned:
            raise ValueError("authority must not be blank")
        return cleaned

    @field_validator("identifier")
    @classmethod
    def valid_identifier(cls, value: str, info: ValidationInfo) -> str:
        authority = info.data.get("authority", "")
        return validate_external_identifier(authority, value)


class GeographicRelationshipCreate(BaseModel):
    target_entity_id: int = Field(gt=0)
    relationship_type: GeographicRelationshipType
    description: str | None = Field(default=None, max_length=500)
    attributes: dict[str, Any] = Field(default_factory=dict)


class GeographicEntityCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    entity_type: GeographicEntityType
    description: str | None = None
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    metadata: dict[str, Any] = Field(default_factory=dict)
    names: list[GeographicEntityNameCreate] = Field(default_factory=list, max_length=100)
    external_identifiers: list[GeographicExternalIdentifierCreate] = Field(
        default_factory=list,
        max_length=50,
    )
    relationships: list[GeographicRelationshipCreate] = Field(
        default_factory=list,
        max_length=100,
    )

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("name must not be blank")
        return cleaned

    @model_validator(mode="after")
    def coordinates_are_a_pair(self):
        if (self.latitude is None) != (self.longitude is None):
            raise ValueError("latitude and longitude must be supplied together")
        return self


class GeographicEntityUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    entity_type: GeographicEntityType | None = None
    description: str | None = None
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    metadata: dict[str, Any] | None = None

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("name must not be blank")
        return cleaned

    @model_validator(mode="after")
    def validate_updated_coordinates(self):
        fields = self.model_fields_set
        if ("latitude" in fields) != ("longitude" in fields):
            raise ValueError("latitude and longitude must be updated together")
        if (self.latitude is None) != (self.longitude is None):
            raise ValueError("latitude and longitude must be supplied together")
        if "name" in fields and self.name is None:
            raise ValueError("name cannot be null")
        if "entity_type" in fields and self.entity_type is None:
            raise ValueError("entity_type cannot be null")
        return self


class GeographicEntityNameOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    language_code: str | None
    name_type: GeographicNameType
    is_preferred: bool
    source: str | None


class GeographicExternalIdentifierOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    authority: str
    identifier: str
    uri: str | None


class GeographicEntityLegacyLinkOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    country_id: int | None
    administrative_region_id: int | None
    city_id: int | None
    mountain_id: int | None
    river_id: int | None
    lake_id: int | None


class GeographicEntitySummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    entity_type: GeographicEntityType
    latitude: float | None
    longitude: float | None


class GeographicEntityOut(GeographicEntitySummary):
    description: str | None
    metadata: dict[str, Any] = Field(validation_alias="metadata_json")
    names: list[GeographicEntityNameOut]
    external_identifiers: list[GeographicExternalIdentifierOut]
    legacy_links: list[GeographicEntityLegacyLinkOut]


class GeographicEntityRelationshipOut(BaseModel):
    id: int
    relationship_type: GeographicRelationshipType
    description: str | None
    attributes: dict[str, Any]
    direction: str
    related_entity: GeographicEntitySummary


class GeographicDuplicateCandidate(BaseModel):
    id: int
    name: str
    entity_type: GeographicEntityType
    latitude: float | None
    longitude: float | None
    matched_name: str


class GeographicEntitySearchResult(BaseModel):
    items: list[GeographicEntitySummary]
    total: int
    limit: int
    offset: int
