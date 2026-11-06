"""Joueur glouton évaluant uniquement la position après son coup."""

from __future__ import annotations

from core.board import ManicMinelayers, PlayerId, Position
from players.base import Player


# Tactic
class Tactic(Player):
	"""Choisit le coup qui conserve le plus de mobilité au joueur."""

	def __init__(self, game: ManicMinelayers, player_id: PlayerId) -> None:
		super().__init__(game, player_id)
		self._strategy_name = "Mobilité maximale"

	def choose_move(self) -> Position:
		"""Retourne le premier coup maximisant la mobilité après le déplacement."""
		legal_moves = self._game.get_legal_moves(self._player_id)
		if not legal_moves:
			raise RuntimeError(f"Aucun coup légal disponible pour le joueur {self._player_id}.")

		return max(legal_moves, key=self._evaluate_move)

	def _evaluate_move(self, move: Position) -> float:
		"""Évalue un coup selon le nombre de coups restant à son auteur."""
		resulting_game = self._game.clone()
		resulting_game.play_move(move)
		return float(len(resulting_game.get_legal_moves(self._player_id)))
