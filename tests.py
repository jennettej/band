import os
import sys
import traceback

# make the project root importable when running from the tests folder or the root
TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(TESTS_DIR))

from models.venue import Venue
from models.cart import Cart
from models.sales import Sales
from data.seat_repo import SeatRepository

# check_seat_pricing.py lives on another branch until it's merged. Try the likely
# locations; if it isn't found, its tests print SKIPPED instead of crashing
check_seat_pricing = None
for _location in ("check_seat_pricing", "models.check_seat_pricing", "utilities.check_seat_pricing"):
    try:
        check_seat_pricing = __import__(_location, fromlist=["check_seat_pricing"]).check_seat_pricing
        break
    except ImportError:
        pass

# tests are written against the customer spec (Change Request: 24 seats per row,
# numbered 1-24, aisles between 8|9 and 16|17, aisle seats +$1)
#
# aisle and row adjustments stack additively
#   A8 (front row + aisle) = 8 + 1 + 1 = $10
#   J9 (back row + aisle)  = 8 - 1 + 1 = $8

passed = 0
failed = 0


def _test(expected, actual, call):
    global passed, failed
    try:
        assert actual == expected, f'{call} should return {expected}. Your code: {actual}'
        print(f'✓ passed: {call} → {expected}')
        passed += 1
    except AssertionError as ae:
        print(f'✗ failed: {ae}')
        failed += 1


def _test_raises(exception, func, call):
    global passed, failed
    try:
        result = func()
        print(f'✗ failed: {call} should raise {exception.__name__}. Your code returned: {result}')
        failed += 1
    except exception:
        print(f'✓ passed: {call} → raises {exception.__name__}')
        passed += 1
    except Exception as e:
        print(f'✗ failed: {call} should raise {exception.__name__}. Your code raised {type(e).__name__}: {e}')
        failed += 1


# runs a call and returns the exception as text instead of crashing,
# so one bad input doesn't stop the rest of a test
def _safe(func, *args):
    try:
        return func(*args)
    except Exception as e:
        return f'<raised {type(e).__name__}: {e}>'


