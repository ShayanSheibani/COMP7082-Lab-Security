import sqlite3
from dataclasses import dataclass


# CartItem represents one product in the cart.
# Using a dataclass makes the code cleaner and easier to maintain.
@dataclass
class CartItem:
    name: str
    price: float
    quantity: int

    def subtotal(self):
        return self.price * self.quantity


# Strategy base class for discounts.
# This is to remove hardcoded discount logic from ShoppingCart.
class DiscountStrategy:
    def apply(self, total):
        return total


class NoDiscount(DiscountStrategy):
    def apply(self, total):
        return total


class WelcomeDiscount(DiscountStrategy):
    def apply(self, total):
        return total * 0.9


class BlackFridayDiscount(DiscountStrategy):
    def apply(self, total):
        return total * 0.5


class StudentDiscount(DiscountStrategy):
    def apply(self, total):
        return total * 0.8


# Factory class used to choose the correct discount strategy.
# Improves flexibility and makes it easier to add new discount types later.
class DiscountFactory:
    @staticmethod
    def get_discount(code):
        discounts = {
            "WELCOME10": WelcomeDiscount(),
            "BLACKFRIDAY": BlackFridayDiscount(),
            "STUDENT20": StudentDiscount()
        }
        return discounts.get(code, NoDiscount())


# PaymentProcessor handles payment specific logic separately from ShoppingCart.
# Improves readability and follows separation of responsibilities.
class PaymentProcessor:
    def detect_card_type(self, card_number):
        if card_number.startswith("4"):
            return "Visa"
        if card_number.startswith("5"):
            return "MasterCard"
        return "Unsupported"

    # Sensitive card numbers should not be printed in full.
    # This masks all digits except the last 4 for safer output.
    def mask_card_number(self, card_number):
        if len(card_number) >= 4:
            return "*" * (len(card_number) - 4) + card_number[-4:]
        return "Invalid"

    # Added validation to prevent invalid or malformed payment input.
    def validate_payment_details(self, card_number, expiry_date, cvv):
        if not card_number.isdigit() or len(card_number) < 13 or len(card_number) > 19:
            raise ValueError("Invalid card number.")

        if len(expiry_date) != 5 or expiry_date[2] != "/":
            raise ValueError("Invalid expiry date format. Use MM/YY.")

        month = expiry_date[:2]
        year = expiry_date[3:]

        if not month.isdigit() or not year.isdigit():
            raise ValueError("Expiry date must contain numbers.")

        if int(month) < 1 or int(month) > 12:
            raise ValueError("Invalid expiry month.")

        if not cvv.isdigit() or len(cvv) not in [3, 4]:
            raise ValueError("Invalid CVV.")

    def process_payment(self, amount, card_number, expiry_date, cvv):
        self.validate_payment_details(card_number, expiry_date, cvv)

        card_type = self.detect_card_type(card_number)
        if card_type == "Unsupported":
            raise ValueError("Unsupported card type.")

        masked = self.mask_card_number(card_number)
        print(f"Processing payment of ${amount:.2f} with {card_type} card {masked}")
        return True


class ShoppingCart:
    def __init__(self, user_id):
        # Added validation so the system does not accept empty user IDs.
        if not str(user_id).strip():
            raise ValueError("User ID cannot be empty.")

        self.user_id = str(user_id)
        self.items = []
        self.discount_strategy = NoDiscount()
        self.payment_processor = PaymentProcessor()

    def load_user_cart(self):
        try:
            conn = sqlite3.connect("shop.db")
            cursor = conn.cursor()

            # Fixed SQL injection by using a parameterized query
            # instead of directly formatting user input into SQL.
            cursor.execute(
                "SELECT name, price, quantity FROM cart WHERE user_id = ?",
                (self.user_id,)
            )
            rows = cursor.fetchall()

            for row in rows:
                self.items.append(CartItem(row[0], row[1], row[2]))

            conn.close()
            print("User cart loaded from database.")

        # Added exception handling so database problems do not crash the program.
        except sqlite3.Error as e:
            print(f"Database error while loading cart: {e}")

    def add_item(self, name, price, quantity):
        # Added input validation to improve reliability and prevent bad data.
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Item name must not be empty.")

        if price <= 0:
            raise ValueError("Price must be greater than 0.")

        if quantity <= 0:
            raise ValueError("Quantity must be greater than 0.")

        item = CartItem(name.strip(), float(price), int(quantity))
        self.items.append(item)
        print(f"Added {quantity} x {name} to cart.")

    def remove_item(self, name):
        for item in self.items:
            if item.name == name:
                self.items.remove(item)
                print(f"{name} removed from cart.")
                return
        print("Item not found.")

    def show_cart(self):
        if not self.items:
            print("Cart is empty.")
            return

        print("\nCurrent cart:")
        for item in self.items:
            print(f"- {item.name}: ${item.price:.2f} x {item.quantity} = ${item.subtotal():.2f}")
        print(f"Total after discount: ${self.calculate_total():.2f}")

    def apply_discount(self, code):
        # Discount selection is delegated to a factory for cleaner design.
        self.discount_strategy = DiscountFactory.get_discount(code)

        if isinstance(self.discount_strategy, NoDiscount) and code not in ["", None]:
            print("Invalid discount code.")
        else:
            print(f"Discount code '{code}' applied.")

    def calculate_total(self):
        total = sum(item.subtotal() for item in self.items)
        return self.discount_strategy.apply(total)

    def checkout(self, card_number, expiry_date, cvv):
        # Early return avoids unnecessary nesting and simplifies the logic.
        if not self.items:
            print("No items in cart to checkout.")
            return

        total_price = self.calculate_total()

        try:
            self.payment_processor.process_payment(total_price, card_number, expiry_date, cvv)
            print("Checkout complete.")
            self.items.clear()
        except ValueError as e:
            print(f"Checkout failed: {e}")


# Simple test script to demonstrate the refactored version.
try:
    cart = ShoppingCart(user_id="1")
    cart.load_user_cart()
    cart.add_item("Laptop", 1000, 1)
    cart.apply_discount("WELCOME10")
    cart.show_cart()
    cart.checkout("4111111111111111", "12/24", "123")
except ValueError as e:
    print(f"Input error: {e}")