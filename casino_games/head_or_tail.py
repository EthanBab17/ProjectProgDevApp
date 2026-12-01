from __future__ import annotations
import customtkinter as ctk
import tkinter as tk
from PIL import Image
from engine import Engine
import random
from assets import Assets

"""Basé sur le jeu de hasard, pile ou face"""
"""https://fr.wikipedia.org/wiki/Pile_ou_face"""

class Head_or_tail(ctk.CTkFrame):
    def __init__(self, master, engine, casino_view:CasinoView, back_callback=None):
        super().__init__(master, fg_color="#0b0e11")
        self.engine = engine
        self.casino_view = casino_view
        self.flipping_coin = False

        self.assets = Assets("Assets")

        self.coin_img = [
            "bitcoin.png",
            "dollar.png",
        ]
        self.image_paths = self.assets.getAssetPathList(self.coin_img)
              
        self.loaded_images = []
        for path in self.image_paths:
            with Image.open(path) as symbol:
                self.loaded_images.append(
                    ctk.CTkImage(dark_image=symbol.copy(), size=(160, 160))
                )

        """En-tête"""

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=28, pady=(18, 8))

        if back_callback:
            self.btn_back = ctk.CTkButton(
                header,
                text="Retour Casino",
                command=back_callback,
                width=120,
                height=35,
                fg_color="gray30",
                hover_color="gray40",
            )
            self.btn_back.pack(side="left")

        ctk.CTkLabel(
            header,
            text="CASINO  /  HEAD OR TAIL",
            text_color="#848e9c",
            font=("Arial", 12, "bold"),
        ).pack(side="right", pady=6)

        """Corps"""

        ctk.CTkLabel(
            self,
            text="Une pièce deux facette, une bonne décision",
            text_color="#eaecef",
            font=("Arial", 28, "bold"),
        ).pack(pady=(5, 2))
        ctk.CTkLabel(
            self,
            text="Deviner la facette de la pièce (฿ : Bitcoin / $ : Dollars)",
            text_color="#848e9c",
            font=("Arial", 13),
        ).pack(pady=(0, 14))

        coin_zone = ctk.CTkFrame(self, fg_color="#181a20", corner_radius=12)
        coin_zone.pack(anchor="center", padx=32, pady=(0, 12))

        self.coin_frame = ctk.CTkFrame(coin_zone, fg_color="transparent")
        self.coin_frame.pack(padx=22, pady=(24, 16))

        self.label = ctk.CTkLabel(self.coin_frame, text="")
        self.label.place(relx=0.5, rely=0.5, anchor="center")

        if self.loaded_images:
            self.label.configure(image=self.loaded_images[0])

        self.result_label = ctk.CTkLabel(
            coin_zone,
            text="Lancer la pièce et découvrez la facette gagnante.",
            text_color="#848e9c",
            font=("Arial", 16, "bold"),
            height=32,
        )
        self.result_label.pack(pady=(0, 8))

        self.spin_button = ctk.CTkButton(
            coin_zone,
            text="LANCER  ·  ESPACE",
            width=240,
            height=50,
            fg_color="#0ecb81",
            hover_color="#0bb878",
            text_color="#0b0e11",
            font=("Arial", 16, "bold"),
            corner_radius=8,
            command=self.flip_coin,
        )
        self.spin_button.pack(pady=(0, 20))

        ctk.CTkLabel(coin_zone, text="Montant de la mise :", font=("Arial", 14)).pack()
        self.ammount_entry = ctk.CTkEntry(coin_zone, font=("Arial", 14))
        self.ammount_entry.pack(pady=(0,20))
        self.ammount_entry.insert(0,"10000")

        self.lbl_result = ctk.CTkLabel(self, text="", font=("Arial", 28, "bold"))
        self.lbl_result.pack(pady=10)

        ctk.CTkLabel(self, text="Choisir la valeur des dés :", font=("Arial", 14)).pack()
        self.coin_var = tk.StringVar(value="dollar")
        number_menu = ctk.CTkOptionMenu(
            self, variable=self.coin_var, values=["dollar", "bitcoin"]
        )
        number_menu.configure(font=("Arial", 12), width=10)
        number_menu.pack(pady=5)

        self.bind("<space>", lambda x: self.flip_coin())
        self.focus_set()

        self.temps = 0

        """Bas du corps (Barre d'Argent)"""

        cash_bar = ctk.CTkFrame(self, fg_color="#181a20", corner_radius=8)
        cash_bar.pack(side="bottom", fill="x", padx=24, pady=(8, 16))
        self.user_cash = ctk.CTkLabel(
            cash_bar,
            text="",
            font=("Arial", 18, "bold"),
            text_color="#0ecb81",
        )
        self.user_cash.pack(pady=10)
        self.update_cash_display()

    def flip_coin(self):
        if self.flipping_coin:
            return
        try:
            self.current_bet = int(self.ammount_entry.get())
        except ValueError:
            self.lbl_result.configure(
                text="Saisissez une mise valide !", text_color="orange"
            )
            return

        current_cash = self.engine.database.getPath(f"cash:{self.engine.username}")

        if self.current_bet > current_cash:
            self.lbl_result.configure(text="Pas assez d'argent !", text_color="orange")
            return

        new_cash = current_cash - self.current_bet
        self.engine.database.setPath(f"cash:{self.engine.username}", new_cash)
        self.update_cash_display(new_cash)

        self.result_label.configure(
            text="Roule...",
            text_color="#848e9c",
        )
        self.flipping_coin = True
        self.lbl_result.configure(text="")

        self.temps = 1500
        self.step_ms = 30
        self.final_index = None

        self.coin_animation()

    def coin_animation(self):
        if self.temps > 0:
            if self.loaded_images:
                self.label.configure(image=random.choice(self.loaded_images))
            self.temps -= self.step_ms
            self.after(self.step_ms, self.coin_animation)
        else:
            if self.loaded_images:
                self.final_index = random.randint(0, len(self.loaded_images) - 1)
                self.label.configure(image=self.loaded_images[self.final_index])
            self.victory()

    def victory(self):
        self.casino_view.head_or_tail_play += 1

        if self.final_index == 1:
            coin = "dollar"
        else :
            coin = "bitcoin"

        choice = self.coin_var.get()

        if choice == coin :
            self.result_label.configure(
                text="GAGNÉ!",
                text_color="#0ecb81",
            )
            self.casino_view.winning_head_or_tail += 1
            player_prize = self.engine.database.getPath(f"cash:{self.engine.username}")
            player_prize += int(self.ammount_entry.get()) * 2
            self.engine.database.setPath(f"cash:{self.engine.username}", player_prize)
            self.update_cash_display(player_prize)
        else:
            self.result_label.configure(
                text="MAUVAIS CHOIX - RÉESSAYEZ",
                text_color="#f6465d",
            )
        self.flipping_coin = False

    def show(self):
        self.update_cash_display()
        self.tkraise()

    def update_cash_display(self, cash=None):
        """Met à jour l'affichage du solde en temps réel"""
        if cash is None:
            cash = self.engine.database.getPath(f"cash:{self.engine.username}")
        self.user_cash.configure(text=f"⭐ {cash} $ ⭐")
        self.update_idletasks()