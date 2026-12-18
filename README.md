# XO-Python

A collection of clean, runnable terminal **Tic-Tac-Toe (XO)** games in Python featuring local 2-player mode, an unbeatable **Minimax AI**, a **Lo Shu Magic Square** heuristic bot, and an **AI-vs-AI** battle mode.

## Repository Contents

| File                 | Description                                                                                                                           | Dependencies                 |
| -------------------- | ------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------- |
| `XO_Minimax.py`      | Local 2-player (`play_xo`) and Player vs. Minimax AI (`play_vs_ai`) with colored ANSI output and typing animation.                    | Python standard library only |
| `XO_Magic_Square.py` | Local 2-player and Player vs. Lo Shu Magic Square bot (user-first or bot-first) using the 8 built-in winning triples summing to `15`. | `colorama`                   |
| `XO_AI_Battle.py`    | Automated AI-vs-AI battle pitting the Lo Shu Magic Square bot against the Minimax AI.                                                 | `colorama`                   |

## Requirements

- **Python 3.8+**
- **`colorama`** (required for `XO_Magic_Square.py` and `XO_AI_Battle.py`):

```bash
pip install colorama
```

## Installation

```bash
git clone https://github.com/DJ-darbar/xo-python.git
cd XO-python
pip install colorama
```

## How to Run

### 1. Local 2-Player or Player vs. Minimax AI

```bash
python XO_Minimax.py
```

### 2. Local 2-Player or Player vs. Magic Square Bot

```bash
python XO_Magic_Square.py
```

### 3. AI-vs-AI Battle (Magic Square Bot vs. Minimax AI)

```bash
python XO_AI_Battle.py
```

## Key Features & Improvements

- **Zero `numpy` dependency:** All board checks (`is_win`, `is_draw`) run in pure Python.
- **Built-in Lo Shu Magic Square logic:** Both `XO_Magic_Square.py` and `XO_AI_Battle.py` use the 8 true Lo Shu magic-square winning combinations (`8,3,4`, `1,5,9`, `6,7,2`, `8,1,6`, `3,5,7`, `4,9,2`, `8,5,2`, `4,5,6`), each summing to `15`, with zero external data files required.
- **Unified coordinates & safe board updates:** Consistent `1–9` or `(row, col)` handling inside each script, with `set_board` guarding against `None`, out-of-range indices, and occupied squares.
- **Strict input validation:** `prompt_int` / `prompt_choice` helpers handle non-numeric input (`ValueError`), out-of-range values, and case-insensitive menu options without crashing or selecting unintended cells.
- **No mutable global state:** Per-match move lists and turn tracking stay local so replays and back-to-back battles always start clean.
- **Accurate battle reporting:** `XO_AI_Battle.py` explicitly identifies the winner (`Magic-Square Bot`, `Minimax AI`, or `Draw`) and returns the chosen move from `make_best_move`.
- **Clean module entry points:** All interactive menus and loops sit strictly inside `if __name__ == "__main__":`, making functions safely importable for testing.
- **Terminal polish:** Colored board display alongside a `1–9` reference guide, proper `Style.RESET_ALL` resets, and typing effects.

## License

This project is licensed under the **MIT License**.

```text
MIT License

Copyright (c) 2026 DJ-darbar

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
