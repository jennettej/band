from data.seat_repo import SeatRepository
from models.venue import Venue

class Sales:
    """Calculates sales metrics and processes refunds via a SeatRepository."""

    def __init__(
        self,
        repository: SeatRepository,
        total_seats: int = Venue.TOTAL_SEATS,
    ) -> None:
        """Initializes the sales tracker with injected storage and capacity."""
        self.repository = repository
        self.total_seats = total_seats

    def get_total_seats_sold(self) -> int:
        """Returns the total number of sold seats."""
        return len(self.repository.load_booked_seats())

    def get_fill_percentage(self) -> float:
        """Returns venue occupancy as a percentage rounded to two decimals."""
        if self.total_seats <= 0:
            return 0.0
        return round((self.get_total_seats_sold() / self.total_seats) * 100, 2)

    def get_total_revenue(self) -> float:
        """Returns total revenue across all sold seats."""
        return sum(self.repository.load_booked_seats().values())

    def refund_all(self) -> tuple[int, float]:
        """Refunds all sold seats and clears storage.

        Returns:
            A tuple of (seats_refunded, total_amount_refunded).
        """
        booked = self.repository.load_booked_seats()
        count = len(booked)
        revenue = sum(booked.values())
        self.repository.clear_booked_seats()
        return count, revenue