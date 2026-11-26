from __future__ import annotations
import customtkinter as ctk
import tkinter as tk
from PIL import Image
from engine import Engine
import random
from assets import Assets

class SlotMachine(ctk.CTkFrame):
    def __init__(self, master, engine, casino_view:CasinoView, back_callback=None):
        super().__init__(master, fg_color="#0b0e11")
        self.engine = engine
        self.machine_running = False
        self.curr = 1
        self.back_callback = back_callback
        self.casino_view = casino_view

        self.assets = Assets("Assets")

        self.img_list = [
            "7.png",
            "black-hole.png",
            "cherries.png",
            "diamond.png",
            "blossom.png",
            "crown.png",
            "dvd-player.png",
            "gem.png",
            "honeycomb.png",
        ]

        self.image_paths = self.assets.getAssetPathList(self.img_list)

        self.loaded_images = []
        for path in self.image_paths:
            with Image.open(path) as symbol:
                self.loaded_images.append(
                    ctk.CTkImage(dark_image=symbol.copy(), size=(160, 160))
                )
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

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=28, pady=(18, 8))
        if back_callback is not None:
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
            text="CASINO  /  MACHINE À SOUS",
            text_color="#848e9c",
            font=("Arial", 12, "bold"),
        ).pack(side="right", pady=6)

        ctk.CTkLabel(
            self,
            text="Trois rouleaux. Un tour chanceux.",
            text_color="#eaecef",
            font=("Arial", 28, "bold"),
        ).pack(pady=(5, 2))
        ctk.CTkLabel(
            self,
            text="Faites correspondre les trois symboles pour gagner.",
            text_color="#848e9c",
            font=("Arial", 13),
        ).pack(pady=(0, 14))

        machine_card = ctk.CTkFrame(self, fg_color="#181a20", corner_radius=12)
        machine_card.pack(padx=32, pady=(0, 12))

        self.rouleaux_frame = ctk.CTkFrame(machine_card, fg_color="transparent")
        self.rouleaux_frame.pack(padx=22, pady=(24, 16))

        self.reel_labels = []
        for column in range(3):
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
            for label in self.reel_labels:
                label.configure(image=self.loaded_images[0])

        self.result_label = ctk.CTkLabel(
            machine_card,
            text="Prêt quand vous l'êtes",
            text_color="#848e9c",
            font=("Arial", 16, "bold"),
            height=32,
        )
        self.result_label.pack(pady=(0, 8))

        self.spin_button = ctk.CTkButton(
            machine_card,
            text="TOURNER  ·  ESPACE",
            width=240,
            height=50,
            fg_color="#0ecb81",
            hover_color="#0bb878",
            text_color="#0b0e11",
            font=("Arial", 16, "bold"),
            corner_radius=8,
            command=self.lancer_machine,
        )
        self.spin_button.pack(pady=(0, 20))

        ctk.CTkLabel(machine_card, text="Montant de la mise :", font=("Arial", 14)).pack()
        self.ammount_entry = ctk.CTkEntry(machine_card, font=("Arial", 14))
        self.ammount_entry.pack(pady=(0,20))
        self.ammount_entry.insert(0,"1000")

        self.lbl_result = ctk.CTkLabel(self, text="", font=("Arial", 28, "bold"))
        self.lbl_result.pack(pady=10)

        self.bind("<space>", lambda x: self.lancer_machine())
        self.focus_set()

        self.temps_1 = 0
        self.temps_2 = 0
        self.temps_3 = 0

    def show(self):
        self.update_cash_display()
        self.tkraise()

    def update_cash_display(self, cash=None):
        """Met à jour l'affichage du solde en temps réel"""
        if cash is None:
            cash = self.engine.database.getPath(f"cash:{self.engine.username}")
        self.user_cash.configure(text=f"⭐ {cash} $ ⭐")
        self.update_idletasks()

    def lancer_machine(self):
        """Déclenche l'animation des 3 rouleaux avec des temps d'arrêt échelonnés"""
        if self.machine_running:
            if self.curr == 1:
                self.temps_1 = 0
            elif self.curr == 2:
                self.temps_2 = 0
            elif self.curr == 3:
                self.temps_3 = 0
            self.curr += 1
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
            text="Tourne...",
            text_color="#848e9c",
        )
        self.machine_running = True
        self.lbl_result.configure(text="")
        self.curr = 1

        # Chaque rouleau tourne un peu plus longtemps que le précédent
        self.temps_1 = 500
        self.temps_2 = 1500
        self.temps_3 = 2500

        self.index_final_1 = None
        self.index_final_2 = None
        self.index_final_3 = None

        self.animer_rouleau_1()
        self.animer_rouleau_2()
        self.animer_rouleau_3()

    def animer_rouleau_1(self):
        if self.temps_1 > 0:
            if self.loaded_images:
                self.reel_labels[0].configure(image=random.choice(self.loaded_images))
            self.temps_1 -= 80
            self.after(80, self.animer_rouleau_1)
        else:
            if self.loaded_images:
                self.index_final_1 = random.randint(0, len(self.loaded_images) - 1)
                self.reel_labels[0].configure(
                    image=self.loaded_images[self.index_final_1]
                )

    def animer_rouleau_2(self):
        if self.temps_2 > 0:
            if self.loaded_images:
                self.reel_labels[1].configure(image=random.choice(self.loaded_images))
            self.temps_2 -= 80
            self.after(80, self.animer_rouleau_2)
        else:
            # Résultat final pour le rouleau 2
            if self.loaded_images:
                self.index_final_2 = random.randint(0, len(self.loaded_images) - 1)
                self.reel_labels[1].configure(
                    image=self.loaded_images[self.index_final_2]
                )

    def animer_rouleau_3(self):
        if self.temps_3 > 0:
            if self.loaded_images:
                self.reel_labels[2].configure(image=random.choice(self.loaded_images))
            self.temps_3 -= 80
            self.after(80, self.animer_rouleau_3)
        else:
            if self.loaded_images:
                self.index_final_3 = random.randint(0, len(self.loaded_images) - 1)
                self.reel_labels[2].configure(
                    image=self.loaded_images[self.index_final_3]
                )

            self.verify_victory()

    def verify_victory(self):
        self.casino_view.slot_machine_play += 1
        if self.index_final_1 == self.index_final_2 == self.index_final_3:
            self.casino_view.winning_slot_machine += 1
            self.result_label.configure(
                text="JACKPOT!",
                text_color="#0ecb81",
            )
            player_prize = self.engine.database.getPath(f"cash:{self.engine.username}")
            player_prize += int(self.ammount_entry.get()) * (len(self.img_list)**2 - 1)
            self.engine.database.setPath(f"cash:{self.engine.username}", player_prize)
            self.update_cash_display(player_prize)
        else:
            self.result_label.configure(
                text="AUCUNE CORRESPONDANCE - RÉESSAYEZ",
                text_color="#f6465d",
            )
        self.machine_running = False
        self.curr = 1