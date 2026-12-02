from pydantic import BaseModel, ConfigDict

from app.schemas.country import SourceRef


class AirportOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    name: str
    iata: str | None = None
    icao: str | None = None
    city: str | None = None
    region: str | None = None
    is_international: bool = True


class RailwaysOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    total_length_km: float | None = None
    high_speed_km: float | None = None
    main_systems: list[str] | None = None
    metro_systems: list[str] | None = None
    reference_year: int | None = None
    source: SourceRef | None = None
    note: str | None = None


class RoadsOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    total_length_km: float | None = None
    highways_note: str | None = None
    expressways_km: float | None = None
    reference_year: int | None = None
    source: SourceRef | None = None
    note: str | None = None


class PortOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    name: str
    city: str | None = None
    port_type: str | None = None
    importance: str | None = None


class InfrastructureOut(BaseModel):
    country: str
    airports: list[AirportOut] = []
    railways: RailwaysOut | None = None
    roads: RoadsOut | None = None
    ports: list[PortOut] = []


class UniversityOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    name: str
    city: str | None = None
    public_private: str | None = None
    founded: int | None = None
    is_major: bool = True


class InternetOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    country: str
    year: int | None = None
    internet_penetration_pct: float | None = None
    mobile_penetration_pct: float | None = None
    internet_users: float | None = None
    mobile_subscriptions: float | None = None
    avg_download_speed_mbps: float | None = None
    source: SourceRef | None = None
    note: str | None = None
