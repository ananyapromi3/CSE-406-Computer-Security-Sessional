import time
import os
from BitVector import *
from enum import Enum


class File_type(Enum):
    TEXT = 1
    IMAGE = 2
    PDF = 3


AES_modulus = BitVector(bitstring='100011011')

key = "BUET CSE20 Batch"

encrypted_file = "ciphertext.enc"

# file_type = File_type.TEXT
file_type = File_type.IMAGE
# file_type = File_type.PDF

if file_type == File_type.TEXT:
    input_file = "plaintext.txt"
    decrypted_file = "decrypted.txt"
elif file_type == File_type.IMAGE:
    input_file = "image.png"
    decrypted_file = "decrypted.png"
elif file_type == File_type.PDF:
    input_file = "pdf.pdf"
    decrypted_file = "decrypted.pdf"


Sbox = (
    0x63, 0x7C, 0x77, 0x7B, 0xF2, 0x6B, 0x6F, 0xC5, 0x30, 0x01, 0x67, 0x2B, 0xFE, 0xD7, 0xAB, 0x76,
    0xCA, 0x82, 0xC9, 0x7D, 0xFA, 0x59, 0x47, 0xF0, 0xAD, 0xD4, 0xA2, 0xAF, 0x9C, 0xA4, 0x72, 0xC0,
    0xB7, 0xFD, 0x93, 0x26, 0x36, 0x3F, 0xF7, 0xCC, 0x34, 0xA5, 0xE5, 0xF1, 0x71, 0xD8, 0x31, 0x15,
    0x04, 0xC7, 0x23, 0xC3, 0x18, 0x96, 0x05, 0x9A, 0x07, 0x12, 0x80, 0xE2, 0xEB, 0x27, 0xB2, 0x75,
    0x09, 0x83, 0x2C, 0x1A, 0x1B, 0x6E, 0x5A, 0xA0, 0x52, 0x3B, 0xD6, 0xB3, 0x29, 0xE3, 0x2F, 0x84,
    0x53, 0xD1, 0x00, 0xED, 0x20, 0xFC, 0xB1, 0x5B, 0x6A, 0xCB, 0xBE, 0x39, 0x4A, 0x4C, 0x58, 0xCF,
    0xD0, 0xEF, 0xAA, 0xFB, 0x43, 0x4D, 0x33, 0x85, 0x45, 0xF9, 0x02, 0x7F, 0x50, 0x3C, 0x9F, 0xA8,
    0x51, 0xA3, 0x40, 0x8F, 0x92, 0x9D, 0x38, 0xF5, 0xBC, 0xB6, 0xDA, 0x21, 0x10, 0xFF, 0xF3, 0xD2,
    0xCD, 0x0C, 0x13, 0xEC, 0x5F, 0x97, 0x44, 0x17, 0xC4, 0xA7, 0x7E, 0x3D, 0x64, 0x5D, 0x19, 0x73,
    0x60, 0x81, 0x4F, 0xDC, 0x22, 0x2A, 0x90, 0x88, 0x46, 0xEE, 0xB8, 0x14, 0xDE, 0x5E, 0x0B, 0xDB,
    0xE0, 0x32, 0x3A, 0x0A, 0x49, 0x06, 0x24, 0x5C, 0xC2, 0xD3, 0xAC, 0x62, 0x91, 0x95, 0xE4, 0x79,
    0xE7, 0xC8, 0x37, 0x6D, 0x8D, 0xD5, 0x4E, 0xA9, 0x6C, 0x56, 0xF4, 0xEA, 0x65, 0x7A, 0xAE, 0x08,
    0xBA, 0x78, 0x25, 0x2E, 0x1C, 0xA6, 0xB4, 0xC6, 0xE8, 0xDD, 0x74, 0x1F, 0x4B, 0xBD, 0x8B, 0x8A,
    0x70, 0x3E, 0xB5, 0x66, 0x48, 0x03, 0xF6, 0x0E, 0x61, 0x35, 0x57, 0xB9, 0x86, 0xC1, 0x1D, 0x9E,
    0xE1, 0xF8, 0x98, 0x11, 0x69, 0xD9, 0x8E, 0x94, 0x9B, 0x1E, 0x87, 0xE9, 0xCE, 0x55, 0x28, 0xDF,
    0x8C, 0xA1, 0x89, 0x0D, 0xBF, 0xE6, 0x42, 0x68, 0x41, 0x99, 0x2D, 0x0F, 0xB0, 0x54, 0xBB, 0x16,
)

