"""Food placement for the playable interior of the board."""

import random
from collections.abc import Collection

from settings import GRID_HEIGHT, GRID_WIDTH
from snake import Position


class Food:
    """Choose an unoccupied cell without retrying unavailable positions."""

    @staticmethod
    def spawn(
        occupied: Collection[Position],
        rng: random.Random | None = None,
    ) -> Position | None:
        """Return a random free interior cell, or None when the board is full."""
        occupied_cells = set(occupied)
        available = [
            (column, row)
            for row in range(1, GRID_HEIGHT - 1)
            for column in range(1, GRID_WIDTH - 1)
            if (column, row) not in occupied_cells
        ]
        if not available:
            return None
        return (rng or random).choice(available)
