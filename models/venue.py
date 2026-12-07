class Venue:
    """Defines venue dimensions, seat validation, and pricing."""

    ROWS: str = "ABCDEFGHIJ"
    COLS: int = 24
    AISLE_COLS: tuple[int, ...] = (9, 17)  # Aisle divider is drawn before these columns
    # Seats on either side of each aisle divider (e.g., 8 and 9, 16 and 17)
    AISLE_SEAT_COLS: frozenset[int] = frozenset(
        col for divider in AISLE_COLS for col in (divider - 1, divider)
    )
    TOTAL_SEATS: int = len(ROWS) * COLS
    BASE_PRICE: float = 8.0
    FRONT_ROW_PREMIUM: float = 1.0
    BACK_ROW_DISCOUNT: float = 1.0
    AISLE_PREMIUM: float = 1.0

    @classmethod
    def normalize_seat(venue, seat: str) -> str:
        """Normalizes a seat identifier to uppercase without whitespace."""
        return seat.strip().upper()

    @classmethod
    def is_valid_seat(venue, seat: str) -> bool:
        """Checks whether a seat identifier exists in the venue layout."""
        seat = venue.normalize_seat(seat)
        if len(seat) < 2:
            return False
        row, col_str = seat[0], seat[1:]
        return row in venue.ROWS and col_str.isdigit() and 1 <= int(col_str) <= venue.COLS

    @classmethod
    def get_seat_price(venue, seat: str, base: float = BASE_PRICE) -> float:
        """Returns the price for a valid seat identifier.

        Pricing rules:
            - Front row (A): base + FRONT_ROW_PREMIUM
            - Back row (J): base - BACK_ROW_DISCOUNT
            - Aisle seats (next to an aisle divider): + AISLE_PREMIUM

        Args:
            seat: Seat label (e.g., "A1").
            base: Base ticket price.

        Raises:
            ValueError: If the seat identifier is invalid.
        """
        seat = venue.normalize_seat(seat)
        if not venue.is_valid_seat(seat):
            raise ValueError(f"Invalid seat '{seat}'. Rows must be A-J and columns 1-24.")

        row, col = seat[0], int(seat[1:])
        price = base
        if row == venue.ROWS[0]:
            price += venue.FRONT_ROW_PREMIUM
        elif row == venue.ROWS[-1]:
            price -= venue.BACK_ROW_DISCOUNT
        if col in venue.AISLE_SEAT_COLS:
            price += venue.AISLE_PREMIUM
        return price