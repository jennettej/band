from models.venue import Venue

class Cart:
    """Manages selected seats and calculates cart totals without I/O."""

    def __init__(self) -> None:
        """Initializes an empty shopping cart."""
        self._items: dict[str, float] = {}

    @property
    def items(self) -> dict[str, float]:
        """Returns a copy of seats and prices currently in the cart."""
        return dict(self._items)

    @property
    def total_price(self) -> float:
        """Returns the sum of all seat prices in the cart."""
        return sum(self._items.values())

    def in_cart(self, seat: str) -> bool:
        """Returns True if the seat is currently in the cart."""
        return Venue.normalize_seat(seat) in self._items

    def add_item(self, seat: str, price: float) -> None:
        """Adds a seat and its price to the cart.

        Raises:
            ValueError: If the seat is already in the cart.
        """
        seat = Venue.normalize_seat(seat)
        if seat in self._items:
            raise ValueError(f"Seat {seat} is already in the cart.")
        self._items[seat] = price

    def remove_item(self, seat: str) -> float:
        """Removes a seat from the cart and returns its price.

        Raises:
            KeyError: If the seat is not in the cart.
        """
        seat = Venue.normalize_seat(seat)
        if seat not in self._items:
            raise KeyError(f"Seat {seat} is not in the cart.")
        return self._items.pop(seat)

    def clear(self) -> None:
        """Removes all items from the cart."""
        self._items.clear()

    def checkout(self) -> dict[str, float]:
        """Returns all items for purchase and clears the cart.

        Raises:
            ValueError: If the cart is empty.
        """
        if not self._items:
            raise ValueError("Cannot checkout an empty cart.")
        purchased = dict(self._items)
        self.clear()
        return purchased