InvSbox = (
    0x52, 0x09, 0x6A, 0xD5, 0x30, 0x36, 0xA5, 0x38, 0xBF, 0x40, 0xA3, 0x9E, 0x81, 0xF3, 0xD7, 0xFB,
    0x7C, 0xE3, 0x39, 0x82, 0x9B, 0x2F, 0xFF, 0x87, 0x34, 0x8E, 0x43, 0x44, 0xC4, 0xDE, 0xE9, 0xCB,
    0x54, 0x7B, 0x94, 0x32, 0xA6, 0xC2, 0x23, 0x3D, 0xEE, 0x4C, 0x95, 0x0B, 0x42, 0xFA, 0xC3, 0x4E,
    0x08, 0x2E, 0xA1, 0x66, 0x28, 0xD9, 0x24, 0xB2, 0x76, 0x5B, 0xA2, 0x49, 0x6D, 0x8B, 0xD1, 0x25,
    0x72, 0xF8, 0xF6, 0x64, 0x86, 0x68, 0x98, 0x16, 0xD4, 0xA4, 0x5C, 0xCC, 0x5D, 0x65, 0xB6, 0x92,
    0x6C, 0x70, 0x48, 0x50, 0xFD, 0xED, 0xB9, 0xDA, 0x5E, 0x15, 0x46, 0x57, 0xA7, 0x8D, 0x9D, 0x84,
    0x90, 0xD8, 0xAB, 0x00, 0x8C, 0xBC, 0xD3, 0x0A, 0xF7, 0xE4, 0x58, 0x05, 0xB8, 0xB3, 0x45, 0x06,
    0xD0, 0x2C, 0x1E, 0x8F, 0xCA, 0x3F, 0x0F, 0x02, 0xC1, 0xAF, 0xBD, 0x03, 0x01, 0x13, 0x8A, 0x6B,
    0x3A, 0x91, 0x11, 0x41, 0x4F, 0x67, 0xDC, 0xEA, 0x97, 0xF2, 0xCF, 0xCE, 0xF0, 0xB4, 0xE6, 0x73,
    0x96, 0xAC, 0x74, 0x22, 0xE7, 0xAD, 0x35, 0x85, 0xE2, 0xF9, 0x37, 0xE8, 0x1C, 0x75, 0xDF, 0x6E,
    0x47, 0xF1, 0x1A, 0x71, 0x1D, 0x29, 0xC5, 0x89, 0x6F, 0xB7, 0x62, 0x0E, 0xAA, 0x18, 0xBE, 0x1B,
    0xFC, 0x56, 0x3E, 0x4B, 0xC6, 0xD2, 0x79, 0x20, 0x9A, 0xDB, 0xC0, 0xFE, 0x78, 0xCD, 0x5A, 0xF4,
    0x1F, 0xDD, 0xA8, 0x33, 0x88, 0x07, 0xC7, 0x31, 0xB1, 0x12, 0x10, 0x59, 0x27, 0x80, 0xEC, 0x5F,
    0x60, 0x51, 0x7F, 0xA9, 0x19, 0xB5, 0x4A, 0x0D, 0x2D, 0xE5, 0x7A, 0x9F, 0x93, 0xC9, 0x9C, 0xEF,
    0xA0, 0xE0, 0x3B, 0x4D, 0xAE, 0x2A, 0xF5, 0xB0, 0xC8, 0xEB, 0xBB, 0x3C, 0x83, 0x53, 0x99, 0x61,
    0x17, 0x2B, 0x04, 0x7E, 0xBA, 0x77, 0xD6, 0x26, 0xE1, 0x69, 0x14, 0x63, 0x55, 0x21, 0x0C, 0x7D,
)

