# alice.py
import socket
import importlib.util
import random
import time
from sympy import isprime, mod_inverse
from secrets import randbelow
from typing import Tuple
from Crypto.Util import number

aes_spec = importlib.util.spec_from_file_location(
    "aes_module", "2005079_aes.py")
aes_module = importlib.util.module_from_spec(aes_spec)
aes_spec.loader.exec_module(aes_module)

ecdh_spec = importlib.util.spec_from_file_location(
    "ecdh_module", "2005079_ecdh.py")
ecdh_module = importlib.util.module_from_spec(ecdh_spec)
ecdh_spec.loader.exec_module(ecdh_module)

k_bits = 128

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.connect(('localhost', 9999))
    p = ecdh_module.generate_large_prime(k_bits)
    a, b = random.randint(0, p-1), random.randint(0, p-1)
    while not ecdh_module.is_nonsingular(a, b, p):
        a, b = random.randint(0, p-1), random.randint(0, p-1)
    G = ecdh_module.generate_point_on_curve(a, b, p)
    Ka = randbelow(p)
    A = ecdh_module.scalar_multiplication(Ka, G, a, p)
    # print(a, b, G, p, A)
    data = f"{a},{b},{G[0]},{G[1]},{p},{A[0]},{A[1]}"
    s.sendall(data.encode())
    Bx, By = s.recv(1024).decode().split(",")
    B = (int(Bx), int(By))
    # print("Bob's Public Key:", B)
    R = ecdh_module.scalar_multiplication(Ka, B, a, p)
    # print("Shared Secret:", R)
    aes_key = aes_module.key_hex_convertion_from_bin(R[0])
    # print(f"Key: {aes_key}")
    s.sendall("READY".encode())
    ack = s.recv(1024).decode()
    if ack == "READY":
        # plaintext = "We need picnic"
        # plaintext = input("Enter the text: ")
        while True:
            type = input("Enter the type of file: ").strip().lower()
            s.sendall(type.encode())
            file_path = input("Enter the file name to send: ")
            with open(file_path, "rb") as f:
                file_data = f.read()

            ciphertext, ktime, etime = aes_module.aes_cbc_encrypt(
                file_data, aes_key)

            s.sendall(ciphertext)
            # s.sendall(message.encode())
