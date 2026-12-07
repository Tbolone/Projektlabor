from pydantic import BaseModel, ConfigDict, EmailStr, Field, UUID4, field_validator
from typing import Optional, List
from datetime import date

class ContactSchema(BaseModel):
    name: str
    email: str
    phone: Optional[str] = None
    zip: str  # DB-ben zip_code
    city: str
    street: str  # DB-ben street_address

class PackageCreateSchema(BaseModel):
    size: str
    weight: float
    pickup_date: Optional[date] = None
    pickup_time_slot: str

class OrderCreateRequest(BaseModel):
    sender: ContactSchema
    receiver: ContactSchema
    package: PackageCreateSchema

class GuestContactSchema(ContactSchema):
    """Vendégfeladásnál szigorúbb ellenőrzés: itt az e-mail cím azonosítja a feladót."""
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=150)
    email: EmailStr
    zip: str = Field(min_length=1, max_length=20)
    city: str = Field(min_length=1, max_length=100)
    street: str = Field(min_length=1, max_length=255)

class GuestPackageCreateSchema(PackageCreateSchema):
    weight: float = Field(gt=0)
    pickup_date: date  # az adatbázisban kötelező

    @field_validator("pickup_date")
    @classmethod
    def not_in_past(cls, value: date) -> date:
        if value < date.today():
            raise ValueError("A felvételi dátum nem lehet a múltban")
        return value

class GuestOrderRequest(OrderCreateRequest):
    sender: GuestContactSchema
    receiver: GuestContactSchema
    package: GuestPackageCreateSchema

class UserResponseSchema(BaseModel):
    user_id: int
    name: str
    email: str

    class Config:
        from_attributes = True

class ContactResponseSchema(BaseModel):
    id: int
    name: str
    email: str
    phone: str
    zip_code: str
    city: str
    street_address: str

    class Config:
        from_attributes = True

class PackageResponseSchema(BaseModel):
    id: int
    tracking_id: UUID4
    size: str
    weight: float
    pickup_date: date
    pickup_time_slot: str
    current_status: str

    pickup_contact: Optional[ContactResponseSchema] = None
    delivery_contact: Optional[ContactResponseSchema] = None

    # Küldő és fogadó felhasználó (User) adatai
    sender: Optional[UserResponseSchema] = None
    receiver: Optional[UserResponseSchema] = None

    class Config:
        from_attributes = True

class CustomerPackageUpdateRequest(BaseModel):
    """Amit a feladó módosíthat az előjegyzett csomagon.

    A specifikáció szerint: átvételi idősáv, szállítási cím és méret.
    """
    size: Optional[str] = None
    weight: Optional[float] = None
    pickup_time_slot: Optional[str] = None
    pickup_date: Optional[date] = None
    delivery_name: Optional[str] = None
    delivery_zip: Optional[str] = None
    delivery_city: Optional[str] = None
    delivery_street: Optional[str] = None
    delivery_phone: Optional[str] = None
