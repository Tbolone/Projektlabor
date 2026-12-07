from datetime import date

import customtkinter as ctk
from src.api.order_api import OrderAPI

class CreateOrderView(ctk.CTkFrame):
    """A 'Create Order' (Csomagfeladás) menüpontra betöltődő űrlap nézet."""
    def __init__(self, master, controller=None):
        super().__init__(master, fg_color="transparent")
        self.controller = controller
        
        # Fő görgethető keret az űrlapnak
        self.scrollable_frame = ctk.CTkScrollableFrame(self, corner_radius=0, fg_color="transparent")
        self.scrollable_frame.pack(fill="both", expand=True)

        self.title_label = ctk.CTkLabel(
            self.scrollable_frame, 
            text="Csomag Adatfelvétel", 
            font=ctk.CTkFont(size=20, weight="bold")
        )
        self.title_label.pack(pady=(0, 15), anchor="w", padx=15)

        # --- 1. BLOKK: FELADÓ ADATAI ---
        self.sender_frame = self.create_section_frame("Feladó adatai")
        self.sender_name = self.add_form_field(self.sender_frame, "Név (Name):")
        self.sender_email = self.add_form_field(self.sender_frame, "E-mail cím:")
        self.sender_phone = self.add_form_field(self.sender_frame, "Telefonszám (Phone):")
        self.sender_zip = self.add_form_field(self.sender_frame, "Irányítószám (Zip code):")
        self.sender_city = self.add_form_field(self.sender_frame, "Város (City):")
        self.sender_street = self.add_form_field(self.sender_frame, "Utca, házszám (Street address):")

        # --- 2. BLOKK: CÍMZETT ADATAI ---
        self.recipient_frame = self.create_section_frame("Címzett adatai")
        self.recipient_name = self.add_form_field(self.recipient_frame, "Név (Name):")
        self.recipient_email = self.add_form_field(self.recipient_frame, "E-mail cím:")
        self.recipient_phone = self.add_form_field(self.recipient_frame, "Telefonszám (Phone):")
        self.recipient_zip = self.add_form_field(self.recipient_frame, "Irányítószám (Zip code):")
        self.recipient_city = self.add_form_field(self.recipient_frame, "Város (City):")
        self.recipient_street = self.add_form_field(self.recipient_frame, "Utca, házszám (Street address):")

        # --- 3. BLOKK: CSOMAG ÉS FELVÉTELI ADATAI ---
        self.package_frame = self.create_section_frame("Csomag és Felvételi adatok")
        
        self.package_size = self.add_dropdown_field(
            self.package_frame, "Méret (Size):", 
            ["S (Kisdoboz)", "M (Közepes)", "L (Nagy)", "XL (Extra nagy)"]
        )
        self.package_weight = self.add_form_field(self.package_frame, "Súly (kg - float):")
        self.pickup_date = self.add_form_field(self.package_frame, "Felvételi dátum (ÉÉÉÉ-HH-NN):")
        self.pickup_time_slot = self.add_dropdown_field(
            self.package_frame, "Felvételi idősáv:", 
            ["08:00 - 12:00", "12:00 - 16:00", "16:00 - 20:00"]
        )

        # Küldés gomb
        self.submit_btn = ctk.CTkButton(
            self.scrollable_frame, 
            text="Űrlap beküldése", 
            command=self.handle_submit,
            font=ctk.CTkFont(size=15, weight="bold"),
            height=40
        )
        self.submit_btn.pack(pady=(20, 5), fill="x", padx=15)

        # Visszajelzés: hibaüzenet, vagy siker esetén a követőkód (kimásolható)
        self.result_label = ctk.CTkLabel(self.scrollable_frame, text="", anchor="w", justify="left")
        self.result_label.pack(fill="x", padx=15)
        self.code_row = ctk.CTkFrame(self.scrollable_frame, fg_color="transparent")
        self.code_entry = ctk.CTkEntry(self.code_row, height=36, font=ctk.CTkFont(size=14, weight="bold"))
        self.code_entry.pack(side="left", expand=True, fill="x")
        self.copy_btn = ctk.CTkButton(self.code_row, text="Másolás", width=100, height=36,
                                      command=self.copy_code)
        self.copy_btn.pack(side="left", padx=(8, 0))

    def create_section_frame(self, title_text):
        frame = ctk.CTkFrame(self.scrollable_frame, corner_radius=8)
        frame.pack(fill="x", pady=10, padx=10)
        label = ctk.CTkLabel(frame, text=title_text, font=ctk.CTkFont(size=14, weight="bold"))
        label.pack(anchor="w", padx=15, pady=(10, 5))
        return frame

    def add_form_field(self, parent_frame, label_text):
        container = ctk.CTkFrame(parent_frame, fg_color="transparent")
        container.pack(fill="x", padx=15, pady=4)
        label = ctk.CTkLabel(container, text=label_text, width=220, anchor="w")
        label.pack(side="left")
        entry = ctk.CTkEntry(container)
        entry.pack(side="right", expand=True, fill="x")
        return entry

    def add_dropdown_field(self, parent_frame, label_text, values):
        container = ctk.CTkFrame(parent_frame, fg_color="transparent")
        container.pack(fill="x", padx=15, pady=4)
        label = ctk.CTkLabel(container, text=label_text, width=220, anchor="w")
        label.pack(side="left")
        dropdown = ctk.CTkOptionMenu(container, values=values)
        dropdown.pack(side="right", expand=True, fill="x")
        return dropdown

    def collect_data(self) -> dict:
        """Kinyeri és strukturálja az űrlap adatait."""
        try:
            weight_val = float(self.package_weight.get().strip().replace(',', '.')) if self.package_weight.get().strip() else 0.0
        except ValueError:
            weight_val = 0.0

        return {
            "sender": {
                "name": self.sender_name.get().strip(),
                "email": self.sender_email.get().strip(),
                "phone": self.sender_phone.get().strip(),
                "zip": self.sender_zip.get().strip(),
                "city": self.sender_city.get().strip(),
                "street": self.sender_street.get().strip()
            },
            "receiver": {
                "name": self.recipient_name.get().strip(),
                "email": self.recipient_email.get().strip(),
                "phone": self.recipient_phone.get().strip(),
                "zip": self.recipient_zip.get().strip(),
                "city": self.recipient_city.get().strip(),
                "street": self.recipient_street.get().strip()
            },
            "package": {
                "size": self.package_size.get(),
                "weight": weight_val,
                "pickup_date": self.pickup_date.get().strip() or None,
                "pickup_time_slot": self.pickup_time_slot.get(),
            }
        }

    @staticmethod
    def validate(data: dict) -> str | None:
        """Küldés előtti ellenőrzés; hibánál olvasható üzenetet ad vissza."""
        labels = {"name": "név", "email": "e-mail cím", "zip": "irányítószám",
                  "city": "város", "street": "utca, házszám"}
        for block, title in (("sender", "Feladó"), ("receiver", "Címzett")):
            for field, label in labels.items():
                if not data[block][field]:
                    return f"{title}: a(z) {label} kötelező."
            email = data[block]["email"]
            if "@" not in email or "." not in email.split("@")[-1]:
                return f"{title}: érvénytelen e-mail cím."
        if data["package"]["weight"] <= 0:
            return "A súly legyen pozitív szám (kg), például 2,5."
        if not data["package"]["pickup_date"]:
            return "A felvételi dátum kötelező (ÉÉÉÉ-HH-NN)."
        try:
            pickup = date.fromisoformat(data["package"]["pickup_date"])
        except ValueError:
            return "A felvételi dátum formátuma: ÉÉÉÉ-HH-NN (például 2026-12-15)."
        if pickup < date.today():
            return "A felvételi dátum nem lehet a múltban."
        return None

    def send(self, data: dict):
        """A bejelentkezett felhasználó nevében adja fel a csomagot."""
        api = OrderAPI()
        try:
            return api.create_order(data)
        finally:
            api.close()

    def handle_submit(self):
        data = self.collect_data()
        error = self.validate(data)
        if error:
            self.show_error(error)
            return

        self.submit_btn.configure(state="disabled", text="Küldés...")
        self.update_idletasks()
        try:
            ok, result = self.send(data)
        finally:
            self.submit_btn.configure(state="normal", text="Űrlap beküldése")

        if ok:
            self.show_success(result)
            self.clear_form()
        else:
            self.show_error(result)

    def show_error(self, message: str):
        self.code_row.pack_forget()
        self.result_label.configure(text=message, text_color="#dc2626")
        self._scroll_to_bottom()

    def show_success(self, result: dict):
        self.result_label.configure(
            text="A csomag rögzítve. Ezzel a követőkóddal követheted (jegyezd fel):",
            text_color="#16a34a",
        )
        self.code_entry.configure(state="normal")
        self.code_entry.delete(0, "end")
        self.code_entry.insert(0, result.get("tracking_id", ""))
        self.code_entry.configure(state="readonly")
        self.code_row.pack(fill="x", padx=15, pady=(4, 15))
        self._scroll_to_bottom()

    def copy_code(self):
        self.clipboard_clear()
        self.clipboard_append(self.code_entry.get())
        self.copy_btn.configure(text="Másolva")
        self.after(1500, lambda: self.copy_btn.configure(text="Másolás"))

    def clear_form(self):
        for entry in (self.sender_name, self.sender_email, self.sender_phone, self.sender_zip,
                      self.sender_city, self.sender_street, self.recipient_name,
                      self.recipient_email, self.recipient_phone, self.recipient_zip,
                      self.recipient_city, self.recipient_street, self.package_weight,
                      self.pickup_date):
            entry.delete(0, "end")

    def _scroll_to_bottom(self):
        try:
            self.update_idletasks()
            self.scrollable_frame._parent_canvas.yview_moveto(1.0)
        except Exception:
            pass
