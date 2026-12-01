def print_cart_summary(items: dict[str, float], total_price: float) -> None:
    """Displays all seats currently in the cart with individual and total prices."""
    if not items:
        print("Cart is currently empty.")
        return

    print("--- Shopping Cart ---")
    for seat, price in items.items():
        print(f"  {seat}: ${price:.2f}")
    print(f"Total: ${total_price:.2f}")
    print("---------------------")


def print_checkout_summary(purchased: dict[str, float]) -> None:
    """Displays a receipt for completed seat purchases."""
    total = sum(purchased.values())
    print("\n=== Checkout Complete ===")
    for seat, price in purchased.items():
        print(f"  {seat}: ${price:.2f}")
    print(f"Total Paid: ${total:.2f}")
    print("=========================\n")