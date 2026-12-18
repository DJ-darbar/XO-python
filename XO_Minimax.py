import time
from typing import Optional

ULTRA_RED = "\033[38;2;255;30;30m"
SKY_BLUE = "\033[38;2;135;206;235m"
PISTACHIO = "\033[38;2;190;245;116m"
ROYAL_GREEN = "\033[38;2;0;100;0m"
RESET = "\033[0m"

COLORED_X = f"{ULTRA_RED}X{RESET}"
COLORED_O = f"{SKY_BLUE}O{RESET}"

Board = list[list[str]]
Coord = tuple[int, int]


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
    """Render the game board alongside a numbered 1-9 reference guide."""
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


def num_to_row_col(num: int) -> Coord:
    """Convert a square number (1-9) to zero-based (row, col) coordinates."""
    if not 1 <= num <= 9:
        raise ValueError(f"Square number must be between 1 and 9, got {num}.")
    return (num - 1) // 3, (num - 1) % 3


def prompt_int(prompt: str, valid_choices: set[int]) -> int:
    """Prompt until the user enters an integer in valid_choices."""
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


def get_empty_squares(board: Board) -> list[Coord]:
    """Return a list of (row, col) coordinates for all empty squares."""
    return [(i, j) for i in range(3) for j in range(3) if board[i][j] == " "]


def set_board(board: Board, mark: str, row_col: Coord) -> bool:
    """Place mark at row_col if the square is empty. Return True on success."""
    row, col = row_col
    if not (0 <= row < 3 and 0 <= col < 3):
        return False
    if board[row][col] == " ":
        board[row][col] = mark
        return True
    return False


def get_move(board: Board, mark: str) -> Optional[Coord]:
    """Prompt the current player for a valid empty square (1-9) and place mark."""
    if not get_empty_squares(board):
        return None

    valid_squares = set(range(1, 10))
    while True:
        move_num = prompt_int("Enter a square (1-9): ", valid_squares)
        coords = num_to_row_col(move_num)
        if set_board(board, mark, coords):
            return coords
        print(f"Square {move_num} is already occupied. Choose another one.")


def is_win(board: Board, mark: str) -> bool:
    """Check whether the given mark has three in a row (pure Python)."""
    for row in board:
        if all(cell == mark for cell in row):
            return True

    for col in range(3):
        if all(board[row][col] == mark for row in range(3)):
            return True

    if all(board[i][i] == mark for i in range(3)):
        return True

    if all(board[i][2 - i] == mark for i in range(3)):
        return True

    return False


def is_draw(board: Board) -> bool:
    """Return True if the board is full and neither player has won."""
    return not get_empty_squares(board) and not (is_win(board, "X") or is_win(board, "O"))


def minimax(
    board: Board,
    is_maximizing: bool,
    ai_mark: str,
    human_mark: str,
    depth: int = 0,
) -> int:
    """Compute the optimal board score using the Minimax algorithm."""
    if is_win(board, ai_mark):
        return 10 - depth
    if is_win(board, human_mark):
        return depth - 10
    if is_draw(board):
        return 0

    if is_maximizing:
        best_score = -float("inf")
        for i, j in get_empty_squares(board):
            board[i][j] = ai_mark
            score = minimax(board, False, ai_mark, human_mark, depth + 1)
            board[i][j] = " "
            best_score = max(best_score, score)
        return int(best_score)

    best_score = float("inf")
    for i, j in get_empty_squares(board):
        board[i][j] = human_mark
        score = minimax(board, True, ai_mark, human_mark, depth + 1)
        board[i][j] = " "
        best_score = min(best_score, score)
    return int(best_score)


def make_best_move(board: Board, ai_mark: str) -> Optional[Coord]:
    """Select and play the optimal move for the AI using Minimax."""
    best_score = -float("inf")
    best_move: Optional[Coord] = None
    human_mark = "O" if ai_mark == "X" else "X"

    for i, j in get_empty_squares(board):
        board[i][j] = ai_mark
        score = minimax(board, False, ai_mark, human_mark, depth=1)
        board[i][j] = " "

        if score > best_score:
            best_score = score
            best_move = (i, j)

    if best_move is not None:
        set_board(board, ai_mark, best_move)
    return best_move


def play_xo() -> None:
    """Run a local 2-player game."""
    board = empty_board()
    print_board(board)
    current_mark = "X"

    while True:
        print(f"\nPlayer '{current_mark}' turn:")
        get_move(board, current_mark)
        print_board(board)

        if is_win(board, current_mark):
            print(f"\nPlayer '{current_mark}' wins!")
            break

        if is_draw(board):
            print("\nTie!")
            break

        current_mark = "O" if current_mark == "X" else "X"


def play_vs_ai() -> None:
    """Run a Player vs Minimax AI game."""
    type_effect("Who should make the first move?\n 1 : Me\n 2 : Computer")
    first_player = prompt_int("Enter choice (1 or 2): ", {1, 2})

    board = empty_board()
    print_board(board)

    human_mark = "X" if first_player == 1 else "O"
    ai_mark = "O" if first_player == 1 else "X"
    current_mark = "X"

    while True:
        if current_mark == human_mark:
            print("\nYour turn:")
            get_move(board, human_mark)
            print_board(board)

            if is_win(board, human_mark):
                print("\nYou win!")
                break
        else:
            print("\nComputer's turn...")
            make_best_move(board, ai_mark)
            print_board(board)

            if is_win(board, ai_mark):
                print("\nComputer wins!")
                break

        if is_draw(board):
            print("\nTie!")
            break

        current_mark = "O" if current_mark == "X" else "X"


def main() -> None:
    """Display the welcome banner and run the main game menu loop."""
    type_effect("Hi! Welcome to the XO Game!")
    time.sleep(1)
    type_effect(
        "This game has been designed by Barbod.\n"
        "The aim is to bring you joy and a good challenge."
    )
    time.sleep(1)

    games_played = 0
    while True:
        games_played += 1
        if games_played >= 2:
            type_effect("Welcome back!")
            time.sleep(1)

        type_effect("But before we begin...")
        time.sleep(1)
        type_effect("Are you alone?\n 1 : Yes :(\n 2 : No :)")
        mode = prompt_int("Enter choice (1 or 2): ", {1, 2})

        if mode == 1:
            type_effect(
                "Ahh poor guy! No problem — that's why we are here.\n"
                "We've brought you a clever, tricky little computer.\n"
                "Stay sharp... it loves to mess with your mind!"
            )
            time.sleep(1)
            play_vs_ai()
        else:
            type_effect("Big challenge between two players begins!\nGood luck to both.")
            play_xo()

        type_effect("\nWanna play again?\n 1 : Yes\n 2 : No")
        again = prompt_int("Enter choice (1 or 2): ", {1, 2})
        if again != 1:
            type_effect("Thanks for playing! Bye!")
            break


if __name__ == "__main__":
    main()