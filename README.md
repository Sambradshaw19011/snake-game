# Snake Game

A small desktop Snake game written in Python and Pygame. The project keeps the
game rules in straightforward classes and uses colored rectangles and lines
instead of external art assets.

## Requirements

- Python 3.11 or newer
- Pygame 2.6.1 (installed from `requirements.txt`)

## Set up and run

From the project directory, create a virtual environment and install Pygame.
Activation is optional.

### Windows PowerShell

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

### macOS or Linux

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
```

The window is 720 by 528 pixels: a 48-pixel status bar above a 30-by-20 grid
of 24-pixel cells.

## Controls and rules

- Use the arrow keys or **WASD** to turn.
- The snake moves automatically one grid cell at a time.
- Eat the red food to grow and earn one point.
- The snake cannot turn directly into its body; only one accepted turn can be
  queued per movement tick.
- Hitting the outer wall or the snake's body ends the game.
- Press **P** to pause or resume. Press **R** after winning or losing to start
  another round. Press **Esc** or close the window to quit.
- Movement starts at 6 cells per second, gains 1 cell per second every 3 points,
  and is capped at 14. The best score lasts only until the program closes.

## How the code works

Game logic uses grid coordinates `(column, row)`, not screen pixels. The
outermost row and column are wall cells, so food and the snake move only
through the interior. Drawing converts each grid position into pixels by
multiplying its column and row by the 24-pixel cell size.

`Snake` stores its head first in a list of body segments. At a movement tick,
the game calculates the next head cell and checks it before changing the list.
If the snake is not eating, its tail vacates its current cell during that tick;
that tail cell is therefore excluded from the body-collision check. If it is
eating, the tail stays in place and is included in the check.

The main loop processes input and measures elapsed time on every rendered
frame. A clock limits drawing to 60 frames per second, while an elapsed-time
accumulator triggers movement at the current speed. This keeps movement
consistent even if rendering runs at a different rate. Long pauses in a frame
are limited so the snake cannot make a large, surprising jump afterward.

The game states are `playing`, `paused`, `game_over`, and `won`. Food is chosen
from an enumerated list of unoccupied interior cells, so placement cannot
retry forever; filling the entire interior produces the win state.

## Project files

- `main.py` starts the game and guarantees Pygame is shut down on exit.
- `settings.py` defines grid dimensions, colors, display sizing, and speed
  settings.
- `game.py` coordinates state, input, scoring, collisions, timing, and drawing.
- `snake.py` contains the rendering-independent snake movement model.
- `food.py` selects a free interior cell.
- `tests/` contains standard-library `unittest` tests for game rules.
- `requirements.txt` pins the only third-party dependency.

## Requirement mapping

| Module requirement | Implementation |
| --- | --- |
| Visible background and subtle grid | Board and grid drawing in `game.py`; colors in `settings.py` |
| Permanent boundary walls that affect play | Wall rendering and boundary checks in `game.py` |
| Moving snake with head and following body | `Snake` model in `snake.py`; movement and drawing in `game.py` |
| Food, wall, and body collision; growth and score | Tick/collision rules in `game.py`; safe placement in `food.py` |
| Arrow keys and WASD; prevent immediate reversal | Input mapping in `game.py`; one-turn and reversal checks in `snake.py` |
| Stretch: faster movement as points increase, with a cap | `Game.speed` in `game.py`, configured in `settings.py` |

This table describes the implementation in this project; the official course
rubric has not been independently checked.

## Tests

Run the automated tests and a syntax compilation check from the project
directory:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m compileall -q main.py game.py snake.py food.py settings.py tests
```

On macOS or Linux, use `.venv/bin/python` in place of
`.\.venv\Scripts\python.exe`.

Automated tests cover initial snake placement and movement, turn restrictions,
food placement and a full board, eating and scoring, all four walls, body
collision, the vacating-tail case, speed thresholds, pause, restart, and the
win state. Automated or headless checks do not replace a human playtest.

## Manual acceptance checklist

Complete these checks by running the game in a graphical desktop session:

- [ ] Window displays correctly; grid, walls, food, and snake are visible.
- [ ] Arrow keys and WASD work naturally.
- [ ] Eating food visibly grows the snake and updates the score.
- [ ] Wall and self collisions show game over.
- [ ] Restart works without relaunching the application.
- [ ] Pause and resume work without sudden jumps.
- [ ] Speed visibly increases after three food items.
- [ ] Escape and window close exit cleanly.

## Demonstration video outline (3–5 minutes)

- **0:00–0:30:** Explain the game and learning objective.
- **0:30–1:15:** Show `main.py` and `settings.py`; explain the window, grid, and walls.
- **1:15–2:00:** Show `snake.py` and `food.py`; explain movement, input, and growth.
- **2:00–2:45:** Show `game.py`; explain collision detection, the game loop, and speed increases.
- **2:45–4:30:** Run the game, demonstrate controls, eat food, show increasing speed, collide, and restart.
- **4:30–5:00:** Summarize the completed requirements and what was learned.

Record your own narration and publish the video as public or unlisted if the
course requires it. No recording or video link is included in this project.
