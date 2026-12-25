import unittest
from itertools import product

from games import WORDS, Match, NumberGame, WordGame
from tools import Countdown, calculate, display, duration


class ToolsTest(unittest.TestCase):
    def test_operations(self):
        for op, expected in zip("+-*/", ["10", "6", "16", "4"], strict=True):
            self.assertEqual(calculate("8", op, "2"), expected)
        self.assertEqual(calculate("0.1", "+", ".20"), "0.3")
        self.assertEqual(calculate("-5", "*", "0"), "0")

    def test_invalid_numbers(self):
        for bad in ("NaN", "1e50", "Infinity", "", "7" * 17, "2.3.4"):
            with self.assertRaises(ValueError):
                calculate(bad, "+", "0")
        with self.assertRaises(ValueError):
            calculate("2", "?", "3")

    def test_zero_divisor(self):
        for zero in ("0", "-0.0", ".0"):
            with self.assertRaises(ValueError):
                calculate("12", "/", zero)

    def test_duration(self):
        self.assertEqual(duration("99", "59"), 5999)
        self.assertEqual(duration("00", "01"), 1)
        for m, s in [
            ("100", "0"),
            ("0", "60"),
            ("0", "0"),
            ("", "0"),
            ("0", "-1"),
            ("1", "a"),
        ]:
            with self.assertRaises(ValueError):
                duration(m, s)

    def test_timer_display(self):
        self.assertEqual(display(59.1), "01:00")
        self.assertEqual(display(-1), "00:00")
        self.assertEqual(display(5999), "99:59")

    def test_pause_resume(self):
        t = Countdown(10)
        t.start(100)
        t.pause(103.5)
        self.assertEqual(t.remaining(200), 6.5)
        t.start(201)
        self.assertFalse(t.tick(207))
        self.assertTrue(t.tick(207.5))

    def test_delayed_callback_only_finishes_once(self):
        t = Countdown(3)
        t.start(1)
        t.start(2)
        self.assertTrue(t.tick(10))
        self.assertFalse(t.tick(11))
        self.assertEqual(t.remaining(12), 0)
        t.start(12)
        self.assertEqual(t.remaining(12), 3)

    def test_reset_cancels_timer(self):
        t = Countdown(90)
        t.start(0)
        t.reset(20)
        self.assertFalse(t.tick(110))
        self.assertEqual(t.remaining(111), 20)
        with self.assertRaises(ValueError):
            t.reset(0)


class GamesTest(unittest.TestCase):
    def test_bad_guesses(self):
        n = NumberGame(50)
        n.guess("45")
        for guess in ("45", "0", "101", "3.5", "", "abc"):
            with self.assertRaises(ValueError):
                n.guess(guess)
        self.assertEqual(n.guesses, [45])

    def test_number_win_on_last_guess(self):
        game = NumberGame(10)
        for i in range(1, 10):
            self.assertIn("higher", game.guess(str(i)))
        self.assertIn("Correct", game.guess("10"))
        self.assertTrue(game.over)

    def test_number_loss(self):
        game = NumberGame(1)
        for i in range(2, 12):
            game.guess(str(i))
        self.assertTrue(game.over)
        with self.assertRaises(ValueError):
            game.guess("1")

    def test_word_reveals_all_occurrences(self):
        game = WordGame("coffee")
        game.guess("F")
        self.assertEqual(game.masked, "_ _ F F _ _")
        for char in "coe":
            game.guess(char)
        self.assertTrue(game.over)
        self.assertEqual(game.left, 8)

    def test_word_invalid_or_repeated(self):
        game = WordGame("bird")
        game.guess("x")
        for c in ("", "xx", "1", "X", "!"):
            with self.assertRaises(ValueError):
                game.guess(c)
        self.assertEqual(game.left, 5)

    def test_word_loss(self):
        game = WordGame("cat")
        for c in "defgh":
            game.guess(c)
        self.assertTrue(game.over)
        with self.assertRaises(ValueError):
            game.guess("a")

    def test_word_bank(self):
        self.assertTrue(WORDS)
        self.assertEqual(len(WORDS), len(set(WORDS)))
        for word in WORDS:
            self.assertRegex(word, "^[a-z]+$")

    def test_all_move_pairs(self):
        match = Match()
        moves = ("Rock", "Paper", "Scissors")
        for a, b in product(range(3), repeat=2):
            expected = ("Draw.", "You win!", "Computer wins.")[(a - b) % 3]
            self.assertEqual(match.play(moves[a], moves[b]), expected)
        self.assertEqual(match, Match(3, 3, 3))
        with self.assertRaises(ValueError):
            match.play("Other", "Rock")
