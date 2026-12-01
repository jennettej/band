class Venue:
    """Defines venue dimensions, seat validation, and pricing."""

    ROWS: str = "ABCDEFGHIJ"
    COLS: int = 24
    AISLE_COLS: tuple[int, ...] = (8, 16)
    TOTAL_SEATS: int = len(ROWS) * COLS
    BASE_PRICE: float = 8.0

    @classmethod
    def normalize_seat(cls, seat: str) -> str:
        """Normalizes a seat identifier to uppercase without whitespace."""
        return seat.strip().upper()

    @classmethod
    def is_valid_seat(cls, seat: str) -> bool:
        """Checks whether a seat identifier exists in the venue layout."""
        seat = cls.normalize_seat(seat)
        if len(seat) < 2:
            return False
        row, col_str = seat[0], seat[1:]
        return row in cls.ROWS and col_str.isdigit() and 0 <= int(col_str) < cls.COLS

    @classmethod
    def get_seat_price(cls, seat: str, base: float = BASE_PRICE) -> float:
        """Returns the price for a valid seat identifier.

        Args:
            seat: Seat label (e.g., "A0").
            base: Base ticket price.

        Raises:
            ValueError: If the seat identifier is invalid.
        """
        seat = cls.normalize_seat(seat)
        if not cls.is_valid_seat(seat):
            raise ValueError(f"Invalid seat '{seat}'. Rows must be A-J and columns 0-23.")

        row = seat[0]
        if row == "A":
            return base + 1.0
        if row == "J":
            return base - 1.0
        return base