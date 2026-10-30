"""Game state and rules for Manic Minelayers."""

from __future__ import annotations

from enum import Enum


PlayerId = int
Position = tuple[int, int]


class CellState(Enum):
	EMPTY = 0
	MARK = 1
	PLAYER_ONE = 2
	PLAYER_TWO = 3


class ManicMinelayers:
	"""Gère l'état du plateau et applique les règles du jeu Manic Minelayers."""

	DEFAULT_ROWS = 5
	DEFAULT_COLUMNS = 10

	_KNIGHT_MOVES = (
		(-2, -1), (-2, 1),
		(-1, -2), (-1, 2),
		(1, -2),  (1, 2),
		(2, -1),  (2, 1),
	)

	_PLAYER_CELLS = {
		1: CellState.PLAYER_ONE,
		2: CellState.PLAYER_TWO,
	}

	def __init__(self, rows: int = DEFAULT_ROWS, columns: int = DEFAULT_COLUMNS) -> None:
		"""Initialise une nouvelle partie avec une grille vide."""
		if rows < 1:
			raise ValueError("Le plateau doit avoir au moins une ligne.")
		if columns < 2:
			raise ValueError("Le plateau doit avoir au moins deux colonnes.")

		self._rows = rows
		self._columns = columns
		self._board: list[list[CellState]] = [
			[CellState.EMPTY for _ in range(columns)] for _ in range(rows)
		]
		self._player_positions: dict[PlayerId, Position | None] = {
			1: None,
			2: None,
		}
		self._current_player: PlayerId = 1
		self._winner: PlayerId | None = None
		self._is_draw = False
		self._game_over = False

	@property
	def rows(self) -> int:
		"""Nombre de lignes du plateau."""
		return self._rows

	@property
	def columns(self) -> int:
		"""Nombre de colonnes du plateau."""
		return self._columns

	@property
	def current_player(self) -> PlayerId:
		"""Identifiant du joueur dont c'est le tour (1 ou 2)."""
		return self._current_player

	@property
	def game_over(self) -> bool:
		"""Indique si la partie est terminée."""
		return self._game_over

	def get_cell(self, position: Position) -> CellState:
		"""Retourne l'état de la case à la position donnée (ligne, colonne)."""
		row, column = self._validate_position(position)
		return self._board[row][column]

	def get_player_position(self, player_id: PlayerId) -> Position | None:
		"""Retourne la position actuelle d'un joueur, ou None s'il n'est pas encore placé."""
		self._validate_player_id(player_id)
		return self._player_positions[player_id]

	def get_legal_moves(self, player_id: PlayerId | None = None) -> list[Position]:
		"""Retourne la liste des coups légaux pour le joueur indiqué (ou le joueur courant).

		- Pendant la phase de pose initiale :
		  - Joueur 1 : toutes les cases vides de la première colonne (colonne 0).
		  - Joueur 2 : toutes les cases vides de la dernière colonne (colonne columns - 1).
		- En cours de partie :
		  - Tous les sauts de cavalier vers des cases vides situées dans les limites du plateau.
		"""
		if player_id is None:
			player_id = self._current_player
		self._validate_player_id(player_id)

		if self._game_over:
			return []

		current_pos = self._player_positions[player_id]

		if current_pos is None:
			target_column = 0 if player_id == 1 else self._columns - 1
			return [
				(row, target_column)
				for row in range(self._rows)
				if self._board[row][target_column] == CellState.EMPTY
			]

		row, column = current_pos
		legal_moves: list[Position] = []
		for delta_row, delta_col in self._KNIGHT_MOVES:
			target = (row + delta_row, column + delta_col)
			if self._is_inside(target) and self._board[target[0]][target[1]] == CellState.EMPTY:
				legal_moves.append(target)

		return legal_moves

	def play_move(self, position: Position) -> None:
		"""Joue un coup à la position donnée pour le joueur courant.

		1. Vérifie la validité du coup.
		2. Laisse une marque (MARK) sur l'ancienne position si le pion était déjà posé.
		3. Place le pion du joueur sur la nouvelle case.
		4. Si les deux pions sont placés, vérifie les conditions de fin de partie.
		5. Si la partie continue, passe la main au joueur suivant.
		"""
		if self._game_over:
			raise ValueError("La partie est déjà terminée.")

		row, column = self._validate_position(position)
		player_id = self._current_player

		if position not in self.get_legal_moves(player_id):
			raise ValueError(f"Coup illégal pour le joueur {player_id}: {position}")

		old_position = self._player_positions[player_id]
		if old_position is not None:
			self._board[old_position[0]][old_position[1]] = CellState.MARK

		self._board[row][column] = self._PLAYER_CELLS[player_id]
		self._player_positions[player_id] = position

		next_player: PlayerId = 2 if player_id == 1 else 1

		if self._player_positions[1] is not None and self._player_positions[2] is not None:
			self._check_end_of_turn(player_id, next_player)

		if not self._game_over:
			self._current_player = next_player

	def player_can_move(self, player_id: PlayerId) -> bool:
		"""Indique si le joueur a au moins un coup légal disponible."""
		self._validate_player_id(player_id)
		return bool(self.get_legal_moves(player_id))

	def get_winner(self) -> PlayerId | None:
		"""Retourne l'identifiant du gagnant (1 ou 2), ou None si partie en cours / match nul."""
		return self._winner

	def is_draw(self) -> bool:
		"""Indique si la partie s'est terminée par un match nul."""
		return self._is_draw

	def clone(self) -> ManicMinelayers:
		"""Crée une copie indépendante du jeu pour les algorithmes d'IA (MinMax, MCTS)."""
		cloned = ManicMinelayers.__new__(ManicMinelayers)
		cloned._rows = self._rows
		cloned._columns = self._columns
		cloned._board = [row[:] for row in self._board]
		cloned._player_positions = dict(self._player_positions)
		cloned._current_player = self._current_player
		cloned._winner = self._winner
		cloned._is_draw = self._is_draw
		cloned._game_over = self._game_over
		return cloned

	def _check_end_of_turn(self, current_player: PlayerId, next_player: PlayerId) -> None:
		"""Détermine si la partie se termine après un coup."""
		current_can_move = bool(self.get_legal_moves(current_player))
		next_can_move = bool(self.get_legal_moves(next_player))

		if not current_can_move and not next_can_move:
			self._is_draw = True
			self._game_over = True
		elif not next_can_move:
			self._winner = current_player
			self._game_over = True
		elif not current_can_move:
			self._winner = next_player
			self._game_over = True

	def _validate_position(self, position: Position) -> Position:
		"""Vérifie le format et les limites d'une position (ligne, colonne)."""
		if (
			not isinstance(position, tuple)
			or len(position) != 2
			or any(not isinstance(coord, int) or isinstance(coord, bool) for coord in position)
		):
			raise ValueError("Une position doit être un tuple (ligne, colonne) d'entiers.")

		if not self._is_inside(position):
			raise ValueError(f"Position hors du plateau: {position}")

		return position

	def _is_inside(self, position: Position) -> bool:
		"""Vérifie si les coordonnées sont à l'intérieur du plateau."""
		row, column = position
		return 0 <= row < self._rows and 0 <= column < self._columns

	@staticmethod
	def _validate_player_id(player_id: PlayerId) -> None:
		"""Vérifie que l'identifiant du joueur vaut 1 ou 2."""
		if player_id not in (1, 2):
			raise ValueError("L'identifiant joueur doit être 1 ou 2.")
