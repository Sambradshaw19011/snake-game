"""Game state, simulation, input, and drawing for Snake."""

import random
from collections.abc import Iterable

import pygame

from food import Food
from settings import (
    BACKGROUND_COLOR,
    BOARD_COLOR,
    BOARD_HEIGHT,
    BOARD_WIDTH,
    CELL_SIZE,
    FOOD_COLOR,
    GRID_COLOR,
    GRID_HEIGHT,
    GRID_WIDTH,
    HUD_COLOR,
    HUD_HEIGHT,
    INITIAL_SPEED,
    MAX_CATCH_UP_STEPS,
    MAX_FRAME_DELTA_MS,
    MAX_SPEED,
    MUTED_TEXT_COLOR,
    OVERLAY_COLOR,
    POINTS_PER_SPEED_INCREASE,
    RENDER_FPS,
    SNAKE_COLOR,
    SNAKE_HEAD_COLOR,
    TEXT_COLOR,
    WALL_COLOR,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)
from snake import Direction, Position, Snake

PLAYING = "playing"
PAUSED = "paused"
GAME_OVER = "game_over"
WON = "won"

_KEY_DIRECTIONS: dict[int, Direction] = {
    pygame.K_UP: (0, -1),
    pygame.K_w: (0, -1),
    pygame.K_DOWN: (0, 1),
    pygame.K_s: (0, 1),
    pygame.K_LEFT: (-1, 0),
    pygame.K_a: (-1, 0),
    pygame.K_RIGHT: (1, 0),
    pygame.K_d: (1, 0),
}


