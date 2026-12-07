"""A specifikacio minden szerepkorenek vegigellenorzese."""
import uuid
from datetime import date, timedelta

import httpx

c = httpx.Client(base_url="http://localhost:8000", timeout=15.0)
results = []


def check(label, actual, expected):
    ok = actual == expected
    results.append((ok, label))
    print(f"{'OK  ' if ok else 'HIBA'} {label}: {actual!r} (vart: {expected!r})")


def login(email, password):
    r = c.post("/api/auth/login", json={"email": email, "password": password})
    if r.status_code != 200:
        return None
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


print("=" * 70)
print("1. REGISZTRACIO")
print("=" * 70)
suffix = uuid.uuid4().hex[:8]
cust_email = f"ugyfel_{suffix}@test.hu"
r = c.post("/api/auth/register", json={
    "email": cust_email, "name": "Teszt Ugyfel", "password": "jelszo123"})
check("regisztracio", r.status_code, 201)
check("ismetelt regisztracio", c.post("/api/auth/register", json={
    "email": cust_email, "name": "Teszt Ugyfel", "password": "jelszo123"}).status_code, 409)
check("rovid jelszo", c.post("/api/auth/register", json={
    "email": f"x{suffix}@test.hu", "name": "X", "password": "rov"}).status_code, 422)
check("hibas email", c.post("/api/auth/register", json={
    "email": "nememail", "name": "X", "password": "jelszo123"}).status_code, 422)

customer = login(cust_email, "jelszo123")
check("belepes az uj fiokkal", customer is not None, True)
admin = login("admin@test.hu", "admin")
courier_h = login("futar@test.hu", "futar")
check("admin belepes", admin is not None, True)
check("futar belepes", courier_h is not None, True)

print()
print("=" * 70)
print("2. ADMIN: FUTAR FELVETELE (futar regisztralas)")
print("=" * 70)
r = c.post("/api/admin/couriers", headers=admin, json={
    "name": f"Uj Futar {suffix}", "email": f"ujfutar_{suffix}@test.hu",
    "password": "futar123", "max_capacity": 150, "vehicle_plate_number": f"UF-{suffix[:3]}"})
check("futar letrehozasa", r.status_code, 201)
new_courier = r.json()
new_courier_id = new_courier["id"]
check("futar belepese az uj fiokkal", login(f"ujfutar_{suffix}@test.hu", "futar123") is not None, True)

print()
print("=" * 70)
print("3. ADMIN: RAKTAROS LETREHOZASA")
print("=" * 70)
r = c.post("/api/admin/users", headers=admin, json={
    "name": f"Raktaros {suffix}", "email": f"raktaros_{suffix}@test.hu",
    "password": "raktar123", "type": "warehouse_staff"})
check("raktaros letrehozasa", r.status_code, 201)
staff = login(f"raktaros_{suffix}@test.hu", "raktar123")
check("raktaros belepes", staff is not None, True)

print()
print("=" * 70)
print("4. UGYFEL: CSOMAGFELADAS")
print("=" * 70)
pickup_day = date.today() + timedelta(days=3)
r = c.post("/orders/", headers=customer, json={
    "sender": {"name": "Teszt Ugyfel", "email": cust_email, "phone": "+36301111111",
               "zip": "1011", "city": "Budapest", "street": "Fo utca 1."},
    "receiver": {"name": "Cimzett Cecil", "email": f"cimzett_{suffix}@test.hu",
                 "phone": "+36302222222", "zip": "4025", "city": "Debrecen",
                 "street": "Piac utca 2."},
    "package": {"size": "M", "weight": 4.5, "pickup_date": str(pickup_day),
                "pickup_time_slot": "08:00-12:00"}})
check("csomagfeladas", r.status_code, 200)
order = r.json()
tracking_id = order["tracking_id"]
package_id = order["package_id"]
print(f"     koveto azonosito: {tracking_id}")

print()
print("=" * 70)
print("5. VENDEG CSOMAGKOVETES (bejelentkezes nelkul)")
print("=" * 70)
r = c.get(f"/api/tracking/{tracking_id}")
check("kovetes kodmal", r.status_code, 200)
tracked = r.json()
check("  allapot", tracked["current_status"], "created")
check("  celvaros lathato", tracked["delivery_city"], "Debrecen")
check("  esemenytortenet", len(tracked["events"]) >= 1, True)
check("  nem szivarog email", "email" in str(tracked).lower(), False)
check("ervenytelen kod", c.get("/api/tracking/nemletezo").status_code, 404)
check("ismeretlen kod", c.get(f"/api/tracking/{uuid.uuid4()}").status_code, 404)

print()
print("=" * 70)
print("6. UGYFEL: SAJAT CSOMAGOK ES MODOSITAS")
print("=" * 70)
mine = c.get("/orders/", headers=customer).json()
check("sajat csomagok listaja", any(p["id"] == package_id for p in mine), True)
check("csak a sajatjat latja", all(
    p["sender"] is None or p["sender"]["email"] == cust_email
    or (p["delivery_contact"] and p["delivery_contact"]["email"] == cust_email)
    for p in mine), True)
check("bejelentkezes nelkul nem listazhato", c.get("/orders/").status_code, 401)

r = c.patch(f"/orders/{package_id}", headers=customer, json={
    "pickup_time_slot": "12:00-16:00", "size": "L",
    "delivery_city": "Szeged", "delivery_street": "Kossuth ter 3."})
check("modositas felvetel elott", r.status_code, 200)
updated = r.json()
check("  uj idosav", updated["pickup_time_slot"], "12:00-16:00")
check("  uj meret", updated["size"], "L")
check("  uj varos", updated["delivery_contact"]["city"], "Szeged")

