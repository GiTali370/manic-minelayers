"""Composant Canvas pour le rendu visuel du plateau de jeu et des pions."""

from __future__ import annotations

import tkinter as tk
from typing import Callable

from core.board import CellState, ManicMinelayers, Position
from core.gui.constants import (
	COLOR_CELL_DARK,
	COLOR_CELL_LIGHT,
	COLOR_GRID_BORDER,
	COLOR_LEGAL_BORDER,
	COLOR_LEGAL_DOT,
	COLOR_MARK_BG,
	COLOR_MARK_INNER,
	COLOR_MARK_TEXT,
	COLOR_P1,
	COLOR_P1_DARK,
	COLOR_P2,
	COLOR_P2_DARK,
	DEFAULT_CELL_SIZE,
)


class BoardView(tk.Frame):
	"""Gère l'affichage visuel de la grille, des pièces et des mines sur un Canvas Tkinter."""

	def __init__(
		self,
		parent: tk.Widget,
		cell_size: int = DEFAULT_CELL_SIZE,
		on_cell_clicked: Callable[[Position], None] | None = None,
	) -> None:
		super().__init__(parent, bg=parent["bg"])
		self._cell_size = cell_size
		self._on_cell_clicked = on_cell_clicked

		self._canvas = tk.Canvas(
			self,
			bg="#FAFAFA",
			highlightthickness=0,
		)
		self._canvas.pack(padx=10, pady=10)
		self._canvas.bind("<Button-1>", self._handle_click)

	def set_cell_size(self, cell_size: int) -> None:
		"""Met à jour la taille d'une case."""
		self._cell_size = cell_size

	def draw(self, game: ManicMinelayers, legal_moves: set[Position]) -> None:
		"""Dessine l'ensemble du plateau : grille, pièces, marques et coups autorisés."""
		width = game.columns * self._cell_size
		height = game.rows * self._cell_size
		self._canvas.config(width=width, height=height)
		self._canvas.delete("all")

		for row in range(game.rows):
			for col in range(game.columns):
				x1 = col * self._cell_size
				y1 = row * self._cell_size
				x2 = x1 + self._cell_size
				y2 = y1 + self._cell_size
				cx = (x1 + x2) // 2
				cy = (y1 + y2) // 2

				bg_color = COLOR_CELL_LIGHT if (row + col) % 2 == 0 else COLOR_CELL_DARK
				self._canvas.create_rectangle(
					x1, y1, x2, y2,
					fill=bg_color,
					outline=COLOR_GRID_BORDER,
					width=1,
				)

				state = game.get_cell((row, col))
				if state == CellState.MARK:
					self._canvas.create_rectangle(
						x1 + 3, y1 + 3, x2 - 3, y2 - 3,
						fill=COLOR_MARK_BG,
						outline=COLOR_MARK_INNER,
						width=1,
					)
					self._canvas.create_text(
						cx, cy,
						text="✕",
						fill=COLOR_MARK_TEXT,
						font=("Helvetica", int(self._cell_size * 0.35), "bold"),
					)

				elif state == CellState.PLAYER_ONE:
					radius = int(self._cell_size * 0.38)
					self._canvas.create_oval(
						cx - radius, cy - radius, cx + radius, cy + radius,
						fill=COLOR_P1,
						outline=COLOR_P1_DARK,
						width=2,
					)
					self._canvas.create_text(
						cx, cy,
						text="♞ J1",
						fill="white",
						font=("Helvetica", int(self._cell_size * 0.22), "bold"),
					)

				elif state == CellState.PLAYER_TWO:
					radius = int(self._cell_size * 0.38)
					self._canvas.create_oval(
						cx - radius, cy - radius, cx + radius, cy + radius,
						fill=COLOR_P2,
						outline=COLOR_P2_DARK,
						width=2,
					)
					self._canvas.create_text(
						cx, cy,
						text="♞ J2",
						fill="white",
						font=("Helvetica", int(self._cell_size * 0.22), "bold"),
					)

				if (row, col) in legal_moves:
					dot_radius = int(self._cell_size * 0.16)
					self._canvas.create_oval(
						cx - dot_radius, cy - dot_radius, cx + dot_radius, cy + dot_radius,
						fill=COLOR_LEGAL_DOT,
						outline=COLOR_LEGAL_BORDER,
						width=1,
					)

	def _handle_click(self, event: tk.Event) -> None:
		"""Convertit les pixels du clic souris en coordonnées de case (ligne, colonne)."""
		col = event.x // self._cell_size
		row = event.y // self._cell_size
		if self._on_cell_clicked is not None:
			self._on_cell_clicked((row, col))
