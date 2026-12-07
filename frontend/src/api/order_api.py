from src.api.authed_api import AuthedAPI


class OrderAPI(AuthedAPI):
    def create_order(self, data: dict) -> tuple[bool, dict | str]:
        """POST /orders/ - csomagfeladás a bejelentkezett felhasználó nevében.

        Siker: (True, {"message", "tracking_id", "package_id"})
        Hiba:  (False, olvasható hibaüzenet)
        """
        return self._request("POST", "/orders/", json=data)

    def create_guest_order(self, data: dict) -> tuple[bool, dict | str]:
        """POST /orders/guest - csomagfeladás vendégként, belépés nélkül."""
        return self._request("POST", "/orders/guest", json=data)

    def list_my_packages(self) -> tuple[bool, list | str]:
        """GET /orders/ - a bejelentkezett felhasználó feladott és érkező csomagjai."""
        return self._request("GET", "/orders/")

    def get_package(self, package_id: int) -> tuple[bool, dict | str]:
        return self._request("GET", f"/orders/{package_id}")

    def update_package(self, package_id: int, **fields) -> tuple[bool, dict | str]:
        """Előjegyzett csomag módosítása a tervezett felvétel előtti napig."""
        payload = {key: value for key, value in fields.items() if value is not None}
        return self._request("PATCH", f"/orders/{package_id}", json=payload)

    def track(self, tracking_id: str) -> tuple[bool, dict | str]:
        """Csomagkövetés követőkóddal, bejelentkezés nélkül is működik."""
        return self._request("GET", f"/api/tracking/{tracking_id}")