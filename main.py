<<<<<<< HEAD
"""
AES-GCM (Galois/Counter Mode) Educational Implementation
This implementation prioritizes clarity and educational value over performance.
"""

from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
import struct


class AESGCM_Educational:
    """
    Educational AES-GCM implementation with detailed logging.
    Uses PyCryptodome for AES primitive, implements GCM mode from scratch.
    """

    def __init__(self, key, verbose=True):
        """
        Initialize AES-GCM with a key.

        Args:
            key: bytes, 16/24/32 bytes (128/192/256 bit key)
            verbose: bool, print detailed steps
        """
        if len(key) not in [16, 24, 32]:
            raise ValueError("Key must be 16, 24, or 32 bytes")

        self.key = key
        self.verbose = verbose
        self.cipher = AES.new(key, AES.MODE_ECB)

        # Step 1: Generate hash subkey H
        self.H = self._generate_hash_subkey()

        if self.verbose:
            print("\n" + "=" * 70)
            print("AES-GCM INITIALIZATION")
            print("=" * 70)
            print(f"Key size: {len(key) * 8} bits")
            print(f"Hash subkey H: {self.H.hex()}")

    def _generate_hash_subkey(self):
        """
        Generate hash subkey H by encrypting a block of zeros.
        H = AES_K(0^128)
        """
        zero_block = bytes(16)
        H = self.cipher.encrypt(zero_block)
        return H

    def _inc32(self, counter):
        """
        Increment the rightmost 32 bits of counter (big-endian).
        Used for counter mode.
        """
        # Split into 96-bit IV and 32-bit counter
        iv_part = counter[:12]
        counter_part = struct.unpack('>I', counter[12:])[0]
        counter_part = (counter_part + 1) & 0xFFFFFFFF
        return iv_part + struct.pack('>I', counter_part)

    def _xor_bytes(self, a, b):
        """XOR two byte strings of equal length."""
        return bytes(x ^ y for x, y in zip(a, b))

    def _pad_to_block(self, data):
        """Pad data to 16-byte blocks with zeros."""
        remainder = len(data) % 16
        if remainder != 0:
            return data + bytes(16 - remainder)
        return data

    def _gf_multiply(self, x, y):
        """
        Multiply two elements in GF(2^128).
        This is the core operation for GHASH.

        Process:
        1. Treat 128-bit blocks as polynomials
        2. Multiply polynomials
        3. Reduce modulo the irreducible polynomial:
           x^128 + x^7 + x^2 + x + 1
        """
        # Convert bytes to integers
        x_int = int.from_bytes(x, 'big')
        y_int = int.from_bytes(y, 'big')

        result = 0

        # Polynomial multiplication in GF(2^128)
        for i in range(128):
            if y_int & 1:
                result ^= x_int

            # Check if x_int will overflow when shifted
            overflow = x_int & 1
            x_int >>= 1

            # If overflow, XOR with R (reduction polynomial)
            # R = 11100001 || 0^120 (in big-endian)
            if overflow:
                result ^= 0xE1000000000000000000000000000000

            y_int >>= 1

        return result.to_bytes(16, 'big')

    def _ghash(self, H, data):
        """
        GHASH authentication function.

        Process:
        1. Split data into 128-bit blocks
        2. For each block: Y_i = (Y_{i-1} ⊕ X_i) • H
        3. Return final Y_n

        Args:
            H: Hash subkey (16 bytes)
            data: Input data (must be multiple of 16 bytes)
        """
        Y = bytes(16)  # Start with zero

        # Process each 16-byte block
        for i in range(0, len(data), 16):
            block = data[i:i + 16]
            # Y_i = (Y_{i-1} ⊕ X_i) • H
            Y = self._xor_bytes(Y, block)
            Y = self._gf_multiply(Y, H)

            if self.verbose and i < 48:  # Show first few blocks
                print(f"  GHASH block {i // 16 + 1}: {block.hex()}")

        return Y

    def _counter_mode_encrypt(self, counter, plaintext):
        """
        Counter (CTR) mode encryption.

        Process:
        1. For each block, encrypt counter to get keystream
        2. XOR keystream with plaintext block
        3. Increment counter for next block
        """
        ciphertext = b''

        if self.verbose:
            print("\nCOUNTER MODE ENCRYPTION:")
            print("-" * 70)

        for i in range(0, len(plaintext), 16):
            # Get plaintext block (may be less than 16 bytes for last block)
            pt_block = plaintext[i:i + 16]

            # Encrypt counter to get keystream
            keystream = self.cipher.encrypt(counter)

            # XOR with plaintext (only up to length of plaintext block)
            ct_block = self._xor_bytes(pt_block, keystream[:len(pt_block)])
            ciphertext += ct_block

            if self.verbose and i < 48:  # Show first few blocks
                print(f"Block {i // 16 + 1}:")
                print(f"  Counter:    {counter.hex()}")
                print(f"  Keystream:  {keystream[:len(pt_block)].hex()}")
                print(f"  Plaintext:  {pt_block.hex()}")
                print(f"  Ciphertext: {ct_block.hex()}")

            # Increment counter
            counter = self._inc32(counter)

        return ciphertext

    def encrypt(self, nonce, plaintext, aad=b''):
        """
        Encrypt with AES-GCM.

        Args:
            nonce: 12 bytes (96 bits) recommended
            plaintext: bytes to encrypt
            aad: Additional Authenticated Data (authenticated but not encrypted)

        Returns:
            (ciphertext, tag) tuple
        """
        if len(nonce) != 12:
            raise ValueError("Nonce should be 12 bytes (96 bits)")

        if self.verbose:
            print("\n" + "=" * 70)
            print("AES-GCM ENCRYPTION")
            print("=" * 70)
            print(f"Nonce (IV):  {nonce.hex()}")
            print(f"Plaintext:   {plaintext.hex()}")
            print(f"AAD:         {aad.hex() if aad else '(none)'}")

        # Construct initial counter block J_0
        # J_0 = nonce || 0^31 || 1
        J_0 = nonce + struct.pack('>I', 0)

        if self.verbose:
            print(f"\nInitial counter J_0: {J_0.hex()}")

        # First counter for encryption (J_0 + 1)
        counter = self._inc32(J_0)

        # Step 2: CTR mode encryption
        ciphertext = self._counter_mode_encrypt(counter, plaintext)

        # Step 3: GHASH authentication
        if self.verbose:
            print("\nGHASH AUTHENTICATION:")
            print("-" * 70)

        # Prepare data for GHASH: AAD || Ciphertext || Lengths
        # All padded to 16-byte blocks
        aad_padded = self._pad_to_block(aad)
        ciphertext_padded = self._pad_to_block(ciphertext)

        # Length block: len(AAD) in bits || len(Ciphertext) in bits
        lengths = struct.pack('>QQ', len(aad) * 8, len(ciphertext) * 8)

        ghash_input = aad_padded + ciphertext_padded + lengths

        if self.verbose:
            print(f"AAD length: {len(aad)} bytes")
            print(f"Ciphertext length: {len(ciphertext)} bytes")
            print(f"Length block: {lengths.hex()}")

        # Compute GHASH
        S = self._ghash(self.H, ghash_input)

        if self.verbose:
            print(f"GHASH output S: {S.hex()}")

        # Step 4: Generate authentication tag
        # Tag = S ⊕ AES_K(J_0)
        tag_mask = self.cipher.encrypt(J_0)
        tag = self._xor_bytes(S, tag_mask)

        if self.verbose:
            print(f"\nTAG GENERATION:")
            print("-" * 70)
            print(f"GHASH(H, data): {S.hex()}")
            print(f"AES_K(J_0):     {tag_mask.hex()}")
            print(f"Tag (S ⊕ mask): {tag.hex()}")
            print("\n" + "=" * 70)
            print(f"FINAL CIPHERTEXT: {ciphertext.hex()}")
            print(f"FINAL TAG:        {tag.hex()}")
            print("=" * 70)

        return ciphertext, tag

    def decrypt(self, nonce, ciphertext, tag, aad=b''):
        """
        Decrypt and verify with AES-GCM.

        Args:
            nonce: 12 bytes (same as used for encryption)
            ciphertext: encrypted data
            tag: authentication tag
            aad: Additional Authenticated Data (must match encryption)

        Returns:
            plaintext if tag is valid

        Raises:
            ValueError if authentication fails
        """
        if self.verbose:
            print("\n" + "=" * 70)
            print("AES-GCM DECRYPTION & VERIFICATION")
            print("=" * 70)
            print(f"Nonce:       {nonce.hex()}")
            print(f"Ciphertext:  {ciphertext.hex()}")
            print(f"Received tag: {tag.hex()}")

        # Recompute tag to verify
        J_0 = nonce + struct.pack('>I', 0)

        # Prepare GHASH input (same as encryption)
        aad_padded = self._pad_to_block(aad)
        ciphertext_padded = self._pad_to_block(ciphertext)
        lengths = struct.pack('>QQ', len(aad) * 8, len(ciphertext) * 8)
        ghash_input = aad_padded + ciphertext_padded + lengths

        # Compute expected tag
        S = self._ghash(self.H, ghash_input)
        tag_mask = self.cipher.encrypt(J_0)
        expected_tag = self._xor_bytes(S, tag_mask)

        if self.verbose:
            print(f"\nComputed tag: {expected_tag.hex()}")

        # Constant-time comparison
        tags_match = self._constant_time_compare(tag, expected_tag)

        if not tags_match:
            if self.verbose:
                print("\n❌ AUTHENTICATION FAILED! Tag mismatch!")
                print("=" * 70)
            raise ValueError("Authentication failed: tag mismatch")

        if self.verbose:
            print("✅ AUTHENTICATION SUCCESSFUL!")

        # Decrypt using CTR mode (same as encryption due to XOR)
        counter = self._inc32(J_0)
        plaintext = self._counter_mode_encrypt(counter, ciphertext)

        if self.verbose:
            print(f"\nDecrypted plaintext: {plaintext.hex()}")
            print("=" * 70)

        return plaintext

    def _constant_time_compare(self, a, b):
        """Constant-time comparison to prevent timing attacks."""
        if len(a) != len(b):
            return False
        result = 0
        for x, y in zip(a, b):
            result |= x ^ y
        return result == 0


