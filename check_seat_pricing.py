Base_Price = 8 # Variable so the base price can easily be adjusted if necessary
Seats_Per_Row = 24 #Variable so seat can be easily adjusted
Aisle_Seats = {8,9,16,17} #Variable that accounts for seats on the aisle
def check_seat_pricing(seat, base = None):
    """Returns the price of a seat."""
    if base is None:
        base = Base_Price #If the base price isn't changed it returns the default
    seat = seat.strip().upper() #Isolates the seat letter and number
    row = seat[:1] #Variable for just the row letter
    number_text = seat[1:] #Variable for the seat number
    if not ("A" <= row <= "J"):
        raise ValueError("Invalid row. Must be between A and J.") #Makes sure the row is between a and j.
    if not number_text.isdigit():
        raise ValueError("Invalid seat. Must be a number between 1 and 24.") #Makes sure the number is between 1 and 24.
    number = int(number_text)
    if not (1 <= number <= Seats_Per_Row):
        raise ValueError("Invalid seat number. Must be between 1 and 24.") #Makes sure the seat exists in the row
    price = base
    if row == "A":
        price += 1  # Adds one to the base price for seats in the front row
    elif row == "J":
        price -= 1  # Subtracts one from the base price for seats in the back row
    if number in Aisle_Seats:
        price += 1 #Adds one if the seat number is in the aisle seats variable
    return price