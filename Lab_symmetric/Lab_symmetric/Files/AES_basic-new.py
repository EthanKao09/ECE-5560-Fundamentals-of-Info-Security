# Task 3: AES-256 CBC (PKCS7) + OFB (manual keystream for compatibility)
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from typing import Optional

BLOCK = 16  # AES block size

# ---------- Helpers ----------
def pkcs7_pad(b: bytes, bs: int = BLOCK) -> bytes:
    pad = bs - (len(b) % bs)
    return b + bytes([pad]) * pad

def pkcs7_unpad(b: bytes, bs: int = BLOCK) -> bytes:
    if len(b) == 0 or len(b) % bs != 0:
        raise ValueError("Invalid padded length")
    pad = b[-1]
    if pad < 1 or pad > bs or b[-pad:] != bytes([pad]) * pad:
        raise ValueError("Bad PKCS7 padding")
    return b[:-pad]

def hb(x: str) -> bytes:
    return bytes.fromhex("".join(x.split()))

def hx(b: bytes) -> str:
    return b.hex()

def read_file_if_exists(path: str) -> Optional[bytes]:
    try:
        with open(path, "rb") as f:
            return f.read()
    except FileNotFoundError:
        return None

def print_utf8_sample(b: bytes, label: str):
    try:
        print(f"{label} (utf8):", b.decode("utf-8"))
    except UnicodeDecodeError:
        print(f"{label} not UTF-8; hex shown above.")

# ---------- Manual OFB (works with any length on old libs) ----------
def ofb_xcrypt(key: bytes, iv: bytes, data: bytes) -> bytes:
    """Encrypt/Decrypt for OFB: XOR data with keystream E_K(IV), E_K(O1), ..."""
    out = bytearray()
    feedback = iv
    aes = AES.new(key, AES.MODE_ECB)  # keystream uses raw AES encrypt
    i = 0
    while i < len(data):
        ks = aes.encrypt(feedback)        # next 16-byte keystream block
        n = min(BLOCK, len(data) - i)
        out.extend(bytes(a ^ b for a, b in zip(data[i:i+n], ks[:n])))
        feedback = ks                     # OFB feeds back the keystream
        i += n
    return bytes(out)

# ---------- Task3.txt vectors ----------
CBC_KEY_HEX = "ffeeddccbbaa99887766554433221100ffeeddccbbaa99887766554433221100"
CBC_IV_HEX  = "0f0e0d0c0b0a09080f0e0d0c0b0a0908"
OFB_KEY_HEX = CBC_KEY_HEX
OFB_IV_HEX  = CBC_IV_HEX

CBC_CT_FILE = "AES_CBC_Ciphertext256.bin"
CBC_PT_FILE = "AES_CBC_Plaintext1"
OFB_CT_FILE = "AES_OFB_Ciphertext256.bin"
OFB_PT_FILE = "AES_OFB_Plaintext1"

# ---------- 1) Validate with vectors ----------
print("=== Validation with Task3.txt vectors (decrypt) ===")

# CBC decrypt
cbc_ct = read_file_if_exists(CBC_CT_FILE)
if cbc_ct:
    key = hb(CBC_KEY_HEX); iv = hb(CBC_IV_HEX)
    pt = AES.new(key, AES.MODE_CBC, iv).decrypt(cbc_ct)
    try: pt = pkcs7_unpad(pt)
    except Exception: pass
    print("[CBC/Vector] Key:", CBC_KEY_HEX)
    print("[CBC/Vector]  IV:", CBC_IV_HEX)
    print("[CBC/Vector]  CT:", hx(cbc_ct))
    print("[CBC/Vector]  PT(hex):", hx(pt))
    print_utf8_sample(pt, "[CBC/Vector]  PT")
else:
    print("[CBC/Vector] Skipped (ciphertext file not found).")