def demo_basic():
    """Basic demonstration of AES-GCM."""
    print("\n" + "=" * 70)
    print("DEMO 1: BASIC AES-GCM ENCRYPTION")
    print("=" * 70)

    # Generate random key and nonce
    key = get_random_bytes(16)  # 128-bit key
    nonce = get_random_bytes(12)  # 96-bit nonce

    # Create cipher
    gcm = AESGCM_Educational(key, verbose=True)

    # Encrypt
    plaintext = b"Hello, AES-GCM!"
    ciphertext, tag = gcm.encrypt(nonce, plaintext)

    # Decrypt
    decrypted = gcm.decrypt(nonce, ciphertext, tag)

    assert decrypted == plaintext
    print("\n✅ Decryption successful! Plaintext matches.")


def demo_with_aad():
    """Demonstration with Additional Authenticated Data."""
    print("\n\n" + "=" * 70)
    print("DEMO 2: AES-GCM WITH ADDITIONAL AUTHENTICATED DATA (AAD)")
    print("=" * 70)
    print("\nAAD is authenticated but NOT encrypted (like packet headers)")

    key = get_random_bytes(16)
    nonce = get_random_bytes(12)

    gcm = AESGCM_Educational(key, verbose=True)

    plaintext = b"Secret message"
    aad = b"Packet Header: seq=123, src=192.168.1.1"

    print(f"\nAAD will be authenticated but sent in cleartext:")
    print(f"AAD: {aad.decode()}")

    ciphertext, tag = gcm.encrypt(nonce, plaintext, aad)
    decrypted = gcm.decrypt(nonce, ciphertext, tag, aad)

    assert decrypted == plaintext
    print("\n✅ Authentication and decryption successful!")


