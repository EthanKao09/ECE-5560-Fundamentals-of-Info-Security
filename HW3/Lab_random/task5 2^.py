# big_key_stream.py — write a key of size 2^n bytes without huge RAM spikes
import os, sys

n = int(sys.argv[1]) if len(sys.argv) > 1 else 24  # default 2^24 = 16 MiB
total = 1 << n
chunk = 1 << 20  # 1 MiB
written = 0
with open(f"key_2pow{n}.bin", "wb") as f:
    while written < total:
        to_write = min(chunk, total - written)
        f.write(os.urandom(to_write))
        written += to_write
print(f"Wrote {total} bytes to key_2pow{n}.bin")
