# Sudoku Solver (Python)

A Python Sudoku solver built around a stateless `sudokusolver` class and an internal `_sudokupuzzle` board helper that represents the 9×9 grid as a flat 81-element 1D list (`0` for empty cells, `1–9` for digits). It supports iterative brute-force backtracking (`bruteforce_solver()`) and single-candidate elimination (`elimination_solver()`), returning a `sudokuresult` dataclass containing the solved board and run statistics while raising explicit exceptions on invalid or unsolvable puzzles.

## How It Works

- **1D Grid Representation (`0–80`):** Stores the 9×9 board in a single 81-element list and maps indices to rows (`index // 9`), columns (`index % 9`), and 3×3 blocks (`((row // 3) * 3) + (col // 3)`).
- **Internal Board & Validation (`_sudokupuzzle`):** Validates that inputs are 81-element `list`s of `int`s in `0–9` (`TypeError` for non-lists, `InvalidPuzzleError` for bad lengths/values), checks that initial non-zero clues do not conflict (`UnsolvablePuzzleError`), and copies the board so caller lists aren't mutated unexpectedly.
- **Iterative Backtracking (`bruteforce_solver(puzzle)`):** Tries candidate values `1–9` in blank cells, checks row, column, and 3×3 block validity, regresses when no valid candidate remains, and raises `UnsolvablePuzzleError` if search exhausts possibilities.
- **Single-Candidate Elimination (`elimination_solver(puzzle, verbose_mode=False)`):** Repeatedly scans the board for empty cells with a single valid candidate digit, optionally logging iteration progress, and raises `UnsolvablePuzzleError` if a full pass makes no progress.
- **Run Statistics (`sudokuresult`):** Each solver returns a `sudokuresult(puzzle, stats)` object with `puzzle` (`list[int]`) and `stats` (`totaltimems`, `totalguesses`, `spacestofill`, `totalregressions`, and `totaltries`).

## Usage

```python
from sudoku_solver import (
    InvalidPuzzleError,
    UnsolvablePuzzleError,
    sudokusolver,
)

puzzle = [
    5, 0, 8, 0, 0, 0, 0, 6, 0,
    0, 4, 2, 0, 0, 8, 0, 0, 3,
    6, 0, 3, 0, 4, 9, 0, 0, 7,
    8, 0, 9, 0, 3, 0, 0, 0, 0,
    3, 7, 0, 2, 0, 1, 0, 4, 8,
    0, 0, 0, 0, 8, 0, 3, 0, 2,
    2, 0, 0, 1, 5, 0, 4, 0, 9,
    1, 0, 0, 4, 0, 0, 2, 5, 0,
    0, 5, 0, 0, 0, 0, 7, 0, 1,
]

solver = sudokusolver()
solver.print_puzzle(puzzle)

try:
    result = solver.bruteforce_solver(puzzle)
    print("\nSolved:")
    solver.print_puzzle(result.puzzle)
    print("\nStats:", result.stats)
except InvalidPuzzleError as exc:
    print(f"\nInvalid puzzle: {exc}")
except UnsolvablePuzzleError as exc:
    print(f"\nUnsolvable: {exc}")