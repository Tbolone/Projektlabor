import uuid
from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database.db import get_db
from models.models import PackageEvent, PackageStatus
from services import package_service

router = APIRouter(prefix="/api/tracking", tags=["Tracking"])


class TrackingEvent(BaseModel):
    status: PackageStatus
    timestamp: str
    comment: str | None = None


class TrackingResponse(BaseModel):
    """Vendégnek megjelenített adatok.

    Szándékosan nem tartalmaz nevet, email címet, telefonszámot és pontos címet:
    a követőkód birtokában bárki lekérheti.
    """
    tracking_id: str
    current_status: PackageStatus
    size: str
    weight: float
    pickup_date: date
    pickup_time_slot: str
    delivery_city: str
    delivery_zip_code: str
    events: list[TrackingEvent]


@router.get("/{tracking_id}", response_model=TrackingResponse)
def track_package(tracking_id: str, db: Session = Depends(get_db)):
    """Csomagkövetés követőkóddal, bejelentkezés nélkül."""
    # Érvénytelen alakú kód esetén az adatbázis hibát dobna, ezért előbb ellenőrizzük
    try:
        code = uuid.UUID(tracking_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Nincs csomag ezzel az azonosítóval")

    # UUID objektumot adunk tovább: SQLite alatt szöveggel a lekérdezés elszállna
    package = package_service.get_package_by_tracking_id(db, code)

    events = (
        db.query(PackageEvent)
        .filter(PackageEvent.package_id == package.id)
        .order_by(PackageEvent.timestamp.desc())
        .all()
    )

    return TrackingResponse(
        tracking_id=str(package.tracking_id),
        current_status=package.current_status,
        size=package.size,
        weight=package.weight,
        pickup_date=package.pickup_date,
        pickup_time_slot=package.pickup_time_slot,
        delivery_city=package.delivery_contact.city,
        delivery_zip_code=package.delivery_contact.zip_code,
        events=[
            TrackingEvent(
                status=event.status,
                timestamp=event.timestamp.strftime("%Y-%m-%d %H:%M"),
                comment=event.comment,
            )
            for event in events
        ],
    )
