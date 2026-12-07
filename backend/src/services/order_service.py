import uuid
from fastapi import HTTPException
from services import package_service
from models.models import Contact, Package, PackageStatus, User, UserType
from repositories import user_repository
from sqlalchemy.orm import Session, joinedload

class OrderService:
    @staticmethod
    def get_or_create_guest(db: Session, sender) -> User:
        """A vendég feladó felhasználója (jelszó nélkül), e-mail cím alapján.

        Ha a címmel már van regisztrált fiók, nem adunk fel a nevében csomagot
        belépés nélkül: jelentkezzen be.
        """
        user = user_repository.get_user_by_email(db, sender.email)
        if user is None:
            user = User(
                name=sender.name,
                email=sender.email,
                password_hash=None,
                type=UserType.UNREGISTERED_CUSTOMER,
            )
            db.add(user)
            db.flush()
            return user

        if user.type == UserType.UNREGISTERED_CUSTOMER:
            return user

        raise HTTPException(
            status_code=409,
            detail="Ezzel az e-mail címmel már van fiók. Jelentkezz be, és úgy add fel a csomagot.",
        )

    @staticmethod
    def create_order(db: Session, order_data: OrderCreateRequest, current_user: User):
        # 1. Feladó kontakt mentése a CONTACTS táblába
        sender_contact = Contact(
            name=order_data.sender.name,
            email=order_data.sender.email,
            phone=order_data.sender.phone,
            zip_code=order_data.sender.zip,        # Frontend 'zip' -> DB 'zip_code'
            city=order_data.sender.city,
            street_address=order_data.sender.street  # Frontend 'street' -> DB 'street_address'
        )
        db.add(sender_contact)
        db.flush()  # ID generálásához

        # 2. Címzett kontakt mentése a CONTACTS táblába (mivel a delivery_contact_id kötelező a packages táblában)
        receiver_contact = Contact(
            name=order_data.receiver.name,
            email=order_data.receiver.email,
            phone=order_data.receiver.phone,
            zip_code=order_data.receiver.zip,        # Frontend 'zip' -> DB 'zip_code'
            city=order_data.receiver.city,
            street_address=order_data.receiver.street  # Frontend 'street' -> DB 'street_address'
        )
        db.add(receiver_contact)
        db.flush()

        # 3. Csomag (PACKAGE) mentése a PACKAGES táblába
        new_package = Package(
            tracking_id=uuid.uuid4(),
            pickup_contact_id=sender_contact.id,
            delivery_contact_id=receiver_contact.id,  # A modell alapján kötelező mező
            sender_id=current_user.user_id,
            receiver_id=None,
            size=order_data.package.size,
            weight=order_data.package.weight,
            pickup_date=order_data.package.pickup_date,
            pickup_time_slot=order_data.package.pickup_time_slot,
        )
        
        db.add(new_package)
        db.flush()
        package_service.add_event(
            db, new_package, current_user, PackageStatus.CREATED,
            comment="Csomag előjegyezve",
            )
        db.commit()

        return {
            "message": "Csomag sikeresen rögzítve!",
            "tracking_id": str(new_package.tracking_id),
            "package_id": new_package.id
        }


    @staticmethod
    def get_all_packages(db: Session):
        """Lekérdezi az összes csomagot az adatbázisból a kapcsolatokkal együtt."""
        return db.query(Package).all()

    @staticmethod
    def get_packages_for_user(db: Session, user: User):
        """A felhasználó feladott és érkező csomagjai.

        Az admin és a raktáros mindent lát. A címzettet a kézbesítési címhez
        tartozó email alapján is megtaláljuk, mert vendégfeladás esetén a
        receiver_id üres marad.
        """
        query = package_service._base_query(db)

        if user.type not in (UserType.ADMIN, UserType.WAREHOUSE_STAFF):
            query = query.filter(
                (Package.sender_id == user.user_id)
                | (Package.receiver_id == user.user_id)
                | (Package.delivery_contact.has(Contact.email == user.email))
            )

        return query.order_by(Package.id.desc()).all()

    @staticmethod
    def ensure_can_view(package: Package, user: User):
        """A saját csomagjain kívül csak az admin és a raktáros nézhet bele."""
        if user.type in (UserType.ADMIN, UserType.WAREHOUSE_STAFF):
            return

        own = (
            package.sender_id == user.user_id
            or package.receiver_id == user.user_id
            or (package.delivery_contact and package.delivery_contact.email == user.email)
        )
        if not own:
            raise HTTPException(status_code=403, detail="Ez nem a te csomagod")

    @staticmethod
    def update_own_package(db: Session, package: Package, data, user: User):
        """Előjegyzett csomag módosítása a feladó által."""
        if package.sender_id != user.user_id and user.type != UserType.ADMIN:
            raise HTTPException(
                status_code=403, detail="Csak a feladó módosíthatja a csomagot"
            )

        if not package_service.can_customer_modify(package):
            raise HTTPException(
                status_code=409,
                detail="A csomag már nem módosítható: legkésőbb a tervezett "
                       "felvétel előtti napig lehet változtatni rajta",
            )

        payload = data.model_dump(exclude_unset=True)

        contact_fields = {
            "delivery_name": "name",
            "delivery_zip": "zip_code",
            "delivery_city": "city",
            "delivery_street": "street_address",
            "delivery_phone": "phone",
        }
        for request_field, contact_field in contact_fields.items():
            value = payload.pop(request_field, None)
            if value is not None:
                setattr(package.delivery_contact, contact_field, value)

        for field, value in payload.items():
            if value is not None:
                setattr(package, field, value)

        db.commit()
        db.refresh(package)
        return package


    @staticmethod
    def get_package_by_id(db: Session, package_id: int):
        """Lekérdez egy adott csomagot ID alapján, beöltve a kapcsolódó kontaktokat és usereket is."""
        package = (
            db.query(Package)
            .options(
                joinedload(Package.pickup_contact),
                joinedload(Package.delivery_contact),
                joinedload(Package.sender),
                joinedload(Package.receiver)
            )
            .filter(Package.id == package_id)
            .first()
        )
        
        if not package:
            raise HTTPException(status_code=404, detail=f"A(z) {package_id} azonosítójú csomag nem található.")
        
        return package