class Game:
    """Coordinate the snake model, game rules, and Pygame display."""

    def __init__(self, rng: random.Random | None = None) -> None:
        self.rng = rng or random.Random()
        self.screen: pygame.Surface | None = None
        self.clock: pygame.time.Clock | None = None
        self.running = True
        self.session_high_score = 0
        self.accumulator_ms = 0.0
        self.reset()

    @property
    def speed(self) -> int:
        """Movement ticks per second, increased every three points."""
        increases = self.score // POINTS_PER_SPEED_INCREASE
        return min(INITIAL_SPEED + increases, MAX_SPEED)

    @property
    def movement_interval_ms(self) -> float:
        return 1000.0 / self.speed

    def reset(self) -> None:
        """Start a new game without clearing the session high score."""
        self.snake = Snake()
        self.score = 0
        self.state = PLAYING
        self.accumulator_ms = 0.0
        self.food: Position | None = Food.spawn(self.snake.segments, self.rng)
        if self.food is None:
            self.state = WON

    def step(self) -> None:
        """Advance one movement tick, applying all collision rules."""
        if self.state != PLAYING:
            return

        next_head = self.snake.next_head()
        eating = next_head == self.food
        column, row = next_head
        hit_wall = (
            column <= 0
            or column >= GRID_WIDTH - 1
            or row <= 0
            or row >= GRID_HEIGHT - 1
        )
        body_to_check = self.snake.segments if eating else self.snake.segments[:-1]
        hit_body = next_head in body_to_check

        if hit_wall or hit_body:
            self.state = GAME_OVER
            self.accumulator_ms = 0.0
            return

        self.snake.move(grow=eating)
        if eating:
            self.score += 1
            self.session_high_score = max(self.session_high_score, self.score)
            self.food = Food.spawn(self.snake.segments, self.rng)
            if self.food is None:
                self.state = WON
                self.accumulator_ms = 0.0

    def update(self, elapsed_ms: float) -> None:
        """Advance timed movement independently of the rendering frame rate."""
        if self.state != PLAYING:
            return

        self.accumulator_ms += min(max(elapsed_ms, 0.0), MAX_FRAME_DELTA_MS)
        steps = 0
        while (
            self.accumulator_ms >= self.movement_interval_ms
            and steps < MAX_CATCH_UP_STEPS
            and self.state == PLAYING
        ):
            self.accumulator_ms -= self.movement_interval_ms
            self.step()
            steps += 1

        if steps == MAX_CATCH_UP_STEPS:
            self.accumulator_ms = min(
                self.accumulator_ms,
                self.movement_interval_ms,
            )

    def handle_events(self, events: Iterable[pygame.event.Event] | None = None) -> None:
        """Process window, pause, restart, and direction input."""
        if events is None:
            events = pygame.event.get()

        for event in events:
            if event.type == pygame.QUIT:
                self.running = False
                continue
            if event.type != pygame.KEYDOWN:
                continue

            if event.key == pygame.K_ESCAPE:
                self.running = False
            elif event.key == pygame.K_p and self.state in (PLAYING, PAUSED):
                self.state = PAUSED if self.state == PLAYING else PLAYING
                self.accumulator_ms = 0.0
            elif event.key == pygame.K_r and self.state in (GAME_OVER, WON):
                self.reset()
            elif self.state == PLAYING and event.key in _KEY_DIRECTIONS:
                self.snake.change_direction(_KEY_DIRECTIONS[event.key])

    def draw(self, surface: pygame.Surface | None = None) -> None:
        """Draw the current frame to the supplied or active display surface."""
        target = surface or self.screen
        if target is None:
            raise RuntimeError("A Pygame surface is required before drawing.")
        if not pygame.font.get_init():
            pygame.font.init()

        target.fill(BACKGROUND_COLOR)
        pygame.draw.rect(target, HUD_COLOR, (0, 0, WINDOW_WIDTH, HUD_HEIGHT))
        pygame.draw.rect(
            target,
            BOARD_COLOR,
            (0, HUD_HEIGHT, BOARD_WIDTH, BOARD_HEIGHT),
        )

        for column in range(GRID_WIDTH + 1):
            x = column * CELL_SIZE
            pygame.draw.line(
                target,
                GRID_COLOR,
                (x, HUD_HEIGHT),
                (x, HUD_HEIGHT + BOARD_HEIGHT),
            )
        for row in range(GRID_HEIGHT + 1):
            y = HUD_HEIGHT + row * CELL_SIZE
            pygame.draw.line(target, GRID_COLOR, (0, y), (BOARD_WIDTH, y))

        for column in range(GRID_WIDTH):
            self._draw_cell(target, (column, 0), WALL_COLOR, inset=0)
            self._draw_cell(
                target,
                (column, GRID_HEIGHT - 1),
                WALL_COLOR,
                inset=0,
            )
        for row in range(1, GRID_HEIGHT - 1):
            self._draw_cell(target, (0, row), WALL_COLOR, inset=0)
            self._draw_cell(
                target,
                (GRID_WIDTH - 1, row),
                WALL_COLOR,
                inset=0,
            )

        if self.food is not None:
            self._draw_cell(target, self.food, FOOD_COLOR, inset=4)
        for index, segment in enumerate(self.snake.segments):
            color = SNAKE_HEAD_COLOR if index == 0 else SNAKE_COLOR
            self._draw_cell(target, segment, color, inset=3)

        self._draw_hud(target)
        if self.state in (PAUSED, GAME_OVER, WON):
            self._draw_overlay(target)

    @staticmethod
    def _draw_cell(
        surface: pygame.Surface,
        position: Position,
        color: tuple[int, int, int],
        inset: int,
    ) -> None:
        column, row = position
        rect = pygame.Rect(
            column * CELL_SIZE + inset,
            HUD_HEIGHT + row * CELL_SIZE + inset,
            CELL_SIZE - inset * 2,
            CELL_SIZE - inset * 2,
        )
        pygame.draw.rect(surface, color, rect, border_radius=4)

    def _draw_hud(self, surface: pygame.Surface) -> None:
        font = pygame.font.Font(None, 22)
        self._draw_text(surface, f"Score: {self.score}", font, TEXT_COLOR, (14, 14))
        self._draw_text(
            surface,
            f"Best: {self.session_high_score}",
            font,
            TEXT_COLOR,
            (145, 14),
        )
        self._draw_text(
            surface,
            f"Speed: {self.speed}",
            font,
            TEXT_COLOR,
            (275, 14),
        )
        self._draw_text(
            surface,
            "Arrows/WASD move  P pause  Esc quit",
            font,
            MUTED_TEXT_COLOR,
            (390, 14),
        )

    def _draw_overlay(self, surface: pygame.Surface) -> None:
        overlay = pygame.Surface((BOARD_WIDTH, BOARD_HEIGHT), pygame.SRCALPHA)
        overlay.fill(OVERLAY_COLOR)
        surface.blit(overlay, (0, HUD_HEIGHT))

        if self.state == PAUSED:
            title, instruction = "Paused", "Press P to resume"
        elif self.state == GAME_OVER:
            title, instruction = "Game over", "Press R to restart"
        else:
            title, instruction = "You win!", "Press R to play again"

        title_font = pygame.font.Font(None, 56)
        instruction_font = pygame.font.Font(None, 30)
        center_x = WINDOW_WIDTH // 2
        center_y = HUD_HEIGHT + BOARD_HEIGHT // 2
        self._draw_text(
            surface,
            title,
            title_font,
            TEXT_COLOR,
            (center_x, center_y - 20),
            centered=True,
        )
        self._draw_text(
            surface,
            instruction,
            instruction_font,
            MUTED_TEXT_COLOR,
            (center_x, center_y + 24),
            centered=True,
        )

    @staticmethod
    def _draw_text(
        surface: pygame.Surface,
        text: str,
        font: pygame.font.Font,
        color: tuple[int, int, int],
        position: tuple[int, int],
        centered: bool = False,
    ) -> None:
        image = font.render(text, True, color)
        rect = image.get_rect()
        if centered:
            rect.center = position
        else:
            rect.topleft = position
        surface.blit(image, rect)

    def run(self) -> None:
        """Run the interactive Pygame loop until the user quits."""
        if not pygame.get_init():
            pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Snake")
        self.clock = pygame.time.Clock()

        while self.running:
            elapsed_ms = self.clock.tick(RENDER_FPS)
            self.handle_events()
            self.update(elapsed_ms)
            self.draw()
            pygame.display.flip()
