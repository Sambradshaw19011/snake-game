"""Snake movement rules, independent of Pygame rendering."""

from typing import TypeAlias

from settings import GRID_HEIGHT, GRID_WIDTH

Position: TypeAlias = tuple[int, int]
Direction: TypeAlias = tuple[int, int]

STARTING_LENGTH = 3


class Snake:
    """A grid-based snake with head-first segments."""

    def __init__(self) -> None:
        self.segments: list[Position] = []
        self.direction: Direction = (1, 0)
        self.pending_direction: Direction = (1, 0)
        self._turned_since_move = False
        self.reset()

    def reset(self) -> None:
        center_x = GRID_WIDTH // 2
        center_y = GRID_HEIGHT // 2
        self.segments = [
            (center_x - offset, center_y)
            for offset in range(STARTING_LENGTH)
        ]
        self.direction = (1, 0)
        self.pending_direction = self.direction
        self._turned_since_move = False

    def change_direction(self, new_direction: Direction) -> bool:
        """Queue one perpendicular turn before the next movement tick."""
        if new_direction not in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            return False
        if self._turned_since_move:
            return False
        if new_direction == (-self.direction[0], -self.direction[1]):
            return False

        self.pending_direction = new_direction
        self._turned_since_move = True
        return True

    def next_head(self) -> Position:
        """Return the next head coordinate using the queued direction."""
        head_x, head_y = self.segments[0]
        direction_x, direction_y = self.pending_direction
        return head_x + direction_x, head_y + direction_y

    def move(self, grow: bool = False) -> None:
        """Advance one cell, optionally keeping the tail to grow."""
        next_position = self.next_head()
        self.direction = self.pending_direction
        self.segments.insert(0, next_position)
        if not grow:
            self.segments.pop()
        self._turned_since_move = False
