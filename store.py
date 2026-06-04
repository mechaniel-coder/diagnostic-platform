from pydantic import BaseModel, HttpUrl
from datetime import datetime
from typing import Optional

class StoreCreate(BaseModel):
    name: str
    platform: str
    store_url: str
    api_key: Optional[str] = None
    api_secret: Optional[str] = None

class StoreUpdate(BaseModel):
    name: Optional[str] = None
    platform: Optional[str] = None
    store_url: Optional[str] = None
    api_key: Optional[str] = None
    api_secret: Optional[str] = None

class StoreResponse(BaseModel):
    id: int
    name: str
    platform: str
    store_url: str
    owner_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