class TestGallery:

    TEST_FILE = os.path.join(TESTS_DIR, "testing_booked_seats.txt")
    MISSING_FILE = os.path.join(TESTS_DIR, "missing.txt")

    def __init__(self, module_name):
        self.module = module_name

    # helper function to write data into a file and clear it afterwards
    def _load_with_contents(self, contents):
        try:
            self._write(contents)
            return SeatRepository(self.TEST_FILE).load_booked_seats()
        finally:
            self._clear()

    def _write(self, contents):
        with open(self.TEST_FILE, "w") as file:
            file.write(contents)

    def _clear(self):
        open(self.TEST_FILE, "w").close()

    def _header(self):
        print('-' * 5, sys._getframe(1).f_code.co_name, '-' * 5)


    # seat_repo.py testing

    def test_01_repo_file_not_existing(self):
        self._header()
        try:
            if os.path.exists(self.MISSING_FILE):
                os.remove(self.MISSING_FILE)

            _test(expected={},
                actual=SeatRepository(self.MISSING_FILE).load_booked_seats(),
                call="load_booked_seats() on 'missing.txt'")

            _test(expected=True,
                actual=os.path.exists(self.MISSING_FILE),
                call="SeatRepository('missing.txt') creates the file")

        except Exception as e:
            print(f"✗ FAILED. calling load_booked_seats() raised an exception. {type(e).__name__}: {e}")
            print(traceback.format_exc())
        finally:
            if os.path.exists(self.MISSING_FILE):
                os.remove(self.MISSING_FILE)

    def test_02_repo_blank_spaces(self):
        self._header()
        try:
            _test(expected={'A5': 9.0, 'C7': 8.0},
                actual=self._load_with_contents("A5\n\nC7"),
                call="load_booked_seats() with 'A5\\n\\nC7'")

            _test(expected={'A5': 9.0, 'C7': 8.0},
                actual=self._load_with_contents("\nA5\n\nC7"),
                call="load_booked_seats() with '\\nA5\\n\\nC7'")

            _test(expected={'A5': 9.0, 'C7': 8.0},
                actual=self._load_with_contents("A5\n\nC7\n"),
                call="load_booked_seats() with 'A5\\n\\nC7\\n'")

            _test(expected={'A5': 9.0, 'C7': 8.0},
                actual=self._load_with_contents("  A5  \n\tC7\t"),
                call="load_booked_seats() with '  A5  \\n\\tC7\\t'")

        except Exception as e:
            print(f"✗ FAILED. calling load_booked_seats() raised an exception. {type(e).__name__}: {e}")
            print(traceback.format_exc())

    def test_03_repo_lowercase(self):
        self._header()
        try:
            _test(expected={'A5': 9.0, 'C6': 8.0},
                actual=self._load_with_contents("a5\nc6"),
                call="load_booked_seats() with 'a5\\nc6'")

            # B8 is an aisle seat: base + 1
            _test(expected={'B8': 9.0, 'D4': 8.0},
                actual=self._load_with_contents("B8\nd4"),
                call="load_booked_seats() with 'B8\\nd4'")

            _test(expected={'G7': 8.0, 'A1': 9.0},
                actual=self._load_with_contents("g7\nA1"),
                call="load_booked_seats() with 'g7\\nA1'")

        except Exception as e:
            print(f"✗ FAILED. calling load_booked_seats() raised an exception. {type(e).__name__}: {e}")
            print(traceback.format_exc())

    def test_04_repo_price_format(self):
        self._header()
        try:
            _test(expected={'A5': 9.0, 'C7': 8.0},
                actual=self._load_with_contents("A5,9.00\nC7,8.00"),
                call="load_booked_seats() with 'A5,9.00\\nC7,8.00'")

            # a stored price is what the customer paid, so it wins over the current price
            _test(expected={'C7': 12.5},
                actual=self._load_with_contents("C7,12.50"),
                call="load_booked_seats() with 'C7,12.50'")

            _test(expected={'A5': 9.0},
                actual=self._load_with_contents(" a5 , 9.00 "),
                call="load_booked_seats() with ' a5 , 9.00 '")

            # Mixed legacy and price lines in one file
            _test(expected={'A5': 9.0, 'C7': 8.0},
                actual=self._load_with_contents("A5\nC7,8.00"),
                call="load_booked_seats() with 'A5\\nC7,8.00'")

        except Exception as e:
            print(f"✗ FAILED. calling load_booked_seats() raised an exception. {type(e).__name__}: {e}")
            print(traceback.format_exc())

    def test_05_repo_is_seat_sold(self):
        self._header()
        try:
            self._write("A5\nC7")
            repo = SeatRepository(self.TEST_FILE)

            _test(expected=True, actual=_safe(repo.is_seat_sold, 'A5'), call="is_seat_sold('A5')")
            _test(expected=True, actual=_safe(repo.is_seat_sold, 'a5'), call="is_seat_sold('a5')")
            _test(expected=True, actual=_safe(repo.is_seat_sold, ' C7 '), call="is_seat_sold(' C7 ')")
            _test(expected=False, actual=_safe(repo.is_seat_sold, 'B1'), call="is_seat_sold('B1')")

        except Exception as e:
            print(f"✗ FAILED. is_seat_sold() raised an exception. {type(e).__name__}: {e}")
            print(traceback.format_exc())
        finally:
            self._clear()

    def test_06_repo_save_booked_seats(self):
        self._header()
        try:
            self._write("A5\n")
            repo = SeatRepository(self.TEST_FILE)
            repo.save_booked_seats({'b2': 8.0, 'J3': 7.0})

            _test(expected={'A5': 9.0, 'B2': 8.0, 'J3': 7.0},
                actual=repo.load_booked_seats(),
                call="save_booked_seats({'b2': 8.0, 'J3': 7.0}) appends to existing seats")

            with open(self.TEST_FILE) as file:
                contents = file.read()
            _test(expected="A5\nB2,8.00\nJ3,7.00\n",
                actual=contents,
                call="save_booked_seats() file contents")

        except Exception as e:
            print(f"✗ FAILED. save_booked_seats() raised an exception. {type(e).__name__}: {e}")
            print(traceback.format_exc())
        finally:
            self._clear()

    def test_07_repo_clear_booked_seats(self):
        self._header()
        try:
            self._write("A5\nC7\n")
            repo = SeatRepository(self.TEST_FILE)
            repo.clear_booked_seats()

            _test(expected={}, actual=repo.load_booked_seats(), call="clear_booked_seats()")

        except Exception as e:
            print(f"✗ FAILED. clear_booked_seats() raised an exception. {type(e).__name__}: {e}")
            print(traceback.format_exc())
        finally:
            self._clear()

    def test_08_repo_invalid_seat_in_file(self):
        self._header()
        # a bad line in the file should be skipped, not crash the app
        _test(expected={'A5': 9.0, 'C7': 8.0},
            actual=_safe(self._load_with_contents, "A5\nZ99\nC7"),
            call="load_booked_seats() with 'A5\\nZ99\\nC7'")

        _test(expected={'A5': 9.0},
            actual=_safe(self._load_with_contents, "A5\nB2,abc"),
            call="load_booked_seats() with 'A5\\nB2,abc'")


    # venue.py testing

    def test_09_venue_capacity(self):
        self._header()
        _test(expected="ABCDEFGHIJ", actual=Venue.ROWS, call="Venue.ROWS")
        _test(expected=24, actual=Venue.COLS, call="Venue.COLS")
        _test(expected=240, actual=Venue.TOTAL_SEATS, call="Venue.TOTAL_SEATS")
        _test(expected=8.0, actual=Venue.BASE_PRICE, call="Venue.BASE_PRICE")

    def test_10_venue_valid_seats(self):
        self._header()
        for seat in ['A1', 'A8', 'A9', 'A16', 'A17', 'A24', 'J1', 'J24', 'F7', 'a1', ' A1 ']:
            _test(expected=True,
                actual=_safe(Venue.is_valid_seat, seat),
                call=f"is_valid_seat({seat!r})")

    def test_11_venue_invalid_seats(self):
        self._header()
        for seat in ['A0', 'A25', 'A26', 'K1', 'Z5', '', '   ', 'A', '1A', 'AA',
                     'A-1', 'A1.5', 'A 1', '13', 'A²']:
            _test(expected=False,
                actual=_safe(Venue.is_valid_seat, seat),
                call=f"is_valid_seat({seat!r})")

    def test_12_venue_invalid_types(self):
        self._header()
        for seat in [None, 5, 1.5, ['A1'], {'A1': True}]:
            _test(expected=False,
                actual=_safe(Venue.is_valid_seat, seat),
                call=f"is_valid_seat({seat!r})")

    def test_13_venue_row_pricing(self):
        self._header()
        for seat, price in [('A3', 9.0), ('B3', 8.0), ('E3', 8.0), ('I3', 8.0), ('J3', 7.0), ('a3', 9.0)]:
            _test(expected=price,
                actual=_safe(Venue.get_seat_price, seat),
                call=f"get_seat_price({seat!r})")

    def test_14_venue_aisle_pricing(self):
        self._header()
        # aisle seats (8, 9, 16, 17) cost base + 1
        for seat in ['E8', 'E9', 'E16', 'E17']:
            _test(expected=9.0,
                actual=_safe(Venue.get_seat_price, seat),
                call=f"get_seat_price({seat!r}) (aisle)")

        # seats next to aisle seats, and the row ends, are not aisle seats
        for seat in ['E1', 'E7', 'E10', 'E15', 'E18', 'E24']:
            _test(expected=8.0,
                actual=_safe(Venue.get_seat_price, seat),
                call=f"get_seat_price({seat!r}) (not aisle)")

    def test_15_venue_aisle_and_row_pricing(self):
        self._header()
        for seat, price in [('A8', 10.0), ('A9', 10.0), ('A16', 10.0), ('A17', 10.0),
                            ('J8', 8.0), ('J9', 8.0), ('J16', 8.0), ('J17', 8.0)]:
            _test(expected=price,
                actual=_safe(Venue.get_seat_price, seat),
                call=f"get_seat_price({seat!r})")

    def test_16_venue_price_invalid_seat(self):
        self._header()
        for seat in ['A0', 'A25', 'K1', '', 'AA']:
            _test_raises(ValueError,
                lambda s=seat: Venue.get_seat_price(s),
                call=f"get_seat_price({seat!r})")


    # cart.py testing

    def test_17_cart_empty(self):
        self._header()
        cart = Cart()
        _test(expected={}, actual=cart.items, call="Cart().items")
        _test(expected=0, actual=cart.total_price, call="Cart().total_price")
        _test(expected=False, actual=cart.in_cart('A1'), call="Cart().in_cart('A1')")

    def test_18_cart_add_and_running_total(self):
        self._header()
        try:
            cart = Cart()
            cart.add_item('A1', 9.0)
            _test(expected=9.0, actual=cart.total_price, call="add_item('A1', 9.0) → total_price")
            cart.add_item('B2', 8.0)
            _test(expected=17.0, actual=cart.total_price, call="add_item('B2', 8.0) → total_price")
            cart.add_item('J3', 7.0)
            _test(expected=24.0, actual=cart.total_price, call="add_item('J3', 7.0) → total_price")
            _test(expected={'A1': 9.0, 'B2': 8.0, 'J3': 7.0}, actual=cart.items, call="cart.items after 3 adds")

        except Exception as e:
            print(f"✗ FAILED. add_item() raised an exception. {type(e).__name__}: {e}")
            print(traceback.format_exc())

    def test_19_cart_normalizes_seats(self):
        self._header()
        try:
            cart = Cart()
            cart.add_item(' a1 ', 9.0)
            _test(expected={'A1': 9.0}, actual=cart.items, call="add_item(' a1 ', 9.0) → items")
            _test(expected=True, actual=cart.in_cart('A1'), call="in_cart('A1')")
            _test(expected=True, actual=cart.in_cart('a1'), call="in_cart('a1')")

        except Exception as e:
            print(f"✗ FAILED. add_item() raised an exception. {type(e).__name__}: {e}")
            print(traceback.format_exc())

    def test_20_cart_duplicate_seat(self):
        self._header()
        cart = Cart()
        cart.add_item('A1', 9.0)
        _test_raises(ValueError, lambda: cart.add_item('A1', 9.0), call="add_item('A1') twice")
        _test_raises(ValueError, lambda: cart.add_item('a1', 9.0), call="add_item('a1') after 'A1'")
        _test(expected=9.0, actual=cart.total_price, call="total_price after rejected duplicates")

    def test_21_cart_remove(self):
        self._header()
        try:
            cart = Cart()
            cart.add_item('A1', 9.0)
            cart.add_item('B2', 8.0)
            _test(expected=9.0, actual=cart.remove_item('a1'), call="remove_item('a1') returns price")
            _test(expected={'B2': 8.0}, actual=cart.items, call="items after remove_item('a1')")
            _test(expected=8.0, actual=cart.total_price, call="total_price after remove_item('a1')")
            _test_raises(KeyError, lambda: cart.remove_item('C3'), call="remove_item('C3') not in cart")

        except Exception as e:
            print(f"✗ FAILED. remove_item() raised an exception. {type(e).__name__}: {e}")
            print(traceback.format_exc())

    def test_22_cart_clear(self):
        self._header()
        cart = Cart()
        cart.add_item('A1', 9.0)
        cart.add_item('B2', 8.0)
        cart.clear()
        _test(expected={}, actual=cart.items, call="items after clear()")
        _test(expected=0, actual=cart.total_price, call="total_price after clear()")

    def test_23_cart_checkout(self):
        self._header()
        try:
            cart = Cart()
            cart.add_item('A1', 9.0)
            cart.add_item('B2', 8.0)
            _test(expected={'A1': 9.0, 'B2': 8.0}, actual=cart.checkout(), call="checkout() returns items")
            _test(expected={}, actual=cart.items, call="items after checkout()")
            _test_raises(ValueError, lambda: cart.checkout(), call="checkout() on empty cart")

        except Exception as e:
            print(f"✗ FAILED. checkout() raised an exception. {type(e).__name__}: {e}")
            print(traceback.format_exc())

    def test_24_cart_items_is_copy(self):
        self._header()
        cart = Cart()
        cart.add_item('A1', 9.0)
        items = cart.items
        items['Z9'] = 100.0
        _test(expected={'A1': 9.0}, actual=cart.items, call="editing cart.items doesn't change the cart")

    def test_25_cart_not_sold_until_checkout(self):
        self._header()
        try:
            self._clear()
            repo = SeatRepository(self.TEST_FILE)
            cart = Cart()
            cart.add_item('A1', 9.0)
            _test(expected=False, actual=repo.is_seat_sold('A1'), call="is_seat_sold('A1') while in cart")

            cart.clear()
            _test(expected=False, actual=repo.is_seat_sold('A1'), call="is_seat_sold('A1') after cart cleared")

            cart.add_item('A1', 9.0)
            repo.save_booked_seats(cart.checkout())
            _test(expected=True, actual=repo.is_seat_sold('A1'), call="is_seat_sold('A1') after checkout")

        except Exception as e:
            print(f"✗ FAILED. cart/repository flow raised an exception. {type(e).__name__}: {e}")
            print(traceback.format_exc())
        finally:
            self._clear()


    # sales.py testing

    def test_26_sales_empty(self):
        self._header()
        try:
            self._clear()
            sales = Sales(SeatRepository(self.TEST_FILE))
            _test(expected=0, actual=sales.get_total_seats_sold(), call="get_total_seats_sold() with no sales")
            _test(expected=0.0, actual=sales.get_fill_percentage(), call="get_fill_percentage() with no sales")
            _test(expected=0, actual=sales.get_total_revenue(), call="get_total_revenue() with no sales")

        except Exception as e:
            print(f"✗ FAILED. Sales raised an exception. {type(e).__name__}: {e}")
            print(traceback.format_exc())

    def test_27_sales_metrics(self):
        self._header()
        try:
            self._write("A1,9.00\nB2,8.00\nJ3,7.00\n")
            sales = Sales(SeatRepository(self.TEST_FILE))
            _test(expected=3, actual=sales.get_total_seats_sold(), call="get_total_seats_sold() with 3 sold")
            _test(expected=1.25, actual=sales.get_fill_percentage(), call="get_fill_percentage() with 3 of 240 sold")
            _test(expected=24.0, actual=sales.get_total_revenue(), call="get_total_revenue() with $9 + $8 + $7")

        except Exception as e:
            print(f"✗ FAILED. Sales raised an exception. {type(e).__name__}: {e}")
            print(traceback.format_exc())
        finally:
            self._clear()

    def test_28_sales_default_capacity(self):
        self._header()
        try:
            self._clear()
            _test(expected=240, actual=Sales(SeatRepository(self.TEST_FILE)).total_seats,
                call="Sales(repo).total_seats")

        except Exception as e:
            print(f"✗ FAILED. Sales raised an exception. {type(e).__name__}: {e}")
            print(traceback.format_exc())

    def test_29_sales_fifty_percent_threshold(self):
        self._header()
        # Rows A-E full = 120 seats = exactly 50% of 240
        seats = [f"{row}{num}" for row in "ABCDE" for num in range(1, 25)]
        try:
            self._write("".join(f"{seat},8.00\n" for seat in seats))
            sales = Sales(SeatRepository(self.TEST_FILE))
            _test(expected=120, actual=sales.get_total_seats_sold(), call="get_total_seats_sold() with 120 sold")
            _test(expected=50.0, actual=sales.get_fill_percentage(), call="get_fill_percentage() with 120 sold")
            _test(expected=True, actual=sales.get_fill_percentage() >= 50, call="concert proceeds with 120 sold")

            self._write("".join(f"{seat},8.00\n" for seat in seats[:-1]))
            _test(expected=49.58, actual=sales.get_fill_percentage(), call="get_fill_percentage() with 119 sold")
            _test(expected=False, actual=sales.get_fill_percentage() >= 50, call="concert proceeds with 119 sold")

        except Exception as e:
            print(f"✗ FAILED. Sales raised an exception. {type(e).__name__}: {e}")
            print(traceback.format_exc())
        finally:
            self._clear()

    def test_30_sales_refund_all(self):
        self._header()
        try:
            self._write("A1,9.00\nB2,8.00\nJ3,7.00\n")
            sales = Sales(SeatRepository(self.TEST_FILE))
            _test(expected=(3, 24.0), actual=sales.refund_all(), call="refund_all() with 3 sold")
            _test(expected=0, actual=sales.get_total_seats_sold(), call="get_total_seats_sold() after refund_all()")
            _test(expected=0, actual=sales.get_total_revenue(), call="get_total_revenue() after refund_all()")
            _test(expected=(0, 0), actual=sales.refund_all(), call="refund_all() with nothing sold")

        except Exception as e:
            print(f"✗ FAILED. refund_all() raised an exception. {type(e).__name__}: {e}")
            print(traceback.format_exc())
        finally:
            self._clear()


    # check_seat_pricing.py testing

    def _pricing_available(self):
        if check_seat_pricing is None:
            print("SKIPPED: check_seat_pricing.py not found (not merged into main yet).")
            return False
        return True

    def test_31_pricing_rows(self):
        self._header()
        if not self._pricing_available():
            return
        for seat, price in [('A3', 9), ('B3', 8), ('E3', 8), ('I3', 8), ('J3', 7),
                            ('a3', 9), (' J3 ', 7), ('A1', 9), ('J24', 7)]:
            _test(expected=price,
                actual=_safe(check_seat_pricing, seat),
                call=f"check_seat_pricing({seat!r})")

    def test_32_pricing_aisles(self):
        self._header()
        if not self._pricing_available():
            return
        for seat in ['E8', 'E9', 'E16', 'E17']:
            _test(expected=9,
                actual=_safe(check_seat_pricing, seat),
                call=f"check_seat_pricing({seat!r}) (aisle)")

        for seat in ['E1', 'E7', 'E10', 'E15', 'E18', 'E24']:
            _test(expected=8,
                actual=_safe(check_seat_pricing, seat),
                call=f"check_seat_pricing({seat!r}) (not aisle)")

    def test_33_pricing_aisle_and_row(self):
        self._header()
        if not self._pricing_available():
            return
        for seat, price in [('A8', 10), ('A9', 10), ('A16', 10), ('A17', 10),
                            ('J8', 8), ('J9', 8), ('J16', 8), ('J17', 8)]:
            _test(expected=price,
                actual=_safe(check_seat_pricing, seat),
                call=f"check_seat_pricing({seat!r})")

    def test_34_pricing_custom_base(self):
        self._header()
        if not self._pricing_available():
            return
        for seat, base, price in [('E5', 10, 10), ('A5', 10, 11), ('J5', 10, 9),
                                  ('E8', 10, 11), ('A8', 10, 12), ('J9', 10, 10)]:
            _test(expected=price,
                actual=_safe(check_seat_pricing, seat, base),
                call=f"check_seat_pricing({seat!r}, base={base})")

        # The default base should still be $8 after a custom base was used
        _test(expected=8,
            actual=_safe(check_seat_pricing, 'E5'),
            call="check_seat_pricing('E5') after a custom base")

    def test_35_pricing_invalid_seats(self):
        self._header()
        if not self._pricing_available():
            return
        # main.py only catches ValueError, so every bad input should raise ValueError
        for seat in ['A0', 'A25', 'A26', 'K1', 'Z5', '', '   ', 'A', '1A', 'AA1',
                     'A-1', 'A1.5', 'A 1', '13', 'A²', None, 5, ['A1']]:
            _test_raises(ValueError,
                lambda s=seat: check_seat_pricing(s),
                call=f"check_seat_pricing({seat!r})")


