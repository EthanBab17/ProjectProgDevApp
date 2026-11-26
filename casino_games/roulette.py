from __future__ import annotations
import customtkinter as ctk
import tkinter as tk
from PIL import Image
from engine import Engine
import random
from assets import Assets

class Roulette(ctk.CTkFrame):
    def __init__(self, master, engine, casino_view:CasinoView, back_callback=None):
        super().__init__(master, fg_color="#0b0e11")
        self.engine = engine
        self.casino_view = casino_view

        self.spinning = False
        self.angle_actuel = 0

        self.assets = Assets("Assets")

        self.roulette_wheel = [
            ("Vert", "0"),
            ("Rouge", "32"),
            ("Noire", "15"),
            ("Rouge", "19"),
            ("Noire", "4"),
            ("Rouge", "21"),
            ("Noire", "2"),
            ("Rouge", "25"),
            ("Noire", "17"),
            ("Rouge", "34"),
            ("Noire", "6"),
            ("Rouge", "27"),
            ("Noire", "13"),
            ("Rouge", "36"),
            ("Noire", "11"),
            ("Rouge", "30"),
            ("Noire", "8"),
            ("Rouge", "23"),
            ("Noire", "10"),
            ("Rouge", "5"),
            ("Noire", "24"),
            ("Rouge", "16"),
            ("Noire", "33"),
            ("Rouge", "1"),
            ("Noire", "20"),
            ("Rouge", "14"),
            ("Noire", "31"),
            ("Rouge", "9"),
            ("Noire", "22"),
            ("Rouge", "18"),
            ("Noire", "29"),
            ("Rouge", "7"),
            ("Noire", "28"),
            ("Rouge", "12"),
            ("Noire", "35"),
            ("Rouge", "3"),
            ("Noire", "26"),
        ]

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
            text="CASINO  /  ROULETTE",
            text_color="#848e9c",
            font=("Arial", 12, "bold"),
        ).pack(side="right", pady=6)

        """Corps"""

        try:
            self.original_image = Image.open(
                self.assets.getAssetPath("Roulette.png")
            ).resize((300, 300), Image.Resampling.LANCZOS)
        except:
            self.original_image = Image.new("RGBA", (300, 300), (34, 139, 34, 255))

        self.wheel_container = ctk.CTkFrame(self, fg_color="transparent")
        self.wheel_container.pack(pady=20)

        self.lbl_pointer = ctk.CTkLabel(
            self.wheel_container,
            text="▼",
            font=("Arial", 24, "bold"),
            text_color="yellow",
        )
        self.lbl_pointer.pack(pady=(0, 5))

        self.wheel_label = ctk.CTkLabel(self.wheel_container, text="")
        self.wheel_label.pack()
        self.update_wheel_image(0)

        self.lbl_instruction = ctk.CTkLabel(
            self,
            text="Cliquez sur ESPACE",
            font=("Arial", 22, "bold"),
            text_color="white",
        )
        self.lbl_instruction.pack(pady=5)

        self.lbl_result = ctk.CTkLabel(self, text="", font=("Arial", 28, "bold"))
        self.lbl_result.pack(pady=10)

        # Montant de la mise
        ctk.CTkLabel(self, text="Montant de la mise :", font=("Arial", 14)).pack()
        self.bet_entry = ctk.CTkEntry(self, font=("Arial", 14))
        self.bet_entry.pack(pady=6)

        # Couleur de la mise
        ctk.CTkLabel(self, text="Choisir la couleur :", font=("Arial", 14)).pack()
        self.color_var = tk.StringVar(value="Rouge")
        color_menu = ctk.CTkOptionMenu(
            self, variable=self.color_var, values=["Rouge", "Noire", "Verte"]
        )
        color_menu.configure(font=("Arial", 12), width=10)
        color_menu.pack(pady=5)

        self.bind("<space>", lambda x: self.lancer_roulette())
        self.focus_set()

        """Bas"""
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

    def update_wheel_image(self, angle):
        """Pivote l'image originale"""
        rotated_img = self.original_image.rotate(
            angle, resample=Image.Resampling.NEAREST, expand=False
        )
        self.ctk_image = ctk.CTkImage(dark_image=rotated_img, size=(300, 300))
        self.wheel_label.configure(image=self.ctk_image)

    def lancer_roulette(self):
        if self.spinning:
            return

        try:
            self.current_bet = int(self.bet_entry.get())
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

        self.spinning = True
        self.lbl_result.configure(text="")

        winning_index = random.randint(0, len(self.roulette_wheel) - 1)
        self.winning_color, self.winning_number = self.roulette_wheel[winning_index]

        degrees_per_pocket = 360 / len(self.roulette_wheel)
        target_relative_angle = winning_index * degrees_per_pocket

        tours_complets = 360 * 3
        current_mod = self.angle_actuel % 360
        extra_degrees = (target_relative_angle - current_mod) % 360
        self.degrees_left = tours_complets + extra_degrees

        self.animer_etape()

    def animer_etape(self):
        if self.degrees_left > 0.5:
            pas = max(self.degrees_left / 10, 1)
            self.angle_actuel += pas
            self.degrees_left -= pas

            self.update_wheel_image(self.angle_actuel % 360)
            self.after(15, self.animer_etape)
        else:
            winning_index = next(
                i
                for i, (col, num) in enumerate(self.roulette_wheel)
                if num == self.winning_number and col == self.winning_color
            )
            degrees_per_pocket = 360 / len(self.roulette_wheel)

            self.angle_actuel = winning_index * degrees_per_pocket
            self.update_wheel_image(self.angle_actuel)

            self.afficher_resultat_final(self.winning_color, self.winning_number)
            self.spinning = False

    def afficher_resultat_final(self, color, number):
        self.casino_view.roulette_play += 1 
        text_color = (
            "red" if color == "Rouge" else ("green" if color == "Vert" else "white")
        )
        self.lbl_result.configure(
            text=f"Résultat : {number} ({color})", text_color=text_color
        )

        choix_utilisateur = self.color_var.get()
        player_cash = self.engine.database.getPath(f"cash:{self.engine.username}")

        if color == choix_utilisateur:
            self.casino_view.winning_roulette += 1
            if color == "Vert":
                winnings = self.current_bet * 36
                player_cash += winnings
                self.lbl_result.configure(
                    text=f"MALADE ! Vert ! +{winnings}$", text_color="green"
                )
            else:
                winnings = self.current_bet * 2
                player_cash += winnings
                self.lbl_result.configure(
                    text=f"Gagné ! +{winnings}$", text_color="green"
                )
            self.engine.database.setPath(f"cash:{self.engine.username}", player_cash)

        else:
            self.lbl_result.configure(
                text=f"Perdu... ({number} {color})", text_color="red"
            )
        self.update_cash_display(player_cash)
        self.spinning = False