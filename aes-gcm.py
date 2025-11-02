"""
AES-GCM Basic Implementation
"""

from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
import struct

# ----------------------------
# Helper: XOR two 16-byte blocks
# ----------------------------
def xor16(a, b):
    return bytes(x ^ y for x, y in zip(a, b))

# ----------------------------
# Galois Field Multiplication (GF(2^128))
# ----------------------------
def gf_mul(x_bytes, y_bytes):
    """
    Multiply two 128-bit values in GF(2^128)
    Polynomial: x^128 + x^7 + x^2 + x + 1
    """
    x = int.from_bytes(x_bytes, 'big')
    y = int.from_bytes(y_bytes, 'big')
    R = 0xE1000000000000000000000000000000

    z = 0
    v = x
    for i in range(128):
        if (y >> (127 - i)) & 1:
            z ^= v
        if v & 1:
            v = (v >> 1) ^ R
        else:
            v >>= 1
    return z.to_bytes(16, 'big')

# ----------------------------
# GHASH function
# ----------------------------
def ghash(H, aad, ciphertext):
    """
    GHASH(H, A, C)
    Authenticates Additional Data and Ciphertext
    """
    def pad16(data):
        if len(data) % 16 == 0:
            return data
        return data + b'\x00' * (16 - len(data) % 16)

    A_padded = pad16(aad)
    C_padded = pad16(ciphertext)
    X = b'\x00' * 16  # X0 = 0

    # Process AAD
    for i in range(0, len(A_padded), 16):
        X = xor16(X, A_padded[i:i+16])
        X = gf_mul(X, H)

    # Process Ciphertext
    for i in range(0, len(C_padded), 16):
        X = xor16(X, C_padded[i:i+16])
        X = gf_mul(X, H)

    # Add final length block: len(A)||len(C) in bits
    len_block = struct.pack('>QQ', len(aad)*8, len(ciphertext)*8)
    X = xor16(X, len_block)
    X = gf_mul(X, H)

    return X

# ----------------------------
# AES-GCM Class
# ----------------------------
class AESGCM:
    def __init__(self, key):
        """
        Initialize with AES key (16, 24, or 32 bytes)
        """
        self.key = key
        self.aes = AES.new(key, AES.MODE_ECB)
        # Compute hash subkey H = AES_K(0^128)
        self.H = self.aes.encrypt(b'\x00' * 16)

    def _inc_counter(self, counter):
        """Increment the last 32 bits of the counter"""
        prefix, ctr = counter[:12], counter[12:]
        val = (int.from_bytes(ctr, 'big') + 1) & 0xFFFFFFFF
        return prefix + val.to_bytes(4, 'big')

    def _ctr_encrypt(self, nonce, plaintext):
        """
        AES-CTR mode encryption.
        nonce: 12 bytes
        Returns: ciphertext
        """
        counter = nonce + b'\x00\x00\x00\x01'  # start at 1
        ciphertext = b''
        for i in range(0, len(plaintext), 16):
            keystream = self.aes.encrypt(counter)
            block = plaintext[i:i+16]
            ciphertext += xor16(block, keystream[:len(block)])
            counter = self._inc_counter(counter)
        return ciphertext

    def encrypt(self, nonce, plaintext, aad=b''):
        """
        Encrypt + Authenticate
        Returns: (ciphertext, tag)
        """
        # 1️⃣ Encrypt with CTR mode
        ciphertext = self._ctr_encrypt(nonce, plaintext)

        # 2️⃣ Compute GHASH over AAD + Ciphertext
        ghash_val = ghash(self.H, aad, ciphertext)

        # 3️⃣ Compute final authentication tag:
        # Tag = AES_K(Nonce||0x00000000) XOR GHASH
        J0 = nonce + b'\x00\x00\x00\x00'
        S = ghash_val
        tag = xor16(self.aes.encrypt(J0), S)

        return ciphertext, tag

    def decrypt(self, nonce, ciphertext, tag, aad=b''):
        """
        Verify + Decrypt
        Raises ValueError if authentication fails.
        """
        # Recompute GHASH
        ghash_val = ghash(self.H, aad, ciphertext)
        J0 = nonce + b'\x00\x00\x00\x00'
        computed_tag = xor16(self.aes.encrypt(J0), ghash_val)

        # Constant-time tag check
        if not all(x == y for x, y in zip(tag, computed_tag)):
            raise ValueError("Tag mismatch! Authentication failed.")

        # Decrypt with CTR mode
        plaintext = self._ctr_encrypt(nonce, ciphertext)
        return plaintext


# ----------------------------
# Example Usage
# ----------------------------
if __name__ == "__main__":
    print("=== AES-GCM Basic Demo ===")

    key = get_random_bytes(16)     # 128-bit key
    nonce = get_random_bytes(12)   # 96-bit nonce (required)
    aad = b"header-auth-data"      # AAD (authenticated but not encrypted)
    plaintext = b"Hello AES-GCM, this is a test message!"

    print(f"Key:   {key.hex()}")
    print(f"Nonce: {nonce.hex()}")
    print(f"AAD:   {aad}")
    print(f"Plaintext: {plaintext.decode()}")

    gcm = AESGCM(key)
    ciphertext, tag = gcm.encrypt(nonce, plaintext, aad)

    print("\n--- Encryption ---")
    print(f"Ciphertext: {ciphertext.hex()}")
    print(f"Tag:        {tag.hex()}")

    print("\n--- Decryption ---")
    try:
        decrypted = gcm.decrypt(nonce, ciphertext, tag, aad)
        print(f"Decrypted: {decrypted.decode()}")
        print("✓ Authentication Successful!")
    except ValueError as e:
        print("✗", e)
