import unittest

from snake import Snake


class SnakeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.snake = Snake()

    def test_initial_length_location_and_direction(self) -> None:
        self.assertEqual(len(self.snake.segments), 3)
        self.assertEqual(self.snake.segments[0], (15, 10))
        self.assertEqual(self.snake.segments, [(15, 10), (14, 10), (13, 10)])
        self.assertEqual(self.snake.direction, (1, 0))

    def test_normal_movement_preserves_length(self) -> None:
        self.snake.move()
        self.assertEqual(len(self.snake.segments), 3)
        self.assertEqual(self.snake.segments[0], (16, 10))

    def test_opposite_direction_is_rejected(self) -> None:
        self.assertFalse(self.snake.change_direction((-1, 0)))
        self.assertEqual(self.snake.pending_direction, (1, 0))

    def test_rapid_turns_cannot_bypass_reversal_protection(self) -> None:
        self.assertTrue(self.snake.change_direction((0, -1)))
        self.assertFalse(self.snake.change_direction((-1, 0)))
        self.snake.move()
        self.assertEqual(self.snake.direction, (0, -1))
        self.assertFalse(self.snake.change_direction((0, 1)))

    def test_invalid_direction_is_rejected(self) -> None:
        self.assertFalse(self.snake.change_direction((1, 1)))
        self.assertEqual(self.snake.pending_direction, (1, 0))


if __name__ == "__main__":
    unittest.main()
