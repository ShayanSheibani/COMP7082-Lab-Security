import sqlite3

class ShoppingCart:
    def __init__(self, user_id):
        self.user_id = user_id
        self.items = []
        self.total_price = 0.0

    def load_user_cart(self):
        # Vulnerable to SQL Injection if user_id is not properly sanitized
        conn = sqlite3.connect('shop.db')
        cursor = conn.cursor()
        cursor.execute(f"SELECT name, price, quantity FROM cart WHERE user_id = '{self.user_id}'")
        for row in cursor.fetchall():
            self.items.append({"name": row[0], "price": row[1], "quantity": row[2]})
            self.total_price += row[1] * row[2]
        conn.close()

    def add_item(self, name, price, quantity):
        # No validation of inputs
        self.items.append({"name": name, "price": price, "quantity": quantity})
        self.total_price += price * quantity

    def apply_discount(self, code):
        # Hardcoded discount logic with no flexibility
        if code == "WELCOME10":
            self.total_price *= 0.9
        elif code == "BLACKFRIDAY":
            self.total_price *= 0.5
        elif code == "STUDENT20":
            self.total_price *= 0.8
        else:
            print("Invalid discount code!")

    def checkout(self, card_number, expiry_date, cvv):
        # Security issues: Storing credit card information insecurely and displaying it in plain text
        print("Processing payment with card details:")
        print(f"Card Number: {card_number}, Expiry Date: {expiry_date}, CVV: {cvv}")
        
        # Deeply nested conditions for different payment types
        if len(self.items) > 0:
            if self.total_price > 1000:
                if card_number.startswith("4"):
                    print("Payment processed with Visa.")
                elif card_number.startswith("5"):
                    print("Payment processed with MasterCard.")
                else:
                    print("Unsupported card type.")
            else:
                print("Payment processed for a small order.")
        else:
            print("No items in cart to checkout.")

        # Clear cart after checkout
        self.items.clear()
        self.total_price = 0.0

    def remove_item(self, name):
        for item in self.items:
            if item["name"] == name:
                self.total_price -= item["price"] * item["quantity"]
                self.items.remove(item)
                return
        print("Item not found.")

# Test script
cart = ShoppingCart(user_id="1 OR 1=1")  # Example of SQL injection vulnerability
cart.load_user_cart()
cart.add_item("Laptop", 1000, 1)
cart.apply_discount("WELCOME10")
cart.checkout("4111111111111111", "12/24", "123")
