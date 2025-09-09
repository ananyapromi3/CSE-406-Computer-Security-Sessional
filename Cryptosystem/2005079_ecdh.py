import random
import time
from sympy import isprime, mod_inverse
from secrets import randbelow
from typing import Tuple
from Crypto.Util import number

random.seed(79)


def generate_large_prime(k):
    return number.getPrime(k)


def is_nonsingular(a, b, p):
    return (4 * pow(a, 3, p) + 27 * pow(b, 2, p)) % p != 0


def is_point_on_curve(x, y, a, b, p):
    return (pow(y, 2, p) - (pow(x, 3, p) + a * x + b)) % p == 0


def eulers_criterion(a, p):
    return pow(a, (p - 1) // 2, p) == 1


def tonelli_shanks(n, p):
    if p % 4 == 3:
        return pow(n, (p + 1) // 4, p)
    q = p - 1
    s = 0
    while q % 2 == 0:
        q //= 2
        s += 1
    z = 2
    while eulers_criterion(z, p):
        z += 1
    m = s
    c = pow(z, q, p)
    t = pow(n, q, p)
    r = pow(n, (q + 1) // 2, p)
    while t != 1:
        i = 0
        temp = t
        while temp != 1:
            temp = pow(temp, 2, p)
            i += 1
            if i == m:
                print("Tonelli-Shanks failed")
        b = pow(c, 2 ** (m - i - 1), p)
        m = i
        c = pow(b, 2, p)
        t = (t * c) % p
        r = (r * b) % p
    return r


def generate_point_on_curve(a, b, p):
    while True:
        x = random.randint(0, p - 1)
        rhs = (pow(x, 3, p) + a * x + b) % p  # y^2 = x^3 + ax + b
        if eulers_criterion(rhs, p):
            y = tonelli_shanks(rhs, p)
            if is_point_on_curve(x, y, a, b, p) and y > 0 and y < p:
                return x, y


def inverse_mod(k, p):
    return pow(k, -1, p)


def add_point(P, Q, a, p):
    if P is None:
        return Q
    if Q is None:
        return P
    x1, y1 = P
    x2, y2 = Q
    if x1 == x2 and y1 != y2:
        return None
    if P == Q:
        s = (3 * pow(x1, 2, p) + a) * inverse_mod(2 * y1, p)
    else:
        s = (y2 - y1) * inverse_mod(x2 - x1, p)
    s %= p
    x3 = (pow(s, 2, p) - x1 - x2) % p
    y3 = (s * (x1 - x3) - y1) % p
    return (x3, y3)


def scalar_multiplication(k, point, a, p):
    result = None
    addend = point
    while k:
        if k & 1:
            result = add_point(result, addend, a, p)
        addend = add_point(addend, addend, a, p)
        k >>= 1
    return result


def run_ecdh(k_bits, trials):
    times_A, times_B, times_R = [], [], []
    for _ in range(trials):
        p = generate_large_prime(k_bits)
        # print(f"Generated prime p: {p}")
        a, b = random.randint(0, p-1), random.randint(0, p-1)
        while not is_nonsingular(a, b, p):
            a, b = random.randint(0, p-1), random.randint(0, p-1)
        # print(f"Generated curve parameters a: {a}, b: {b}")
        G = generate_point_on_curve(a, b, p)
        # print(f"Generated base point G: {G}")
        Ka = randbelow(p)
        Kb = randbelow(p)
        start = time.time()
        A = scalar_multiplication(Ka, G, a, p)
        times_A.append(time.time() - start)
        start = time.time()
        B = scalar_multiplication(Kb, G, a, p)
        times_B.append(time.time() - start)
        start = time.time()
        R1 = scalar_multiplication(Ka, B, a, p)
        # R2 = scalar_multiplication(Kb, A, a, p)
        # print(f"Shared secret R1: {R1}")
        # print(f"Shared secret R2: {R2}")
        # assert R1 == R2, "Shared keys do not match!"
        times_R.append(time.time() - start)
    avg_A = sum(times_A) / trials
    avg_B = sum(times_B) / trials
    avg_R = sum(times_R) / trials
    return avg_A, avg_B, avg_R


if __name__ == "__main__":
    print("k     | Computation time for A | Computation time for B | Computation time for shared key R")
    print("-" * 92)
    for k in [128, 192, 256]:
        avg_A, avg_B, avg_R = run_ecdh(k, 5)
        print(
            f"{k:<5} | {avg_A:.5f} s              | {avg_B:.5f} s              | {avg_R:.5f} s")
