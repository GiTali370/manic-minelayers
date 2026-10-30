"""Écran d'accueil et menu de configuration de la partie (JcJ, contre bot, choix des bots)."""

from __future__ import annotations

import tkinter as tk
from typing import Any, Callable

from core.gui.constants import (
	BG_CARD,
	BG_HEADER,
	BG_WINDOW,
	COLOR_P1,
	COLOR_P2,
	COLOR_SUCCESS,
	DEFAULT_COLUMNS,
	DEFAULT_ROWS,
	FONT_BODY,
	FONT_BUTTON,
	FONT_SECTION,
	FONT_SUBTITLE,
	FONT_TITLE,
)

BOT_OPTIONS = [
	"StupidBot (Aléatoire)",
	"Tactic (Glouton)",
	"MinMax (Alpha-Bêta)",
	"MCTS (Monte Carlo)",
]


class MenuView(tk.Frame):
	"""Menu principal permettant de choisir le mode de jeu, les bots et la taille du plateau."""

	def __init__(
		self,
		parent: tk.Widget,
		on_start_game: Callable[[dict[str, Any]], None],
		on_quit: Callable[[], None] | None = None,
	) -> None:
		super().__init__(parent, bg=BG_WINDOW)
		self._on_start_game = on_start_game
		self._on_quit = on_quit

		self._game_mode = tk.StringVar(value="pve")  # "pvp", "pve", "eve"
		self._p1_choice = tk.StringVar(value="Humain")
		self._p2_choice = tk.StringVar(value=BOT_OPTIONS[0])
		self._rows_var = tk.IntVar(value=DEFAULT_ROWS)
		self._cols_var = tk.IntVar(value=DEFAULT_COLUMNS)

		self._build_ui()

	def _build_ui(self) -> None:
		"""Construit l'interface du menu d'accueil."""
		header_frame = tk.Frame(self, bg=BG_HEADER, pady=16)
		header_frame.pack(fill=tk.X)

		tk.Label(
			header_frame,
			text="♞ MANIC MINELAYERS",
			font=FONT_TITLE,
			fg="white",
			bg=BG_HEADER,
		).pack()

		tk.Label(
			header_frame,
			text="Jeu de stratégie du cavalier & pose de mines",
			font=FONT_SUBTITLE,
			fg="#CFD8DC",
			bg=BG_HEADER,
		).pack(pady=2)

		content_frame = tk.Frame(self, bg=BG_WINDOW, padx=25, pady=15)
		content_frame.pack(fill=tk.BOTH, expand=True)

		mode_card = tk.LabelFrame(
			content_frame,
			text=" 1. Mode de jeu ",
			font=FONT_SECTION,
			bg=BG_CARD,
			fg="#37474F",
			padx=15,
			pady=10,
			relief=tk.GROOVE,
		)
		mode_card.pack(fill=tk.X, pady=6)

		modes = [
			("Joueur contre Joueur (JcJ - Deux humains)", "pvp"),
			("Joueur contre Bot (JcE - Humain vs IA)", "pve"),
			("Bot contre Bot (Démonstration)", "eve"),
		]
		for label, val in modes:
			tk.Radiobutton(
				mode_card,
				text=label,
				value=val,
				variable=self._game_mode,
				command=self._on_mode_changed,
				font=FONT_BODY,
				bg=BG_CARD,
				activebackground=BG_CARD,
				anchor="w",
				cursor="hand2",
			).pack(fill=tk.X, pady=3)

		self._players_card = tk.LabelFrame(
			content_frame,
			text=" 2. Configuration des joueurs ",
			font=FONT_SECTION,
			bg=BG_CARD,
			fg="#37474F",
			padx=15,
			pady=10,
			relief=tk.GROOVE,
		)
		self._players_card.pack(fill=tk.X, pady=6)

		p1_frame = tk.Frame(self._players_card, bg=BG_CARD)
		p1_frame.pack(fill=tk.X, pady=4)
		tk.Label(
			p1_frame,
			text="Joueur 1 (Bleu) :",
			font=FONT_BODY,
			fg=COLOR_P1,
			bg=BG_CARD,
			width=16,
			anchor="w",
		).pack(side=tk.LEFT)
		self._p1_menu = tk.OptionMenu(p1_frame, self._p1_choice, "Humain", *BOT_OPTIONS)
		self._p1_menu.config(bg="#ECEFF1", font=FONT_BODY, relief=tk.GROOVE, width=22)
		self._p1_menu.pack(side=tk.LEFT, padx=6)

		p2_frame = tk.Frame(self._players_card, bg=BG_CARD)
		p2_frame.pack(fill=tk.X, pady=4)
		tk.Label(
			p2_frame,
			text="Joueur 2 (Rouge) :",
			font=FONT_BODY,
			fg=COLOR_P2,
			bg=BG_CARD,
			width=16,
			anchor="w",
		).pack(side=tk.LEFT)
		self._p2_menu = tk.OptionMenu(p2_frame, self._p2_choice, "Humain", *BOT_OPTIONS)
		self._p2_menu.config(bg="#ECEFF1", font=FONT_BODY, relief=tk.GROOVE, width=22)
		self._p2_menu.pack(side=tk.LEFT, padx=6)

		self._on_mode_changed()

		board_card = tk.LabelFrame(
			content_frame,
			text=" 3. Dimensions du plateau ",
			font=FONT_SECTION,
			bg=BG_CARD,
			fg="#37474F",
			padx=15,
			pady=8,
			relief=tk.GROOVE,
		)
		board_card.pack(fill=tk.X, pady=6)

		dims_frame = tk.Frame(board_card, bg=BG_CARD)
		dims_frame.pack(fill=tk.X)

		tk.Label(dims_frame, text="Lignes :", font=FONT_BODY, bg=BG_CARD).pack(side=tk.LEFT, padx=4)
		tk.Spinbox(
			dims_frame,
			from_=3,
			to=8,
			textvariable=self._rows_var,
			width=4,
			font=FONT_BODY,
			justify="center",
		).pack(side=tk.LEFT, padx=6)

		tk.Label(dims_frame, text="Colonnes :", font=FONT_BODY, bg=BG_CARD).pack(side=tk.LEFT, padx=12)
		tk.Spinbox(
			dims_frame,
			from_=4,
			to=15,
			textvariable=self._cols_var,
			width=4,
			font=FONT_BODY,
			justify="center",
		).pack(side=tk.LEFT, padx=6)

		tk.Label(
			dims_frame,
			text="(Standard : 5 × 10)",
			font=FONT_SUBTITLE,
			fg="#78909C",
			bg=BG_CARD,
		).pack(side=tk.LEFT, padx=10)

		actions_frame = tk.Frame(self, bg=BG_WINDOW, pady=12)
		actions_frame.pack(fill=tk.X)

		btn_start = tk.Button(
			actions_frame,
			text="LANCER LA PARTIE",
			font=FONT_BUTTON,
			bg=COLOR_SUCCESS,
			fg="white",
			activebackground="#2E7D32",
			activeforeground="white",
			padx=20,
			pady=8,
			relief=tk.RAISED,
			cursor="hand2",
			command=self._launch_game,
		)
		btn_start.pack(pady=4)

		if self._on_quit is not None:
			tk.Button(
				actions_frame,
				text="Quitter",
				font=FONT_BODY,
				bg="#CFD8DC",
				fg="#37474F",
				padx=14,
				pady=3,
				relief=tk.GROOVE,
				cursor="hand2",
				command=self._on_quit,
			).pack(pady=2)

	def _on_mode_changed(self) -> None:
		"""Ajuste les sélections par défaut selon le mode choisi."""
		mode = self._game_mode.get()
		if mode == "pvp":
			self._p1_choice.set("Humain")
			self._p2_choice.set("Humain")
		elif mode == "pve":
			self._p1_choice.set("Humain")
			if self._p2_choice.get() == "Humain":
				self._p2_choice.set(BOT_OPTIONS[0])
		elif mode == "eve":
			if self._p1_choice.get() == "Humain":
				self._p1_choice.set(BOT_OPTIONS[0])
			if self._p2_choice.get() == "Humain":
				self._p2_choice.set(BOT_OPTIONS[0])

	def _launch_game(self) -> None:
		"""Valide la configuration et démarre la partie."""
		config = {
			"mode": self._game_mode.get(),
			"player_1": self._p1_choice.get(),
			"player_2": self._p2_choice.get(),
			"rows": max(2, int(self._rows_var.get())),
			"columns": max(2, int(self._cols_var.get())),
		}
		self._on_start_game(config)
