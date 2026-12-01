from pathlib import Path
from models.venue import Venue

class SeatRepository:
    """Manages reading and writing booked seats and prices to a text file."""

    def __init__(self, filepath: str = "data/booked_seats.txt") -> None:
        """Initializes the repository with a target file path."""
        self.filepath = Path(filepath)
        self.filepath.parent.mkdir(parents=True, exist_ok=True)
        if not self.filepath.exists():
            self.filepath.touch()

    def load_booked_seats(self) -> dict[str, float]:
        """
        Loads booked seats and their recorded prices from disk.
        Supports both 'SEAT,PRICE' format and legacy 'SEAT' lines.
        """
        booked: dict[str, float] = {}
        with self.filepath.open("r", encoding="utf-8") as file:
            for line in file:
                raw = line.strip()
                if not raw:
                    continue
                parts = raw.split(",")
                seat = Venue.normalize_seat(parts[0])
                if len(parts) > 1:
                    price = float(parts[1])
                else:
                    price = Venue.get_seat_price(seat)
                booked[seat] = price
        return booked

    def is_seat_sold(self, seat: str) -> bool:
        """Returns True if the given seat is already booked."""
        return Venue.normalize_seat(seat) in self.load_booked_seats()

    def save_booked_seats(self, seats: dict[str, float]) -> None:
        """Appends purchased seats and their prices to the storage file."""
        with self.filepath.open("a", encoding="utf-8") as file:
            for seat, price in seats.items():
                file.write(f"{Venue.normalize_seat(seat)},{price:.2f}\n")

    def clear_booked_seats(self) -> None:
        """Clears all booked seats from storage (used for refunds)."""
        self.filepath.write_text("", encoding="utf-8")