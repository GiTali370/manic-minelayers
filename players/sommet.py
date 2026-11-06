"""Sommet de l'arbre de recherche MCTS : représente un état de jeu."""

from __future__ import annotations

import math

from core.board import ManicMinelayers, PlayerId, Position


# Sommet
class Sommet:
    """Un sommet de l'arbre MCTS (définition récursive : il contient ses enfants).

    Convention de score (à respecter partout dans MCTS) :
    - un résultat vaut 1.0 (victoire), 0.5 (nul) ou 0.0 (défaite) ;
    - ``wins`` est cumulé du point de vue du joueur qui a joué le coup
      menant à ce sommet (``player_who_moved``).
    Ainsi, depuis un parent, choisir l'enfant au meilleur score revient à
    choisir le meilleur coup pour le joueur qui doit jouer chez le parent.
    """

    def __init__(
        self,
        game: ManicMinelayers,
        player_to_move: PlayerId,
        parent: Sommet | None = None,
        move: Position | None = None,
    ) -> None:
        self._game = game
        self._player_to_move = player_to_move
        self._parent = parent
        self._move = move
        self._children: list[Sommet] = []
        self._untried_moves: list[Position] = list(game.get_legal_moves())
        self._visits = 0
        self._wins = 0.0

    @property
    def game(self) -> ManicMinelayers:
        """État de jeu stocké dans ce sommet (copie propre au sommet)."""
        return self._game

    @property
    def player_to_move(self) -> PlayerId:
        """Joueur dont c'est le tour dans cet état."""
        return self._player_to_move

    @property
    def player_who_moved(self) -> PlayerId:
        """Joueur qui a joué le coup menant à ce sommet.

        Pour la racine, c'est par convention l'adversaire du joueur à jouer.
        """
        if self._parent is not None:
            return self._parent.player_to_move
        return 2 if self._player_to_move == 1 else 1

    @property
    def parent(self) -> Sommet | None:
        return self._parent

    @property
    def move(self) -> Position | None:
        """Coup joué depuis le parent pour arriver ici (None pour la racine)."""
        return self._move

    @property
    def children(self) -> tuple[Sommet, ...]:
        return tuple(self._children)

    @property
    def untried_moves(self) -> tuple[Position, ...]:
        return tuple(self._untried_moves)

    @property
    def visits(self) -> int:
        return self._visits

    @property
    def wins(self) -> float:
        return self._wins

    def add_child(self, child: Sommet) -> None:
        """Rattache un enfant et retire son coup de la liste des coups non essayés."""
        self._children.append(child)
        if child.move in self._untried_moves:
            self._untried_moves.remove(child.move)

    def is_fully_expanded(self) -> bool:
        """Vrai quand chaque coup légal possède déjà un enfant."""
        return not self._untried_moves

    def is_terminal(self) -> bool:
        """Vrai si la partie est terminée dans l'état de ce sommet."""
        return self._game.game_over

    def ucb_score(self, exploration_constant: float) -> float:
        """Score UCB1 : exploitation + exploration (infini si jamais visité)."""
        if self._visits == 0:
            return math.inf
        exploitation = self._wins / self._visits
        if self._parent is None or self._parent.visits == 0:
            return exploitation
        exploration = exploration_constant * math.sqrt(
            math.log(self._parent.visits) / self._visits
        )
        return exploitation + exploration

    def update(self, result: float) -> None:
        """Rétropropagation : une visite de plus et le résultat cumulé."""
        self._visits += 1
        self._wins += result
