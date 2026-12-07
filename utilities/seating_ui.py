from collections.abc import Collection
from models.venue import Venue


def print_seating_chart(
    unavailable_seats: Collection[str],
    selected_seats: Collection[str],
) -> None:
    """Prints the seating chart with color-coded booked and selected seats."""
    stage="STAGE"
    blank = ""
    print(f"|{blank:^101}|")
    print(f"|{stage:^101}|")
    print("L"+101*"_"+"⅃")
    print()
    print()
    print("STAGE".center(103, "="), "\n\n\n")
    for row in Venue.ROWS:
        for col in range(1, Venue.COLS + 1):
            if col in Venue.AISLE_COLS:
                print(" | ", end=" ")

            seat = f"{row}{col}"
            if seat in unavailable_seats:
                print("\033[33mXXX\033[0m", end=" ")
            elif seat in selected_seats:
                print("\033[32mOOO\033[0m", end=" ")
            else:
                print(f"{seat:<3}", end=" ")
        print()
    print()