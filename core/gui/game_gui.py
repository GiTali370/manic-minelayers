"""Coordinateur principal de l'interface graphique Tkinter pour Manic Minelayers."""

from __future__ import annotations

import tkinter as tk
from typing import Any

from core.board import ManicMinelayers, PlayerId, Position
from core.gui.board_view import BoardView
from core.gui.constants import (
	BG_WINDOW,
	DEFAULT_CELL_SIZE,
	DEFAULT_COLUMNS,
	DEFAULT_ROWS,
)
from core.gui.menu_view import MenuView
from core.gui.status_banner import StatusBanner


class GameGUI:
	"""Orchestre la fenêtre Tkinter, le menu de démarrage, le plateau et les contrôleurs de jeu."""

	def __init__(
		self,
		game: ManicMinelayers | None = None,
		cell_size: int = DEFAULT_CELL_SIZE,
		title: str = "Manic Minelayers - Jeu du Cavalier",
	) -> None:
		self._game = game
		self._cell_size = cell_size
		self._title = title

		self._root: tk.Tk | None = None
		self._menu_view: MenuView | None = None
		self._board_view: BoardView | None = None
		self._status_banner: StatusBanner | None = None
		self._game_frame: tk.Frame | None = None

		self._selected_move: Position | None = None
		self._move_ready: tk.BooleanVar | None = None
		self._is_closed = False

		self._player_one: Any = None
		self._player_two: Any = None
		self._last_config: dict[str, Any] | None = None
		self._is_menu_mode = (game is None)

	@property
	def root(self) -> tk.Tk | None:
		"""Retourne la fenêtre racine Tkinter."""
		return self._root

	def show(self) -> None:
		"""Crée la fenêtre Tkinter et affiche soit le menu principal, soit le plateau de jeu."""
		if self._root is not None:
			return

		self._root = tk.Tk()
		self._root.title(self._title)
		self._root.configure(bg=BG_WINDOW)
		self._root.protocol("WM_DELETE_WINDOW", self.close)

		self._move_ready = tk.BooleanVar(master=self._root, value=False)

		self._menu_view = MenuView(
			self._root,
			on_start_game=self._start_game_from_menu,
			on_quit=self.close,
		)

		self._game_frame = tk.Frame(self._root, bg=BG_WINDOW)

		self._status_banner = StatusBanner(
			self._game_frame,
			on_back_to_menu=self.show_menu,
			on_restart_game=self._restart_current_game,
		)
		self._status_banner.pack(fill=tk.X)

		self._board_view = BoardView(
			self._game_frame,
			cell_size=self._cell_size,
			on_cell_clicked=self._on_cell_clicked,
		)
		self._board_view.pack(padx=10, pady=5)

		if self._is_menu_mode:
			self.show_menu()
		else:
			self.show_game()

	def show_menu(self) -> None:
		"""Bascule l'affichage vers l'écran de menu."""
		if self._game_frame:
			self._game_frame.pack_forget()
		if self._menu_view:
			self._menu_view.pack(fill=tk.BOTH, expand=True)

	def show_game(self) -> None:
		"""Bascule l'affichage vers le plateau de jeu."""
		if self._menu_view:
			self._menu_view.pack_forget()
		if self._game_frame:
			self._game_frame.pack(fill=tk.BOTH, expand=True)
		self.draw_board()

	def draw_board(self) -> None:
		"""Redessine le plateau complet et met à jour les informations de statut."""
		if self._root is None or self._is_closed or self._game is None:
			return

		legal_moves = (
			set(self._game.get_legal_moves(self._game.current_player))
			if not self._game.game_over
			else set()
		)

		if self._status_banner:
			self._status_banner.update_status(self._game)

		if self._board_view:
			self._board_view.draw(self._game, legal_moves)

		self._root.update_idletasks()

	def handle_click(self, event: tk.Event) -> None:
		"""Compatibilité directe avec le gestionnaire d'événement du squelette initial."""
		if self._board_view:
			self._board_view._handle_click(event)

	def wait_for_move(self, player_id: PlayerId) -> Position:
		"""Attend que le joueur humain clique sur un coup légal et renvoie la position."""
		if self._root is None:
			self.show()

		self.draw_board()
		self._selected_move = None
		if self._move_ready is not None:
			self._move_ready.set(False)

		if self._move_ready is not None and self._root is not None:
			self._root.wait_variable(self._move_ready)

		if self._is_closed or self._selected_move is None:
			raise KeyboardInterrupt("Partie interrompue : fenêtre fermée.")

		return self._selected_move

	def update(self) -> None:
		"""Met à jour l'affichage de la fenêtre Tkinter."""
		if self._root is not None and not self._is_closed:
			self._root.update()

	def close(self) -> None:
		"""Ferme proprement la fenêtre et libère les ressources."""
		self._is_closed = True
		if self._move_ready is not None:
			self._move_ready.set(True)
		if self._root is not None:
			self._root.destroy()
			self._root = None
			self._menu_view = None
			self._board_view = None
			self._status_banner = None

	def run_with_menu(self) -> None:
		"""Point d'entrée principal pour lancer l'application avec le menu interactif."""
		self._is_menu_mode = True
		self.show()
		if self._root is not None:
			self._root.mainloop()

	def _on_cell_clicked(self, position: Position) -> None:
		"""Traite le clic d'une case et notifie si le coup est légal."""
		if self._is_closed or self._game is None:
			return

		legal_moves = self._game.get_legal_moves(self._game.current_player)

		if position in legal_moves:
			self._selected_move = position
			if self._status_banner:
				self._status_banner.set_info(f"Coup sélectionné : {position}", "#2E7D32")
			if self._move_ready is not None:
				self._move_ready.set(True)

			if self._is_menu_mode and not self._game.game_over:
				self._game.play_move(position)
				self.draw_board()
				self._root.after(200, self._step_menu_game)
		else:
			if self._status_banner:
				self._status_banner.set_info(
					f"Coup invalide sur {position}. Cliquez sur un point vert.",
					"#C62828",
				)

	def _start_game_from_menu(self, config: dict[str, Any]) -> None:
		"""Instancie le jeu et les joueurs depuis les sélections du menu d'accueil."""
		self._last_config = config
		rows = config.get("rows", DEFAULT_ROWS)
		cols = config.get("columns", DEFAULT_COLUMNS)

		self._game = ManicMinelayers(rows=rows, columns=cols)
		self._player_one = self._create_player(config.get("player_1", "Humain"), 1)
		self._player_two = self._create_player(config.get("player_2", "StupidBot (Aléatoire)"), 2)

		self.show_game()
		self._root.after(200, self._step_menu_game)

	def _restart_current_game(self) -> None:
		"""Relance une nouvelle partie avec la même configuration."""
		if self._last_config:
			self._start_game_from_menu(self._last_config)

	def _step_menu_game(self) -> None:
		"""Étape suivante de la partie lancée via le menu interactif."""
		if self._game is None or self._game.game_over or self._is_closed:
			self.draw_board()
			return

		curr_id = self._game.current_player
		curr_player = self._player_one if curr_id == 1 else self._player_two

		from players.human import Human

		if not isinstance(curr_player, Human):
			try:
				move = curr_player.choose_move()
				self._game.play_move(move)
				self.draw_board()
				self._root.after(350, self._step_menu_game)
			except Exception as err:
				if self._status_banner:
					self._status_banner.set_info(f"Erreur Bot : {err}", "#C62828")
		else:
			self.draw_board()

	def _create_player(self, choice: str, player_id: PlayerId) -> Any:
		"""Fabrique le joueur correspondant au choix sélectionné dans le menu."""
		from players.human import Human
		from players.stupid_bot import StupidBot

		if "Humain" in choice:
			return Human(self._game, player_id, self)
		elif "StupidBot" in choice:
			return StupidBot(self._game, player_id)
		elif "Tactic" in choice:
			try:
				from players.tactic import Tactic
				return Tactic(self._game, player_id)
			except Exception:
				return StupidBot(self._game, player_id)
		elif "MinMax" in choice:
			try:
				from players.minmax import MinMax
				return MinMax(self._game, player_id)
			except Exception:
				return StupidBot(self._game, player_id)
		elif "MCTS" in choice:
			try:
				from players.mcts import MCTS
				return MCTS(self._game, player_id)
			except Exception:
				return StupidBot(self._game, player_id)

		return StupidBot(self._game, player_id)
