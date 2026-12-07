"""Csomagkövetés követőkóddal, bejelentkezés nélkül.

Vendég feladó és vendég címzett egyaránt innen követheti a csomagot.
"""
import customtkinter as ctk

from src.api.order_api import OrderAPI
from src.views.widgets import status_color, status_label


class TrackingView(ctk.CTkFrame):
    def __init__(self, master, controller):
        super().__init__(master)
        self.controller = controller
        self.api = OrderAPI()

        self.grid_rowconfigure(3, weight=1)
        self.grid_columnconfigure(0, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=30, pady=(25, 5))
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header, text="Csomagkövetés",
            font=ctk.CTkFont(size=24, weight="bold"), anchor="w",
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            header, text="← Vissza a belépéshez", width=180, height=32,
            fg_color="transparent", border_width=1, text_color=("gray10", "gray90"),
            command=lambda: self.controller.show_view("login"),
        ).grid(row=0, column=1, sticky="e")

        ctk.CTkLabel(
            self,
            text="Írd be a csomagfeladáskor kapott követőkódot. Belépés nem szükséges.",
            text_color=("gray40", "gray60"), anchor="w",
        ).grid(row=1, column=0, sticky="w", padx=30, pady=(0, 12))

        search = ctk.CTkFrame(self, fg_color="transparent")
        search.grid(row=2, column=0, sticky="ew", padx=30)
        search.grid_columnconfigure(0, weight=1)

        self.code_entry = ctk.CTkEntry(
            search, placeholder_text="Követőkód (például 3e40cf37-c2a6-46ba-a0c5-f8f0a441e6f2)",
            height=40,
        )
        self.code_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.code_entry.bind("<Return>", lambda event: self.track())

        self.track_btn = ctk.CTkButton(search, text="Keresés", width=130, height=40,
                                       command=self.track)
        self.track_btn.grid(row=0, column=1)

        self.result = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.result.grid(row=3, column=0, sticky="nsew", padx=30, pady=15)
        self.result.grid_columnconfigure(0, weight=1)

        self._message("A találat itt fog megjelenni.")

    def _message(self, text, error=False):
        for child in self.result.winfo_children():
            child.destroy()
        ctk.CTkLabel(
            self.result, text=text, anchor="w", justify="left",
            text_color="#dc2626" if error else ("gray40", "gray60"),
        ).grid(row=0, column=0, sticky="w", pady=10)

    def track(self):
        code = self.code_entry.get().strip()
        if not code:
            self._message("Add meg a követőkódot.", error=True)
            return

        self.track_btn.configure(state="disabled", text="Keresés...")
        try:
            ok, data = self.api.track(code)
        finally:
            self.track_btn.configure(state="normal", text="Keresés")

        if not ok:
            self._message(str(data), error=True)
            return

        self._show(data)

    def _show(self, data):
        for child in self.result.winfo_children():
            child.destroy()

        status = data["current_status"]

        card = ctk.CTkFrame(self.result, corner_radius=8)
        card.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            card, text=status_label(status), text_color=status_color(status),
            font=ctk.CTkFont(size=20, weight="bold"), anchor="w",
        ).grid(row=0, column=0, sticky="w", padx=20, pady=(16, 2))

        ctk.CTkLabel(
            card,
            text=(f"Követőkód: {data['tracking_id']}\n"
                  f"Méret: {data['size']}   ·   Súly: {data['weight']} kg\n"
                  f"Tervezett felvétel: {data['pickup_date']} ({data['pickup_time_slot']})\n"
                  f"Kézbesítés ide: {data['delivery_zip_code']} {data['delivery_city']}"),
            justify="left", anchor="w",
        ).grid(row=1, column=0, sticky="w", padx=20, pady=(0, 16))

        ctk.CTkLabel(
            self.result, text="A csomag útja",
            font=ctk.CTkFont(size=15, weight="bold"), anchor="w",
        ).grid(row=1, column=0, sticky="w", pady=(0, 6))

        for index, event in enumerate(data.get("events", []), start=2):
            row = ctk.CTkFrame(self.result, corner_radius=6)
            row.grid(row=index, column=0, sticky="ew", pady=2)
            row.grid_columnconfigure(1, weight=1)

            ctk.CTkLabel(row, text=event["timestamp"], width=130, anchor="w",
                         text_color=("gray40", "gray60")).grid(
                row=0, column=0, padx=(14, 8), pady=8, sticky="w")
            ctk.CTkLabel(row, text=status_label(event["status"]), anchor="w",
                         text_color=status_color(event["status"])).grid(
                row=0, column=1, padx=8, pady=8, sticky="w")

    def on_show(self):
        """Belépés nélküli képernyő, nincs mit frissíteni."""
