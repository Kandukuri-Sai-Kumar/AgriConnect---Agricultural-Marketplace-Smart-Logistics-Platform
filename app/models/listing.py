from sqlalchemy import String, Float, ForeignKey, Enum, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base
import enum

class ListingStatus(str, enum.Enum):
    open = "open"
    partially_sold = "partially_sold"
    sold = "sold"
    cancelled = "cancelled"

class CropListing(Base):
    __tablename__ = "crop_listings"
    id: Mapped[int] = mapped_column(primary_key=True)
    farmer_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    crop_id: Mapped[int] = mapped_column(ForeignKey("crops.id"), index=True)
    quantity_quintals: Mapped[float] = mapped_column(Float)
    remaining_quintals: Mapped[float] = mapped_column(Float)
    expected_price_per_quintal: Mapped[float] = mapped_column(Float)
    quality_grade: Mapped[str] = mapped_column(String(30), default="Unspecified")
    state: Mapped[str] = mapped_column(String(80), index=True)
    district: Mapped[str] = mapped_column(String(80), index=True)
    region: Mapped[str | None] = mapped_column(String(100), nullable=True)
    status: Mapped[ListingStatus] = mapped_column(Enum(ListingStatus), default=ListingStatus.open, index=True)
    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now())
