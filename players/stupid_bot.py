"""Joueur aléatoire pour Manic Minelayers."""

from __future__ import annotations

import random

from core.board import ManicMinelayers, PlayerId, Position
from players.base import Player


# StupidBot
class StupidBot(Player):
	"""Bot élémentaire qui choisit un coup légal uniformément au hasard."""

	def __init__(
		self,
		game: ManicMinelayers,
		player_id: PlayerId,
		seed: int | None = None,
	) -> None:
		super().__init__(game, player_id)
		self._rng = random.Random(seed)

	def choose_move(self) -> Position:
		"""Choisit uniformément parmi tous les coups légaux disponibles."""
		legal_moves = self._game.get_legal_moves(self._player_id)
		if not legal_moves:
			raise RuntimeError(f"Aucun coup légal disponible pour le joueur {self._player_id}.")
		return self._rng.choice(legal_moves)