def demo_tampering():
    """Demonstration of tampering detection."""
    print("\n\n" + "=" * 70)
    print("DEMO 3: TAMPERING DETECTION")
    print("=" * 70)

    key = get_random_bytes(16)
    nonce = get_random_bytes(12)

    gcm = AESGCM_Educational(key, verbose=False)

    plaintext = b"Original message"
    ciphertext, tag = gcm.encrypt(nonce, plaintext)

    print(f"\nOriginal ciphertext: {ciphertext.hex()}")

    # Tamper with ciphertext (flip one bit)
    tampered = bytearray(ciphertext)
    tampered[0] ^= 0x01  # Flip one bit
    tampered = bytes(tampered)

    print(f"Tampered ciphertext: {tampered.hex()}")
    print("\nAttempting to decrypt tampered ciphertext...")

    try:
        gcm.decrypt(nonce, tampered, tag)
        print("❌ ERROR: Should have detected tampering!")
    except ValueError as e:
        print(f"✅ Tampering detected: {e}")


def demo_network_packet():
    """Simulate encrypting a network packet."""
    print("\n\n" + "=" * 70)
    print("DEMO 4: SIMULATING TLS/NETWORK PACKET ENCRYPTION")
    print("=" * 70)

    key = get_random_bytes(16)
    nonce = get_random_bytes(12)

    # Simulate TLS record
    tls_header = b'\x17\x03\x03\x00\x20'  # Type, Version, Length
    http_data = b"GET /api/data HTTP/1.1\r\nHost: example.com\r\n"

    print("\nTLS Record Structure:")
    print(f"Header (AAD):  {tls_header.hex()} (authenticated, not encrypted)")
    print(f"Payload:       {http_data[:30]}... (encrypted)")

    gcm = AESGCM_Educational(key, verbose=False)

    # Encrypt with header as AAD
    ciphertext, tag = gcm.encrypt(nonce, http_data, aad=tls_header)

    print(f"\nEncrypted packet:")
    print(f"Nonce:       {nonce.hex()}")
    print(f"Ciphertext:  {ciphertext.hex()}")
    print(f"Tag:         {tag.hex()}")

    # Verify decryption
    decrypted = gcm.decrypt(nonce, ciphertext, tag, aad=tls_header)
    assert decrypted == http_data
    print("\n✅ Packet decrypted and verified successfully!")


