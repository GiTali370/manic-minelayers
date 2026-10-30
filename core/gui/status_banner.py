"""Bannières d'état supérieure et commandes de jeu inférieures."""

from __future__ import annotations

import tkinter as tk
from typing import Callable

from core.board import ManicMinelayers
from core.gui.constants import (
	BG_HEADER,
	BG_WINDOW,
	COLOR_DRAW,
	COLOR_P1,
	COLOR_P2,
	FONT_BODY,
	FONT_BUTTON,
	FONT_HEADER,
	FONT_STATUS,
)


class StatusBanner(tk.Frame):
	"""Gère la bannière d'information en haut du plateau et les contrôles de pied de page."""

	def __init__(
		self,
		parent: tk.Widget,
		on_back_to_menu: Callable[[], None] | None = None,
		on_restart_game: Callable[[], None] | None = None,
	) -> None:
		super().__init__(parent, bg=BG_WINDOW)
		self._on_back_to_menu = on_back_to_menu
		self._on_restart_game = on_restart_game

		self._banner_label = tk.Label(
			self,
			text="Bienvenue dans Manic Minelayers",
			font=FONT_HEADER,
			fg="white",
			bg=BG_HEADER,
			pady=10,
		)
		self._banner_label.pack(fill=tk.X)

		self._controls_frame = tk.Frame(self, bg=BG_WINDOW)
		self._controls_frame.pack(fill=tk.X, padx=12, pady=6)

		self._info_label = tk.Label(
			self._controls_frame,
			text="Cliquez sur un point vert pour jouer.",
			font=FONT_STATUS,
			fg="#546E7A",
			bg=BG_WINDOW,
		)
		self._info_label.pack(side=tk.LEFT, pady=4)

		self._btn_restart = tk.Button(
			self._controls_frame,
			text="Rejouer",
			font=FONT_BUTTON,
			bg="#ECEFF1",
			fg="#37474F",
			relief=tk.GROOVE,
			cursor="hand2",
			command=self._restart_clicked,
		)

		self._btn_menu = tk.Button(
			self._controls_frame,
			text="Menu",
			font=FONT_BUTTON,
			bg="#ECEFF1",
			fg="#37474F",
			relief=tk.GROOVE,
			cursor="hand2",
			command=self._menu_clicked,
		)
		self._btn_menu.pack(side=tk.RIGHT, padx=4)

	def update_status(self, game: ManicMinelayers) -> None:
		"""Met à jour le texte et la couleur de la bannière selon l'état actuel du jeu."""
		if game.game_over:
			self._btn_restart.pack(side=tk.RIGHT, padx=4)

			if game.is_draw():
				self._banner_label.config(
					text="Partie terminée — Match Nul !",
					bg=COLOR_DRAW,
				)
				self.set_info("Les deux joueurs sont bloqués. Égalité !", "#37474F")
			elif game.get_winner() == 1:
				self._banner_label.config(
					text="Partie terminée — Victoire du Joueur 1 (Bleu) !",
					bg=COLOR_P1,
				)
				self.set_info("Le Joueur 1 l'emporte !", COLOR_P1)
			elif game.get_winner() == 2:
				self._banner_label.config(
					text="Partie terminée — Victoire du Joueur 2 (Rouge) !",
					bg=COLOR_P2,
				)
				self.set_info("Le Joueur 2 l'emporte !", COLOR_P2)
		else:
			self._btn_restart.pack_forget()

			curr = game.current_player
			is_setup = game.get_player_position(curr) is None

			if curr == 1:
				action = "Placez votre pion (colonne 0)" if is_setup else "Déplacez votre cavalier"
				self._banner_label.config(
					text=f"Tour du Joueur 1 (Bleu) — {action}",
					bg=COLOR_P1,
				)
			else:
				action = "Placez votre pion (dernière colonne)" if is_setup else "Déplacez votre cavalier"
				self._banner_label.config(
					text=f"Tour du Joueur 2 (Rouge) — {action}",
					bg=COLOR_P2,
				)

	def set_info(self, text: str, color: str = "#546E7A") -> None:
		"""Affiche un message temporaire d'information ou d'erreur."""
		self._info_label.config(text=text, fg=color)

	def _menu_clicked(self) -> None:
		if self._on_back_to_menu is not None:
			self._on_back_to_menu()

	def _restart_clicked(self) -> None:
		if self._on_restart_game is not None:
			self._on_restart_game()
