import csv
import random
import time
from pathlib import Path
from typing import Optional

from colorama import Fore, Style, init

init(autoreset=False)

CSV_PATH = Path(__file__).with_name("my_data (2).csv")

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
COORD_TO_MAGIC: dict[tuple[int, int], int] = {
    (0, 0): 8,
    (0, 1): 3,
    (0, 2): 4,
    (1, 0): 1,
    (1, 1): 5,
    (1, 2): 9,
    (2, 0): 6,
    (2, 1): 7,
    (2, 2): 2,
}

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
    """Return the magic number needed to reach a sum of 15 with a and b."""
    return 15 - (a + b)


def print_slow(text: str, delay: float = 0.05) -> None:
    """Print text character by character with a typing effect."""
    for char in text:
        print(char, end="", flush=True)
        time.sleep(delay)
    print()


def empty_board() -> Board:
    """Create and return an empty 3x3 board."""
    return [[" " for _ in range(3)] for _ in range(3)]


def print_board(board: Board) -> None:
    """Render the colored game board next to a numbered 1-9 guide."""
    blue = Fore.CYAN
    reset = Style.RESET_ALL
    x_color = Fore.LIGHTGREEN_EX
    o_color = Fore.LIGHTRED_EX

    for i in range(3):
        cells = []
        for j in range(3):
            mark = board[i][j]
            color = x_color if mark == "X" else o_color if mark == "O" else ""
            cells.append(f"{color}{mark}{reset}")

        line1 = f" {cells[0]}{blue} | {reset}{cells[1]}{blue} | {reset}{cells[2]}"
        line2 = (
            f" {3 * i + 1}{blue}  | {reset}"
            f"{3 * i + 2}{blue} | {reset}"
            f"{3 * i + 3}"
        )
        print(f"{line1}     {line2}")
        if i < 2:
            print(f"{blue}---+---+---{reset}     {blue}---+---+---{reset}")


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
    free: list[int] = []
    for i in range(1, 10):
        row, col = num_to_row_col(i)
        if board[row][col] == " ":
            free.append(i)
    return free


def prompt_int(prompt: str, valid_choices: set[int]) -> int:
    """Prompt until the user enters a valid integer from valid_choices."""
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


def prompt_choice(prompt: str, valid_choices: set[str]) -> str:
    """Prompt until the user enters one of the valid string choices (case-insensitive)."""
    normalized = {c.upper() for c in valid_choices}
    while True:
        value = input(prompt).strip().upper()
        if value in normalized:
            return value
        print(f"Invalid choice. Please enter one of: {', '.join(sorted(normalized))}.")


def get_move(board: Board, mark: str, moves_user: Optional[list[int]] = None) -> Optional[int]:
    """Prompt the user for a valid empty square (1-9) and place mark."""
    if not get_empty_squares(board):
        return None

    valid_squares = set(range(1, 10))
    while True:
        move = prompt_int("Enter a square (1-9): ", valid_squares)
        if set_board(board, mark, move):
            if moves_user is not None:
                moves_user.append(move)
            return move
        print(f"Square {move} is already occupied. Choose another one.")


def is_win(board: Board, mark: str) -> bool:
    """Return True if mark occupies any row, column, or diagonal."""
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
    """Check whether two magic-square numbers are collinear and can reach 15."""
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


def aligned_empty_squares(board: Board, coord: tuple[int, int]) -> list[int]:
    """Return empty board squares (1-9) sharing a row, column, or diagonal with coord."""
    empty = set(get_empty_squares(board))
    aligned: list[int] = []
    num = 1
    for i in range(3):
        for j in range(3):
            same_row = i == coord[0]
            same_col = j == coord[1]
            on_main_diag = coord[0] == coord[1] and i == j
            on_anti_diag = coord[0] + coord[1] == 2 and i + j == 2
            if (same_row or same_col or on_main_diag or on_anti_diag) and num in empty:
                aligned.append(num)
            num += 1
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
    last_coord: tuple[int, int],
    path: Path = CSV_PATH,
) -> Optional[int]:
    """Suggest an empty aligned square using CSV triples, then built-in magic triples."""
    aligned = aligned_empty_squares(board, last_coord)
    if not aligned:
        return None
    aligned_set = set(aligned)
    last_board_num = MAGIC_TO_BOARD[COORD_TO_MAGIC[last_coord]]

    triple_sources = [load_magic_triples(path)]
    if triple_sources[0] != MAGIC_WINNING_TRIPLES:
        triple_sources.append(MAGIC_WINNING_TRIPLES)

    for triples in triple_sources:
        for triple in triples:
            board_nums = [MAGIC_TO_BOARD[m] for m in triple]
            if last_board_num in board_nums:
                for candidate in board_nums:
                    if candidate in aligned_set:
                        return candidate

    return aligned[0]


def _find_completing_move(moves: list[int], empty_set: set[int]) -> Optional[int]:
    """Return a board square (1-9) that completes a winning line from moves, if any."""
    magic_moves = [BOARD_TO_MAGIC[m] for m in moves]
    for i in range(len(magic_moves)):
        for j in range(i + 1, len(magic_moves)):
            a, b = magic_moves[i], magic_moves[j]
            if is_winning_pair(a, b):
                target = MAGIC_TO_BOARD[third_magic_number(a, b)]
                if target in empty_set:
                    return target
    return None


