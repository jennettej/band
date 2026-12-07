from models.cart import Cart
from models.sales import Sales
from models.venue import Venue
from data.seat_repo import SeatRepository
from utilities.cart_ui import print_cart_summary, print_checkout_summary
from utilities.manager_ui import run_manager_view
from utilities.seating_ui import print_seating_chart


def main() -> None:
    """Runs the main ticketing interaction loop."""
    repository = SeatRepository("data/booked_seats.txt")
    cart = Cart()
    sales = Sales(repository, Venue.TOTAL_SEATS)

    booked_seats = repository.load_booked_seats()
    print_seating_chart(booked_seats, cart.items)

    while True:
        if cart.items:
            print_cart_summary(cart.items, cart.total_price)

        action = input(
            "Enter 'add', 'remove', 'clear', 'checkout', 'manager', or 'quit': "
        ).strip().lower()

        if action == "add":
            seat = Venue.normalize_seat(input("Enter seat to add (e.g., A1): "))
            try:
                price = Venue.get_seat_price(seat)
                if repository.is_seat_sold(seat):
                    print(f"Error: Seat {seat} is already sold.")
                    continue

                cart.add_item(seat, price)
                print(f"Seat {seat} added (${price:.2f}). Running total: ${cart.total_price:.2f}")
            except ValueError as err:
                print(f"Error: {err}")

            print_seating_chart(booked_seats, cart.items)

        elif action == "remove":
            seat = Venue.normalize_seat(input("Enter seat to remove (e.g., A0): "))
            try:
                cart.remove_item(seat)
                print(f"Removed seat {seat}.")
            except KeyError as err:
                print(f"Error: {err}")

            print_seating_chart(booked_seats, cart.items)

        elif action == "clear":
            cart.clear()
            print("All selected seats have been cleared.")
            print_seating_chart(booked_seats, cart.items)

        elif action == "checkout":
            try:
                purchased = cart.checkout()
                repository.save_booked_seats(purchased)
                booked_seats = repository.load_booked_seats()
                print_checkout_summary(purchased)
            except ValueError as err:
                print(f"Error: {err}")

            print_seating_chart(booked_seats, cart.items)

        elif action == "manager":
            run_manager_view(sales)
            booked_seats = repository.load_booked_seats()
            print_seating_chart(booked_seats, cart.items)

        elif action == "quit":
            break
        else:
            print("Invalid action. Please try again.")


if __name__ == "__main__":
    main()