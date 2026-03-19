from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_OAEP, AES
from Crypto.Signature import pkcs1_15
from Crypto.Hash import SHA256
import os
import hashlib
import time


# Generate RSA key pair for the server
def generate_rsa_keys():
    key = RSA.generate(2048)
    private_key = key.export_key()
    public_key = key.publickey().export_key()
    return private_key, public_key

# Encrypt with public key (client to server)
def rsa_encrypt_with_public_key(public_key, message):
    rsa_key = RSA.import_key(public_key)
    cipher = PKCS1_OAEP.new(rsa_key)
    return cipher.encrypt(message)

# Decrypt with private key (server side)
def rsa_decrypt_with_private_key(private_key, encrypted_message):
    rsa_key = RSA.import_key(private_key)
    cipher = PKCS1_OAEP.new(rsa_key)
    return cipher.decrypt(encrypted_message)

# Sign message with private key (server side)
def sign_message(private_key, message):
    rsa_key = RSA.import_key(private_key)
    h = SHA256.new(message)
    signature = pkcs1_15.new(rsa_key).sign(h)
    return signature

# Verify signature with public key (client side)
def verify_signature(public_key, message, signature):
    rsa_key = RSA.import_key(public_key)
    h = SHA256.new(message)
    try:
        pkcs1_15.new(rsa_key).verify(h, signature)
        return True
    except (ValueError, TypeError):
        return False

# Symmetric encryption using AES
def aes_encrypt(key, data):
    cipher = AES.new(key, AES.MODE_EAX)
    ciphertext, tag = cipher.encrypt_and_digest(data)
    return cipher.nonce, ciphertext, tag

# Symmetric decryption using AES
def aes_decrypt(key, nonce, ciphertext, tag):
    cipher = AES.new(key, AES.MODE_EAX, nonce=nonce)
    return cipher.decrypt_and_verify(ciphertext, tag)

# Generate symmetric key from server_random and client_random
def generate_symmetric_key(server_random, client_random):
    combined = server_random + client_random
    return hashlib.sha256(combined).digest()

# TLS Handshake Simulation
def tls_handshake():
    
    server_private_key, server_public_key = generate_rsa_keys()
    print("Server RSA keys generated.")

    server_random = os.urandom(16)
    print("Server random generated:", server_random.hex())

    start_sign = time.perf_counter()
    server_signature = sign_message(server_private_key, server_random)
    end_sign = time.perf_counter()
    print("Server signed server_random.")

    start_verify = time.perf_counter()
    is_valid = verify_signature(server_public_key, server_random, server_signature)
    end_verify = time.perf_counter()

    if is_valid:
        print("Client verified server_random successfully.")
    else:
        print("Client could not verify server_random.")
        return

    client_random = os.urandom(16)
    print("Client random generated:", client_random.hex())

    start_rsa_encrypt = time.perf_counter()
    encrypted_client_random = rsa_encrypt_with_public_key(server_public_key, client_random)
    end_rsa_encrypt = time.perf_counter()
    print("Client encrypted client_random and sent it to server.")

    start_rsa_decrypt = time.perf_counter()
    decrypted_client_random = rsa_decrypt_with_private_key(server_private_key, encrypted_client_random)
    end_rsa_decrypt = time.perf_counter()
    print("Server decrypted client_random:", decrypted_client_random.hex())

    client_symmetric_key = generate_symmetric_key(server_random, client_random)
    server_symmetric_key = generate_symmetric_key(server_random, decrypted_client_random)

    print("Client symmetric key:", client_symmetric_key.hex())
    print("Server symmetric key:", server_symmetric_key.hex())

    if client_symmetric_key == server_symmetric_key:
        print("Shared symmetric key successfully established.")
    else:
        print("Symmetric key mismatch.")
        return

    message = b"Hello Server, this is a secure message from the client."
    print("Original message:", message.decode())

    start_aes_encrypt = time.perf_counter()
    nonce, ciphertext, tag = aes_encrypt(client_symmetric_key, message)
    end_aes_encrypt = time.perf_counter()
    print("Client encrypted the message.")

    start_aes_decrypt = time.perf_counter()
    decrypted_message = aes_decrypt(server_symmetric_key, nonce, ciphertext, tag)
    end_aes_decrypt = time.perf_counter()
    print("Server decrypted message:", decrypted_message.decode())

    print("\n--- Performance Analysis ---")
    print(f"RSA signing time: {(end_sign - start_sign):.6f} seconds")
    print(f"RSA verification time: {(end_verify - start_verify):.6f} seconds")
    print(f"RSA encryption time: {(end_rsa_encrypt - start_rsa_encrypt):.6f} seconds")
    print(f"RSA decryption time: {(end_rsa_decrypt - start_rsa_decrypt):.6f} seconds")
    print(f"AES encryption time: {(end_aes_encrypt - start_aes_encrypt):.6f} seconds")
    print(f"AES decryption time: {(end_aes_decrypt - start_aes_decrypt):.6f} seconds")


if __name__ == "__main__":
    tls_handshake()