def interactive_mode():
    """Interactive terminal mode."""
    print("\n" + "=" * 70)
    print("AES-GCM INTERACTIVE MODE")
    print("=" * 70)

    # Get key
    print("\n1. Key setup")
    key_choice = input("Use random key? (y/n): ").lower()
    if key_choice == 'y':
        key_size = int(input("Key size (128/192/256 bits): "))
        key = get_random_bytes(key_size // 8)
        print(f"Generated key: {key.hex()}")
    else:
        key_hex = input("Enter key (hex): ")
        key = bytes.fromhex(key_hex)

    gcm = AESGCM_Educational(key, verbose=True)

    # Get plaintext
    print("\n2. Message")
    plaintext = input("Enter message to encrypt: ").encode()

    # Get AAD
    use_aad = input("Include Additional Authenticated Data? (y/n): ").lower()
    aad = b''
    if use_aad == 'y':
        aad = input("Enter AAD: ").encode()

    # Generate nonce
    nonce = get_random_bytes(12)
    print(f"\nGenerated nonce: {nonce.hex()}")

    # Encrypt
    ciphertext, tag = gcm.encrypt(nonce, plaintext, aad)

    # Ask if user wants to decrypt
    print("\n" + "-" * 70)
    decrypt_choice = input("\nDecrypt the message? (y/n): ").lower()
    if decrypt_choice == 'y':
        decrypted = gcm.decrypt(nonce, ciphertext, tag, aad)
        print(f"\nDecrypted message: {decrypted.decode()}")


def main():
    """Main menu."""
    while True:
        print("\n" + "=" * 70)
        print("AES-GCM EDUCATIONAL TERMINAL PROGRAM")
        print("=" * 70)
        print("\nChoose a demo:")
        print("1. Basic AES-GCM encryption/decryption")
        print("2. Encryption with Additional Authenticated Data (AAD)")
        print("3. Tampering detection demonstration")
        print("4. Network packet simulation (TLS-like)")
        print("5. Interactive mode")
        print("6. Run all demos")
        print("0. Exit")

        choice = input("\nEnter choice: ").strip()

        if choice == '1':
            demo_basic()
        elif choice == '2':
            demo_with_aad()
        elif choice == '3':
            demo_tampering()
        elif choice == '4':
            demo_network_packet()
        elif choice == '5':
            interactive_mode()
        elif choice == '6':
            demo_basic()
            demo_with_aad()
            demo_tampering()
            demo_network_packet()
        elif choice == '0':
            print("\nExiting...")
            break
        else:
            print("Invalid choice!")

        input("\nPress Enter to continue...")


if __name__ == "__main__":
    1

    try:
        main()
    except KeyboardInterrupt:
        print("\n\nInterrupted by user. Exiting...")
    except Exception as e:
        print(f"\nError: {e}")
        import traceback

        traceback.print_exc()
=======
# string = 'I love coding'
# reversed_words = [word[::-1] for word in string.split()]
# result = ' '.join(reversed_words)
# print(result)
#
#
# string = '{[()]}'
# stack = string.split()
#
#
# # implementing queues using stack
#
#
# class QueueUsingStacks:
#     def __init__(self):
#         self.stack1 = []
#         self.stack2 = []
#
#     def enqueue(self,item):
#         self.stack1.append(item)
#
#     def dequeue(self):
#         if self.stack1 == [] and self.stack2 == []:
#             return "Queue is empty"
#         if self.stack2 == []:
#             while(self.stack1[-1] != ''):
#                 temp = self.stack1.pop()
#                 self.stack2.append(temp)
#         return self.stack2.pop()
#
#     def empty(self):
#         return self.stack1 == [] and self.stack2 == []
#
#     def size(self):
#         return len(self.stack1)
#
#
# if __name__ == "__main__":
#     queue = QueueUsingStacks()
#     queue.enqueue(1)
#     queue.enqueue(2)
#     queue.enqueue(3)
#
#     print(f"Size: {queue.size()}")
#     print(f"Empty: {queue.empty()}")
#
#     # Test dequeue
#     print(f"Dequeued: {queue.dequeue()}")
#     print(f"Dequeued: {queue.dequeue()}")
#
#     # Add more items
#     queue.enqueue(4)
#     queue.enqueue(5)
#
#     print(f"Size: {queue.size()}")  # Should be 3
#     print(f"Dequeued: {queue.dequeue()}")  # Should be 3
#     print(f"Dequeued: {queue.dequeue()}")  # Should be 4
#     print(f"Dequeued: {queue.dequeue()}")  # Should be 5
#
#     print(f"Empty: {queue.empty()}")  # Should be True
#     print(f"Dequeued: {queue.dequeue()}")  #
# Create an instance of PrintingJob
#
# class PrintingJob:
#     def __init__(self):
#         self.queue = []
#
#     def add_job(self, filename, user_id):
#         job = (filename, user_id)
#         self.queue.append(job)
#         print(f'File {filename} of {user_id} added to queue')
#
#     def get_next_job(self):
#         if len(self.queue) == 0:
#             return "Empty queue. No jobs found"
#         else:
#             return self.queue[0]
#
#     def mark_job_completed(self):
#         if len(self.queue) > 0:
#             job = self.queue.pop(0)
#             print(f'File {job[0]} of {job[1]} marked complete')
#         else:
#             print("No job to mark complete")
#
#     def get_pending_jobs_count(self):
#        return len(self.queue)
#
#
# # Create an instance of PrintingJob
# printer = PrintingJob()
#
# # Add jobs
# printer.add_job("document1.pdf", "user1")
# printer.add_job("image2.png", "user2")
#
# # Check next job
# print("Next job:", printer.get_next_job())
#
# # Check pending jobs count
# print("Pending jobs:", printer.get_pending_jobs_count())
#
# # Mark one job as completed
# printer.mark_job_completed()
#
# # Check next job again
# print("Next job:", printer.get_next_job())
#
# # Final count
# print("Pending jobs:", printer.get_pending_jobs_count())


# define a simplified order processing new orders arrive continuously and the
# Orders need to be processed by a limited number of workers simulated
# the urgent orders must be processed before regular orders

#  MICROSOFT CRACKED


# class ProcessingOrders:
#     def __init__(self):
#         self.urgent_orders = []
#         self.normal_orders = []
# 
#     def addOrder(self, order, isUrgent: bool):
#         if isUrgent:
#             self.urgent_orders.append(order)
#         else:
#             self.normal_orders.append(order)
# 
#     def processOrder(self):
#         if self.urgent_orders:
#             while self.urgent_orders:
#                 urgent_order = self.urgent_orders.pop(0)
#                 print(f'{urgent_order}: removed (urgent)')
#         elif self.normal_orders:
#             while self.normal_orders:
#                 normal_order = self.normal_orders.pop(0)
#                 print(f'{normal_order}: removed (normal)')
#         else:
#             print("No orders to process")
# 
#     def checkNoOrder(self):
#         return not self.urgent_orders and not self.normal_orders
# 
# 
# orders = ProcessingOrders()
# 
# orders.addOrder("Order1", True)
# orders.addOrder("Order2", False)
# orders.addOrder("Order3", True)
# #
# # print("Any orders left?", not orders.checkNoOrder())
# 
# orders.processOrder()
# 
# print("Any orders left?", not orders.checkNoOrder())
# orders.processOrder()
# 
# print("Any orders left?", not orders.checkNoOrder())
# 
# orders.processOrder()
# 
# print("Any orders left?", not orders.checkNoOrder())

# g = {
#     'a':['b','c'],
#     'b':['a','d'],
#     'c':['a'],
#     'd':['b'],
# }
#

g = {}

g['a'] = []
g['b'] = []
g['c'] = []
g['d'] = []

g['a'].append('b')
g['a'].append('c')
g['b'].append('d')
g['b'].append('a')
g['c'].append('a')
g['d'].append('c')

print(g)

class Graph:
    def __init__(self):
        self.graph = {}
    def newVertex(self, what):
        if what not in self.graph:
            self.graph[what] = []
        return self.graph[what]

    def addEdge(self, where, what):

        if where not in self.graph:
            self.graph[where] = []
        self.graph[where].append(what)

        if what not in self.graph:
            self.graph[what] = []

        return self.graph

    def printGraph(self):
        print(self.graph)


g = Graph()
g.addEdge('a', 'b')
g.addEdge('a', 'c')
g.addEdge('b', 'a')
g.addEdge('b', 'd')
g.addEdge('c', 'a')
g.addEdge('d', 'c')
g.newVertex("e")


g.printGraph()


# class SearchInGraph:
#     def __init__(self):
#         self.graph = {}
#
#     def addEdge(self, where, what):

from collections import deque

class SearchInGraph:
    def __init__(self):
        self.graph = {}

    def addEdge(self, where, what):
        if where not in self.graph:
            self.graph[where] = []
        self.graph[where].append(what)

        if what not in self.graph:
            self.graph[what] = []  # Ensure all nodes exist

    def bfs(self, start):
        visited = set()
        queue = deque([start])

        print("BFS Traversal:")
        while queue:
            vertex = queue.popleft()
            if vertex not in visited:
                print(vertex, end=' ')
                visited.add(vertex)
                queue.extend([neighbor for neighbor in self.graph[vertex] if neighbor not in visited])
        print()

    def dfs_iterative(self, start):
        visited = set()
        stack = [start]

        print("DFS (iterative) Traversal:")
        while stack:
            vertex = stack.pop()
            if vertex not in visited:
                print(vertex, end=' ')
                visited.add(vertex)
                # Reverse to simulate recursive behavior (left children visited first)
                stack.extend(reversed(self.graph[vertex]))
        print()

    def printGraph(self):
        print("Graph adjacency list:")
        for vertex in self.graph:
            print(f"{vertex}: {self.graph[vertex]}")

g = SearchInGraph()
g.addEdge('a', 'b')
g.addEdge('a', 'c')
g.addEdge('b', 'd')
g.addEdge('c', 'e')
g.addEdge('e', 'f')
g.printGraph()
g.bfs('a')
g.dfs_iterative('a')
g.dfs_iterative('a')
>>>>>>> 9cb19db (basic implementation)
