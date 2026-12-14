# task5_pow2.py
# Modified from task5.py to generate 2^n random bytes
# using os.urandom() and print the result in hexadecimal.

import os
import math

# Ask user for exponent n
n = int(input("Enter n to generate 2^n bytes of random data: "))

# Compute size in bytes
size = 2 ** n
print(f"\nGenerating {size} bytes ({size * 8} bits)...\n")

# Generate random bytes
key = os.urandom(size)

# Print as hex (truncate if huge)
if size <= 64:
    print("Random key (hex):", key.hex())
else:
    print("Random key (first 128 hex chars):", key.hex()[:128], "...")
    print(f"Total length of key: {len(key)} bytes")

# Optional: save to file for verification
with open("random_key.bin", "wb") as f:
    f.write(key)

print("\nKey saved to 'random_key.bin'")
