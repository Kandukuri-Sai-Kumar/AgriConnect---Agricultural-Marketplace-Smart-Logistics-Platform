from sqlalchemy import Float, ForeignKey, Enum, DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base
import enum

class OfferStatus(str, enum.Enum):
    pending = "pending"
    accepted = "accepted"
    rejected = "rejected"
    withdrawn = "withdrawn"

class BuyerOffer(Base):
    __tablename__ = "buyer_offers"
    id: Mapped[int] = mapped_column(primary_key=True)
    listing_id: Mapped[int] = mapped_column(ForeignKey("crop_listings.id"), index=True)
    buyer_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    quantity_quintals: Mapped[float] = mapped_column(Float)
    price_per_quintal: Mapped[float] = mapped_column(Float)
    message: Mapped[str | None] = mapped_column(String(500), nullable=True)
    status: Mapped[OfferStatus] = mapped_column(Enum(OfferStatus), default=OfferStatus.pending)
    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now())
