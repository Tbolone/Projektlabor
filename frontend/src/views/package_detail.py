import customtkinter as ctk
from src.api.order_api import OrderAPI
from src.views.widgets import FormDialog


class PackageDetailView(ctk.CTkFrame):
    """A kiválasztott csomag adatait ID alapján lekérdező és megjelenítő nézet."""
    def __init__(self, master, package_id, controller=None):
        super().__init__(master, fg_color="transparent")
        self.package_id = package_id
        self.controller = controller
        self.load_error = None

        # Fő görgethető keret
        self.scrollable_frame = ctk.CTkScrollableFrame(self, corner_radius=0, fg_color="transparent")
        self.scrollable_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Adat lekérése API-n keresztül az induláskor (Initial load)
        self.package_data = self.fetch_package_details()

        # UI felépítése a kapott adatok alapján
        self.build_ui()

    def fetch_package_details(self):
        """Lekéri az egyedi csomag adatait a backendről a megadott ID alapján."""
        ok, data = OrderAPI().get_package(self.package_id)
        if ok:
            return data

        self.load_error = str(data)
        return None

    def build_ui(self):
        """Felépíti a felületet a lekért adatokkal."""
        # Címsor és Vissza gomb
        top_bar = ctk.CTkFrame(self.scrollable_frame, fg_color="transparent")
        top_bar.pack(fill="x", pady=(0, 15))

        title_text = f"Csomag Részletek (ID: {self.package_id})"
        if self.package_data:
            title_text = f"Csomag Részletek (ID: {self.package_data.get('id')})"

        self.title_label = ctk.CTkLabel(
            top_bar, 
            text=title_text, 
            font=ctk.CTkFont(size=22, weight="bold")
        )
        self.title_label.pack(side="left")

        self.back_btn = ctk.CTkButton(
            top_bar, 
            text="← Vissza a listához", 
            width=130, 
            command=self.go_back
        )
        self.back_btn.pack(side="right")

        if not self.package_data:
            err_lbl = ctk.CTkLabel(self.scrollable_frame, text=self.load_error or "Nem sikerült betölteni a csomag adatait a szerverről.", text_color="red", font=ctk.CTkFont(size=14))
            err_lbl.pack(pady=30)
            return

        # Módosítás: a backend engedi a tervezett felvétel előtti naptári napig
        self.modify_btn = ctk.CTkButton(
            top_bar, text="✏  Módosítás", width=130, command=self.modify_package
        )
        self.modify_btn.pack(side="right", padx=(0, 10))

        self.status_label = ctk.CTkLabel(self.scrollable_frame, text="", anchor="w")
        self.status_label.pack(fill="x", pady=(0, 6))

        # --- 1. Csomag alapadatok kártya ---
        self.create_info_card("Csomag Alapadatok", [
            ("Tracking ID:", str(self.package_data.get("tracking_id"))),
            ("Méret:", str(self.package_data.get("size"))),
            ("Súly:", f"{self.package_data.get('weight')} kg"),
            ("Felvételi Dátum:", str(self.package_data.get("pickup_date"))),
            ("Felvételi Idősáv:", str(self.package_data.get("pickup_time_slot"))),
            ("Jelenlegi Státusz:", str(self.package_data.get("current_status"))),
        ])

        # --- 2. Feladó (Pickup) kontakt adatok kártya ---
        p_contact = self.package_data.get("pickup_contact") or {}
        self.create_info_card("Feladó Kontakt Adatok", [
            ("Név:", p_contact.get("name", "N/A")),
            ("Email:", p_contact.get("email", "N/A")),
            ("Telefonszám:", p_contact.get("phone", "N/A")),
            ("Irányítószám:", p_contact.get("zip_code", "N/A")),
            ("Város:", p_contact.get("city", "N/A")),
            ("Utca, házszám:", p_contact.get("street_address", "N/A")),
        ])

        # --- 3. Címzett / Fogadó (Delivery) kontakt adatok kártya ---
        d_contact = self.package_data.get("delivery_contact") or {}
        self.create_info_card("Címzett Kontakt Adatok", [
            ("Név:", d_contact.get("name", "N/A")),
            ("Email:", d_contact.get("email", "N/A")),
            ("Telefonszám:", d_contact.get("phone", "N/A")),
            ("Irányítószám:", d_contact.get("zip_code", "N/A")),
            ("Város:", d_contact.get("city", "N/A")),
            ("Utca, házszám:", d_contact.get("street_address", "N/A")),
        ])

    def create_info_card(self, title, items):
        """Segédfüggvény egy vizuális kártya létrehozásához az adatoknak."""
        card = ctk.CTkFrame(self.scrollable_frame, corner_radius=8)
        card.pack(fill="x", pady=10, padx=5)

        title_lbl = ctk.CTkLabel(card, text=title, font=ctk.CTkFont(size=16, weight="bold"))
        title_lbl.pack(anchor="w", padx=15, pady=(12, 8))

        for label_text, value_text in items:
            row = ctk.CTkFrame(card, fg_color="transparent")
            row.pack(fill="x", padx=15, pady=3)

            lbl = ctk.CTkLabel(row, text=label_text, width=160, anchor="w", font=ctk.CTkFont(weight="bold"))
            lbl.pack(side="left")

            val = ctk.CTkLabel(row, text=value_text, anchor="w")
            val.pack(side="left", expand=True, fill="x")

        ctk.CTkLabel(card, text="", height=5).pack()

    def modify_package(self):
        """Az előjegyzett csomag módosítása: idősáv, méret és szállítási cím."""
        package = self.package_data
        delivery = package.get("delivery_contact") or {}

        dialog = FormDialog(
            self,
            f"Csomag módosítása — #{package['id']}",
            [
                ("size", "Méret", "text", package.get("size", ""), None),
                ("weight", "Súly (kg)", "number", package.get("weight", ""), None),
                ("pickup_time_slot", "Átvételi idősáv", "text",
                 package.get("pickup_time_slot", ""), None),
                ("delivery_name", "Címzett neve", "text", delivery.get("name", ""), None),
                ("delivery_zip", "Irányítószám", "text", delivery.get("zip_code", ""), None),
                ("delivery_city", "Város", "text", delivery.get("city", ""), None),
                ("delivery_street", "Utca, házszám", "text",
                 delivery.get("street_address", ""), None),
            ],
            submit_text="Mentés",
        )
        values = dialog.show()
        if values is None:
            return

        try:
            weight = float(values["weight"].replace(",", ".")) if values["weight"] else None
        except ValueError:
            self.status_label.configure(text="A súlynak számnak kell lennie.", text_color="#dc2626")
            return

        ok, data = OrderAPI().update_package(
            package["id"],
            size=values["size"] or None,
            weight=weight,
            pickup_time_slot=values["pickup_time_slot"] or None,
            delivery_name=values["delivery_name"] or None,
            delivery_zip=values["delivery_zip"] or None,
            delivery_city=values["delivery_city"] or None,
            delivery_street=values["delivery_street"] or None,
        )

        if not ok:
            self.status_label.configure(text=str(data), text_color="#dc2626")
            return

        # Újratöltjük a nézetet a mentett adatokkal
        self.package_data = data
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        self.build_ui()
        self.status_label.configure(text="A módosítás elmentve.", text_color="#16a34a")

    def go_back(self):
        """Visszanavigál a csomaglistához."""
        main_layout = self.master
        while main_layout and not hasattr(main_layout, "load_package_list"):
            main_layout = main_layout.master

        if main_layout and hasattr(main_layout, "load_package_list"):
            main_layout.load_package_list()