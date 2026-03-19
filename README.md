# Security and Reliable Programming Lab
Shayan nosrat Sheibani (A01408831)

--------------------------------------------------
Part I: TLS Implementation
--------------------------------------------------

In this part, a simplified version of the TLS protocol is implemented using Python.

Features:
- RSA key generation for the server
- Digital signature for server authentication
- Secure exchange of client and server random values
- Generation of a shared symmetric key using SHA-256
- AES encryption and decryption for secure communication
- Performance comparison between asymmetric and symmetric operations

Key Concepts:
- Asymmetric encryption (RSA) is used for secure key exchange
- Symmetric encryption (AES) is used for fast communication
- The symmetric key is never directly transmitted


--------------------------------------------------
Part II: Refactored Shopping Cart System
--------------------------------------------------

Major Improvements:

Security:
- Fixed SQL injection using parameterized queries
- Removed exposure of sensitive payment data
- Masked credit card numbers
- Added validation for user input and payment details

Reliability:
- Added exception handling for database and payment operations
- Prevented crashes due to invalid input or missing database

Code Quality:
- Simplified complex and nested logic
- Improved readability and maintainability
- Separated responsibilities into multiple classes

Design Patterns Used:
- Strategy Pattern for handling discounts
- Factory Pattern for selecting discount types

New Structure:
- CartItem class for item representation
- PaymentProcessor class for handling payments
- Discount classes for flexible discount logic
- ShoppingCart class focused only on cart operations
