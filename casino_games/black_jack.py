from __future__ import annotations
import customtkinter as ctk
import tkinter as tk
from PIL import Image
from engine import Engine
import random
from assets import Assets

"""Basé sur le jeu de casino, le black jack"""
"""https://fr.wikipedia.org/wiki/Blackjack_(jeu)"""

class BlackJack(ctk.CTkFrame):
    def __init__(self, master, engine, casino_view:CasinoView, back_callback=None):
        super().__init__(master, fg_color="#0b0e11")
        self.engine = engine
        self.casino_view = casino_view
        self.player_standing = False
        self.deck = []
        self.dealer_hand = []
        self.player_hand = []
        self.dealer_labels = []
        self.player_labels = []
        self.player_cash = self.engine.database.getPath(f"cash:{self.engine.username}")
        self.current_bet = 0

        self.assets = Assets("Assets")

        cards_back = self.assets.getAssetPath("red_back_light_inner.png")
        with Image.open(cards_back) as back_img:
            self.card_back_image = ctk.CTkImage(
                dark_image=back_img.copy(), size=(110, 154)
            )

        suits = ["clubs", "diamond", "heart", "spade"]
        self.cards = {}
        self.loaded_images = []
        for suit in suits:
            for rank in range(1, 14):
                filename = f"card_{suit}_{rank}.png"
                path = self.assets.getAssetPath(filename)
                with Image.open(path) as card_img:
                    ctk_img = ctk.CTkImage(
                        dark_image=card_img.copy(), size=(110, 154)
                    )
                self.loaded_images.append(ctk_img)
                self.cards[(suit, rank)] = {
                    "filename": filename,
                    "suit": suit,
                    "rank": rank,
                    "image": ctk_img,
                }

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
            text="CASINO  /  BLACK JACK",
            text_color="#848e9c",
            font=("Arial", 12, "bold"),
        ).pack(side="right", pady=6)

        """Corps"""

        ctk.CTkLabel(
            self,
            text="Un croupier, un joueur. Un gagnant, un perdant",
            text_color="#eaecef",
            font=("Arial", 28, "bold"),
        ).pack(pady=(5, 2))
        ctk.CTkLabel(
            self,
            text="Ayez une main plus forte que le Croupier",
            text_color="#848e9c",
            font=("Arial", 13),
        ).pack(pady=(0, 14))

        align = ctk.CTkFrame(self, fg_color="#0b0e11", corner_radius=12)
        align.pack(anchor="center", padx=32, pady=(0, 12))

        croupier_card = ctk.CTkFrame(align, fg_color="#181a20", corner_radius=12)
        #croupier_card.pack(anchor="nw", padx=32, pady=(0, 12))
        croupier_card.grid(row= 0, column=0, padx=75)

        ctk.CTkLabel(croupier_card, text="Croupier :", text_color="#e13131", font=("Arial", 28)).pack()
        self.lbl_dealer_score = ctk.CTkLabel(croupier_card, text="", text_color="#848e9c",font=("Arial", 15))
        self.lbl_dealer_score.pack(pady=10)

        self.card_frame = ctk.CTkFrame(croupier_card, fg_color="transparent")
        self.card_frame.pack(padx=22, pady=(24, 16))

        self.player_frame = ctk.CTkFrame(align, fg_color="#181a20", corner_radius=12)
        #self.player_frame.pack(anchor="ne", padx=22, pady=(24, 16))
        self.player_frame.grid(row= 0, column=1, padx=75)

        ctk.CTkLabel(self.player_frame, text="Joueur :", text_color="#0ecb81", font=("Arial", 28)).pack()
        self.lbl_player_score = ctk.CTkLabel(self.player_frame, text="", text_color="#848e9c",font=("Arial", 15))
        self.lbl_player_score.pack(pady=10)

        self.player_cards_frame = ctk.CTkFrame(self.player_frame, fg_color="transparent")
        self.player_cards_frame.pack(padx=16, pady=(8, 16))

        self.bet_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.bet_frame.pack(pady=10)

        ctk.CTkLabel(self.player_frame, text="Montant de la mise :", font=("Arial", 14)).pack()
        self.ammount_entry = ctk.CTkEntry(self.bet_frame, font=("Arial", 14))
        self.ammount_entry.grid(row=0, column=1, padx=(0, 8))
        self.ammount_entry.insert(0,"1000")

        self.btn_bet = ctk.CTkButton(
            self.bet_frame,
            text="Pariez",
            width=120,
            height=34,
            fg_color="#0ecb81",
            hover_color="#0bb878",
            text_color="#0b0e11",
            font=("Arial", 14, "bold"),
            corner_radius=8,
            command=self.gamble,
        )
        self.btn_bet.grid(row=0, column=0, padx=10)

        self.btn_all_in = ctk.CTkButton(
            self.bet_frame,
            text="ALL-IN",
            width=120,
            height=34,
            fg_color="#0ecb81",
            hover_color="#0bb878",
            text_color="#0b0e11",
            font=("Arial", 14, "bold"),
            corner_radius=8,
            command=self.all_in,
        )
        self.btn_all_in.grid(row=0, column=2, padx=10)

        actions_frame = ctk.CTkFrame(self, fg_color="transparent")
        actions_frame.pack(pady=(4, 10))

        self.btn_hit = ctk.CTkButton(
            actions_frame,
            text="Ajouter une carte",
            width=150,
            height=38,
            fg_color="#0ecb81",
            hover_color="#0bb878",
            text_color="#0b0e11",
            font=("Arial", 14, "bold"),
            corner_radius=8,
            command=self.hit_card,
        )
        self.btn_hit.grid(row=0, column=0, padx=8)

        self.btn_stand = ctk.CTkButton(
            actions_frame,
            text="S'arrêter",
            width=150,
            height=38,
            fg_color="gray30",
            hover_color="gray40",
            font=("Arial", 14, "bold"),
            corner_radius=8,
            command=self.stand_turn,
        )
        self.btn_stand.grid(row=0, column=1, padx=8)

        self.btn_restart = ctk.CTkButton(
            actions_frame,
            text="Recommenceer",
            width=150,
            height=38,
            fg_color="gray30",
            hover_color="gray40",
            font=("Arial", 14, "bold"),
            corner_radius=8,
            command=self.refresh,
        )
        self.btn_restart.grid(row=0, column=2, padx=8)

        self.lbl_status = ctk.CTkLabel(
            self,
            text="",
            text_color="#eaecef",
            font=("Arial", 16, "bold"),
        )
        self.lbl_status.pack(pady=(2, 6))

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

        self.refresh()

    def show(self):
        self.refresh()
        self.update_cash_display()
        self.tkraise()

    def update_cash_display(self, cash=None):
        """Met à jour l'affichage du solde en temps réel"""
        if cash is None:
            cash = self.engine.database.getPath(f"cash:{self.engine.username}")
        self.user_cash.configure(text=f"⭐ {cash} $ ⭐")
        self.update_idletasks()

    def card_master(self, reveal_hidden=False, new_hand=False):
        self.dealer_labels = []

        if new_hand or len(self.dealer_hand) < 2:
            self.dealer_hand = [self._draw_card(), self._draw_card()]

        for widget in self.card_frame.winfo_children():
            widget.destroy()

        for column, card in enumerate(self.dealer_hand):
            reel = ctk.CTkFrame(
                self.card_frame,
                fg_color="#0b0e11",
                corner_radius=10,
                width=124,
                height=168,
            )
            reel.grid(row=0, column=column, padx=9)
            reel.grid_propagate(False)

            img = card["image"] if (column == 0 or reveal_hidden) else self.card_back_image
            label = ctk.CTkLabel(reel, text="", image=img)
            label.place(relx=0.5, rely=0.5, anchor="center")
            self.dealer_labels.append(label)

    def player(self):
        self.player_labels = []

        for widget in self.player_cards_frame.winfo_children():
            widget.destroy()

        for column, card in enumerate(self.player_hand):
            reel = ctk.CTkFrame(
                self.player_cards_frame,
                fg_color="#0b0e11",
                corner_radius=10,
                width=110,
                height=154,
            )
            reel.grid(row=0, column=column, padx=9)
            reel.grid_propagate(False)

            label = ctk.CTkLabel(reel, text="", image=card["image"])
            label.place(relx=0.5, rely=0.5, anchor="center")
            self.player_labels.append(label)

    def _draw_card(self):
        """Pioche une carte"""
        if not self.deck:
            used_cards = {
                c["filename"] for c in (self.dealer_hand + self.player_hand)
            }
            self.deck = [
                card for card in self.cards.values()
                if card["filename"] not in used_cards
            ]
            random.shuffle(self.deck)

        return self.deck.pop() if self.deck else random.choice(list(self.cards.values()))

    def hit_card(self):
        """Ajoute une carte dans la main du joueur"""
        if self.player_standing or not self.cards:
            return
        if self.current_bet <= 0:
            self.lbl_status.configure(
                text="Placez une mise avant de jouer !",
                text_color="orange",
            )
            return

        self.player_hand.append(self._draw_card())
        self.player()
        self._update_scores_display(reveal_dealer=False)

        player_score = self.calculate_hand_value(self.player_hand)
        if player_score > 21:
            self.player_standing = True
            self.btn_hit.configure(state="disabled")
            self.btn_stand.configure(state="disabled")
            self.btn_bet.configure(state="disabled")
            self.btn_all_in.configure(state="disabled")
            self.card_master(reveal_hidden=True, new_hand=False)
            self._update_scores_display(reveal_dealer=True)
            self.victory()

    def stand_turn(self):
        """Stop la pioche de carte du joueur"""
        if self.player_standing:
            return
        if self.current_bet <= 0:
            self.lbl_status.configure(
                text="Placez une mise avant de jouer !",
                text_color="orange",
            )
            return

        self.player_standing = True
        self.btn_hit.configure(state="disabled")
        self.btn_stand.configure(state="disabled")
        self.btn_bet.configure(state="disabled")
        self.btn_all_in.configure(state="disabled")

        while self.calculate_hand_value(self.dealer_hand) < 17:
            self.dealer_hand.append(self._draw_card())

        self.card_master(reveal_hidden=True, new_hand=False)
        self._update_scores_display(reveal_dealer=True)
        self.lbl_status.configure(text="Tour terminé — Carte du croupier révélée")

        self.victory()

    def victory(self):
        self.casino_view.black_jack_play += 1
        self.player_cash = self.engine.database.getPath(f"cash:{self.engine.username}")
        player_score = self.calculate_hand_value(self.player_hand)
        dealer_score = self.calculate_hand_value(self.dealer_hand)

        if player_score > 21:
            self.lbl_status.configure(
                text=f"Bust ({player_score}) ! Vous avez dépassé 21.",
                text_color="#f6465d",
            )
        elif dealer_score > 21 or player_score > dealer_score:
            winnings = self.current_bet * 2
            self.player_cash += winnings
            self.engine.database.setPath(f"cash:{self.engine.username}", self.player_cash)
            self.lbl_status.configure(
                text=f"Gagné ! +{winnings} $ ({player_score} contre {dealer_score})",
                text_color="#0ecb81",
            )
            self.casino_view.winning_black_jack += 1
        elif player_score < dealer_score:
            self.lbl_status.configure(
                text=f"Perdu... ({player_score} contre {dealer_score})",
                text_color="#f6465d",
            )   
        else:
            self.player_cash += self.current_bet
            self.engine.database.setPath(f"cash:{self.engine.username}", self.player_cash)
            self.lbl_status.configure(
                text=f"Égalité ! Mise rendue ({player_score} partout)",
                text_color="#eaecef",
            )
            self.casino_view.winning_black_jack += 1

        self.current_bet = 0
        self.update_cash_display(self.player_cash)

    def calculate_hand_value(self, hand):
        total = 0
        aces = 0

        for card in hand:
            rank = card["rank"]
            if rank == 1:
                aces += 1
                total += 11
            elif rank >= 11:
                total += 10
            else:
                total += rank

        """21 dépassé, avec as alors as 11 => 1"""
        while total > 21 and aces > 0:
            total -= 10
            aces -= 1

        return total

    def _update_scores_display(self, reveal_dealer=False):
        player_score = self.calculate_hand_value(self.player_hand)
        self.lbl_player_score.configure(text=f"Score : {player_score}")

        if not self.dealer_hand:
            self.lbl_dealer_score.configure(text="Score : ?")
        elif reveal_dealer:
            dealer_score = self.calculate_hand_value(self.dealer_hand)
            self.lbl_dealer_score.configure(text=f"Score : {dealer_score}")
        else:
            visible_score = self.calculate_hand_value([self.dealer_hand[0]])
            self.lbl_dealer_score.configure(text=f"Score : {visible_score} + ?")

    def refresh(self):
        self.player_standing = False
        self.current_bet = 0
        self.player_cash = self.engine.database.getPath(f"cash:{self.engine.username}")
        self.btn_hit.configure(state="normal")
        self.btn_stand.configure(state="normal")
        self.btn_bet.configure(state="normal")
        self.btn_all_in.configure(state="normal")
        self.lbl_status.configure(
            text="Misez avec 'Pariez' pour commencer", text_color="#eaecef"
        )

        if self.cards:
            self.deck = list(self.cards.values())
            random.shuffle(self.deck)

            self.player_hand = [self._draw_card(), self._draw_card()]
            self.card_master(reveal_hidden=False, new_hand=True)
            self.player()
            self.update_cash_display(self.player_cash)
            self._update_scores_display(reveal_dealer=False)

    def restart(self):
        for widget in self.player_frame.winfo_children():
            widget.destroy()

    def gamble(self):
        if self.player_standing:
            self.lbl_status.configure(
                text="La manche est terminée, cliquez sur Recommenceer.",
                text_color="orange",
            )
            return

        try:
            bet = int(self.ammount_entry.get())
            if bet <= 0:
                raise ValueError
        except ValueError:
            self.lbl_status.configure(
                text="Saisissez une mise valide !", text_color="orange"
            )
            return

        self.player_cash = self.engine.database.getPath(f"cash:{self.engine.username}")

        if bet > self.player_cash:
            self.lbl_status.configure(
                text="Pas assez d'argent !", text_color="orange"
            )
            return

        self.current_bet += bet
        self.player_cash -= bet
        self.engine.database.setPath(f"cash:{self.engine.username}", self.player_cash)
        self.update_cash_display(self.player_cash)
        self.lbl_status.configure(
            text=f"Mise actuelle : {self.current_bet} $ — À vous de jouer",
            text_color="#0ecb81",
        )

    def all_in(self):
        if self.player_standing:
            self.lbl_status.configure(
                text="La manche est terminée, cliquez sur Recommenceer.",
                text_color="orange",
            )
            return

        cash = self.engine.database.getPath(f"cash:{self.engine.username}")
        if cash <= 0:
            self.lbl_status.configure(
                text="Pas assez d'argent !", text_color="orange"
            )
            return

        self.current_bet += cash
        self.player_cash = 0
        self.engine.database.setPath(f"cash:{self.engine.username}", 0)
        self.update_cash_display(0)
        self.lbl_status.configure(
            text=f"ALL-IN ! Mise actuelle : {self.current_bet} $ — À vous de jouer",
            text_color="#0ecb81",
        )