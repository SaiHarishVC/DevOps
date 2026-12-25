"""Pure game rules. No pygame imports, so this is easy to test."""
import random
from collections import deque
from enum import Enum


class Direction(Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

    def is_opposite(self, other: "Direction") -> bool:
        return self.value[0] == -other.value[0] and self.value[1] == -other.value[1]


Cell = tuple[int, int]


class SnakeGame:
    def __init__(self, columns: int, rows: int, points_per_food: int = 10,
                 seed: int | None = None) -> None:
        if columns < 5 or rows < 5:
            raise ValueError("board must be at least 5x5")
        self.columns, self.rows = columns, rows
        self.points_per_food = points_per_food
        self.rng = random.Random(seed)
        self.high_score = 0
        self.reset()

    def reset(self) -> None:
        """Start a new round. The high score is kept."""
        x, y = self.columns // 2, self.rows // 2
        self.snake: deque[Cell] = deque([(x, y), (x - 1, y), (x - 2, y)])  # head first
        self.direction = Direction.RIGHT
        self._turns: deque[Direction] = deque()
        self.score = 0
        self.game_over = False
        self.won = False
        self.food: Cell | None = self._spawn_food()

    def turn(self, direction: Direction) -> None:
        """Queue up to two turns, rejecting reversals and repeats."""
        last = self._turns[-1] if self._turns else self.direction
        if len(self._turns) < 2 and direction != last and not direction.is_opposite(last):
            self._turns.append(direction)

    def next_cell(self, direction: Direction) -> Cell:
        x, y = self.snake[0]
        dx, dy = direction.value
        return x + dx, y + dy

    def is_blocked(self, cell: Cell) -> bool:
        x, y = cell
        if not (0 <= x < self.columns and 0 <= y < self.rows):
            return True
        if cell not in self.snake:
            return False
        # The tail moves away this step unless the snake is about to grow.
        return not (cell == self.snake[-1] and cell != self.food)

    def step(self) -> None:
        if self.game_over:
            return
        if self._turns:
            self.direction = self._turns.popleft()
        head = self.next_cell(self.direction)
        if self.is_blocked(head):
            self.game_over = True
            return
        ate = head == self.food
        if not ate:
            self.snake.pop()
        self.snake.appendleft(head)
        if ate:
            self.score += self.points_per_food
            self.high_score = max(self.high_score, self.score)
            self.food = self._spawn_food()
            if self.food is None:  # board is full
                self.game_over = self.won = True

    def _spawn_food(self) -> Cell | None:
        occupied = set(self.snake)
        free = [(x, y) for x in range(self.columns) for y in range(self.rows)
                if (x, y) not in occupied]
        return self.rng.choice(free) if free else None
