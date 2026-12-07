import random
import unittest

import pygame

from game import GAME_OVER, PAUSED, PLAYING, WON, Game
from settings import (
    GRID_HEIGHT,
    GRID_WIDTH,
    INITIAL_SPEED,
    MAX_SPEED,
)


class GameTests(unittest.TestCase):
    def setUp(self) -> None:
        self.game = Game(random.Random(0))

    def set_snake(self, segments: list[tuple[int, int]], direction: tuple[int, int]) -> None:
        self.game.snake.segments = segments
        self.game.snake.direction = direction
        self.game.snake.pending_direction = direction
        self.game.snake._turned_since_move = False

    def test_eating_grows_and_scores_once(self) -> None:
        self.game.food = (16, 10)

        self.game.step()

        self.assertEqual(self.game.score, 1)
        self.assertEqual(self.game.session_high_score, 1)
        self.assertEqual(len(self.game.snake.segments), 4)
        self.assertNotEqual(self.game.food, self.game.snake.segments[0])

        self.game.food = (20, 15)
        self.game.step()
        self.assertEqual(self.game.score, 1)
        self.assertEqual(len(self.game.snake.segments), 4)

    def test_collision_with_each_wall_ends_game_without_moving(self) -> None:
        cases = (
            ((1, 5), (2, 5), (3, 5), (-1, 0)),
            ((GRID_WIDTH - 2, 5), (GRID_WIDTH - 3, 5), (GRID_WIDTH - 4, 5), (1, 0)),
            ((5, 1), (5, 2), (5, 3), (0, -1)),
            (
                (5, GRID_HEIGHT - 2),
                (5, GRID_HEIGHT - 3),
                (5, GRID_HEIGHT - 4),
                (0, 1),
            ),
        )
        for head, body_one, body_two, direction in cases:
            with self.subTest(direction=direction):
                original = [head, body_one, body_two]
                self.set_snake(original.copy(), direction)
                self.game.food = (10, 10)

                self.game.step()

                self.assertEqual(self.game.state, GAME_OVER)
                self.assertEqual(self.game.snake.segments, original)
                self.game.reset()

    def test_collision_with_body_ends_game(self) -> None:
        original = [(5, 5), (5, 6), (6, 6), (6, 5), (7, 5)]
        self.set_snake(original.copy(), (1, 0))
        self.game.food = (10, 10)

        self.game.step()

        self.assertEqual(self.game.state, GAME_OVER)
        self.assertEqual(self.game.snake.segments, original)

    def test_moving_into_vacating_tail_cell_is_legal(self) -> None:
        self.set_snake([(2, 2), (2, 3), (3, 3), (3, 2)], (1, 0))
        self.game.food = (10, 10)

        self.game.step()

        self.assertEqual(self.game.state, PLAYING)
        self.assertEqual(self.game.snake.segments[0], (3, 2))
        self.assertEqual(len(self.game.snake.segments), 4)

    def test_filling_the_last_free_cell_enters_won_state(self) -> None:
        final_cell = (5, 5)
        head = (4, 5)
        interior = [
            (column, row)
            for row in range(1, GRID_HEIGHT - 1)
            for column in range(1, GRID_WIDTH - 1)
            if (column, row) not in (final_cell, head)
        ]
        self.set_snake([head, *interior], (1, 0))
        self.game.food = final_cell

        self.game.step()

        self.assertEqual(self.game.score, 1)
        self.assertEqual(len(self.game.snake.segments), (GRID_WIDTH - 2) * (GRID_HEIGHT - 2))
        self.assertEqual(self.game.food, None)
        self.assertEqual(self.game.state, WON)

    def test_speed_increases_every_three_points_and_is_capped(self) -> None:
        for score, expected in ((0, 6), (2, 6), (3, 7), (6, 8), (24, MAX_SPEED), (60, MAX_SPEED)):
            with self.subTest(score=score):
                self.game.score = score
                self.assertEqual(self.game.speed, expected)
        self.assertEqual(INITIAL_SPEED, 6)

    def test_pause_prevents_movement_and_restart_preserves_high_score(self) -> None:
        original = self.game.snake.segments.copy()
        self.game.handle_events([self._key_event(pygame.K_p)])
        self.assertEqual(self.game.state, PAUSED)
        self.game.update(1000)
        self.assertEqual(self.game.snake.segments, original)

        self.game.handle_events([self._key_event(pygame.K_p)])
        self.assertEqual(self.game.state, PLAYING)
        self.assertEqual(self.game.accumulator_ms, 0)

        self.game.score = 7
        self.game.session_high_score = 7
        self.game.state = GAME_OVER
        self.game.snake.segments = [(3, 3)]
        self.game.accumulator_ms = 80
        self.game.handle_events([self._key_event(pygame.K_r)])

        self.assertEqual(self.game.state, PLAYING)
        self.assertEqual(self.game.score, 0)
        self.assertEqual(self.game.speed, INITIAL_SPEED)
        self.assertEqual(len(self.game.snake.segments), 3)
        self.assertEqual(self.game.session_high_score, 7)
        self.assertEqual(self.game.accumulator_ms, 0)

    def test_arrow_keys_and_wasd_queue_the_same_directions(self) -> None:
        for key in (pygame.K_UP, pygame.K_w):
            with self.subTest(key=key):
                self.game.snake.reset()
                self.game.handle_events([self._key_event(key)])
                self.assertEqual(self.game.snake.pending_direction, (0, -1))

        for key in (pygame.K_DOWN, pygame.K_s):
            with self.subTest(key=key):
                self.game.snake.reset()
                self.game.handle_events([self._key_event(key)])
                self.assertEqual(self.game.snake.pending_direction, (0, 1))

        for key in (pygame.K_LEFT, pygame.K_a):
            with self.subTest(key=key):
                self.game.snake.reset()
                self.game.snake.direction = (0, 1)
                self.game.snake.pending_direction = (0, 1)
                self.game.handle_events([self._key_event(key)])
                self.assertEqual(self.game.snake.pending_direction, (-1, 0))

        for key in (pygame.K_RIGHT, pygame.K_d):
            with self.subTest(key=key):
                self.game.snake.reset()
                self.game.handle_events([self._key_event(key)])
                self.assertEqual(self.game.snake.pending_direction, (1, 0))

    def test_movement_uses_elapsed_time_not_update_call_count(self) -> None:
        original = self.game.snake.segments.copy()

        self.game.update(166)
        self.assertEqual(self.game.snake.segments, original)
        self.game.update(1)
        self.assertEqual(self.game.snake.segments[0], (16, 10))

    @staticmethod
    def _key_event(key: int) -> pygame.event.Event:
        return pygame.event.Event(pygame.KEYDOWN, key=key)


if __name__ == "__main__":
    unittest.main()
