import csv
import random
import time
from pathlib import Path
from typing import Optional

from colorama import Style, init

init(autoreset=False)

CSV_PATH = Path(__file__).with_name("my_data (2).csv")

ULTRA_RED = "\033[38;2;255;30;30m"
SKY_BLUE = "\033[38;2;135;206;235m"
PISTACHIO = "\033[38;2;190;245;116m"
ROYAL_GREEN = "\033[38;2;0;100;0m"
RESET = Style.RESET_ALL

COLORED_X = f"{ULTRA_RED}X{RESET}"
COLORED_O = f"{SKY_BLUE}O{RESET}"

# Standard 3x3 Lo Shu magic square mapping (board square 1-9 <-> magic value 1-9):
#   8 3 4    (squares 1 2 3)
#   1 5 9    (squares 4 5 6)
#   6 7 2    (squares 7 8 9)
MAGIC_TO_BOARD: dict[int, int] = {
    8: 1,
    3: 2,
    4: 3,
    1: 4,
    5: 5,
    9: 6,
    6: 7,
    7: 8,
    2: 9,
}
BOARD_TO_MAGIC: dict[int, int] = {v: k for k, v in MAGIC_TO_BOARD.items()}

# The 8 true Lo Shu magic-square winning triples (each sums to 15).
MAGIC_WINNING_TRIPLES: list[tuple[int, int, int]] = [
    (8, 3, 4),
    (1, 5, 9),
    (6, 7, 2),
    (8, 1, 6),
    (3, 5, 7),
    (4, 9, 2),
    (8, 5, 2),
    (4, 5, 6),
]

Board = list[list[str]]


def third_magic_number(a: int, b: int) -> int:
    """Return the magic number needed to sum to 15 with a and b."""
    return 15 - (a + b)


def type_effect(text: str, delay: float = 0.05) -> None:
    """Print text character by character with a typing effect."""
    for char in text:
        print(char, end="", flush=True)
        time.sleep(delay)
    print()


def empty_board() -> Board:
    """Create and return an empty 3x3 Tic-Tac-Toe board."""
    return [[" " for _ in range(3)] for _ in range(3)]


def print_board(board: Board) -> None:
    """Render the colored game board alongside a numbered 1-9 guide."""
    display_board: list[list[str]] = []
    for row in board:
        display_row = []
        for cell in row:
            if cell == "X":
                display_row.append(COLORED_X)
            elif cell == "O":
                display_row.append(COLORED_O)
            else:
                display_row.append(" ")
        display_board.append(display_row)

    for i in range(3):
        line1 = (
            f" {display_board[i][0]}{PISTACHIO} | {RESET}"
            f"{display_board[i][1]}{PISTACHIO} | {RESET}"
            f"{display_board[i][2]}"
        )
        line2 = (
            f" {3 * i + 1}{ROYAL_GREEN}  | {RESET}"
            f"{3 * i + 2}{ROYAL_GREEN} | {RESET}"
            f"{3 * i + 3}"
        )
        print(f"{line1}     {line2}")
        if i < 2:
            print(
                f"{PISTACHIO}---+---+---{RESET}     "
                f"{ROYAL_GREEN}---+---+---{RESET}"
            )


def num_to_row_col(num: int) -> tuple[int, int]:
    """Convert a square number (1-9) to zero-based (row, col) coordinates."""
    if not 1 <= num <= 9:
        raise ValueError(f"Square number must be between 1 and 9, got {num}.")
    return (num - 1) // 3, (num - 1) % 3


def set_board(board: Board, mark: str, num: Optional[int]) -> bool:
    """Place mark on square num (1-9) if valid and empty. Return True on success."""
    if num is None or not isinstance(num, int) or not 1 <= num <= 9:
        return False
    row, col = num_to_row_col(num)
    if board[row][col] == " ":
        board[row][col] = mark
        return True
    return False


