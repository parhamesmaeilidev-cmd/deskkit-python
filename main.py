"""DeskKit: one event loop, five persistent views."""

import math
import random
import time
import tkinter as tk
from string import ascii_lowercase
from tkinter import ttk

from games import BEATS, WORDS, Match, NumberGame, WordGame
from tools import Countdown, calculate, display, duration

NAV = "#14253d"
INK = "#122940"
MUTED = "#52667b"
ACCENT = "#1556c5"
TINT = "#e9f0fc"
MINT = "#68e1bf"
BG = "#f6f8fc"
ERROR = "#a02e38"
FONT = "Segoe UI"


def label(parent, text="", size=11, color=INK, bold=False, **kw):
    return tk.Label(
        parent,
        text=text,
        font=(FONT, -size, "bold" if bold else "normal"),
        fg=color,
        bg=parent["bg"],
        **kw,
    )


def button(parent, text, command, primary=False, width=12):
    return tk.Button(
        parent,
        text=text,
        command=command,
        font=(FONT, -14, "bold"),
        width=width,
        fg="white" if primary else INK,
        bg=ACCENT if primary else TINT,
        activebackground="#cfdef8",
        activeforeground=INK,
        relief="flat",
        bd=0,
        highlightthickness=1,
        highlightcolor=ACCENT,
        highlightbackground=parent["bg"],
        pady=10,
        cursor="hand2",
    )


def row(parent, pady=0):
    frame = tk.Frame(parent, bg=parent["bg"])
    frame.pack(pady=pady)
    return frame


def entry(parent, width):
    field = tk.Entry(
        parent,
        width=width,
        justify="center",
        font=(FONT, -18),
        fg=INK,
        bd=0,
        highlightthickness=1,
        highlightbackground="#bdcae0",
        highlightcolor=ACCENT,
        disabledforeground=MUTED,
    )
    field.pack(side="left", ipady=8, padx=5)
    return field


def fill(field, text):
    field.delete(0, "end")
    field.insert(0, str(text))


