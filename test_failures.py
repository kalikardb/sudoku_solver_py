from sudoku_solver import (
    InvalidPuzzleError,
    UnsolvablePuzzleError,
    sudokusolver,
)

# Valid 81-element base board (5 blanks)
BASE_BOARD = [
    5, 3, 4, 6, 7, 8, 9, 1, 2,
    6, 7, 2, 1, 9, 5, 3, 4, 8,
    1, 9, 8, 3, 4, 2, 5, 6, 7,
    8, 5, 9, 7, 6, 1, 4, 2, 3,
    4, 2, 6, 8, 5, 3, 7, 9, 1,
    7, 1, 3, 9, 2, 4, 8, 5, 6,
    9, 6, 1, 5, 3, 7, 2, 8, 4,
    2, 8, 7, 4, 1, 9, 6, 3, 5,
    3, 4, 5, 2, 8, 6, 1, 7, 0,
]

# No duplicate initial clues, but impossible to complete (conflicting 9s)
IMPOSSIBLE_BOARD = [
    1, 2, 3, 4, 5, 6, 7, 8, 0,
    0, 0, 0, 0, 9, 0, 0, 0, 0,
    0, 0, 9, 0, 0, 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0, 0, 0, 9,
    0, 0, 0, 0, 0, 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0, 0, 0, 0,
]


def expect_error(label: str, expected_error: type[BaseException], fn) -> None:
    """Run `fn()` and verify it raises `expected_error`."""
    try:
        fn()
    except expected_error:
        print(f"[PASS] {label} -> raised {expected_error.__name__}")
        return
    except BaseException as exc:
        raise AssertionError(
            f"[FAIL] {label} -> expected {expected_error.__name__}, "
            f"but got {type(exc).__name__}: {exc}"
        ) from exc

    raise AssertionError(
        f"[FAIL] {label} -> expected {expected_error.__name__}, but no exception was raised"
    )


def check_non_list_inputs(solver: sudokusolver) -> None:
    bad_types = [
        None,
        "not a puzzle",
        12345,
        tuple(BASE_BOARD),
        {i: v for i, v in enumerate(BASE_BOARD)},
    ]
    for bad in bad_types:
        expect_error(f"bruteforce non-list ({type(bad).__name__})", TypeError, lambda b=bad: solver.bruteforce_solver(b))
        expect_error(f"elimination non-list ({type(bad).__name__})", TypeError, lambda b=bad: solver.elimination_solver(b))


def check_wrong_lengths(solver: sudokusolver) -> None:
    for length in (0, 1, 80, 82, 100):
        board = [0] * length
        expect_error(f"bruteforce length={length}", InvalidPuzzleError, lambda b=board: solver.bruteforce_solver(b))
        expect_error(f"elimination length={length}", InvalidPuzzleError, lambda b=board: solver.elimination_solver(b))


def check_invalid_values(solver: sudokusolver) -> None:
    invalid_entries = [-1, 10, 99, "5", 5.0, None, True, False]
    for bad_val in invalid_entries:
        board = BASE_BOARD.copy()
        board[0] = bad_val
        expect_error(
            f"bruteforce bad element {bad_val!r}",
            InvalidPuzzleError,
            lambda b=board: solver.bruteforce_solver(b),
        )
        expect_error(
            f"elimination bad element {bad_val!r}",
            InvalidPuzzleError,
            lambda b=board: solver.elimination_solver(b),
        )


def check_unsolvable_boards(solver: sudokusolver) -> None:
    expect_error(
        "bruteforce unsolvable board",
        UnsolvablePuzzleError,
        lambda: solver.bruteforce_solver(IMPOSSIBLE_BOARD.copy()),
    )
    expect_error(
        "elimination unsolvable board",
        UnsolvablePuzzleError,
        lambda: solver.elimination_solver(IMPOSSIBLE_BOARD.copy()),
    )

    duplicate_row_board = BASE_BOARD.copy()
    duplicate_row_board[1] = 5
    expect_error(
        "bruteforce duplicate clue in row 0",
        UnsolvablePuzzleError,
        lambda: solver.bruteforce_solver(duplicate_row_board),
    )


def run_all_checks() -> None:
    solver = sudokusolver()
    checks = [
        check_non_list_inputs,
        check_wrong_lengths,
        check_invalid_values,
        check_unsolvable_boards,
    ]

    passed = 0
    for check in checks:
        check(solver)
        passed += 1

    print(f"\nAll {passed} failure check groups passed!")


if __name__ == "__main__":
    run_all_checks()