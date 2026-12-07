"""Csomagfeladás vendégként, belépés nélkül.

Ugyanaz az űrlap, mint a bejelentkezett ügyfélnél, csak a vendég végpontra küld,
és a végén egy gombbal rögtön meg lehet nyitni a csomag követését.
"""
import customtkinter as ctk

from src.api.order_api import OrderAPI
from src.views.create_order import CreateOrderView


class GuestOrderView(CreateOrderView):
    def __init__(self, master, controller):
        super().__init__(master, controller)
        self.title_label.configure(text="Csomagfeladás vendégként")

        header = ctk.CTkFrame(self, fg_color="transparent")
        # A görgethető rész egy belső keretbe van csomagolva, ezért "before"-ral nem lehet elé tenni:
        # levesszük, kirakjuk a fejlécet, majd visszatesszük alá.
        self.scrollable_frame.pack_forget()
        header.pack(fill="x", padx=25, pady=(15, 10))
        self.scrollable_frame.pack(fill="both", expand=True)
        ctk.CTkLabel(
            header,
            text="Belépés nélkül is feladhatsz csomagot. A követőkódot a végén kapod meg, "
                 "azzal bármikor követheted. Ha később ugyanezzel az e-mail címmel regisztrálsz, "
                 "a csomag a fiókodban is megjelenik.",
            text_color=("gray40", "gray60"), anchor="w", justify="left", wraplength=620,
        ).pack(side="left", fill="x", expand=True)
        ctk.CTkButton(
            header, text="← Vissza a belépéshez", width=180, height=32,
            fg_color="transparent", border_width=1, text_color=("gray10", "gray90"),
            command=lambda: self.controller.show_view("login"),
        ).pack(side="right", padx=(10, 0))

        self.track_btn = ctk.CTkButton(self.code_row, text="Csomag követése", width=150, height=36,
                                       command=self.open_tracking)
        self.track_btn.pack(side="left", padx=(8, 0))

    def send(self, data: dict):
        api = OrderAPI()
        try:
            return api.create_guest_order(data)
        finally:
            api.close()

    def open_tracking(self):
        """A követés képernyőre lép, a kapott kóddal kitöltve."""
        code = self.code_entry.get()
        tracking = self.controller.views["tracking"]
        tracking.code_entry.delete(0, "end")
        tracking.code_entry.insert(0, code)
        self.controller.show_view("tracking")
        tracking.track()

    def on_show(self):
        # Új látogatásnál ne maradjon ott az előző csomag kódja
        self.code_row.pack_forget()
        self.result_label.configure(text="")
