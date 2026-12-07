from models.sales import Sales
from getpass import getpass

MANAGER_PASSWORD: str = "password123"

def authenticate_manager() -> bool:
    while True:
        """Prompts for the manager password and returns True if valid."""
        entered = getpass("Enter manager password: ").strip()
        if entered == MANAGER_PASSWORD:
            return True
        retry = input("Access denied: incorrect password. Press enter to try again. Type 'exit' to return: ").strip().lower()
        if retry == "exit":
            return False


def run_manager_view(sales: Sales) -> None:
    """Runs the interactive manager dashboard for occupancy, revenue, and refunds."""
    if not authenticate_manager():
        return

    while True:
        print("\n=== Manager Dashboard ===")
        print(f"Venue Occupancy : {sales.get_fill_percentage():.2f}%")
        print(f"Seats Sold      : {sales.get_total_seats_sold()} / {sales.total_seats}")
        print(f"Total Revenue   : ${sales.get_total_revenue():.2f}")
        print("=========================")

        choice = input("Enter 'refund' to refund all seats, or 'back' to return: ").strip().lower()
        if choice == "refund":
            confirm = input("Confirm refunding ALL sold seats? (y/n): ").strip().lower()
            if confirm == "y":
                count, amount = sales.refund_all()
                print(f"Refunded {count} seat(s) totaling ${amount:.2f}.")
        elif choice == "back":
            break
        else:
            print("Invalid option.")