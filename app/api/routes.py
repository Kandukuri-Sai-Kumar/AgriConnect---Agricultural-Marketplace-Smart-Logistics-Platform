from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.models.user import User, UserRole
from app.models.crop import Crop
from app.models.listing import CropListing, ListingStatus
from app.models.offer import BuyerOffer, OfferStatus
from app.models.truck import Truck
from app.models.booking import TransportBooking, BookingStatus
from app.models.market_price import MarketPrice
from app import schemas

api_router = APIRouter()

@api_router.post("/users", response_model=schemas.UserOut, status_code=201, tags=["Users"])
async def create_user(payload: schemas.UserCreate, db: AsyncSession = Depends(get_db)):
    existing = await db.scalar(select(User).where(User.phone == payload.phone))
    if existing:
        raise HTTPException(409, "Phone number already registered")
    user = User(**payload.model_dump())
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user

@api_router.get("/users/{user_id}", response_model=schemas.UserOut, tags=["Users"])
async def get_user(user_id: int, db: AsyncSession = Depends(get_db)):
    user = await db.get(User, user_id)
    if not user:
        raise HTTPException(404, "User not found")
    return user

@api_router.post("/crops", response_model=schemas.CropOut, status_code=201, tags=["Crops"])
async def create_crop(payload: schemas.CropCreate, db: AsyncSession = Depends(get_db)):
    crop = Crop(**payload.model_dump())
    db.add(crop)
    try:
        await db.commit()
    except Exception:
        await db.rollback()
        raise HTTPException(409, "Crop may already exist")
    await db.refresh(crop)
    return crop

@api_router.get("/crops", response_model=list[schemas.CropOut], tags=["Crops"])
async def list_crops(db: AsyncSession = Depends(get_db)):
    return (await db.scalars(select(Crop).where(Crop.is_active.is_(True)).order_by(Crop.name))).all()

@api_router.post("/listings", response_model=schemas.ListingOut, status_code=201, tags=["Marketplace"])
async def create_listing(payload: schemas.ListingCreate, db: AsyncSession = Depends(get_db)):
    farmer = await db.get(User, payload.farmer_id)
    if not farmer or farmer.role != UserRole.farmer:
        raise HTTPException(400, "A valid farmer account is required")
    if not await db.get(Crop, payload.crop_id):
        raise HTTPException(404, "Crop not found")
    data = payload.model_dump()
    data["remaining_quintals"] = data["quantity_quintals"]
    listing = CropListing(**data)
    db.add(listing)
    await db.commit()
    await db.refresh(listing)
    return listing

