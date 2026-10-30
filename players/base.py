"""Shared contract for player controllers."""

from __future__ import annotations

from abc import ABC, abstractmethod

from core.board import ManicMinelayers, PlayerId, Position


class Player(ABC):
    """Base class for any controller that chooses a game move."""

    def __init__(self, game: ManicMinelayers, player_id: PlayerId) -> None:
        self._game = game
        self._player_id = player_id

    @abstractmethod
    def choose_move(self) -> Position:
        """Return a legal destination for this player's turn."""
        raise NotImplementedError