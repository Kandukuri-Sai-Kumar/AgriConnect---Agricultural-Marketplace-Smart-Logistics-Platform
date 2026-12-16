from sqlalchemy import String, Float, Date, Index
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base

class MarketPrice(Base):
    __tablename__ = "market_prices"
    __table_args__ = (
        Index("ix_market_crop_date", "crop_name", "market_name", "price_date"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    state: Mapped[str] = mapped_column(String(80), index=True)
    district: Mapped[str] = mapped_column(String(80), index=True)
    market_name: Mapped[str] = mapped_column(String(120), index=True)
    crop_name: Mapped[str] = mapped_column(String(100), index=True)
    variety: Mapped[str | None] = mapped_column(String(100), nullable=True)
    price_date: Mapped[Date] = mapped_column(Date, index=True)
    min_price: Mapped[float] = mapped_column(Float)
    max_price: Mapped[float] = mapped_column(Float)
    modal_price: Mapped[float] = mapped_column(Float)
