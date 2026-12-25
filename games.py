"""Round state and rules. Random choices are supplied by the interface."""

import re
from dataclasses import dataclass, field
from string import ascii_lowercase

WORDS = (
    "anchor",
    "apricot",
    "artist",
    "autumn",
    "bamboo",
    "bicycle",
    "bottle",
    "breeze",
    "bridge",
    "button",
    "cactus",
    "camera",
    "canyon",
    "carpet",
    "castle",
    "cherry",
    "circuit",
    "cloud",
    "coffee",
    "comet",
    "compass",
    "coral",
    "crystal",
    "desert",
    "dolphin",
    "dragon",
    "engine",
    "falcon",
    "feather",
    "forest",
    "garden",
    "glacier",
    "guitar",
    "harbor",
    "island",
    "jacket",
    "jungle",
    "kettle",
    "lantern",
    "lemon",
    "library",
    "light",
    "magnet",
    "marble",
    "meadow",
    "mirror",
    "mountain",
    "ocean",
    "olive",
    "orchid",
    "orange",
    "paper",
    "pencil",
    "pepper",
    "piano",
    "planet",
    "pocket",
    "rabbit",
    "rainbow",
    "river",
    "rocket",
    "sailboat",
    "silver",
    "spring",
    "sunset",
    "tablet",
    "tiger",
    "timber",
    "tomato",
    "tunnel",
    "turtle",
    "valley",
    "velvet",
    "violet",
    "walnut",
    "window",
    "winter",
    "zebra",
)


@dataclass
class NumberGame:
    target: int
    guesses: list[int] = field(default_factory=list, init=False)

    @property
    def over(self):
        return self.target in self.guesses or len(self.guesses) >= 10

    def guess(self, text: str) -> str:
        if self.over:
            raise ValueError("Start a new round.")
        if not re.fullmatch(r"\d{1,3}", text.strip()) or not 1 <= int(text) <= 100:
            raise ValueError("Enter a whole number between 1 and 100.")
        value = int(text)
        if value in self.guesses:
            raise ValueError("Already tried. Choose another number.")
        self.guesses.append(value)
        if value == self.target:
            return f"Correct! The answer is {value}."
        if self.over:
            return f"Out of guesses. The answer was {self.target}."
        return "Try higher." if value < self.target else "Try lower."


@dataclass
class WordGame:
    word: str
    letters: set[str] = field(default_factory=set, init=False)

    @property
    def left(self):
        return len(self.word) + 2 - len(self.letters.difference(self.word))

    @property
    def masked(self):
        return " ".join(c.upper() if c in self.letters else "_" for c in self.word)

    @property
    def over(self):
        return self.left <= 0 or "_" not in self.masked

    def guess(self, text: str) -> str:
        if self.over:
            raise ValueError("Start a new round.")
        letter = text.strip().lower()
        if len(letter) != 1 or letter not in ascii_lowercase:
            raise ValueError("Pick one letter from A to Z.")
        if letter in self.letters:
            raise ValueError("Already tried. Choose another letter.")
        self.letters.add(letter)
        if self.over:
            return (
                ("Solved! " if self.left else "Out of guesses. The word was ")
                + self.word.upper()
                + "."
            )
        return "Good guess!" if letter in self.word else "Not in the word."


BEATS = {"Rock": "Scissors", "Scissors": "Paper", "Paper": "Rock"}


@dataclass
class Match:
    wins: int = 0
    draws: int = 0
    losses: int = 0

    def play(self, you: str, computer: str) -> str:
        if you not in BEATS or computer not in BEATS:
            raise ValueError("Unknown move.")
        if you == computer:
            self.draws += 1
            return "Draw."
        if BEATS[you] == computer:
            self.wins += 1
            return "You win!"
        self.losses += 1
        return "Computer wins."
