"""Arithmetic and timing rules, independent of Tk's event loop."""

import math
import operator
import re
from dataclasses import dataclass
from decimal import Decimal, localcontext

OPERATIONS = {
    "+": operator.add,
    "-": operator.sub,
    "*": operator.mul,
    "/": operator.truediv,
}


def number(value: str) -> Decimal:
    text = value.strip()
    if len(text) > 16 or not re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)", text):
        raise ValueError("Enter two decimal numbers, up to 16 characters each.")
    return Decimal(text)


def calculate(left: str, op: str, right: str) -> str:
    x, y = number(left), number(right)
    if op not in OPERATIONS:
        raise ValueError("Select an operation.")
    if op == "/" and not y:
        raise ValueError("Division by zero is undefined. Change the second number.")
    with localcontext() as ctx:
        ctx.prec = 32
        result = OPERATIONS[op](x, y)
    if not result:
        return "0"
    text = format(result, "f")
    return text.rstrip("0").rstrip(".") if "." in text else text


def duration(minutes: str, seconds: str) -> int:
    parts = (minutes.strip(), seconds.strip())
    if not all(re.fullmatch(r"\d{1,2}", part) for part in parts):
        raise ValueError("Use 0–99 minutes and 0–59 seconds.")
    m, s = map(int, parts)
    if s >= 60 or not m + s:
        raise ValueError(
            "Set a duration between 00:01 and 99:59. Seconds must be below 60."
        )
    return m * 60 + s


def display(seconds: float) -> str:
    m, s = divmod(math.ceil(max(0, seconds)), 60)
    return f"{m:02}:{s:02}"


@dataclass
class Countdown:
    """Read a monotonic clock supplied by the caller, never count callbacks."""

    total: int = 1500
    deadline: float | None = None
    paused: float | None = None
    finished: bool = False

    def reset(self, seconds: int):
        if not 1 <= seconds <= 5999:
            raise ValueError("Choose a time from 00:01 to 99:59.")
        self.total = seconds
        self.deadline = self.paused = None
        self.finished = False

    def remaining(self, now: float) -> float:
        if self.finished:
            return 0
        if self.deadline is not None:
            return max(0, self.deadline - now)
        return self.total if self.paused is None else self.paused

    def start(self, now: float):
        if self.deadline is None:
            self.finished = False
            self.deadline = now + self.remaining(now)
            self.paused = None

    def pause(self, now: float):
        if self.deadline is not None and now < self.deadline:
            self.paused = self.remaining(now)
            self.deadline = None

    def tick(self, now: float) -> bool:
        """True exactly once per completion, even after a delayed callback."""
        if self.deadline is None or now < self.deadline:
            return False
        self.deadline = None
        self.finished = True
        return True
