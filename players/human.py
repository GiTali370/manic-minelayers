"""Contrôleur pour un joueur humain via l'interface graphique."""

from __future__ import annotations

from core.board import ManicMinelayers, PlayerId, Position
from core.gui import GameGUI
from players.base import Player


# Human
class Human(Player):
	"""Joueur humain utilisant l'interface graphique Tkinter pour choisir ses coups."""

	def __init__(self, game: ManicMinelayers, player_id: PlayerId, gui: GameGUI) -> None:
		super().__init__(game, player_id)
		self._gui = gui

	def choose_move(self) -> Position:
		"""Attend une sélection valide de la souris dans l'interface et retourne la position choisie."""
		return self._gui.wait_for_move(self._player_id)
