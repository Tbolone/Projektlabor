# src/views/login.py
import customtkinter as ctk
from src.api.session import auth_api

# Melyik szerepkör melyik felületre lép be. A kulcsok a backend UserType
# értékei, pontosan úgy, ahogy az API visszaadja őket.
VIEW_BY_USER_TYPE = {
    "admin": "admin",
    "delivery_man": "courier",
    "warehouse_staff": "warehouse",
    "registered customer": "main_layout",
}

class LoginView(ctk.CTkFrame):
    def __init__(self, master, controller):
        super().__init__(master)

        self.controller = controller
        # Közös példány: a token itt tárolódik el, és a többi nézet is ezt használja
        self.api = auth_api

        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(8, weight=1)

        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_columnconfigure(2, weight=1)


        self.email = ctk.CTkEntry(self, placeholder_text="Email", height=40)
        self.email.grid(row=1, column=1, padx=10, pady=5, sticky="nsew")

        self.password = ctk.CTkEntry(self, placeholder_text="Password", height=40, show="*")
        self.password.grid(row=2, column=1, padx=10, pady=5, sticky="nsew")

        self.error_label = ctk.CTkLabel(self, text="", text_color="red")
        self.error_label.grid(row=3, column=1, padx=10, pady=(0, 5), sticky="nsew")

        self.login_btn = ctk.CTkButton(self, text="Login", command=self.login, height=40)
        self.login_btn.grid(row=4, column=1, padx=10, pady=5, sticky="nsew")

        self.register_link = ctk.CTkButton(
            self, text="Nincs még fiókod? Regisztrálj", height=28, fg_color="transparent",
            text_color=("gray10", "gray90"),
            command=lambda: self.controller.show_view("register")
        )
        self.register_link.grid(row=5, column=1, padx=10, pady=(0, 10), sticky="n")

        # Vendégként is követhető a csomag, belépés nélkül
        self.tracking_link = ctk.CTkButton(
            self, text="📍  Csomagkövetés követőkóddal", height=28, fg_color="transparent",
            text_color=("gray10", "gray90"),
            command=lambda: self.controller.show_view("tracking")
        )
        self.tracking_link.grid(row=6, column=1, padx=10, pady=(0, 10), sticky="n")

        # Csomagfeladás regisztráció nélkül
        self.guest_order_link = ctk.CTkButton(
            self, text="📦  Csomagfeladás vendégként", height=28, fg_color="transparent",
            text_color=("gray10", "gray90"),
            command=lambda: self.controller.show_view("guest_order")
        )
        self.guest_order_link.grid(row=7, column=1, padx=10, pady=(0, 10), sticky="n")

        self.password.bind("<Return>", lambda event: self.login())

    def clear_fields(self):
        self.email.delete(0, "end")
        self.password.delete(0, "end")
        self.error_label.configure(text="")

    def login(self):
        email = self.email.get().strip()
        password = self.password.get()

        self.login_btn.configure(state="disabled", text="Bejelentkezés...")
        self.error_label.configure(text="")

        try:
            success, message = self.api.login(email, password)
            if not success:
                self.error_label.configure(text=message)
                return

            success, data = self.api.get_current_user()
            if not success:
                self.error_label.configure(text=str(data))
                return

            # A szerepkör dönti el, melyik felület nyílik meg
            self.clear_fields()
            self.controller.show_view(VIEW_BY_USER_TYPE.get(data["type"], "home"))
        finally:
            self.login_btn.configure(state="normal", text="Login")