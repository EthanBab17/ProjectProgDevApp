import customtkinter as ctk
import tkinter as tk
from PIL import Image
from engine import Engine
from casino_games.black_jack import BlackJack
from casino_games.craps import Craps
from casino_games.head_or_tail import Head_or_tail
from casino_games.roulette import Roulette
from casino_games.slot_machine import SlotMachine
from casino_games.gacha import Gacha, CollectionView
import random
import pandas as pd
import csv
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
from assets import Assets

import sys
from pathlib import Path

def get_base_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent

CSV_PATH = get_base_dir() / "utilisateurs.csv"


class CasinoView(ctk.CTkFrame):
    def __init__(self, master, controller, engine):
        super().__init__(master, fg_color="#0b0e11")
        self.controller = controller
        self.engine = engine
        self.pack(fill="both", expand=True)
        self.slot_machine_play = 0
        self.winning_slot_machine = 0
        self.roulette_play = 0
        self.winning_roulette = 0
        self.craps_play = 0
        self.winning_craps = 0
        self.black_jack_play = 0
        self.winning_black_jack = 0
        self.head_or_tail_play = 0
        self.winning_head_or_tail = 0
        self.gacha_play = 0
        self.winning_gacha = 0

        self.owned_cards = {}
        self.commun = 0
        self.rare = 0
        self.epic = 0
        self.legendary = 0
        self.secret = 0

        self.casino_frames = {}
        self.assets = Assets("Assets")
        self.create_selecter()

    def create_selecter(self):
        self.container_casino = ctk.CTkFrame(self, fg_color="#0b0e11")
        self.container_casino.pack(fill="both", expand=True)

        self.menu_casino = ctk.CTkFrame(self.container_casino, fg_color="#0b0e11")
        self.menu_casino.pack(fill="both", expand=True)

        for column in range(2):
            self.menu_casino.grid_columnconfigure(column, weight=1)

        promo_banner = ctk.CTkFrame(
            self.menu_casino, fg_color="#181a20", corner_radius=8
        )
        promo_banner.grid(
            row=0, column=0, columnspan=2, padx=24, pady=(20, 8), sticky="ew"
        )
        ctk.CTkLabel(
            promo_banner,
            text="PYNANCE CORPORATION | TECHNOLOGIES EXCLUSIVES MAKE-O-RICH™",
            text_color="#0ecb81",
            font=("Arial", 12, "bold"),
        ).pack(anchor="w", padx=20, pady=(14, 2))
        ctk.CTkLabel(
            promo_banner,
            text="Une nouvelle référence en matière de jeu.",
            text_color="#eaecef",
            font=("Arial", 24, "bold"),
        ).pack(anchor="w", padx=20)
        ctk.CTkLabel(
            promo_banner,
            text="Découvrez notre gamme d'expériences haute performance de nouvelle génération,"
            " conçue pour accompagner chacun de vos moments de victoire.",
            text_color="#848e9c",
            font=("Arial", 13),
            wraplength=760,
            justify="left",
        ).pack(anchor="w", padx=20, pady=(2, 14))

        try:
            wheel_pic = ctk.CTkImage(
                Image.open(self.assets.getAssetPath("roulette.png")),
                size=(180, 180),
            )
            slot_pic = ctk.CTkImage(
                Image.open(self.assets.getAssetPath("SlotMachine.png")),
                size=(180, 180),
            )
            craps_pic = ctk.CTkImage(
                Image.open(self.assets.getAssetPath("dice.png")),
                size=(180, 180),
            )
            card_pic = ctk.CTkImage(
                Image.open(self.assets.getAssetPath("poker-cards.png")),
                size=(180, 180),
            )
            coin_pic = ctk.CTkImage(
                Image.open(self.assets.getAssetPath("coin.png")),
                size=(180, 180),
            )
            gacha_pic = ctk.CTkImage(
                Image.open(self.assets.getAssetPath("summon.png")),
                size=(180, 180),
            )
            addiction_pic = ctk.CTkImage(
                Image.open(self.assets.getAssetPath("casino.png")),
                size=(180, 180),
            )
        except:
            wheel_pic = slot_pic = craps_pic = card_pic = coin_pic = None

        games_frame = ctk.CTkFrame(self.menu_casino, fg_color="transparent")
        games_frame.grid(
            row=1, column=0, columnspan=2, padx=18, pady=(16, 8), sticky="w"
        )

        for column in range(2):
            games_frame.grid_columnconfigure(column, weight=1)

        self.btn_wheel = ctk.CTkButton(
            games_frame,
            text="PyWheel™",
            width=240,
            height=225,
            fg_color="#181a20",
            hover_color="#2b313a",
            text_color="#eaecef",
            corner_radius=8,
            image=wheel_pic,
            compound="top",
            command=self.open_roulette,
        )
        self.btn_wheel.grid(row=0, column=0, padx=6, pady=(0, 8))

        self.btn_slot_machine = ctk.CTkButton(
            games_frame,
            text="PySlots™",
            width=240,
            height=225,
            fg_color="#181a20",
            hover_color="#2b313a",
            text_color="#eaecef",
            corner_radius=8,
            image=slot_pic,
            compound="top",
            command=self.open_slot_machine,
        )
        self.btn_slot_machine.grid(row=0, column=1, padx=6, pady=(0, 8))

        self.btn_craps = ctk.CTkButton(
                    games_frame,
                    text="PyCraps™",
                    width=240,
                    height=225,
                    fg_color="#181a20",
                    hover_color="#2b313a",
                    text_color="#eaecef",
                    corner_radius=8,
                    image=craps_pic,
                    compound="top",
                    command=self.open_craps,
                )
        self.btn_craps.grid(row=0, column=2, padx=6, pady=(0, 8))

        self.btn_black_jack = ctk.CTkButton(
                    games_frame,
                    text="PyJack™",
                    width=240,
                    height=225,
                    fg_color="#181a20",
                    hover_color="#2b313a",
                    text_color="#eaecef",
                    corner_radius=8,
                    image=card_pic,
                    compound="top",
                    command=self.open_black_jack,
                )
        self.btn_black_jack.grid(row=0, column=3, padx=6, pady=(0, 8))

        self.btn_head_or_tail = ctk.CTkButton(
                    games_frame,
                    text="PyTail™",
                    width=240,
                    height=225,
                    fg_color="#181a20",
                    hover_color="#2b313a",
                    text_color="#eaecef",
                    corner_radius=8,
                    image=coin_pic,
                    compound="top",
                    command=self.open_head_or_tail,
                )
        self.btn_head_or_tail.grid(row=0, column=4, padx=6, pady=(0, 8))

        self.btn_gacha = ctk.CTkButton(
                    games_frame,
                    text="PyCha™",
                    width=240,
                    height=225,
                    fg_color="#181a20",
                    hover_color="#2b313a",
                    text_color="#eaecef",
                    corner_radius=8,
                    image=gacha_pic,
                    compound="top",
                    command=self.open_gacha,
                )
        self.btn_gacha.grid(row=0, column=5, padx=6, pady=(0, 8))

        self.btn_stats = ctk.CTkButton(
                    games_frame,
                    text="Addiction™",
                    width=240,
                    height=225,
                    fg_color="#181a20",
                    hover_color="#2b313a",
                    text_color="#eaecef",
                    corner_radius=8,
                    image=addiction_pic,
                    compound="top",
                    command=self.open_stat,
                )
        self.btn_stats.grid(row=2, column=5, padx=6, pady=(0, 8))

        ctk.CTkLabel(
            games_frame,
            text="Notre plateforme décisionnelle à 360 degrés, conçue avec précision,"
            " intègre des analyses des probabilités de nouvelle génération à chaque tirage.",
            text_color="#848e9c",
            font=("Arial", 13),
            width=240,
            wraplength=230,
            justify="center",
        ).grid(row=1, column=0, padx=6, sticky="n")

        ctk.CTkLabel(
            games_frame,
            text="Activez notre moteur de récompenses ultra-rapide,"
            " reposant sur une dynamique multi-rouleaux et un système exclusif de synchronisation des symboles.",
            text_color="#848e9c",
            font=("Arial", 13),
            width=240,
            wraplength=230,
            justify="center",
        ).grid(row=1, column=1, padx=6, sticky="n")

        ctk.CTkLabel(
            games_frame,
            text="Activez notre technologie cubique d'investissements personnalisée de précision de renommée mondiale "
            "et découvrez les nombreuses possibilités offertes par son design innovant et dynamique.",
            text_color="#848e9c",
            font=("Arial", 13),
            width=240,
            wraplength=230,
            justify="center",
                ).grid(row=1, column=2, padx=6, sticky="n")

        ctk.CTkLabel(
            games_frame,
            text="Découvrez PyJack™, une simulation du jeu iconique BlackJack, développée par nos experts en cartomancie" \
            " et maintenue à la fine pointe de la technologie. Avec ses deux couleurs et ses quatre types, notre prototype " \
            "vous offre 8x10^67 possibilités d'investissements.",
            text_color="#848e9c",
            font=("Arial", 13),
            width=240,
            wraplength=230,
            justify="center",
                ).grid(row=1, column=3, padx=6, sticky="n")

        ctk.CTkLabel(
            games_frame,
            text="Découvrez PyTail, le simulateur de lancer de pièce ultra-réaliste, fièrement développé par des chômeurs ! " \
            "Mettez votre chance à l'épreuve avec deux des monnaies les plus célèbres au monde : le dollar côté face, le bitcoin côté pile.",
            text_color="#848e9c",
            font=("Arial", 13),
            width=240,
            wraplength=230,
            justify="center",
                ).grid(row=1, column=4, padx=6, sticky="n")

        ctk.CTkLabel(
            games_frame,
            text="En manque de dopamine? Venez tenter votre chance dans ce jeu où la chance est l'unique qualité nécessaire." \
            "Soyez prêt à devenir accro a cette dose de dopamine constante",
            text_color="#848e9c",
            font=("Arial", 13),
            width=240,
            wraplength=230,
            justify="center",
                ).grid(row=1, column=5, padx=6, sticky="n")

        """ Initialisation SlotMachine arrière-plan """
        self.roulette_view = Roulette(
            self.container_casino, self.engine, self, back_callback=self.return_menu
        )
        self.roulette_view.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.roulette_view.lower()

        self.slot_view = SlotMachine(
            self.container_casino, self.engine, self, back_callback=self.return_menu
        )
        self.slot_view.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.slot_view.lower()

        self.craps_view = Craps(
            self.container_casino, self.engine, self, back_callback=self.return_menu
        )
        self.craps_view.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.craps_view.lower()

        self.black_jack_view = BlackJack(
            self.container_casino, self.engine, self, back_callback=self.return_menu
        )
        self.black_jack_view.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.black_jack_view.lower()

        self.head_or_tail_view = Head_or_tail(
            self.container_casino, self.engine, self, back_callback=self.return_menu
        )
        self.head_or_tail_view.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.head_or_tail_view.lower()

        self.gacha_view = Gacha(
            self.container_casino, self.engine, self, back_callback=self.return_menu
        )
        self.gacha_view.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.gacha_view.lower()

        self.collection_view = CollectionView(
            self.container_casino, self.engine, self, self.gacha_view, back_callback=self.gacha_view.show,
        )
        self.collection_view.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.collection_view.lower()
        self.gacha_view.collection_view = self.collection_view

        self.stat_view = stat_of_addiction(
            self.container_casino, self.engine, self, back_callback=self.return_menu
        )
        self.stat_view.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.stat_view.lower()

    def actualize(self):
        self.roulette_view.update_cash_display()
        self.slot_view.update_cash_display()

    def open_roulette(self):
        """Roulette premier plan"""
        self.roulette_view.show()

    def open_slot_machine(self):
        """Machine à sous premier plan"""
        self.slot_view.show()

    def open_craps(self):
        """Craps premier plan"""
        self.craps_view.show()

    def open_black_jack(self):
        self.actualize()
        self.black_jack_view.show()

    def open_head_or_tail(self):
        self.head_or_tail_view.show()

    def open_gacha(self):
        self.gacha_view.show()

    def open_stat(self):
        self.stat_view.show()

    def return_menu(self):
        """Casino premier plan"""
        self.actualize()
        self.menu_casino.tkraise()

