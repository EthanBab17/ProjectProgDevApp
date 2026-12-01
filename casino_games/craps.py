from __future__ import annotations
import customtkinter as ctk
import tkinter as tk
from PIL import Image
from engine import Engine
import random
from assets import Assets

"""Basé sur le jeu de casino, le craps"""
"""https://fr.wikipedia.org/wiki/Craps"""

class Craps(ctk.CTkFrame):
    def __init__(self, master, engine, casino_view:CasinoView, back_callback=None):
        super().__init__(master, fg_color="#0b0e11")
        self.engine = engine
        self.casino_view = casino_view
        self.dice_rolling = False

        self.assets = Assets("Assets")
        
        self.dice_list = [
            "1.png",
            "2.png",
            "3.png",
            "4.png",
            "5.png",
            "6.png",
        ]
        self.white_dice_list = [
            "white_1.png",
            "white_2.png",
            "white_3.png",
            "white_4.png",
            "white_5.png",
            "white_6.png",
        ]
        
        self.image_paths = self.assets.getAssetPathList(self.dice_list)
        
        self.loaded_images = []
        for path in self.image_paths:
            with Image.open(path) as symbol:
                self.loaded_images.append(
                ctk.CTkImage(dark_image=symbol.copy(), size=(160, 160))
                )

        self.image_white_paths = self.assets.getAssetPathList(self.white_dice_list)
                
        self.loaded_white_images = []
        for path in self.image_white_paths:
            with Image.open(path) as symbol:
                self.loaded_white_images.append(
                ctk.CTkImage(dark_image=symbol.copy(), size=(160, 160))
                )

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
            text="CASINO  /  CRAPS",
            text_color="#848e9c",
            font=("Arial", 12, "bold"),
        ).pack(side="right", pady=6)

        ctk.CTkLabel(
            self,
            text="Deux dés. Un lancé chanceux.",
            text_color="#eaecef",
            font=("Arial", 28, "bold"),
        ).pack(pady=(5, 2))
        ctk.CTkLabel(
            self,
            text="Deviner le résultat des dés.",
            text_color="#848e9c",
            font=("Arial", 13),
        ).pack(pady=(0, 14))

        dice_card = ctk.CTkFrame(self, fg_color="#181a20", corner_radius=12)
        dice_card.pack(padx=32, pady=(0, 12))

        self.rouleaux_frame = ctk.CTkFrame(dice_card, fg_color="transparent")
        self.rouleaux_frame.pack(padx=22, pady=(24, 16))
        
        self.reel_labels = []
        for column in range(2):
            reel = ctk.CTkFrame(
                self.rouleaux_frame,
                fg_color="#0b0e11",
                corner_radius=10,
                width=180,
                height=180,
            )
            reel.grid(row=0, column=column, padx=9)
            reel.grid_propagate(False)
            label = ctk.CTkLabel(reel, text="")
            label.place(relx=0.5, rely=0.5, anchor="center")
            self.reel_labels.append(label)

        if self.loaded_images:
            self.reel_labels[0].configure(image=(self.loaded_images[0]))
        if self.loaded_images:
            self.reel_labels[1].configure(image=(self.loaded_white_images[1]))
        
        self.result_label = ctk.CTkLabel(
            dice_card,
            text="Lancer les dés quand vous êtes prêt",
            text_color="#848e9c",
            font=("Arial", 16, "bold"),
            height=32,
        )
        self.result_label.pack(pady=(0, 8))
            
        ctk.CTkLabel(dice_card, text="Montant de la mise :", font=("Arial", 14)).pack()
        self.ammount_entry = ctk.CTkEntry(dice_card, font=("Arial", 14))
        self.ammount_entry.pack(pady=(0,20))
        self.ammount_entry.insert(0,"1000")
        
        self.lbl_result = ctk.CTkLabel(self, text="", font=("Arial", 28, "bold"))
        self.lbl_result.pack(pady=10)

        ctk.CTkLabel(self, text="Choisir la valeur des dés :", font=("Arial", 14)).pack()
        self.number_var = tk.StringVar(value="2")
        number_menu = ctk.CTkOptionMenu(
            self, variable=self.number_var, values=["2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12"]
        )
        number_menu.configure(font=("Arial", 12), width=10)
        number_menu.pack(pady=5)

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

        self.spin_button = ctk.CTkButton(
            dice_card,
            text="ROULER  ·  ESPACE",
            width=240,
            height=50,
            fg_color="#0ecb81",
            hover_color="#0bb878",
            text_color="#0b0e11",
            font=("Arial", 16, "bold"),
            corner_radius=8,
            command=self.role_dice,
        )
        self.spin_button.pack(pady=(0, 20))

        self.bind("<space>", lambda x: self.role_dice())
        self.focus_set()
        
        self.temps_1 = 0
        self.temps_2 = 0

    def show(self):
        self.update_cash_display()
        self.tkraise()

    def update_cash_display(self, cash=None):
        """Met à jour l'affichage du solde en temps réel"""
        if cash is None:
            cash = self.engine.database.getPath(f"cash:{self.engine.username}")
        self.user_cash.configure(text=f"⭐ {cash} $ ⭐")
        self.update_idletasks()

    def role_dice(self):
        if self.dice_rolling:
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
        self.dice_rolling = True
        self.lbl_result.configure(text="")

        self.temps_1 = 1500
        self.temps_2 = 2500
        
        self.final_index_1 = None
        self.final_index_2 = None
        

        self.dice_animation_1()
        self.dice_animation_2()

    def dice_animation_1(self):
        if self.temps_1 > 0:
            if self.loaded_images:
                self.reel_labels[0].configure(image=random.choice(self.loaded_images))
            self.temps_1 -= 80
            self.after(80, self.dice_animation_1)
        else:
            if self.loaded_images:
                self.final_index_1 = random.randint(0, len(self.loaded_images) - 1)
                self.reel_labels[0].configure(
                    image=self.loaded_images[self.final_index_1]
                )
    def dice_animation_2(self):
        if self.temps_2 > 0:
            if self.loaded_white_images:
                self.reel_labels[1].configure(image=random.choice(self.loaded_white_images))
            self.temps_2 -= 80
            self.after(80, self.dice_animation_2)
        else:
            if self.loaded_white_images:
                self.final_index_2 = random.randint(0, len(self.loaded_white_images) - 1)
                self.reel_labels[1].configure(
                    image=self.loaded_white_images[self.final_index_2]
                )
            self.victory()

    def victory(self):
        dice_1 = (self.final_index_1 + 1)
        dice_2 = (self.final_index_2 + 1)
        self.casino_view.craps_play += 1

        rarety = {2:30, 3:15, 4:10, 5:7, 6:6, 7:5,
                  8:6, 9:7, 10:10, 11:15, 12:30}

        total = (dice_1 + dice_2)
        Choice = int(self.number_var.get())

        if total == Choice :
            self.casino_view.winning_craps += 1
            self.result_label.configure(
                text="GAGNÉ!",
                text_color="#0ecb81",
            )
            player_prize = self.engine.database.getPath(f"cash:{self.engine.username}")
            player_prize += int(self.ammount_entry.get()) * rarety.get(total, 5)
            self.engine.database.setPath(f"cash:{self.engine.username}", player_prize)
            self.update_cash_display(player_prize)
        else:
            self.result_label.configure(
                text="MAUVAIS CHOIX - RÉESSAYEZ",
                text_color="#f6465d",
            )
        self.dice_rolling = False