def compute_bot_move(
    board: Board,
    moves_computer: list[int],
    moves_user: list[int],
    preferred_first: list[int],
    csv_path: Path = CSV_PATH,
) -> Optional[int]:
    """Choose the next square (1-9) for the magic-square/CSV bot without ever crashing."""
    empty = get_empty_squares(board)
    if not empty:
        return None
    empty_set = set(empty)

    # 1. Take an immediate winning move if available.
    winning_move = _find_completing_move(moves_computer, empty_set)
    if winning_move is not None:
        return winning_move

    # 2. Block the opponent's immediate winning move.
    blocking_move = _find_completing_move(moves_user, empty_set)
    if blocking_move is not None:
        return blocking_move

    # 3. Opening move: choose from preferred squares that are actually empty.
    if not moves_computer:
        available_first = [sq for sq in preferred_first if sq in empty_set]
        if available_first:
            return random.choice(available_first)
        return random.choice(empty)

    # 4. Mid-game heuristic using CSV (with built-in Lo Shu winning-triple fallback).
    last_coord = num_to_row_col(moves_computer[-1])
    suggestion = csv_suggest_move(board, last_coord, path=csv_path)
    if suggestion is not None and suggestion in empty_set:
        return suggestion

    # 5. Final safe fallback: pick any remaining empty square.
    return empty[0]


def play_xo(name1: str, name2: str, mark1: str, mark2: str) -> None:
    """Run a local 2-player game with isolated per-game state."""
    board = empty_board()
    print_board(board)

    while True:
        print_slow(f"Getting {name1}'s move...")
        get_move(board, mark1)
        print()
        print_board(board)

        if is_win(board, mark1):
            print_slow(f"{name1} wins!")
            break
        if is_draw(board):
            print_slow("It's a draw!")
            break

        print_slow(f"Getting {name2}'s move...")
        get_move(board, mark2)
        print()
        print_board(board)

        if is_win(board, mark2):
            print_slow(f"{name2} wins!")
            break
        if is_draw(board):
            print_slow("It's a draw!")
            break


def play_vs_bot(user_goes_first: bool, csv_path: Path = CSV_PATH) -> None:
    """Run a Player vs magic-square/CSV bot game with fresh local state."""
    board = empty_board()
    moves_computer: list[int] = []
    moves_user: list[int] = []

    mark_user = "O" if user_goes_first else "O"
    mark_bot = "X"
    user_is_turn = user_goes_first

    print_board(board)

    while True:
        if user_is_turn:
            print_slow("Enter your move...")
            get_move(board, mark_user, moves_user=moves_user)
            print()
            print_board(board)

            if is_win(board, mark_user):
                print_slow("User wins!")
                break
        else:
            print_slow("Getting computer move...")
            if user_goes_first:
                # Prefer center (5) if free, otherwise take a corner.
                preferred = [1, 3, 7, 9] if (moves_user and moves_user[0] == 5) else [5]
            else:
                preferred = [1, 3, 7, 9]

            bot_move = compute_bot_move(
                board=board,
                moves_computer=moves_computer,
                moves_user=moves_user,
                preferred_first=preferred,
                csv_path=csv_path,
            )
            if bot_move is not None and set_board(board, mark_bot, bot_move):
                moves_computer.append(bot_move)
            print_board(board)

            if is_win(board, mark_bot):
                print_slow("Computer wins!")
                break

        if is_draw(board):
            print_slow("It's a draw!")
            break

        user_is_turn = not user_is_turn


def run_game_menu() -> bool:
    """Show the game mode menu and play one match. Return False to quit."""
    print_slow("Ready to crush some XOs?")
    play_choice = prompt_choice("Y : yes\nN : no\n> ", {"Y", "N"})
    if play_choice != "Y":
        print_slow("Yo! Don't be chicken — come back when you're ready!")
        return False

    print_slow("Quick question dude: You lonely or got a buddy to destroy?")
    mode = prompt_choice("S : solo\nB : Got a buddy\n> ", {"S", "B"})

    if mode == "S":
        print_slow("No worries, my lonely legend — I'll be your rival!")
        order = prompt_choice("F : I'll go first\nU : You go first\n> ", {"F", "U"})
        play_vs_bot(user_goes_first=(order == "F"))
    else:
        name1 = input("What should we call you, champion_1? ").strip() or "Player 1"
        mark1 = input("Pick your warrior's mark (one character): ").strip()[:1] or "X"
        name2 = input("What should we call you, champion_2? ").strip() or "Player 2"
        mark2 = input("Pick your warrior's mark (one character): ").strip()[:1] or "O"
        if mark1 == mark2:
            mark2 = "O" if mark1 != "O" else "X"
            print(f"Both players picked the same mark; {name2} will use '{mark2}'.")
        play_xo(name1, name2, mark1, mark2)

    return True


def main() -> None:
    """Entry point for the Tic-Tac-Toe game."""
    print_slow("Welcome to my game, dude!")

    while True:
        if not run_game_menu():
            print_slow("Game over... for now! Go touch grass, then come back for revenge.")
            break

        again = prompt_choice("\nDo you want to play again?\nY : yes\nN : no\n> ", {"Y", "N"})
        if again != "Y":
            print_slow("Game over... for now! Go touch grass, then come back for revenge.")
            break


if __name__ == "__main__":
    main()