class stat_of_addiction(ctk.CTkFrame):
    def __init__(self, master, engine, casino_view:CasinoView, back_callback=None):
        super().__init__(master, fg_color="#0b0e11")
        self.engine = engine
        self.casino_view = casino_view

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

        self.btn_save = ctk.CTkButton(
            header,
            text="Sauvegarder",
            command=self.save,
            width=120,
            height=35,
            fg_color="gray30",
            hover_color="gray40"
            )
        self.btn_save.pack(side="right", padx=10)

        self.btn_load = ctk.CTkButton(
            header,
            text="Charger",
            command=self.load,
            width=120,
            height=35,
            fg_color="gray30",
            hover_color="gray40"
            )
        self.btn_load.pack(side="right", padx=10)

        self.figs = {}
        self.axes = {}
        self.canvases = {}
        
        self._init_graphs()
        self.refresh_graph()

    def _init_graphs(self):
        self.graphs_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.graphs_frame.pack(fill="both", expand=True, padx=20, pady=(10, 15))

        for col in range(4):
            self.graphs_frame.grid_columnconfigure(col, weight=1)

        games = self._get_games_stats()
        num_donut_rows = max(1, (len(games) + 1) // 2)

        for r in range(num_donut_rows + 1):
            self.graphs_frame.grid_rowconfigure(r, weight=1)

        self.fig_games, self.ax_games = plt.subplots(figsize=(6, 4), facecolor="#0b0e11")
        self.canvas_games = FigureCanvasTkAgg(self.fig_games, master=self.graphs_frame)
        self.canvas_games.get_tk_widget().grid(
            row=0,
            column=0,
            rowspan=num_donut_rows,
            columnspan=2,
            padx=(0, 10),
            pady=10,
            sticky="nsew",
        )

        for idx, game in enumerate(games):
            key = game["key"]
            row = idx // 2
            col = 2 + (idx % 2)

            fig, ax = plt.subplots(figsize=(3.5, 3.0), facecolor="#0b0e11")
            canvas = FigureCanvasTkAgg(fig, master=self.graphs_frame)
            canvas.get_tk_widget().grid(
                row=row,
                column=col,
                padx=10,
                pady=10,
                sticky="nsew",
            )

            self.figs[key] = fig
            self.axes[key] = ax
            self.canvases[key] = canvas

        gacha_row = num_donut_rows
        self.fig_gacha, self.ax_gacha = plt.subplots(figsize=(3.5, 3.0), facecolor="#0b0e11")
        self.canvas_gacha = FigureCanvasTkAgg(self.fig_gacha, master=self.graphs_frame)
        self.canvas_gacha.get_tk_widget().grid(
            row=gacha_row,
            column=2,
            columnspan=2,
            padx=10,
            pady=10,
            sticky="nsew",
        )

    def graph_of_play(self):
        game_name = ["Roulette", "Machine à sous", "Craps", "Black Jack","Pile ou Face", "Gacha"]
        played_game = [
            self.casino_view.roulette_play,
            self.casino_view.slot_machine_play,
            self.casino_view.craps_play,
            self.casino_view.black_jack_play,
            self.casino_view.head_or_tail_play,
            self.casino_view.gacha_play
        ]

        self.ax_games.clear()
        self.ax_games.set_facecolor("#0b0e11")
        self.ax_games.bar(game_name, played_game, color=("#a30fed", "#3b0fed", "#0f82ed","#0CBAE6","#0CE6E2","#0CE6AF"))
        self.ax_games.set_title("Nombre de parties lancées", color="white")
        self.ax_games.set_xlabel("Jeux", color="white")
        self.ax_games.tick_params(colors="white")
        self.canvas_games.draw()

    def _get_games_stats(self):
        return [
            {
                "key": "roulette",
                "label": "Roulette",
                "plays": self.casino_view.roulette_play,
                "wins": self.casino_view.winning_roulette,
            },
            {
                "key": "slot_machine",
                "label": "Machine à sous",
                "plays": self.casino_view.slot_machine_play,
                "wins": self.casino_view.winning_slot_machine,
            },
            {
                "key": "craps",
                "label": "Craps",
                "plays": self.casino_view.craps_play,
                "wins": self.casino_view.winning_craps,
            },
            {
                "key": "black_jack",
                "label": "Black Jack",
                "plays": self.casino_view.black_jack_play,
                "wins": self.casino_view.winning_black_jack,
            },
            {
                "key": "head_or_tail",
                "label": "Pile ou Face",
                "plays": self.casino_view.head_or_tail_play,
                "wins": self.casino_view.winning_head_or_tail,
            },
        ]

    def graph_of_win(self):
        for game in self._get_games_stats():
            key = game["key"]
            label = game["label"]
            plays = max(0, game["plays"])
            wins = max(0, game["wins"])
            losses = max(0, plays - wins)

            ax = self.axes[key]
            canvas = self.canvases[key]

            ax.clear()
            ax.set_facecolor("#0b0e11")

            if plays == 0:
                ax.pie(
                    [1],
                    wedgeprops={"width": 0.4},
                    colors=["#525457"],
                )
                ax.text(
                    0,
                    0,
                    "Aucune partie",
                    ha="center",
                    va="center",
                    color="white",
                    fontsize=10,
                    fontweight="bold",
                )
            else:
                game_won = pd.Series([losses, wins], index=["Perdu", "Gagné"])
                ax.pie(
                    game_won,
                    labels=game_won.index,
                    autopct="%1.0f%%",
                    startangle=90,
                    wedgeprops={"width": 0.4},
                    colors=("#ed0f0f", "#1eed0f"),
                    textprops={"color": "white"},
                    pctdistance=0.8,
                )

            ax.set_title(f"{label} — Gagné / Perdu", color="white")
            ax.set_xlabel(label, color="white")
            ax.tick_params(colors="white")
            canvas.draw()

    def graph_of_gacha(self):
        labels = ["Commun", "Rare", "Épique", "Légendaire", "Secrète"]
        counts = [
            max(0, self.casino_view.commun),
            max(0, self.casino_view.rare),
            max(0, self.casino_view.epic),
            max(0, self.casino_view.legendary),
            max(0, self.casino_view.secret),
        ]
        colors = ["#9ca3af", "#3b82f6", "#a855f7", "#f59e0b", "#f55d0b"]

        ax = self.ax_gacha
        canvas = self.canvas_gacha

        ax.clear()
        ax.set_facecolor("#0b0e11")
        
        total = sum(counts)
        if total == 0:
            ax.pie(
                [1],
                wedgeprops={"width": 0.4},
                colors=["#525457"],
            )
            ax.text(
                0,
                0,
                "Aucun tirage",
                ha="center",
                va="center",
                color="white",
                fontsize=10,
                fontweight="bold",
            )
        else:
            filtered = [
                (l, c, col) for l, c, col in zip(labels, counts, colors) if c > 0
            ]
            f_labels, f_counts, f_colors = zip(*filtered)

            ax.pie(
                f_counts,
                labels=None,
                startangle=90,
                wedgeprops={"width": 0.4},
                colors=f_colors,
            )

            legend_labels = [
                f"{l} ({c / total * 100:.2f}%)" for l, c in zip(f_labels, f_counts)
            ]
            ax.legend(
                legend_labels,
                loc="center left",
                bbox_to_anchor=(1.0, 0.5),
                frameon=False,
                labelcolor="white",
                fontsize=9,
            )
            self.fig_gacha.subplots_adjust(right=0.68)

        ax.set_title("Gacha — Répartition des raretés", color="white")
        canvas.draw()

    def save(self):
        cash = self.engine.database.getPath(f"cash:{self.engine.username}")
        donnees = [
            ["game","play","win"],
            ["Black Jack", self.casino_view.black_jack_play, self.casino_view.winning_black_jack],
            ["Craps", self.casino_view.craps_play, self.casino_view.winning_craps],
            ["Gacha",self.casino_view.gacha_play, self.casino_view.winning_gacha],
            ["Head or tail",self.casino_view.head_or_tail_play,self.casino_view.winning_head_or_tail],
            ["Roulette",self.casino_view.roulette_play,self.casino_view.winning_roulette],
            ["Slot machine",self.casino_view.slot_machine_play,self.casino_view.winning_slot_machine],
            [
                "Gacha_rarities",
                self.casino_view.commun,
                self.casino_view.rare,
                self.casino_view.epic,
                self.casino_view.legendary,
                self.casino_view.secret,
            ],
        ]
        if hasattr(self.casino_view, "gacha_view"):
            for card_id, qty in self.casino_view.owned_cards.items():
                if qty > 0:
                    donnees.append(["carte", card_id, qty])

        with open(CSV_PATH, mode="w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["cash",cash])
            writer.writerows(donnees)

    def load(self):
        if hasattr(self.casino_view, "gacha_view"):
            self.casino_view.owned_cards = {}

        try:
            with open(CSV_PATH, mode="r", newline='') as file:
                reader = csv.reader(file)
                rows = [row for row in reader if row]
        except FileNotFoundError:
            return

        if not rows:
            return

        """Récupérer le cash sur la première ligne"""
        if rows[0][0].lower() == "cash" and len(rows[0]) >= 2:
            try:
                saved_cash = int(float(rows[0][1]))
                self.engine.database.setPath(f"cash:{self.engine.username}", saved_cash)
            except ValueError:
                pass
            game_rows = rows[1:]
        else:
            game_rows = rows

        """Correspondance le CSV et les attributs de CasinoView"""
        game_map = {
            "black jack": ("black_jack_play", "winning_black_jack"),
            "craps": ("craps_play", "winning_craps"),
            "gacha": ("gacha_play","winning_gacha"),
            "head or tail": ("head_or_tail_play", "winning_head_or_tail"),
            "roulette": ("roulette_play", "winning_roulette"),
            "slot machine": ("slot_machine_play", "winning_slot_machine"),
        }

        for row in game_rows:
            if not row:
                continue
            label_row = row[0].strip().lower()
            if label_row == "game":
                continue
            if label_row == "gacha_rarities" and len(row) >= 6:
                try:
                    self.casino_view.commun = int(float(row[1]))
                    self.casino_view.rare = int(float(row[2]))
                    self.casino_view.epic = int(float(row[3]))
                    self.casino_view.legendary = int(float(row[4]))
                    self.casino_view.secret = int(float(row[5]))
                except ValueError:
                    pass
                continue
            if len(row) >= 3 and label_row in game_map:
                play_attr, win_attr = game_map[label_row]
                try:
                    plays = int(float(row[1]))
                    wins = int(float(row[2]))
                    setattr(self.casino_view, play_attr, plays)
                    setattr(self.casino_view, win_attr, wins)
                except ValueError:
                    pass
            if label_row == "carte" and len(row) >= 3 and hasattr(self.casino_view, "gacha_view"):
                try:
                    card_id = row[1].strip()
                    qty = int(float(row[2]))
                    if qty > 0:
                        self.casino_view.owned_cards[card_id] = qty
                except ValueError:
                    pass
                continue

        """Mettre à jour l'affichage du cash dans les jeux et les graphiques"""
        if hasattr(self.casino_view, "actualize"):
            self.casino_view.actualize()
        if hasattr(self.casino_view, "black_jack_view"):
            self.casino_view.black_jack_view.update_cash_display()
        if hasattr(self.casino_view, "head_or_tail_view"):
            self.casino_view.head_or_tail_view.update_cash_display()
        if hasattr(self.casino_view, "craps_view"):
            self.casino_view.craps_view.update_cash_display()
        if hasattr(self.casino_view, "roulette_view"):
            self.casino_view.roulette_view.update_cash_display()
        if hasattr(self.casino_view, "slot_view"):
            self.casino_view.slot_view.update_cash_display()
        if hasattr(self.casino_view, "gacha_view"):
            self.casino_view.gacha_view.update_cash_display()

        self.refresh_graph()

    def refresh_graph(self):
        self.graph_of_play()
        self.graph_of_win()
        self.graph_of_gacha()

    def show(self):
        self.refresh_graph()
        self.tkraise()
