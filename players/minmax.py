"""Joueur MinMax avec élagage Alpha-Bêta et deux heuristiques d'évaluation."""

from __future__ import annotations

from collections import deque
import math
import random

from core.board import CellState, ManicMinelayers, PlayerId, Position
from players.base import Player


# MinMax
class MinMax(Player):
	_KNIGHT_MOVES = (
		(-2, -1), (-2, 1),
		(-1, -2), (-1, 2),
		(1, -2),  (1, 2),
		(2, -1),  (2, 1),
	)

	def __init__(
		self,
		game: ManicMinelayers,
		player_id: PlayerId,
		max_depth: int = 4,
		heuristic_id: int = 1,
		seed: int | None = None,
	) -> None:
		super().__init__(game, player_id)
		self._max_depth = max_depth
		self._heuristic_id = heuristic_id
		self._rng = random.Random(seed)

	def choose_move(self) -> Position:
		"""Explore l'arbre de jeu jusqu'à max_depth et retourne le meilleur coup pour le joueur."""
		legal_moves = self._game.get_legal_moves(self._player_id)
		if not legal_moves:
			raise RuntimeError(f"Aucun coup légal disponible pour le joueur {self._player_id}.")

		if len(legal_moves) == 1:
			return legal_moves[0]

		best_score = -math.inf
		best_moves: list[Position] = []
		alpha = -math.inf
		beta = math.inf

		shuffled_moves = list(legal_moves)
		self._rng.shuffle(shuffled_moves)

		for move in shuffled_moves:
			cloned_game = self._game.clone()
			cloned_game.play_move(move)

			if cloned_game.game_over and cloned_game.get_winner() == self._player_id:
				return move

			score = self._alpha_beta(
				game=cloned_game,
				depth=self._max_depth - 1,
				alpha=alpha,
				beta=beta,
				maximizing=False,
			)

			if score > best_score:
				best_score = score
				best_moves = [move]
			elif math.isclose(score, best_score, rel_tol=1e-5):
				best_moves.append(move)

			alpha = max(alpha, best_score)

		return self._rng.choice(best_moves)

	def _alpha_beta(
		self,
		game: ManicMinelayers,
		depth: int,
		alpha: float,
		beta: float,
		maximizing: bool,
	) -> float:
		"""Implémente la recherche MinMax récursive avec élagage Alpha-Bêta."""
		opponent_id: PlayerId = 2 if self._player_id == 1 else 1

		if game.game_over:
			winner = game.get_winner()
			if winner == self._player_id:
				return 10_000.0 + depth
			elif winner == opponent_id:
				return -10_000.0 - depth
			else:
				return 0.0

		if depth <= 0:
			return self._evaluate(game)

		if maximizing:
			my_moves = game.get_legal_moves(self._player_id)
			if not my_moves:
				return -10_000.0 - depth

			max_eval = -math.inf
			for move in my_moves:
				child = game.clone()
				child.play_move(move)
				eval_score = self._alpha_beta(child, depth - 1, alpha, beta, False)
				max_eval = max(max_eval, eval_score)
				alpha = max(alpha, eval_score)
				if beta <= alpha:
					break
			return max_eval

		else:
			opp_moves = game.get_legal_moves(opponent_id)
			if not opp_moves:
				return 10_000.0 + depth

			min_eval = math.inf
			for move in opp_moves:
				child = game.clone()
				child.play_move(move)
				eval_score = self._alpha_beta(child, depth - 1, alpha, beta, True)
				min_eval = min(min_eval, eval_score)
				beta = min(beta, eval_score)
				if beta <= alpha:
					break
			return min_eval

	def _evaluate(self, game: ManicMinelayers) -> float:
		"""Aiguille vers l'heuristique choisie à l'initialisation."""
		if self._heuristic_id == 2:
			return self._heuristic_two(game)
		return self._heuristic_one(game)

	def _heuristic_one(self, game: ManicMinelayers) -> float:
		"""Heuristique 1 : Mobilité légale immédiate.

		Compare le nombre de coups autorisés à l'instant t entre les deux joueurs.
		Un joueur ayant plus d'options directes restreint la liberté adverse.
		"""
		opponent_id: PlayerId = 2 if self._player_id == 1 else 1

		my_mobility = len(game.get_legal_moves(self._player_id))
		opp_mobility = len(game.get_legal_moves(opponent_id))

		return float(my_mobility - opp_mobility)

	def _heuristic_two(self, game: ManicMinelayers) -> float:
		"""Heuristique 2 : Espace accessible et Territoire de Voronoi (BFS).

		Parcours en largeur (BFS) simulant tous les sauts de cavalier atteignables
		sans franchir les mines. Compare la taille des territoires accessibles.
		Permet d'éviter de se faire enfermer dans un cul-de-sac de quelques cases.
		"""
		opponent_id: PlayerId = 2 if self._player_id == 1 else 1

		my_pos = game.get_player_position(self._player_id)
		opp_pos = game.get_player_position(opponent_id)

		if my_pos is None or opp_pos is None:
			return self._heuristic_one(game)

		my_distances = self._bfs_distances(game, my_pos)
		opp_distances = self._bfs_distances(game, opp_pos)

		my_reachable_count = len(my_distances)
		opp_reachable_count = len(opp_distances)

		my_territory = 0
		opp_territory = 0

		all_reachable_cells = set(my_distances.keys()) | set(opp_distances.keys())
		for cell in all_reachable_cells:
			d_my = my_distances.get(cell, math.inf)
			d_opp = opp_distances.get(cell, math.inf)

			if d_my < d_opp:
				my_territory += 1
			elif d_opp < d_my:
				opp_territory += 1

		score = 2.0 * (my_territory - opp_territory) + (my_reachable_count - opp_reachable_count)
		return float(score)

	def _bfs_distances(self, game: ManicMinelayers, start: Position) -> dict[Position, int]:
		"""Calcule par BFS la distance minimale (en nombre de sauts) vers chaque case accessible."""
		distances: dict[Position, int] = {start: 0}
		queue: deque[Position] = deque([start])

		rows = game.rows
		cols = game.columns

		while queue:
			curr_r, curr_c = queue.popleft()
			curr_dist = distances[(curr_r, curr_c)]

			for dr, dc in self._KNIGHT_MOVES:
				nr, nc = curr_r + dr, curr_c + dc
				target = (nr, nc)

				if 0 <= nr < rows and 0 <= nc < cols:
					if game.get_cell(target) == CellState.EMPTY and target not in distances:
						distances[target] = curr_dist + 1
						queue.append(target)

		return distances
