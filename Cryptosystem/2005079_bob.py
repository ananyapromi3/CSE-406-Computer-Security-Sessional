import socket
import importlib.util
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

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.bind(('localhost', 9999))
    s.listen()
    conn, addr = s.accept()
    with conn:
        data = conn.recv(1024).decode()
        # a, b, G, p, A = map(int, data.split(","))
        a, b, Gx, Gy, p, Ax, Ay = map(int, data.split(","))
        G = (int(Gx), int(Gy))
        A = (int(Ax), int(Ay))
        # print("Received from Alice:", a, b, G, p, A)
        Kb = randbelow(p)
        B = ecdh_module.scalar_multiplication(Kb, G, a, p)
        # print("Bob's Public Key:", B)
        data = f"{B[0]},{B[1]}"
        conn.sendall(data.encode())
        R = ecdh_module.scalar_multiplication(Kb, A, a, p)
        # print("Shared Secret:", R)
        aes_key = aes_module.key_hex_convertion_from_bin(R[0])
        # print(f"Key: {aes_key}")
        if conn.recv(1024).decode() == "READY":
            while True:
                conn.sendall("READY".encode())
                type = conn.recv(1024).decode()
                ciphertext = conn.recv(1024)
                # print("Ciphertext: ", ciphertext)
                decrypted_text, dtime = aes_module.aes_cbc_decrypt(
                    ciphertext, aes_key)
                # print("Decrypted Message:", decrypted_text.decode())
                if (type == "txt"):
                    received_file_path = "received_decrypted_file.txt"
                elif (type == "png"):
                    received_file_path = "received_decrypted_image.png"
                elif (type == "pdf"):
                    received_file_path = "received_decrypted_pdf.pdf"
                else:
                    received_file_path = "received_decrypted_file.bin"

                with open(received_file_path, "wb") as f:
                    f.write(decrypted_text)