# Mas felhasznalo nem modosithatja es nem is latja
other_email = f"masik_{suffix}@test.hu"
c.post("/api/auth/register", json={"email": other_email, "name": "Masik", "password": "jelszo123"})
other = login(other_email, "jelszo123")
check("mas nem modosithatja", c.patch(f"/orders/{package_id}", headers=other,
                                      json={"size": "S"}).status_code, 403)
check("mas nem nezheti meg", c.get(f"/orders/{package_id}", headers=other).status_code, 403)

print()
print("=" * 70)
print("7. RAKTAROS: KIOSZTAS ES RAKTARI MUVELETEK")
print("=" * 70)
check("raktaros latja a csomagokat", c.get("/api/warehouse/packages", headers=staff).status_code, 200)
check("ugyfel nem erheti el a raktarat", c.get("/api/warehouse/packages", headers=customer).status_code, 403)
couriers = c.get("/api/warehouse/couriers", headers=staff).json()
check("raktaros latja a futarokat", len(couriers) > 0, True)

r = c.post(f"/api/warehouse/packages/{package_id}/assign", headers=staff,
           json={"courier_id": 1, "stage": "pickup"})
check("felveteli futar kijelolese", r.status_code, 200)
check("  allapot", r.json()["current_status"], "assigned_for_pickup")

# A kijelolt futar elindul -> a raktaros mar nem modosithat
c.post(f"/api/courier/packages/{package_id}/start-pickup", headers=courier_h, json={})
check("elindult futar athelyezese TILOS",
      c.post(f"/api/warehouse/packages/{package_id}/assign", headers=staff,
             json={"courier_id": new_courier_id, "stage": "pickup"}).status_code, 409)
check("az admin viszont athelyezheti",
      c.post(f"/api/admin/packages/{package_id}/assign", headers=admin,
             json={"courier_id": 1, "stage": "pickup"}).status_code, 200)

print()
print("=" * 70)
print("8. FUTAR: TELJES ELETUT")
print("=" * 70)


def status_of(pid):
    return c.get(f"/api/admin/packages/{pid}", headers=admin).json()["current_status"]


c.post(f"/api/courier/packages/{package_id}/pickup", headers=courier_h, json={})
check("felvetel rogzitese", status_of(package_id), "picked_up")

r = c.post(f"/api/warehouse/packages/{package_id}/receive", headers=staff, json={})
check("raktaros beveteleze", r.status_code, 200)
check("  allapot", status_of(package_id), "in_warehouse")

r = c.post(f"/api/warehouse/packages/{package_id}/assign", headers=staff,
           json={"courier_id": 1, "stage": "delivery"})
check("kiszallito futar kijelolese", r.status_code, 200)
check("  allapot", status_of(package_id), "assigned_for_delivery")

c.post(f"/api/courier/packages/{package_id}/start-delivery", headers=courier_h, json={})
check("kiszallitas inditasa", status_of(package_id), "out_for_delivery")
c.post(f"/api/courier/packages/{package_id}/deliver", headers=courier_h, json={})
check("kezbesites", status_of(package_id), "delivered")

check("lezart csomag ujra felvetele TILOS",
      c.post(f"/api/courier/packages/{package_id}/pickup", headers=courier_h, json={}).status_code, 409)
check("kezbesitett csomag mar nem modosithato",
      c.patch(f"/orders/{package_id}", headers=customer, json={"size": "S"}).status_code, 409)

print()
print("=" * 70)
print("9. FUTAR: SAJAT ADATOK ES TORTENET")
print("=" * 70)
profile = c.get("/api/courier/me", headers=courier_h).json()
check("futar profil", "vehicle_plate_number" in profile, True)
for period in ("day", "week", "month"):
    check(f"tortenet {period}", c.get(f"/api/courier/history?period={period}",
                                      headers=courier_h).status_code, 200)
check("elerhetoseg atallitasa",
      c.patch("/api/courier/me/availability", headers=courier_h,
              json={"is_available": True}).status_code, 200)

print()
print("=" * 70)
print("10. ADMIN: STATISZTIKAK")
print("=" * 70)
stats = c.get("/api/admin/stats", headers=admin).json()
check("osszes csomag", stats["total_packages"] > 0, True)
check("raktar pillanatkep", "in_warehouse" in stats["warehouse"], True)
check("historikus kihasznaltsag", len(stats["warehouse_history"]) > 0, True)
check("futar statisztika", len(stats["couriers"]) > 0, True)
check("  csomag/nap mero", "packages_per_day" in stats["couriers"][0], True)
check("  atlag kiszallitasi ido", "avg_delivery_hours" in stats["couriers"][0], True)

print()
print("=" * 70)
print("11. TAKARITAS")
print("=" * 70)
check("futar torlese", c.delete(f"/api/admin/couriers/{new_courier_id}",
                                headers=admin).status_code, 204)
for email in (cust_email, other_email, f"raktaros_{suffix}@test.hu"):
    users = c.get(f"/api/admin/users?search={email}", headers=admin).json()
    if users:
        c.delete(f"/api/admin/users/{users[0]['user_id']}", headers=admin)
print("     teszt felhasznalok torolve")

print()
print("=" * 70)
failed = [label for ok, label in results if not ok]
print(f"OSSZESEN: {sum(1 for ok, _ in results if ok)} / {len(results)} rendben")
if failed:
    print("\nHIBAS ESETEK:")
    for label in failed:
        print("  -", label)
