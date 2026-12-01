from __future__ import annotations
import customtkinter as ctk
import tkinter as tk
from PIL import Image
from engine import Engine
import random
from assets import Assets

"""OPTIONNEL"""
"""Basé sur le type de jeu Gacha"""

class Gacha(ctk.CTkFrame):
    def __init__(self, master, engine, casino_view:CasinoView, back_callback=None):
        super().__init__(master, fg_color="#0b0e11")
        self.engine = engine
        self.casino_view = casino_view
        self.collection_view = None
        self.assets = Assets("Assets")

        self.single_cost = 1600
        self.multi_cost = 16000  # 10 tirages
        self.pity_counter = 0
        self.pity_limit = 60

        self.rarity = [
            {"name": "Commun", "weight": 6500, "color": "#9ca3af"},
            {"name": "Rare", "weight": 2500, "color": "#3b82f6"},
            {"name": "Épique", "weight": 750, "color": "#a855f7"},
            {"name": "Légendaire", "weight": 249, "color": "#f59e0b"},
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
            "Secrète": [
                {"id": "s1", "name": "As Divin", "image": "card_spade_1.png"},
            ],
        }
        self.large_images = {}
        self.small_images = {}
        self.locked_images = {}
        for rarity in self.cards.values():
            for card in rarity:
                filename = card["image"]
                if filename not in self.large_images:
                    path = self.assets.getAssetPath(filename)
                    with Image.open(path) as img:
                        base_img = img.copy().convert("RGBA")
                        self.large_images[filename] = ctk.CTkImage(
                            dark_image=base_img, size=(150, 210)
                        )
                        self.small_images[filename] = ctk.CTkImage(
                            dark_image=base_img, size=(85, 119)
                        )

                        """Version non obtenu"""
                        dark_img = base_img.copy()
                        r, g, b, a = dark_img.split()
                        """RGB très sombre, carte caché"""
                        black_r = r.point(lambda _: 18)
                        black_g = g.point(lambda _: 20)
                        black_b = b.point(lambda _: 26)
                        silhouette = Image.merge("RGBA", (black_r, black_g, black_b, a))
                        self.locked_images[filename] = ctk.CTkImage(
                            dark_image=silhouette, size=(85, 119)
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
            text="Taux : Commun 65%  |  Rare 25%  |  Épique 7.5%  |  Légendaire 2.5% (Garantie à 60 tirages)",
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

        """Zone de Tirage de carte"""

        self.pull_zone = ctk.CTkFrame(self, fg_color="#181a20", corner_radius=12)
        self.pull_zone.pack(fill="both", expand=True, padx=32, pady=(0, 12))

        self.cards_container = ctk.CTkFrame(self.pull_zone, fg_color="transparent")
        self.cards_container.pack(expand=True, pady=12)

        self.lbl_status = ctk.CTkLabel(
            self.pull_zone,
            text=f"Tirez une carte pour {self.single_cost} $",
            text_color="#848e9c",
            font=("Arial", 15, "bold"),
        )
        self.lbl_status.pack(pady=(0, 12))

        actions_frame = ctk.CTkFrame(self, fg_color="transparent")
        actions_frame.pack(pady=(0, 8))

        self.btn_pull_1 = ctk.CTkButton(
            actions_frame,
            text=f"INVOCATION x1  ({self.single_cost} $)",
            width=210,
            height=44,
            fg_color="#0ecb81",
            hover_color="#0bb878",
            text_color="#0b0e11",
            font=("Arial", 15, "bold"),
            corner_radius=8,
            command=lambda: self.pull(1),
        )
        self.btn_pull_1.grid(row=0, column=0, padx=12)

        self.btn_pull_10 = ctk.CTkButton(
            actions_frame,
            text=f"INVOCATION x10  ({self.multi_cost} $)",
            width=220,
            height=44,
            fg_color="#f59e0b",
            hover_color="#d97706",
            text_color="#0b0e11",
            font=("Arial", 15, "bold"),
            corner_radius=8,
            command=lambda: self.pull(10),
        )
        self.btn_pull_10.grid(row=0, column=1, padx=12)

        """Bas du corps (Barre d'Argent)"""
        
        cash_bar = ctk.CTkFrame(self, fg_color="#181a20", corner_radius=8)
        cash_bar.pack(side="bottom", fill="x", padx=24, pady=(8, 16))

        cash_bar.grid_columnconfigure(0, weight=1, uniform="size")
        cash_bar.grid_columnconfigure(1, weight=0)
        cash_bar.grid_columnconfigure(2, weight=1, uniform="size")

        self.user_cash = ctk.CTkLabel(
            cash_bar,
            text="",
            font=("Arial", 18, "bold"),
            text_color="#0ecb81",
        )
        self.user_cash.grid(row=0, column=1, pady=10)

        self.btn_collection = ctk.CTkButton(
            cash_bar,
            text="Ma collection™",
            width=180,
            height=36,
            fg_color="#181a20",
            hover_color="#2b313a",
            text_color="#0ecb81",
            corner_radius=8,
            command=self.open_collection,
        )
        self.btn_collection.grid(row=0, column=2, sticky="e", padx=(0, 14), pady=10)
        
        self.update_cash_display()

    def pull(self, count: int):
        cost = self.single_cost if count == 1 else self.multi_cost
        current_cash = self.engine.database.getPath(f"cash:{self.engine.username}")

        if current_cash < cost:
            self.lbl_status.configure(
                text="Fond insuffisant pour ce tirage !",
                text_color="orange",
            )
            return

        new_cash = current_cash - cost
        self.engine.database.setPath(f"cash:{self.engine.username}", new_cash)
        self.update_cash_display(new_cash)

        results = [self.draw_card() for _ in range(count)]
        self.lbl_pity.configure(
            text=f"Pity Légendaire : {self.pity_counter} / {self.pity_limit}"
        )
        self._display_results(results)

    def draw_card(self):
        self.pity_counter += 1

        if self.pity_counter >= self.pity_limit:
            rarity_obj = next(r for r in self.rarity if r["name"] == "Légendaire")
        else:
            rarity_obj = random.choices(
                self.rarity,
                weights=[r["weight"] for r in self.rarity],
                k=1,
            )[0]

        if rarity_obj["name"] == "Légendaire":
            self.pity_counter = 0

        rarity_attribute = {
            "Commun": "commun",
            "Rare": "rare",
            "Épique": "epic",
            "Légendaire": "legendary",
            "Secrète": "secret",
        }
        attribute = rarity_attribute[rarity_obj["name"]]
        setattr(self.casino_view, attribute, getattr(self.casino_view, attribute) + 1)

        card = random.choice(self.cards[rarity_obj["name"]])
        card_id = card["id"]
        self.casino_view.owned_cards[card_id] = self.casino_view.owned_cards.get(card_id, 0) + 1
        return {
            **card,
            "rarity": rarity_obj["name"],
            "color": rarity_obj["color"],
        }

    def _display_results(self, results):
        for widget in self.cards_container.winfo_children():
            widget.destroy()

        is_single = len(results) == 1
        img_map = self.large_images if is_single else self.small_images

        for idx, card in enumerate(results):
            row = idx // 5
            col = idx % 5

            slot = ctk.CTkFrame(
                self.cards_container,
                fg_color="#0b0e11",
                corner_radius=10,
                border_width=2,
                border_color=card["color"],
            )
            slot.grid(row=row, column=col, padx=8, pady=6)

            ctk.CTkLabel(
                slot,
                text=card["rarity"].upper(),
                text_color=card["color"],
                font=("Arial", 11 if not is_single else 14, "bold"),
            ).pack(pady=(6, 2), padx=10)

            ctk.CTkLabel(
                slot,
                text="",
                image=img_map[card["image"]],
            ).pack(padx=10, pady=4)

            ctk.CTkLabel(
                slot,
                text=card["name"],
                text_color="#eaecef",
                font=("Arial", 10 if not is_single else 13, "bold"),
                wraplength=95 if not is_single else 160,
            ).pack(pady=(2, 8), padx=6)

        if is_single:
            c = results[0]
            self.lbl_status.configure(
                text=f"Vous avez obtenu : {c['name']} ({c['rarity']}) !",
                text_color=c["color"],
            )
            self.casino_view.gacha_play += 1
        else:
            best = max(
                results,
                key=lambda x: ["Commun", "Rare", "Épique", "Légendaire", "Secrète"].index(x["rarity"]),
            )
            self.lbl_status.configure(
                text=f"Tirage x10 terminé — Meilleure carte : {best['name']} ({best['rarity']}) !",
                text_color=best["color"],
            )
            self.casino_view.gacha_play += 10

    def open_collection(self):
        if self.collection_view is not None:
            self.collection_view.show()

    def show(self):
        self.update_cash_display()
        self.tkraise()

    def update_cash_display(self, cash=None):
        """Met à jour l'affichage du solde en temps réel"""
        if cash is None:
            cash = self.engine.database.getPath(f"cash:{self.engine.username}")
        self.user_cash.configure(text=f"⭐ {cash} $ ⭐")
        self.update_idletasks()


class CollectionView(ctk.CTkFrame):
    def __init__(self, master, engine, casino_view, gacha_view, back_callback=None):
        super().__init__(master, fg_color="#0b0e11")
        self.engine = engine
        self.casino_view = casino_view
        self.gacha_view = gacha_view

        # En-tête
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=28, pady=(18, 8))

        if back_callback:
            ctk.CTkButton(
                header,
                text="Retour Gacha",
                command=back_callback,
                width=120,
                height=35,
                fg_color="gray30",
                hover_color="gray40",
            ).pack(side="left")

        ctk.CTkLabel(
            header,
            text="CASINO  /  GACHA  /  COLLECTION",
            text_color="#848e9c",
            font=("Arial", 12, "bold"),
        ).pack(side="right", pady=6)

        ctk.CTkLabel(
            self,
            text="CARTES OBTENUES",
            text_color="#eaecef",
            font=("Arial", 20, "bold"),
        ).pack(pady=(6, 8))

        self.scroll = ctk.CTkScrollableFrame(
            self, fg_color="#181a20", corner_radius=10
        )
        self.scroll.pack(fill="both", expand=True, padx=32, pady=(0, 12))

        """Cash en bas"""
        cash_bar = ctk.CTkFrame(self, fg_color="#181a20", corner_radius=8)
        cash_bar.pack(side="bottom", fill="x", padx=24, pady=(8, 16))
        self.user_cash = ctk.CTkLabel(
            cash_bar,
            text="",
            font=("Arial", 18, "bold"),
            text_color="#0ecb81",
        )
        self.user_cash.pack(pady=10)

    def _rebuild_cards(self):
        for widget in self.scroll.winfo_children():
            widget.destroy()

        rarity_colors = {r["name"]: r["color"] for r in self.gacha_view.rarity}

        """Carte ordonnées avec carte noir pour les carte pas encore eu"""
        ordered_cards = []
        for rarity_name, card_list in self.gacha_view.cards.items():
            for c in card_list:
                ordered_cards.append({**c, "rarity": rarity_name})

        for idx, card in enumerate(ordered_cards):
            cid = card["id"]
            qty = self.casino_view.owned_cards.get(cid, 0)
            is_owned = qty > 0

            row = idx // 4
            col = idx % 4

            border_col = rarity_colors.get(card["rarity"], "#eaecef") if is_owned else "#2b313a"
            header_text = (
                f"{card['rarity'].upper()}  •  x{qty}"
                if is_owned
                else f"{card['rarity'].upper()}  •  x0"
            )
            header_color = rarity_colors.get(card["rarity"], "#eaecef") if is_owned else "#5e6673"
            img = (
                self.gacha_view.small_images[card["image"]]
                if is_owned
                else self.gacha_view.locked_images[card["image"]]
            )
            title_text = card["name"] if is_owned else "???"
            title_color = "#eaecef" if is_owned else "#5e6673"

            box = ctk.CTkFrame(
                self.scroll,
                fg_color="#0b0e11",
                corner_radius=10,
                border_width=2,
                border_color=border_col,
            )
            box.grid(row=row, column=col, padx=10, pady=10, sticky="n")

            ctk.CTkLabel(
                box,
                text=header_text,
                text_color=header_color,
                font=("Arial", 11, "bold"),
            ).pack(pady=(8, 4), padx=10)

            ctk.CTkLabel(
                box,
                text="",
                image=img,
            ).pack(padx=10, pady=4)

            ctk.CTkLabel(
                box,
                text=title_text,
                text_color=title_color,
                font=("Arial", 12, "bold"),
                wraplength=130,
            ).pack(pady=(2, 10), padx=8)

    def update_cash_display(self, cash=None):
        if cash is None:
            cash = self.engine.database.getPath(f"cash:{self.engine.username}")
        self.user_cash.configure(text=f"⭐ {cash} $ ⭐")
        self.update_idletasks()

    def show(self):
        self._rebuild_cards()
        self.update_cash_display()
        self.tkraise()