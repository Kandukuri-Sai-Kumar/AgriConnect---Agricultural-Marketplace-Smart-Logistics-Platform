from sqlalchemy import String, Float, ForeignKey, Enum, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base
import enum

class BookingStatus(str, enum.Enum):
    requested = "requested"
    accepted = "accepted"
    picked_up = "picked_up"
    delivered = "delivered"
    cancelled = "cancelled"

class TransportBooking(Base):
    __tablename__ = "transport_bookings"
    id: Mapped[int] = mapped_column(primary_key=True)
    listing_id: Mapped[int] = mapped_column(ForeignKey("crop_listings.id"), index=True)
    truck_id: Mapped[int] = mapped_column(ForeignKey("trucks.id"), index=True)
    booked_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    quantity_tonnes: Mapped[float] = mapped_column(Float)
    pickup_location: Mapped[str] = mapped_column(String(200))
    drop_location: Mapped[str] = mapped_column(String(200))
    quoted_amount: Mapped[float] = mapped_column(Float)
    status: Mapped[BookingStatus] = mapped_column(Enum(BookingStatus), default=BookingStatus.requested)
    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now())
