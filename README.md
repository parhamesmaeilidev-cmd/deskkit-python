# DeskKit

Five small Python programs in a single Tkinter window. Start a countdown, switch to a puzzle, and keep an eye on the timer in the sidebar. No accounts, network calls or third-party packages.

![DeskKit running a countdown](preview.png)

## Run locally

Extract all files together. Use Python 3.10+ with Tkinter and a graphical desktop. On Windows, run these commands from this directory. Close the Tkinter test window before starting DeskKit.

```bat
py -m tkinter
py main.py
```

On Linux and macOS, use `python3` instead of `py`. If the first command fails, install the Tk support matching your Python distribution. Tkinter is not a pip dependency.

## Try it

- **Countdown:** Enter 0 minutes and 10 seconds, then press Start. Switch to Word puzzle and choose a letter. The sidebar shows the countdown, then a completion message. The system bell may be silent depending on OS settings. Reset stops the current timer. The four presets fill in a duration without starting it.
- **Calculator:** Try `0.1 + 0.2`. Input is limited to 16 characters per operand. Use a period for decimals. Operations use `Decimal` with 32 significant digits and the five most recent calculations stay in memory.
- **Guess the number:** Find an integer from 1 to 100 in ten guesses. Invalid or repeated entries do not use a guess.
- **Word puzzle:** Choose letters on the on-screen keyboard. A hit reveals every matching position. The miss budget is the word length plus two. The English word bank is included in `games.py`.
- **Rock paper scissors:** Play against random computer moves. Wins, draws and losses are tracked until you reset the score or close the app.

Closing DeskKit ends the timer and clears session data. Switching views keeps progress. This is an in-app countdown, not a background alarm service.

## From console to desktop

The original launcher started functions that called `input()` and `sleep()`. This blocked Tk's event loop. The new `main.py` builds the five views once and switches between them. Tk's `after()` schedules refreshes every 100 ms. `tools.py` calculates the remaining time from a monotonic deadline, so a late refresh does not add seconds. Pausing preserves fractional seconds. `games.py` holds round state, separate from widgets and random selection.

## Tests

Run `py -m unittest -v` (or `python3 -m unittest -v`). The 16 tests in `test_deskkit.py` do not require Tkinter, a display or real delays. They check decimal math, invalid inputs, timer transitions, repeated letters, final guesses and all nine move pairs. For a GUI check, try the ten-second workflow above, then pause and resume a second countdown.

Personal project by Parham Esmaeili, developed with AI assistance.
