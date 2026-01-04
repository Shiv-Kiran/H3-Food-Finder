from pydantic import BaseModel
from typing import List, Optional

class Restaurant(BaseModel):
    id: int
    name: str
    lat: float
    lng: float
    h3_index: str
    type: str

class SearchRequest(BaseModel):
    lat: float
    lng: float
    radius_km: float

class SearchResponse(BaseModel):
    restaurants: List[Restaurant]
    scanned_count: int
    query_time_ms: float
    distance_computations: int