class DeskKit(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("DeskKit   /   Desktop tools and games")
        self.configure(bg=BG)
        self.minsize(875, 596)
        self.geometry("940x630")
        side = tk.Frame(self, bg=NAV, width=236)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)
        logo = row(side, (30, 20))
        icon = tk.Canvas(logo, bg=NAV, width=35, height=35, highlightthickness=0)
        icon.pack(side="left", padx=(0, 10))
        for i in range(4):
            x, y = 2 + 17 * (i % 2), 2 + 17 * (i // 2)
            icon.create_rectangle(
                x, y, x + 13, y + 13, fill=MINT if i != 1 else "white", outline=""
            )
        label(logo, "DeskKit", 26, "white", True).pack(side="left")
        self.views = []
        self.nav = []
        pages = [
            ("Countdown", self.timer_page),
            ("Calculator", self.calc_page),
            ("Guess the number", self.number_page),
            ("Word puzzle", self.word_page),
            ("Rock paper scissors", self.match_page),
        ]
        for i, (name, builder) in enumerate(pages):
            if i in (0, 2):
                label(side, "TOOLS" if i == 0 else "GAMES", 11, "#a3b9d4", True).pack(
                    anchor="w", padx=26, pady=(20, 8)
                )
            action = button(side, name, lambda index=i: self.show(index))
            action.configure(anchor="w", padx=13, highlightthickness=0, pady=12)
            action.pack(fill="x", padx=12, pady=2)
            self.nav.append(action)
            view = tk.Frame(self, bg=BG)
            self.views.append(view)
            label(view, name, 30, INK, True).pack(pady=(28, 4))
            builder(view)
        self.clock = label(side, "", 18, "white", True)
        self.clock.pack(side="bottom", pady=(0, 24))
        self.indicator = label(side, "", 14, MINT, True)
        self.indicator.pack(side="bottom", pady=5)
        self.show(0)
        self.update_clock()

    def show(self, index):
        for i, (view, action) in enumerate(zip(self.views, self.nav)):
            view.pack_forget()
            action.configure(
                bg="#25446a" if index == i else NAV,
                fg=MINT if index == i else "#edf4ff",
            )
        self.views[index].pack(fill="both", expand=True)
        self.views[index].focus_set()

    def timer_page(self, parent):
        self.timer = Countdown()
        label(
            parent, "Start a countdown and keep using the other tools.", 15, MUTED
        ).pack()
        self.dial = tk.Canvas(
            parent, width=268, height=268, highlightthickness=0, bg=BG
        )
        self.dial.pack(pady=10)
        presets = row(parent)
        for m in (1, 5, 15, 25):
            button(presets, f"{m} min", lambda n=m: self.preset(n), width=8).pack(
                side="left", padx=3
            )
        settings = row(parent, 12)
        self.minutes = entry(settings, 4)
        label(settings, "min", 14, MUTED).pack(side="left")
        self.seconds = entry(settings, 4)
        label(settings, "sec", 14, MUTED).pack(side="left")
        self.preset(25)
        actions = row(parent)
        self.toggle_button = button(actions, "Start", self.toggle, True, 14)
        self.toggle_button.pack(side="left", padx=5)
        button(actions, "Reset", self.reset_timer, width=10).pack(side="left", padx=5)
        self.notice = label(parent, "", 13, ERROR)
        self.notice.pack(pady=6)
        self.last_dial = None

    def preset(self, minutes):
        if self.timer.deadline is not None or self.timer.paused is not None:
            self.notice.configure(
                text="Reset the current countdown before changing the duration."
            )
            return
        self.timer.reset(minutes * 60)
        fill(self.minutes, minutes)
        fill(self.seconds, "00")
        if hasattr(self, "notice"):
            self.notice.configure(text="")
            self.toggle_button.configure(text="Start")

    def controls(self, text, locked):
        self.toggle_button.configure(text=text)
        for field in (self.minutes, self.seconds):
            field.configure(state="disabled" if locked else "normal")
        self.notice.configure(text="")

    def reset_timer(self):
        self.timer.reset(self.timer.total)
        self.controls("Start", False)
        m, s = divmod(self.timer.total, 60)
        fill(self.minutes, m)
        fill(self.seconds, f"{s:02}")

    def toggle(self):
        now = time.monotonic()
        if self.timer.deadline is not None:
            if self.timer.remaining(now) > 0:
                self.timer.pause(now)
                self.controls("Resume", True)
            return
        if self.timer.paused is None:
            try:
                self.timer.reset(duration(self.minutes.get(), self.seconds.get()))
            except ValueError as error:
                self.notice.configure(text=str(error))
                return
        self.timer.start(now)
        self.controls("Pause", True)

    def update_clock(self):
        now = time.monotonic()
        timer = self.timer
        self.clock.configure(text=time.strftime("%H:%M:%S"))
        if timer.tick(now):
            self.controls("Start again", False)
            self.bell()
        remaining = timer.remaining(now)
        state = (
            "Finished"
            if timer.finished
            else "Running"
            if timer.deadline is not None
            else "Paused"
            if timer.paused is not None
            else "Ready"
        )
        current = (state, math.ceil(remaining), timer.total)
        if current != self.last_dial:
            self.last_dial = current
            text = display(remaining)
            status = {
                "Finished": "Time is up!",
                "Ready": "",
                "Paused": f"Paused   {text}",
                "Running": f"Timer   {text}",
            }
            self.indicator.configure(text=status[state])
            self.draw_dial(text, state, remaining / timer.total)
        self.after(100, self.update_clock)

    def draw_dial(self, text, state, ratio):
        c = self.dial
        c.delete("all")
        for i in range(60):
            a = math.tau * i / 60

            def point(r, angle=a):
                return (134 + r * math.sin(angle), 134 - r * math.cos(angle))

            c.create_line(
                *point(113 if i % 5 == 0 else 119),
                *point(129),
                width=4 if i % 5 == 0 else 3,
                fill=ACCENT if i < ratio * 60 else "#c9d6ec",
            )
        c.create_text(
            134, 90, text=state.upper(), font=(FONT, -12, "bold"), fill="#00765e"
        )
        c.create_text(134, 133, text=text, font=(FONT, -49, "bold"), fill=INK)
        c.create_text(
            134,
            179,
            text="of " + display(self.timer.total),
            font=(FONT, -15),
            fill=MUTED,
        )

    def calc_page(self, parent):
        label(parent, "Enter two numbers, then choose an operation.", 15, MUTED).pack()
        inputs = row(parent, (62, 18))
        self.left = entry(inputs, 14)
        self.op = ttk.Combobox(
            inputs,
            width=3,
            state="readonly",
            values=("+", "-", "*", "/"),
            font=(FONT, -18),
        )
        self.op.current(0)
        self.op.pack(side="left", padx=6)
        self.right = entry(inputs, 14)
        for field in (self.left, self.right):
            field.bind("<Return>", lambda _: self.compute())
        button(parent, "Calculate", self.compute, True).pack()
        self.result = label(parent, "", 20, ACCENT, True, wraplength=560)
        self.result.pack(pady=26)
        label(parent, "RECENT CALCULATIONS", 12, MUTED, True).pack()
        self.history = tk.Listbox(
            parent,
            height=5,
            width=58,
            bd=0,
            highlightthickness=0,
            bg=BG,
            fg=INK,
            font=(FONT, -14),
        )
        self.history.pack(pady=12)
        button(parent, "Clear history", lambda: self.history.delete(0, "end")).pack()

    def compute(self):
        a, op, b = self.left.get().strip(), self.op.get(), self.right.get().strip()
        try:
            result = calculate(a, op, b)
        except ValueError as error:
            self.result.configure(text=str(error), fg=ERROR)
            return
        self.result.configure(text=result, fg=ACCENT)
        self.history.insert(0, f"{a}  {op}  {b}  =  {result}")
        self.history.delete(5, "end")

    def number_page(self, parent):
        label(
            parent, "Find a whole number from 1 to 100 in ten guesses.", 15, MUTED
        ).pack()
        self.clue = label(parent, "", 26, ACCENT, True, wraplength=550)
        self.clue.pack(pady=(80, 22))
        inputs = row(parent)
        self.guess = entry(inputs, 8)
        self.guess.bind("<Return>", lambda _: self.try_number())
        self.check = button(inputs, "Guess", self.try_number, True)
        self.check.pack(side="left")
        self.attempts = label(parent, "", 15, MUTED)
        self.attempts.pack(pady=24)
        self.tried = label(parent, "", 16, INK, True)
        self.tried.pack(pady=(0, 50))
        button(parent, "New round", self.new_number).pack()
        self.new_number()

    def new_number(self):
        self.numbers = NumberGame(random.randint(1, 100))
        self.check.configure(state="normal")
        self.guess.configure(state="normal")
        fill(self.guess, "")
        self.clue.configure(text="What’s your first guess?", fg=ACCENT)
        self.attempts.configure(text="10 guesses left")
        self.tried.configure(text="")

    def try_number(self):
        try:
            message = self.numbers.guess(self.guess.get())
        except ValueError as error:
            self.clue.configure(text=str(error), fg=ERROR)
            self.guess.selection_range(0, "end")
            return
        self.clue.configure(text=message, fg=ACCENT)
        values = self.numbers.guesses
        self.tried.configure(text="    ".join(map(str, values)))
        left = 10 - len(values)
        self.attempts.configure(
            text="Round complete"
            if self.numbers.over
            else f"{left} guesses left"
            if left != 1
            else "1 guess left"
        )
        fill(self.guess, "")
        self.guess.focus_set()
        if self.numbers.over:
            self.check.configure(state="disabled")
            self.guess.configure(state="disabled")

    def word_page(self, parent):
        label(
            parent,
            "Reveal the word one letter at a time. Only misses cost a turn.",
            15,
            MUTED,
        ).pack()
        self.mask = label(parent, "", 36, INK, True)
        self.mask.pack(pady=(48, 10))
        self.feedback = label(parent, "", 16, ACCENT, True)
        self.feedback.pack(pady=(0, 24))
        keys = row(parent)
        self.keys = {}
        for i, letter in enumerate(ascii_lowercase):
            key = button(
                keys, letter.upper(), lambda c=letter: self.try_letter(c), width=4
            )
            key.grid(row=i // 9, column=i % 9, padx=3, pady=3)
            self.keys[letter] = key
        self.misses = label(parent, "", 15, MUTED)
        self.misses.pack(pady=22)
        button(parent, "New word", self.new_word).pack()
        self.new_word()

    def new_word(self):
        self.puzzle = WordGame(random.choice(WORDS))
        for key in self.keys.values():
            key.configure(state="normal", bg=TINT)
        self.word_status("Choose a letter.")

    def try_letter(self, letter):
        message = self.puzzle.guess(letter)
        self.keys[letter].configure(
            state="disabled", bg="#c1eddc" if letter in self.puzzle.word else "#e1e4ea"
        )
        if self.puzzle.over:
            for key in self.keys.values():
                key.configure(state="disabled")
        self.word_status(message)

    def word_status(self, message):
        self.mask.configure(text=self.puzzle.masked)
        self.feedback.configure(text=message)
        self.misses.configure(
            text="Round complete"
            if self.puzzle.over
            else f"Misses left: {self.puzzle.left}"
        )

    def match_page(self, parent):
        label(
            parent, "Choose your move. The computer picks at random.", 15, MUTED
        ).pack()
        self.score = label(parent, "", 19, MUTED, True)
        self.score.pack(pady=(72, 34))
        choices = row(parent)
        for move in ("Rock", "Paper", "Scissors"):
            button(choices, move, lambda m=move: self.play(m), True).pack(
                side="left", padx=5
            )
        self.outcome = label(parent, "", 25, ACCENT, True)
        self.outcome.pack(pady=(32, 9))
        self.moves = label(parent, "", 17)
        self.moves.pack(pady=(0, 49))
        button(parent, "Reset score", self.reset_match).pack()
        self.reset_match()

    def reset_match(self):
        self.match = Match()
        self.moves.configure(text="")
        self.outcome.configure(text="Ready to play?")
        self.update_score()

    def update_score(self):
        self.score.configure(
            text=f"You   {self.match.wins}       Draws   {self.match.draws}       Computer   {self.match.losses}"
        )

    def play(self, move):
        other = random.choice(tuple(BEATS))
        self.outcome.configure(text=self.match.play(move, other))
        self.moves.configure(text=f"You: {move}     /     Computer: {other}")
        self.update_score()


if __name__ == "__main__":
    DeskKit().mainloop()
