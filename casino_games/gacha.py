"""OPTIONNEL"""

from __future__ import annotations
import customtkinter as ctk
import tkinter as tk
from PIL import Image
from engine import Engine
import random
from assets import Assets

class Gacha(ctk.CTkFrame):
    def __init__(self, master, engine, casino_view:CasinoView, back_callback=None):
        super().__init__(master, fg_color="#0b0e11")
        self.engine = engine
        self.casino_view = casino_view
        self.assets = Assets("Assets")

        self.single_cost = 500
        self.multi_cost = 5000  # 10 tirages
        self.pity_counter = 0
        self.pity_limit = 60

        rarity = [
            {"name": "Commun", "weight": 65, "color": "#9ca3af"},
            {"name": "Rare", "weight": 25, "color": "#3b82f6"},
            {"name": "Épique", "weight": 7, "color": "#a855f7"},
            {"name": "Légendaire", "weight": 2, "color": "#f59e0b"},
            {"name": "Secrète", "weight": 1, "color": "#f55d0b"},
        ]
        self.cards = {
            "Commun": [
                {"id": "c1", "name": "Jeton Rouillé", "image": "card_clubs_2.png"},
                {"id": "c2", "name": "Carte Froissée", "image": "card_spade_3.png"},
            ],
            "Rare": [
                {"id": "r1", "name": "Croupier Chanceux", "image": "card_heart_11.png"},
                {"id": "r2", "name": "Dé Équilibré", "image": "card_diamond_12.png"},
            ],
            "Épique": [
                {"id": "e1", "name": "Reine de Pique", "image": "card_spade_12.png"},
                {"id": "e2", "name": "Roi de Cœur", "image": "card_heart_13.png"},
            ],
            "Légendaire": [
                {"id": "l1", "name": "Roi Suprême du Jackpot", "image": "card_spade_13.png"},
                {"id": "l2", "name": "As Suprême du Jackpot", "image": "card_spade_1.png"},
            ],
            "Légendaire": [
                {"id": "s1", "name": "As Divin", "image": "card_spade_1.png"},
            ],
        }
        self.large_images = {}
        self.small_images = {}
        for rarity in self.cards.values():
            for card in rarity:
                filename = card["image"]
                if filename not in self.large_images:
                    path = self.assets.getAssetPath(filename)
                    with Image.open(path) as img:
                        self.large_images[filename] = ctk.CTkImage(
                            dark_image=img.copy(), size=(150, 210)
                        )
                        self.small_images[filename] = ctk.CTkImage(
                            dark_image=img.copy(), size=(85, 119)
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
            text="CASINO  /  GACHA",
            text_color="#848e9c",
            font=("Arial", 12, "bold"),
        ).pack(side="right", pady=6)

        """Corps"""

        """Banière avec image"""
        banner_frame = ctk.CTkFrame(
            self, fg_color="#181a20", corner_radius=12, border_width=2, border_color="#0bf5ed"
        )
        banner_frame.pack(fill="x", padx=32, pady=(4, 12))

        ctk.CTkLabel(
            banner_frame,
            text="★ BANNIÈRE VEDETTE : LES GARDIENS DU JACKPOT ★",
            text_color="#f59e0b",
            font=("Arial", 18, "bold"),
        ).pack(pady=(12, 2))

        ctk.CTkLabel(
            banner_frame,
            text="Taux : Commun 65%  |  Rare 25%  |  Épique 7%  |  Légendaire 2% (Garantie à 60 tirages)",
            text_color="#848e9c",
            font=("Arial", 12),
        ).pack(pady=(0, 6))

        self.lbl_pity = ctk.CTkLabel(
            banner_frame,
            text=f"Pity Légendaire : {self.pity_counter} / {self.pity_limit}",
            text_color="#eaecef",
            font=("Arial", 13, "bold"),
        )
        self.lbl_pity.pack(pady=(0, 12))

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

    def show(self):
        self.update_cash_display()
        self.tkraise()

    def update_cash_display(self, cash=None):
        """Met à jour l'affichage du solde en temps réel"""
        if cash is None:
            cash = self.engine.database.getPath(f"cash:{self.engine.username}")
        self.user_cash.configure(text=f"⭐ {cash} $ ⭐")
        self.update_idletasks()