Mixer = [
    [BitVector(hexstring="02"), BitVector(hexstring="03"),
     BitVector(hexstring="01"), BitVector(hexstring="01")],
    [BitVector(hexstring="01"), BitVector(hexstring="02"),
     BitVector(hexstring="03"), BitVector(hexstring="01")],
    [BitVector(hexstring="01"), BitVector(hexstring="01"),
     BitVector(hexstring="02"), BitVector(hexstring="03")],
    [BitVector(hexstring="03"), BitVector(hexstring="01"),
     BitVector(hexstring="01"), BitVector(hexstring="02")]
]

InvMixer = [
    [BitVector(hexstring="0E"), BitVector(hexstring="0B"),
     BitVector(hexstring="0D"), BitVector(hexstring="09")],
    [BitVector(hexstring="09"), BitVector(hexstring="0E"),
     BitVector(hexstring="0B"), BitVector(hexstring="0D")],
    [BitVector(hexstring="0D"), BitVector(hexstring="09"),
     BitVector(hexstring="0E"), BitVector(hexstring="0B")],
    [BitVector(hexstring="0B"), BitVector(hexstring="0D"),
     BitVector(hexstring="09"), BitVector(hexstring="0E")]
]


def key_hex_convertion_from_bin(x):
    x_bytes = x.to_bytes((x.bit_length() + 7) // 8, 'big')
    if len(x_bytes) < 16:
        x_bytes = x_bytes.rjust(16, b'\x01')
    elif len(x_bytes) > 16:
        x_bytes = x_bytes[:16]
    return list(x_bytes)


def key_hex_convertion_from_str(key_ascii):
    key = [ord(c) for c in key_ascii]
    if len(key) < 16:
        key += [0x01] * (16 - len(key))
    elif len(key) > 16:
        key = key[:16]
    return key


def pad_pkcs7(data):
    pad_len = 16 - len(data) % 16
    return data + bytes([pad_len] * pad_len)


def unpad_pkcs7(data):
    pad_len = data[-1]
    return data[:-pad_len]


def substitute_word(word):
    return [Sbox[b] for b in word]


def substitute_bytes(state):
    return [[Sbox[b] for b in row] for row in state]


def inverse_substitute_bytes(state):
    return [[InvSbox[b] for b in row] for row in state]


def rotate_word(word):
    return word[1:] + word[:1]


def key_schedule(key):
    w = [key[4*i:4*(i+1)] for i in range(4)]
    Rcon = [1]
    for i in range(1, 10):
        Rcon.append(BitVector(intVal=Rcon[i-1], size=8).gf_multiply_modular(
            BitVector(intVal=2, size=8), AES_modulus, 8).intValue())
    for i in range(4, 44):
        temp = w[i - 1]
        if i % 4 == 0:
            temp = substitute_word(rotate_word(temp))
            temp[0] ^= Rcon[i // 4 - 1]
        w.append([x ^ y for x, y in zip(w[i - 4], temp)])
    # for i in range(0, len(w), 4):
    #     block = w[i:i+4]
    #     print([[f"{byte:02x}" for byte in word] for word in block])
    return w


def add_round_key(state, round_key):
    return [[s ^ t for s, t in zip(state[i], round_key[i])] for i in range(4)]


def shift_rows(state):
    return [row[i:] + row[:i] for i, row in enumerate(state)]


def inverse_shift_rows(state):
    return [row[-i:] + row[:-i] for i, row in enumerate(state)]


def mix_columns(state):
    result = [[BitVector(intVal=0, size=8) for _ in range(4)]
              for _ in range(4)]
    for i in range(4):
        for j in range(4):
            for k in range(4):
                result[i][j] ^= Mixer[i][k].gf_multiply_modular(
                    BitVector(intVal=state[k][j], size=8), AES_modulus, 8)
    return [[val.intValue() for val in row] for row in result]


def inverse_mix_columns(state):
    result = [[BitVector(intVal=0, size=8) for _ in range(4)]
              for _ in range(4)]
    for i in range(4):
        for j in range(4):
            for k in range(4):
                result[i][j] ^= InvMixer[i][k].gf_multiply_modular(
                    BitVector(intVal=state[k][j], size=8), AES_modulus, 8)
    return [[val.intValue() for val in row] for row in result]


def bytes_to_state(block):
    return [[block[i + 4 * j] for j in range(4)] for i in range(4)]


def state_to_bytes(state):
    return bytes([state[i][j] for i in range(4) for j in range(4)])


def inverse_matrix(state):
    return [[state[j][i] for j in range(4)] for i in range(4)]


def encrypt_block(block, key_schedule):
    state = bytes_to_state(block)
    state = add_round_key(state, inverse_matrix(key_schedule[:4]))
    # print("\nRound 0:")
    # print("Key for this round:")
    # print(' '.join(
    #     f"{val:02X}" for row in key_schedule[:4] for val in row))
    # print("Encrypted text till now:")
    # print(' '.join(f"{b:02x}" for b in state_to_bytes(state)))
    for round in range(1, 10):
        # print(f"\nRound {round}:")
        # print("Key for this round:")
        # print(' '.join(
        #     f"{val:02X}" for row in key_schedule[4 * round: 4 * (round + 1)] for val in row))
        state = substitute_bytes(state)
        # print("Substituted text:")
        # print(' '.join(f"{b:02x}" for b in state_to_bytes(state)))
        state = shift_rows(state)
        # print("Shifted text:")
        # print(' '.join(f"{b:02x}" for b in state_to_bytes(state)))
        state = mix_columns(state)
        # print("Mixed text:")
        # print(' '.join(f"{b:02x}" for b in state_to_bytes(state)))
        state = add_round_key(state, inverse_matrix(
            key_schedule[4 * round: 4 * (round + 1)]))
        # print("Encrypted text till now:")
        # print(' '.join(f"{b:02x}" for b in state_to_bytes(state)))
    # print("\nFinal Round:")
    # print("Key for this round:")
    # print(' '.join(
    #     f"{val:02X}" for row in key_schedule[40:44] for val in row))
    state = substitute_bytes(state)
    # print("Substituted text:")
    # print(' '.join(f"{b:02x}" for b in state_to_bytes(state)))
    state = shift_rows(state)
    # print("Shifted text:")
    # print(' '.join(f"{b:02x}" for b in state_to_bytes(state)))
    state = add_round_key(state, inverse_matrix(key_schedule[40:44]))
    # print("Encrypted text till now:")
    # print(' '.join(f"{b:02x}" for b in state_to_bytes(state)))
    return state_to_bytes(inverse_matrix(state))


def aes_cbc_encrypt(plaintext, key):
    key_schedule_start = time.time()
    key_scheduled = key_schedule(key)
    key_schedule_time = time.time() - key_schedule_start
    encryption_start = time.time()
    plaintext = pad_pkcs7(plaintext)
    iv = os.urandom(16)
    previous = iv
    ciphertext = b''
    for i in range(0, len(plaintext), 16):
        block = plaintext[i:i+16]
        xored = bytes([b ^ p for b, p in zip(block, previous)])
        # xored = block
        encrypted = encrypt_block(xored, key_scheduled)
        ciphertext += encrypted
        # print("Encrypted block:")
        # print(' '.join(f"{b:02x}" for b in encrypted))
        previous = encrypted
    encryption_time = time.time() - encryption_start
    return iv + ciphertext, key_schedule_time * 1000, encryption_time * 1000


def encrypt_block2(block, key_schedule):
    state = bytes_to_state(block)
    state = add_round_key(state, inverse_matrix(key_schedule[:4]))
    for round in range(1, 10):
        state = substitute_bytes(state)
        state = shift_rows(state)
        state = mix_columns(state)
        state = add_round_key(state, inverse_matrix(
            key_schedule[4 * round: 4 * (round + 1)]))
    state = substitute_bytes(state)
    state = shift_rows(state)
    state = add_round_key(state, inverse_matrix(key_schedule[40:44]))
    return state_to_bytes(inverse_matrix(state))


def decrypt_block(block, key_schedule):
    state = bytes_to_state(block)
    state = add_round_key(state, inverse_matrix(key_schedule[40:44]))
    # state = inv_shift_rows(state)
    # state = inv_sub_bytes(state)
    for rnd in range(9, 0, -1):
        state = inverse_shift_rows(state)
        state = inverse_substitute_bytes(state)
        state = add_round_key(state, inverse_matrix(
            key_schedule[4 * rnd: 4 * (rnd + 1)]))
        state = inverse_mix_columns(state)
    state = inverse_shift_rows(state)
    state = inverse_substitute_bytes(state)
    state = add_round_key(state, inverse_matrix(key_schedule[:4]))
    return state_to_bytes(inverse_matrix(state))


def aes_cbc_decrypt(ciphertext, key):
    key_scheduled = key_schedule(key)
    decryption_start = time.time()
    iv = ciphertext[:16]
    ciphertext = ciphertext[16:]
    previous = iv
    decrypted = b''
    for i in range(0, len(ciphertext), 16):
        block = ciphertext[i:i+16]
        decrypted_block = decrypt_block(block, key_scheduled)
        decrypted += bytes([b ^ p for b, p in zip(decrypted_block, previous)])
        previous = block
    decryption_time = time.time() - decryption_start
    return unpad_pkcs7(decrypted), decryption_time * 1000


# -------------------------------------------------------------------------- #
if __name__ == '__main__':
    with open(input_file, 'rb') as f:
        plaintext = f.read()
        
    aes_key = key_hex_convertion_from_str(key)

    ciphertext, ktime, etime = aes_cbc_encrypt(plaintext, aes_key)

    print("Key:")
    print("In ASCII:", key)
    print("In HEX:", ' '.join(f"{ord(c):02x}" for c in key))

    print("\nPlain Text:")
    try:
        print("In ASCII:", plaintext.decode())
    except UnicodeDecodeError:
        print("UnicodeDecodeError: Cannot decode plaintext to ASCII.")
    print("In HEX:", ' '.join(f"{b:02x}" for b in plaintext))

    padded = pad_pkcs7(plaintext)
    try:
        print("In ASCII (After Padding):", padded.decode())
    except UnicodeDecodeError:
        print("UnicodeDecodeError: Cannot decode padded data to ASCII.")
    print("In HEX (After Padding):", ' '.join(f"{b:02x}" for b in padded))

    print("\nCiphered Text:")
    print("In HEX:", ' '.join(f"{b:02x}" for b in ciphertext))
    print("In ASCII:", ''.join(chr(b) if 32 <=
          b <= 126 else '.' for b in ciphertext))

    with open(encrypted_file, 'wb') as f:
        f.write(ciphertext)

    with open(encrypted_file, 'rb') as f:
        ciphertext = f.read()

    decrypted_text, dtime = aes_cbc_decrypt(ciphertext, aes_key)
    print("\nDecrypted Text:")
    try:
        print("In ASCII:", decrypted_text.decode())
    except UnicodeDecodeError:
        print("UnicodeDecodeError: Cannot decode decrypted text to ASCII.")
    print("In HEX:", ' '.join(f"{b:02x}" for b in decrypted_text))

    with open(decrypted_file, 'wb') as f:
        f.write(decrypted_text)

    print("\nExecution Time Details:")
    print(f"Key Schedule Time: {ktime} ms")
    print(f"Encryption Time: {etime} ms")
    print(f"Decryption Time: {dtime} ms")
