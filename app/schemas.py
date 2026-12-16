from datetime import date
from pydantic import BaseModel, ConfigDict, Field
from app.models.user import UserRole

class UserCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    phone: str = Field(min_length=8, max_length=20)
    email: str | None = None
    role: UserRole
    state: str
    district: str

class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    full_name: str
    phone: str
    role: UserRole
    state: str
    district: str

class CropCreate(BaseModel):
    name: str
    variety: str | None = None

class CropOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    variety: str | None
    is_active: bool

class ListingCreate(BaseModel):
    farmer_id: int
    crop_id: int
    quantity_quintals: float = Field(gt=0)
    expected_price_per_quintal: float = Field(gt=0)
    quality_grade: str = "Unspecified"
    state: str
    district: str
    region: str | None = None

class ListingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    farmer_id: int
    crop_id: int
    quantity_quintals: float
    remaining_quintals: float
    expected_price_per_quintal: float
    quality_grade: str
    state: str
    district: str
    region: str | None
    status: str

class OfferCreate(BaseModel):
    buyer_id: int
    quantity_quintals: float = Field(gt=0)
    price_per_quintal: float = Field(gt=0)
    message: str | None = None

class OfferOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    listing_id: int
    buyer_id: int
    quantity_quintals: float
    price_per_quintal: float
    status: str

class TruckCreate(BaseModel):
    owner_id: int
    vehicle_number: str
    vehicle_type: str
    capacity_tonnes: float = Field(gt=0)
    current_state: str
    current_district: str

class TruckOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    owner_id: int
    vehicle_number: str
    vehicle_type: str
    capacity_tonnes: float
    current_state: str
    current_district: str
    is_available: bool

class BookingCreate(BaseModel):
    listing_id: int
    truck_id: int
    booked_by_user_id: int
    quantity_tonnes: float = Field(gt=0)
    pickup_location: str
    drop_location: str
    quoted_amount: float = Field(gt=0)

class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    listing_id: int
    truck_id: int
    booked_by_user_id: int
    quantity_tonnes: float
    pickup_location: str
    drop_location: str
    quoted_amount: float
    status: str

class MarketPriceCreate(BaseModel):
    state: str
    district: str
    market_name: str
    crop_name: str
    variety: str | None = None
    price_date: date
    min_price: float = Field(ge=0)
    max_price: float = Field(ge=0)
    modal_price: float = Field(ge=0)

class MarketPriceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    state: str
    district: str
    market_name: str
    crop_name: str
    variety: str | None
    price_date: date
    min_price: float
    max_price: float
    modal_price: float
