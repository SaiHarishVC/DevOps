import unittest

from game.logic import Direction, SnakeGame


class SnakeLogicTests(unittest.TestCase):
    def setUp(self):
        self.game = SnakeGame(10, 10, seed=1)

    def test_eating_scores_and_grows(self):
        self.game.food = self.game.next_cell(Direction.RIGHT)
        self.game.step()
        self.assertEqual((self.game.score, len(self.game.snake)), (10, 4))

    def test_wall_ends_game_and_restart_keeps_best(self):
        self.game.food = self.game.next_cell(Direction.RIGHT)
        for _ in range(20):
            self.game.step()
        self.assertTrue(self.game.game_over)
        best = self.game.high_score
        self.game.reset()
        self.assertEqual((self.game.score, self.game.high_score), (0, best))
        self.assertFalse(self.game.game_over)

    def test_cannot_reverse(self):
        self.game.turn(Direction.LEFT)
        self.game.step()
        self.assertEqual(self.game.direction, Direction.RIGHT)


if __name__ == "__main__":
    unittest.main()
