from fastapi import APIRouter, Depends, HTTPException
from models.models import User
from sqlalchemy.orm import Session
from database.db import get_db
from schemas.order import (
    CustomerPackageUpdateRequest,
    GuestOrderRequest,
    OrderCreateRequest,
    PackageResponseSchema,
)
from services.order_service import OrderService
from deps import get_current_user

from typing import List
router = APIRouter(prefix="/orders", tags=["Orders"])

@router.post("/", summary="Új csomagfelvétel rögzítése")
def create_new_order(
    order_data: OrderCreateRequest, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return OrderService.create_order(
            db=db, order_data=order_data, current_user=current_user
        )
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"HIBA TÖRTÉNT A MENTÉS SORÁN: setError: {str(e)}")
        raise HTTPException(status_code=400, detail=f"setError: {str(e)}")


@router.post("/guest", summary="Csomagfeladás vendégként, belépés nélkül")
def create_guest_order(order_data: GuestOrderRequest, db: Session = Depends(get_db)):
    """A feladót az e-mail címe azonosítja: jelszó nélküli vendég felhasználóként
    tároljuk, így ha később ugyanezzel a címmel regisztrál, a csomagjai megmaradnak."""
    guest = OrderService.get_or_create_guest(db, order_data.sender)
    return OrderService.create_order(db=db, order_data=order_data, current_user=guest)


@router.get("/", response_model=List[PackageResponseSchema], summary="A saját csomagjaim listázása")
def get_packages(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """A bejelentkezett felhasználó feladott és érkező csomagjai.

    Az admin és a raktáros mindent lát, mindenki más csak a sajátját.
    """
    return OrderService.get_packages_for_user(db, current_user)


@router.get("/{package_id}", response_model=PackageResponseSchema, summary="Egyedi csomag lekérdezése ID alapján")
def get_package_details(
    package_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    package = OrderService.get_package_by_id(db=db, package_id=package_id)
    OrderService.ensure_can_view(package, current_user)
    return package


@router.patch("/{package_id}", response_model=PackageResponseSchema, summary="Előjegyzett csomag módosítása")
def update_own_package(
    package_id: int,
    request: CustomerPackageUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """A feladó módosíthatja az előjegyzést a tervezett felvétel előtti napig."""
    package = OrderService.get_package_by_id(db=db, package_id=package_id)
    return OrderService.update_own_package(db, package, request, current_user)