# Fundamentals of Information Security

**ECE/CS 5560 · Ethan Kao**

Hands-on cryptography labs, mostly in C and Python, many run in Docker containers.

| Folder | Lab | What I did |
|---|---|---|
| `Lab_symmetric`, `HW2` | Secret-key encryption | AES in ECB/CBC/OFB modes, encrypted-image experiments, a known-IV attack against an encryption-oracle server |
| `HW3` | Pseudo-random number generation | Showed why time-seeded random keys are predictable, and generated keys safely (`task1`–`task5`) |
| `HW4` | Public-key cryptography | RSA encryption, decryption and digital signatures with big-number arithmetic (OpenSSL BIGNUM) |
| `HW5` | Hash collisions | Built MD5 collisions with `fastcoll` and showed how two different files can share one hash |

**Tech:** C · Python · OpenSSL · Docker · Linux

Two large HW archives (HW3 answers, HW5 files) are not included because of GitHub's file-size limit.