test = TestGallery(sys.modules[__name__])
test.test_01_repo_file_not_existing()
test.test_02_repo_blank_spaces()
test.test_03_repo_lowercase()
test.test_04_repo_price_format()
test.test_05_repo_is_seat_sold()
test.test_06_repo_save_booked_seats()
test.test_07_repo_clear_booked_seats()
test.test_08_repo_invalid_seat_in_file()
test.test_09_venue_capacity()
test.test_10_venue_valid_seats()
test.test_11_venue_invalid_seats()
test.test_12_venue_invalid_types()
test.test_13_venue_row_pricing()
test.test_14_venue_aisle_pricing()
test.test_15_venue_aisle_and_row_pricing()
test.test_16_venue_price_invalid_seat()
test.test_17_cart_empty()
test.test_18_cart_add_and_running_total()
test.test_19_cart_normalizes_seats()
test.test_20_cart_duplicate_seat()
test.test_21_cart_remove()
test.test_22_cart_clear()
test.test_23_cart_checkout()
test.test_24_cart_items_is_copy()
test.test_25_cart_not_sold_until_checkout()
test.test_26_sales_empty()
test.test_27_sales_metrics()
test.test_28_sales_default_capacity()
test.test_29_sales_fifty_percent_threshold()
test.test_30_sales_refund_all()
test.test_31_pricing_rows()
test.test_32_pricing_aisles()
test.test_33_pricing_aisle_and_row()
test.test_34_pricing_custom_base()
test.test_35_pricing_invalid_seats()

print('=' * 40)
print(f'{passed} passed, {failed} failed')