@api_router.get("/listings", response_model=list[schemas.ListingOut], tags=["Marketplace"])
async def search_listings(
    crop_id: int | None = None,
    state: str | None = None,
    district: str | None = None,
    min_quantity: float | None = Query(default=None, ge=0),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(CropListing).where(CropListing.status == ListingStatus.open)
    if crop_id is not None: stmt = stmt.where(CropListing.crop_id == crop_id)
    if state: stmt = stmt.where(CropListing.state == state)
    if district: stmt = stmt.where(CropListing.district == district)
    if min_quantity is not None: stmt = stmt.where(CropListing.remaining_quintals >= min_quantity)
    return (await db.scalars(stmt.order_by(desc(CropListing.created_at)))).all()

@api_router.post("/listings/{listing_id}/offers", response_model=schemas.OfferOut, status_code=201, tags=["Offers"])
async def place_offer(listing_id: int, payload: schemas.OfferCreate, db: AsyncSession = Depends(get_db)):
    listing = await db.get(CropListing, listing_id)
    buyer = await db.get(User, payload.buyer_id)
    if not listing or listing.status != ListingStatus.open:
        raise HTTPException(404, "Active listing not found")
    if not buyer or buyer.role != UserRole.buyer:
        raise HTTPException(400, "A valid buyer account is required")
    if payload.quantity_quintals > listing.remaining_quintals:
        raise HTTPException(400, "Offer quantity exceeds available quantity")
    offer = BuyerOffer(listing_id=listing_id, **payload.model_dump())
    db.add(offer)
    await db.commit()
    await db.refresh(offer)
    return offer

@api_router.get("/listings/{listing_id}/offers", response_model=list[schemas.OfferOut], tags=["Offers"])
async def get_offers(listing_id: int, db: AsyncSession = Depends(get_db)):
    return (await db.scalars(select(BuyerOffer).where(BuyerOffer.listing_id == listing_id).order_by(desc(BuyerOffer.price_per_quintal)))).all()

@api_router.patch("/offers/{offer_id}/accept", response_model=schemas.OfferOut, tags=["Offers"])
async def accept_offer(offer_id: int, db: AsyncSession = Depends(get_db)):
    # MVP implementation. Production version must use SELECT ... FOR UPDATE
    # and validate farmer ownership from the authenticated principal.
    offer = await db.get(BuyerOffer, offer_id)
    if not offer or offer.status != OfferStatus.pending:
        raise HTTPException(404, "Pending offer not found")
    listing = await db.get(CropListing, offer.listing_id)
    if not listing or offer.quantity_quintals > listing.remaining_quintals:
        raise HTTPException(409, "Listing quantity is no longer available")
    offer.status = OfferStatus.accepted
    listing.remaining_quintals -= offer.quantity_quintals
    if listing.remaining_quintals <= 0:
        listing.status = ListingStatus.sold
    await db.commit()
    await db.refresh(offer)
    return offer

@api_router.post("/trucks", response_model=schemas.TruckOut, status_code=201, tags=["Transport"])
async def register_truck(payload: schemas.TruckCreate, db: AsyncSession = Depends(get_db)):
    owner = await db.get(User, payload.owner_id)
    if not owner or owner.role != UserRole.transporter:
        raise HTTPException(400, "A valid transporter account is required")
    truck = Truck(**payload.model_dump())
    db.add(truck)
    try:
        await db.commit()
    except Exception:
        await db.rollback()
        raise HTTPException(409, "Vehicle number already registered")
    await db.refresh(truck)
    return truck

@api_router.get("/trucks", response_model=list[schemas.TruckOut], tags=["Transport"])
async def search_trucks(state: str | None = None, district: str | None = None, min_capacity: float | None = None, db: AsyncSession = Depends(get_db)):
    stmt = select(Truck).where(Truck.is_available.is_(True))
    if state: stmt = stmt.where(Truck.current_state == state)
    if district: stmt = stmt.where(Truck.current_district == district)
    if min_capacity is not None: stmt = stmt.where(Truck.capacity_tonnes >= min_capacity)
    return (await db.scalars(stmt)).all()

@api_router.post("/transport-bookings", response_model=schemas.BookingOut, status_code=201, tags=["Transport"])
async def create_booking(payload: schemas.BookingCreate, db: AsyncSession = Depends(get_db)):
    truck = await db.get(Truck, payload.truck_id)
    listing = await db.get(CropListing, payload.listing_id)
    if not truck or not truck.is_available:
        raise HTTPException(409, "Truck is not available")
    if not listing or listing.status not in (ListingStatus.open, ListingStatus.partially_sold):
        raise HTTPException(404, "Active crop listing not found")
    if payload.quantity_tonnes > truck.capacity_tonnes:
        raise HTTPException(400, "Quantity exceeds truck capacity")
    booking = TransportBooking(**payload.model_dump())
    truck.is_available = False
    db.add(booking)
    await db.commit()
    await db.refresh(booking)
    return booking

@api_router.patch("/transport-bookings/{booking_id}/status", response_model=schemas.BookingOut, tags=["Transport"])
async def update_booking_status(booking_id: int, status: BookingStatus, db: AsyncSession = Depends(get_db)):
    booking = await db.get(TransportBooking, booking_id)
    if not booking:
        raise HTTPException(404, "Booking not found")
    booking.status = status
    if status in (BookingStatus.delivered, BookingStatus.cancelled):
        truck = await db.get(Truck, booking.truck_id)
        if truck:
            truck.is_available = True
    await db.commit()
    await db.refresh(booking)
    return booking

@api_router.post("/market-prices", response_model=schemas.MarketPriceOut, status_code=201, tags=["Market Prices"])
async def add_market_price(payload: schemas.MarketPriceCreate, db: AsyncSession = Depends(get_db)):
    if payload.min_price > payload.max_price:
        raise HTTPException(400, "Minimum price cannot exceed maximum price")
    if not payload.min_price <= payload.modal_price <= payload.max_price:
        raise HTTPException(400, "Modal price must be between minimum and maximum price")
    price = MarketPrice(**payload.model_dump())
    db.add(price)
    await db.commit()
    await db.refresh(price)
    return price

@api_router.get("/market-prices", response_model=list[schemas.MarketPriceOut], tags=["Market Prices"])
async def search_market_prices(
    crop_name: str,
    state: str | None = None,
    district: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    stmt = select(MarketPrice).where(MarketPrice.crop_name == crop_name)
    if state: stmt = stmt.where(MarketPrice.state == state)
    if district: stmt = stmt.where(MarketPrice.district == district)
    return (await db.scalars(stmt.order_by(desc(MarketPrice.price_date)).limit(500))).all()

@api_router.get("/market-prices/best-markets", tags=["Market Prices"])
async def best_markets(crop_name: str, state: str | None = None, db: AsyncSession = Depends(get_db)):
    stmt = select(MarketPrice).where(MarketPrice.crop_name == crop_name)
    if state: stmt = stmt.where(MarketPrice.state == state)
    rows = (await db.scalars(stmt.order_by(desc(MarketPrice.price_date)))).all()
    latest_by_market = {}
    for row in rows:
        key = (row.state, row.district, row.market_name)
        if key not in latest_by_market:
            latest_by_market[key] = row
    return [
        {"state": r.state, "district": r.district, "market": r.market_name,
         "date": r.price_date, "modal_price": r.modal_price}
        for r in sorted(latest_by_market.values(), key=lambda x: x.modal_price, reverse=True)
    ]
