"""A vendég csomagfeladás ellenőrzése (belépés nélkül, majd regisztráció ugyanazzal a címmel).

Futtatás: elindított backend mellett, a frontend mappából:
    uv run python ../tests/vendeg_test.py
"""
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
    return {"Authorization": f"Bearer {r.json()['access_token']}"} if r.status_code == 200 else None


suffix = uuid.uuid4().hex[:8]
guest_email = f"vendeg_{suffix}@test.hu"
tomorrow = (date.today() + timedelta(days=2)).isoformat()


def order(sender_email, **package):
    return {
        "sender": {"name": "Vendeg Elek", "email": sender_email, "phone": "+36301112233",
                   "zip": "8200", "city": "Veszprem", "street": "Egyetem u. 10."},
        "receiver": {"name": "Cimzett Cecil", "email": f"cimzett_{suffix}@test.hu",
                     "phone": "+36302223344", "zip": "9021", "city": "Gyor", "street": "Fo ter 1."},
        "package": {"size": "M (Közepes)", "weight": 2.5, "pickup_date": tomorrow,
                    "pickup_time_slot": "08:00 - 12:00", **package},
    }


print("--- feladas belepes nelkul ---")
r = c.post("/orders/guest", json=order(guest_email))
check("vendeg feladas token nelkul", r.status_code, 200)
first = r.json()
check("kovetokod a valaszban", len(first.get("tracking_id", "")), 36)

r = c.get(f"/api/tracking/{first['tracking_id']}")
check("a csomag kovetheto", r.status_code, 200)
check("allapot: elojegyezve", r.json().get("current_status"), "created")

r = c.post("/orders/guest", json=order(guest_email, weight=1.0))
check("masodik feladas ugyanazzal a cimmel", r.status_code, 200)
second = r.json()

print("\n--- hibas adatok ---")
check("hibas e-mail cim", c.post("/orders/guest", json=order("nem-email")).status_code, 422)
bad = order(guest_email); bad["sender"]["name"] = "   "
check("ures nev", c.post("/orders/guest", json=bad).status_code, 422)
check("nulla suly", c.post("/orders/guest", json=order(guest_email, weight=0)).status_code, 422)
past = (date.today() - timedelta(days=1)).isoformat()
check("multbeli datum", c.post("/orders/guest", json=order(guest_email, pickup_date=past)).status_code, 422)
check("hianyzo datum", c.post("/orders/guest", json=order(guest_email, pickup_date=None)).status_code, 422)

print("\n--- regisztralt cimmel nem lehet vendegkent feladni ---")
reg_email = f"regisztralt_{suffix}@test.hu"
c.post("/api/auth/register", json={"email": reg_email, "name": "Reg Elek", "password": "jelszo123"})
check("regisztralt cim vendegkent", c.post("/orders/guest", json=order(reg_email)).status_code, 409)

print("\n--- kesobbi regisztracio ugyanazzal a cimmel ---")
check("vendeg nem tud belepni jelszo nelkul",
      c.post("/api/auth/login", json={"email": guest_email, "password": "barmi123"}).status_code, 401)
r = c.post("/api/auth/register", json={"email": guest_email, "name": "Vendeg Elek", "password": "jelszo123"})
check("regisztracio a vendeg cimmel", r.status_code, 201)
headers = login(guest_email, "jelszo123")
check("belepes az uj fiokkal", headers is not None, True)
mine = {p["id"] for p in c.get("/orders/", headers=headers).json()}
check("a vendegkent feladott csomagok a fiokban", {first["package_id"], second["package_id"]} <= mine, True)
check("ujra regisztralni mar nem lehet",
      c.post("/api/auth/register", json={"email": guest_email, "name": "X", "password": "jelszo123"}).status_code, 409)

print("\n--- takaritas ---")
admin = login("admin@test.hu", "admin")
for package_id in (first["package_id"], second["package_id"]):
    c.delete(f"/api/admin/packages/{package_id}", headers=admin)
for email in (guest_email, reg_email):
    users = c.get(f"/api/admin/users?search={email}", headers=admin).json()
    if users:
        c.delete(f"/api/admin/users/{users[0]['user_id']}", headers=admin)

print()
print(f"OSSZESEN: {sum(1 for ok, _ in results if ok)} / {len(results)} rendben")
