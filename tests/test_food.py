import random
import unittest

from food import Food
from settings import GRID_HEIGHT, GRID_WIDTH


class FoodTests(unittest.TestCase):
    def test_food_is_inside_walls_and_not_on_snake(self) -> None:
        occupied = {(15, 10), (14, 10), (13, 10)}
        position = Food.spawn(occupied, random.Random(4))

        self.assertIsNotNone(position)
        assert position is not None
        column, row = position
        self.assertGreater(column, 0)
        self.assertLess(column, GRID_WIDTH - 1)
        self.assertGreater(row, 0)
        self.assertLess(row, GRID_HEIGHT - 1)
        self.assertNotIn(position, occupied)

    def test_full_board_returns_no_food(self) -> None:
        occupied = {
            (column, row)
            for column in range(1, GRID_WIDTH - 1)
            for row in range(1, GRID_HEIGHT - 1)
        }
        self.assertIsNone(Food.spawn(occupied, random.Random(1)))

    def test_rng_makes_food_placement_reproducible(self) -> None:
        self.assertEqual(
            Food.spawn(set(), random.Random(12)),
            Food.spawn(set(), random.Random(12)),
        )


if __name__ == "__main__":
    unittest.main()