def get_empty_squares(board: Board) -> list[int]:
    """Return a list of empty square numbers (1-9)."""
    return [
        num
        for num in range(1, 10)
        if board[(num - 1) // 3][(num - 1) % 3] == " "
    ]


def is_win(board: Board, mark: str) -> bool:
    """Return True if mark has three in a row (pure Python)."""
    for row in board:
        if all(cell == mark for cell in row):
            return True

    for col in zip(*board):
        if all(cell == mark for cell in col):
            return True

    if all(board[i][i] == mark for i in range(3)):
        return True

    if all(board[i][2 - i] == mark for i in range(3)):
        return True

    return False


def is_draw(board: Board) -> bool:
    """Return True if the board is full with no winner."""
    return not get_empty_squares(board) and not (is_win(board, "X") or is_win(board, "O"))


def is_winning_pair(magic_a: int, magic_b: int) -> bool:
    """Return True if two magic-square numbers are collinear and can reach 15."""
    third = third_magic_number(magic_a, magic_b)
    if not (1 <= third <= 9) or third in (magic_a, magic_b):
        return False
    row_a, col_a = num_to_row_col(MAGIC_TO_BOARD[magic_a])
    row_b, col_b = num_to_row_col(MAGIC_TO_BOARD[magic_b])
    return (
        row_a == row_b
        or col_a == col_b
        or (row_a + col_a == row_b + col_b)
        or (row_a - col_a == row_b - col_b)
    )


def aligned_empty_squares(board: Board, square_num: int) -> list[int]:
    """Return empty squares (1-9) sharing a row, column, or diagonal with square_num."""
    base_row, base_col = num_to_row_col(square_num)
    empty_set = set(get_empty_squares(board))
    aligned: list[int] = []

    for num in range(1, 10):
        if num not in empty_set:
            continue
        r, c = num_to_row_col(num)
        same_row = r == base_row
        same_col = c == base_col
        on_main_diag = base_row == base_col and r == c
        on_anti_diag = base_row + base_col == 2 and r + c == 2
        if same_row or same_col or on_main_diag or on_anti_diag:
            aligned.append(num)
    return aligned


def load_magic_triples(path: Path = CSV_PATH) -> list[tuple[int, int, int]]:
    """Load candidate magic-square triples from CSV, falling back to the 8 true lines."""
    triples: list[tuple[int, int, int]] = []
    if path.is_file():
        try:
            with path.open("r", encoding="utf-8", newline="") as file:
                reader = csv.reader(file)
                for row in reader:
                    cleaned = [cell.strip() for cell in row if cell.strip()]
                    if len(cleaned) != 3:
                        continue
                    try:
                        nums = tuple(int(c) for c in cleaned)
                    except ValueError:
                        continue
                    if all(1 <= n <= 9 for n in nums):
                        triples.append((nums[0], nums[1], nums[2]))
        except OSError:
            pass

    if not triples:
        return list(MAGIC_WINNING_TRIPLES)
    return triples


def csv_suggest_move(
    board: Board,
    last_square: int,
    path: Path = CSV_PATH,
) -> Optional[int]:
    """Suggest an empty aligned square (1-9) from CSV, with Lo Shu fallback."""
    aligned = aligned_empty_squares(board, last_square)
    if not aligned:
        return None
    aligned_set = set(aligned)

    triple_sources = [load_magic_triples(path)]
    if triple_sources[0] != MAGIC_WINNING_TRIPLES:
        triple_sources.append(MAGIC_WINNING_TRIPLES)

    for triples in triple_sources:
        for triple in triples:
            board_nums = [MAGIC_TO_BOARD[m] for m in triple]
            if last_square in board_nums:
                for candidate in board_nums:
                    if candidate in aligned_set:
                        return candidate

    return aligned[0]


def _find_completing_move(moves: list[int], empty_set: set[int]) -> Optional[int]:
    """Return a square (1-9) that completes a winning line from moves, if any."""
    magic_moves = [BOARD_TO_MAGIC[m] for m in moves]
    for i in range(len(magic_moves)):
        for j in range(i + 1, len(magic_moves)):
            a, b = magic_moves[i], magic_moves[j]
            if is_winning_pair(a, b):
                target = MAGIC_TO_BOARD[third_magic_number(a, b)]
                if target in empty_set:
                    return target
    return None


def compute_magic_square_move(
    board: Board,
    own_moves: list[int],
    opponent_moves: list[int],
    preferred_first: list[int],
    csv_path: Path = CSV_PATH,
) -> Optional[int]:
    """Choose the next square (1-9) for the CSV/Magic-Square Bot."""
    empty = get_empty_squares(board)
    if not empty:
        return None
    empty_set = set(empty)

    # 1. Play an immediate winning move if available.
    winning_move = _find_completing_move(own_moves, empty_set)
    if winning_move is not None:
        return winning_move

    # 2. Block the opponent's immediate winning move.
    blocking_move = _find_completing_move(opponent_moves, empty_set)
    if blocking_move is not None:
        return blocking_move

    # 3. Opening move from preferred squares that are empty.
    if not own_moves:
        available_first = [sq for sq in preferred_first if sq in empty_set]
        if available_first:
            return random.choice(available_first)
        return random.choice(empty)

    # 4. Mid-game suggestion from CSV (falling back to the 8 Lo Shu winning triples).
    suggestion = csv_suggest_move(board, own_moves[-1], path=csv_path)
    if suggestion is not None and suggestion in empty_set:
        return suggestion

    # 5. Safe fallback to the first remaining empty square.
    return empty[0]


def minimax(
    board: Board,
    is_maximizing: bool,
    ai_mark: str,
    opponent_mark: str,
    depth: int = 0,
) -> int:
    """Compute the optimal score for ai_mark using the Minimax algorithm."""
    if is_win(board, ai_mark):
        return 10 - depth
    if is_win(board, opponent_mark):
        return depth - 10
    if is_draw(board):
        return 0

    if is_maximizing:
        best_score = -float("inf")
        for num in get_empty_squares(board):
            row, col = num_to_row_col(num)
            board[row][col] = ai_mark
            score = minimax(board, False, ai_mark, opponent_mark, depth + 1)
            board[row][col] = " "
            best_score = max(best_score, score)
        return int(best_score)

    best_score = float("inf")
    for num in get_empty_squares(board):
        row, col = num_to_row_col(num)
        board[row][col] = opponent_mark
        score = minimax(board, True, ai_mark, opponent_mark, depth + 1)
        board[row][col] = " "
        best_score = min(best_score, score)
    return int(best_score)


def make_best_move(board: Board, ai_mark: str) -> Optional[int]:
    """Select, play, and return the optimal square (1-9) for Minimax AI."""
    empty = get_empty_squares(board)
    if not empty:
        return None

    best_score = -float("inf")
    best_move: Optional[int] = None
    opponent_mark = "O" if ai_mark == "X" else "X"

    for num in empty:
        row, col = num_to_row_col(num)
        board[row][col] = ai_mark
        score = minimax(board, False, ai_mark, opponent_mark, depth=1)
        board[row][col] = " "

        if score > best_score:
            best_score = score
            best_move = num

    if best_move is not None and set_board(board, ai_mark, best_move):
        return best_move
    return None


def prompt_int(prompt: str, valid_choices: set[int]) -> int:
    """Prompt until the user enters an integer from valid_choices."""
    while True:
        raw = input(prompt).strip()
        try:
            value = int(raw)
        except ValueError:
            print("Invalid input. Please enter a number.")
            continue
        if value not in valid_choices:
            choices_str = ", ".join(str(c) for c in sorted(valid_choices))
            print(f"Please choose a valid number ({choices_str}).")
            continue
        return value


def play_battle(
    magic_goes_first: bool,
    csv_path: Path = CSV_PATH,
    verbose: bool = True,
) -> str:
    """Run one AI-vs-AI match with fresh local state.

    Returns 'Magic-Square Bot', 'Minimax AI', or 'Draw'.
    """
    board = empty_board()
    magic_moves: list[int] = []
    minimax_moves: list[int] = []

    magic_mark = "X" if magic_goes_first else "O"
    minimax_mark = "O" if magic_goes_first else "X"
    turn = "magic" if magic_goes_first else "minimax"

    if verbose:
        print_board(board)

    while True:
        if turn == "magic":
            if verbose:
                print("\nMagic-Square Bot turn...")
            if magic_goes_first:
                preferred = [5]
            else:
                preferred = [1, 3, 7, 9] if (minimax_moves and minimax_moves[0] == 5) else [5]

            move = compute_magic_square_move(
                board=board,
                own_moves=magic_moves,
                opponent_moves=minimax_moves,
                preferred_first=preferred,
                csv_path=csv_path,
            )
            if move is not None and set_board(board, magic_mark, move):
                magic_moves.append(move)

            if verbose:
                print_board(board)

            if is_win(board, magic_mark):
                if verbose:
                    print("\nMagic-Square Bot wins!")
                return "Magic-Square Bot"
            turn = "minimax"
        else:
            if verbose:
                print("\nMinimax AI turn...")
            move = make_best_move(board, minimax_mark)
            if move is not None:
                minimax_moves.append(move)

            if verbose:
                print_board(board)

            if is_win(board, minimax_mark):
                if verbose:
                    print("\nMinimax AI wins!")
                return "Minimax AI"
            turn = "magic"

        if is_draw(board):
            if verbose:
                print("\nDraw!")
            return "Draw"


def main() -> None:
    """Display the intro and run repeated AI-vs-AI battles."""
    type_effect("Hi! Welcome to the XO AI Battle!")
    time.sleep(1)
    type_effect(
        "Two strategies face off: Magic-Square Bot (CSV/Lo Shu) vs Minimax AI.\n"
        "Let's see who comes out on top!"
    )
    time.sleep(1)

    match_number = 0
    while True:
        match_number += 1
        if match_number >= 2:
            type_effect("\nWelcome back for another battle!")
            time.sleep(1)

        type_effect(
            "Who should make the first move?\n"
            " 1 : Magic-Square Bot\n"
            " 2 : Minimax AI"
        )
        choice = prompt_int("Enter choice (1 or 2): ", {1, 2})
        play_battle(magic_goes_first=(choice == 1))

        type_effect("\nWatch another battle?\n 1 : Yes\n 2 : No")
        again = prompt_int("Enter choice (1 or 2): ", {1, 2})
        if again != 1:
            type_effect("Thanks for watching! Bye!")
            break


if __name__ == "__main__":
    main()