"""Joueur Monte Carlo Tree Search avec simulations (rollouts) aléatoires."""

from __future__ import annotations

import random
import time

from core.board import ManicMinelayers, PlayerId, Position
from players.base import Player
from players.sommet import Sommet


# MCTS
class MCTS(Player):
	def __init__(
		self,
		game: ManicMinelayers,
		player_id: PlayerId,
		max_iterations: int = 2_000,
		max_time_seconds: float = 1.0,
		exploration_constant: float = 1.414,
		seed: int | None = None,
	) -> None:
		super().__init__(game, player_id)
		self._max_iterations = max_iterations
		self._max_time_seconds = max_time_seconds
		self._exploration_constant = exploration_constant
		self._rng = random.Random(seed)
		self._root: Sommet | None = None

	def choose_move(self) -> Position:
		legal_moves = self._game.get_legal_moves(self._player_id)
		if not legal_moves:
			raise RuntimeError(f"Aucun coup légal disponible pour le joueur {self._player_id}.")
		if len(legal_moves) == 1:
			return legal_moves[0]

		root = Sommet(self._game.clone(), self._game.current_player)
		self._root = root

		start = time.perf_counter()
		for _ in range(self._max_iterations):
			if time.perf_counter() - start >= self._max_time_seconds:
				break

			node = self._select(root)
			if not node.is_terminal():
				node = self._expand(node)
			result = self._random_rollout(node)
			self._backpropagate(node, result)

		best_child = max(root.children, key=lambda child: child.visits)
		return best_child.move

	def _select(self, node: Sommet) -> Sommet:
		"""Descend dans l'arbre tant que le sommet est complet et non terminal."""
		while not node.is_terminal() and node.is_fully_expanded():
			node = max(
				node.children,
				key=lambda child: child.ucb_score(self._exploration_constant),
			)
		return node

	def _expand(self, node: Sommet) -> Sommet:
		"""Joue un coup non essayé sur une copie du jeu et crée l'enfant."""
		move = self._rng.choice(node.untried_moves)
		child_game = node.game.clone()
		child_game.play_move(move)
		child = Sommet(
			child_game,
			child_game.current_player,
			parent=node,
			move=move,
		)
		node.add_child(child)
		return child

	def _random_rollout(self, node: Sommet) -> float:
		"""Joue au hasard jusqu'à la fin et retourne le résultat pour ``node.player_who_moved``."""
		game = node.game.clone()
		while not game.game_over:
			game.play_move(self._rng.choice(game.get_legal_moves()))

		winner = game.get_winner()
		if winner is None:
			return 0.5
		return 1.0 if winner == node.player_who_moved else 0.0

	def _backpropagate(self, node: Sommet, result: float) -> None:
		"""Remonte jusqu'à la racine en inversant le point de vue à chaque niveau.

		``result`` est donné du point de vue de ``node.player_who_moved`` ;
		les joueurs alternent à chaque coup, donc le parent reçoit ``1 - result``.
		"""
		current: Sommet | None = node
		while current is not None:
			current.update(result)
			result = 1.0 - result
			current = current.parent