# OFB decrypt (manual keystream)
ofb_ct = read_file_if_exists(OFB_CT_FILE)
if ofb_ct:
    key = hb(OFB_KEY_HEX); iv = hb(OFB_IV_HEX)
    pt = ofb_xcrypt(key, iv, ofb_ct)
    print("\n[OFB/Vector] Key:", OFB_KEY_HEX)
    print("[OFB/Vector]  IV:", OFB_IV_HEX)
    print("[OFB/Vector]  CT:", hx(ofb_ct))
    print("[OFB/Vector]  PT(hex):", hx(pt))
    print_utf8_sample(pt, "[OFB/Vector]  PT")
else:
    print("[OFB/Vector] Skipped (ciphertext file not found).")

# ---------- 2) Optional: encrypt given plaintexts and compare ----------
print("\n=== Optional cross-check (encrypt given plaintext files if present) ===")

cbc_pt_given = read_file_if_exists(CBC_PT_FILE)
if cbc_pt_given:
    key = hb(CBC_KEY_HEX); iv = hb(CBC_IV_HEX)
    ct = AES.new(key, AES.MODE_CBC, iv).encrypt(pkcs7_pad(cbc_pt_given))
    print("[CBC/Check]  PT(hex):", hx(cbc_pt_given))
    print("[CBC/Check]  CT(hex):", hx(ct))
    if cbc_ct: print("[CBC/Check]  Matches provided CT?:", ct == cbc_ct)
else:
    print("[CBC/Check]  Skipped (CBC plaintext file not found).")

ofb_pt_given = read_file_if_exists(OFB_PT_FILE)
if ofb_pt_given:
    key = hb(OFB_KEY_HEX); iv = hb(OFB_IV_HEX)
    ct = ofb_xcrypt(key, iv, ofb_pt_given)
    print("\n[OFB/Check]  PT(hex):", hx(ofb_pt_given))
    print("[OFB/Check]  CT(hex):", hx(ct))
    if ofb_ct: print("[OFB/Check]  Matches provided CT?:", ct == ofb_ct)
else:
    print("[OFB/Check]  Skipped (OFB plaintext file not found).")

# ---------- 3) Your own demo runs ----------
print("\n=== Your own demo runs (AES-256) ===")

# CBC demo
key_demo_cbc = get_random_bytes(32)
iv_demo_cbc  = get_random_bytes(16)
pt_demo_cbc  = b"This is my Task 3 CBC demo."
ct_demo_cbc  = AES.new(key_demo_cbc, AES.MODE_CBC, iv_demo_cbc).encrypt(pkcs7_pad(pt_demo_cbc))
rt_demo_cbc  = pkcs7_unpad(AES.new(key_demo_cbc, AES.MODE_CBC, iv_demo_cbc).decrypt(ct_demo_cbc))
print("\n[CBC/Demo]  Key:", hx(key_demo_cbc))
print("[CBC/Demo]   IV:", hx(iv_demo_cbc))
print("[CBC/Demo]   PT:", hx(pt_demo_cbc))
print("[CBC/Demo]   CT:", hx(ct_demo_cbc))
print("[CBC/Demo]   OK:", rt_demo_cbc == pt_demo_cbc)

# OFB demo (manual)
key_demo_ofb = get_random_bytes(32)
iv_demo_ofb  = get_random_bytes(16)
pt_demo_ofb  = b"This is my Task 3 OFB demo."
ct_demo_ofb  = ofb_xcrypt(key_demo_ofb, iv_demo_ofb, pt_demo_ofb)
rt_demo_ofb  = ofb_xcrypt(key_demo_ofb, iv_demo_ofb, ct_demo_ofb)
print("\n[OFB/Demo]  Key:", hx(key_demo_ofb))
print("[OFB/Demo]   IV:", hx(iv_demo_ofb))
print("[OFB/Demo]   PT:", hx(pt_demo_ofb))
print("[OFB/Demo]   CT:", hx(ct_demo_ofb))
print("[OFB/Demo]   OK:", rt_demo_ofb == pt_demo_ofb)
