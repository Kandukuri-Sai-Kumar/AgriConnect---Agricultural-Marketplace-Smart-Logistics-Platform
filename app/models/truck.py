from sqlalchemy import String, Float, ForeignKey, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base

class Truck(Base):
    __tablename__ = "trucks"
    id: Mapped[int] = mapped_column(primary_key=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    vehicle_number: Mapped[str] = mapped_column(String(30), unique=True, index=True)
    vehicle_type: Mapped[str] = mapped_column(String(60))
    capacity_tonnes: Mapped[float] = mapped_column(Float)
    current_state: Mapped[str] = mapped_column(String(80), index=True)
    current_district: Mapped[str] = mapped_column(String(80), index=True)
    is_available: Mapped[bool] = mapped_column(Boolean, default=True, index=True)
