// task2_from_task1.c
// Compile: gcc task2_from_task1.c -o task2_from_task1 -lcrypto
// Usage: ./task2_from_task1 <start_epoch> <end_epoch>
// Example: ./task2_from_task1 1523999329 1524006529

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <openssl/evp.h>

#define KEYLEN 16
#define BLOCKLEN 16

// convert hex string to bytes (expects outlen bytes)
int hex2bytes(const char *hex, unsigned char *out, size_t outlen) {
    size_t hlen = strlen(hex);
    if (hlen != outlen*2) return -1;
    for (size_t i = 0; i < outlen; ++i) {
        unsigned int v;
        if (sscanf(hex + 2*i, "%2x", &v) != 1) return -1;
        out[i] = (unsigned char)v;
    }
    return 0;
}

// generate 128-bit key exactly like Task1: srand(seed) then 16 bytes rand()%256
void gen_key_from_seed(unsigned int seed, unsigned char key[KEYLEN]) {
    srand(seed);
    for (int i = 0; i < KEYLEN; ++i) {
        key[i] = (unsigned char)(rand() % 256);
    }
}

// AES-128-CBC encrypt one 16-byte block with no padding
// pt: 16 bytes, key: 16 bytes, iv: 16 bytes; ct_out must have room for 16 bytes
int aes_128_cbc_encrypt_oneblock(const unsigned char *pt, const unsigned char *key,
                                 const unsigned char *iv, unsigned char *ct_out) {
    EVP_CIPHER_CTX *ctx = EVP_CIPHER_CTX_new();
    if (!ctx) return -1;
    int outlen = 0, tmplen = 0;
    if (!EVP_EncryptInit_ex(ctx, EVP_aes_128_cbc(), NULL, key, iv)) { EVP_CIPHER_CTX_free(ctx); return -1; }
    // disable padding (we encrypt exactly one block)
    EVP_CIPHER_CTX_set_padding(ctx, 0);
    if (!EVP_EncryptUpdate(ctx, ct_out, &outlen, pt, BLOCKLEN)) { EVP_CIPHER_CTX_free(ctx); return -1; }
    if (!EVP_EncryptFinal_ex(ctx, ct_out + outlen, &tmplen)) { EVP_CIPHER_CTX_free(ctx); return -1; }
    outlen += tmplen;
    EVP_CIPHER_CTX_free(ctx);
    return (outlen == BLOCKLEN) ? 0 : -1;
}

void print_hex(const unsigned char *b, size_t n) {
    for (size_t i=0;i<n;i++) printf("%02x", b[i]);
    printf("\n");
}

int main(int argc, char **argv) {
    if (argc != 3) {
        fprintf(stderr, "Usage: %s <start_epoch> <end_epoch>\n", argv[0]);
        return 1;
    }

    unsigned long start = strtoul(argv[1], NULL, 10);
    unsigned long end   = strtoul(argv[2], NULL, 10);
    if (start > end) { fprintf(stderr, "start <= end required\n"); return 1; }

    // Known lab values (16-byte plaintext/ciphertext/iv)
    const char *plaintext_hex  = "255044462d312e350a25d0d4c5d80a34";
    const char *ciphertext_hex = "d06bf9d0dab8e8ef880660d2af65aa82";
    const char *iv_hex         = "09080706050403020100a2b2c2d2e2f2";

    unsigned char pt[16], target_ct[16], iv[16];
    if (hex2bytes(plaintext_hex, pt, 16) != 0 ||
        hex2bytes(ciphertext_hex, target_ct, 16) != 0 ||
        hex2bytes(iv_hex, iv, 16) != 0) {
        fprintf(stderr, "hex -> bytes conversion error\n");
        return 1;
    }

    unsigned char key[KEYLEN], ct[16];

    printf("Searching seeds from %lu to %lu ...\n", start, end);
    for (unsigned long seed = start; seed <= end; ++seed) {
        gen_key_from_seed((unsigned int)seed, key);

        if (aes_128_cbc_encrypt_oneblock(pt, key, iv, ct) != 0) {
            fprintf(stderr, "AES error\n");
            return 1;
        }

        if (memcmp(ct, target_ct, 16) == 0) {
            printf("\n*** MATCH FOUND ***\n");
            printf("seed (epoch seconds) = %lu\n", seed);
            time_t t = (time_t)seed;
            struct tm *gm = gmtime(&t);
            char buf[64];
            strftime(buf, sizeof(buf), "%Y-%m-%d %H:%M:%S (UTC)", gm);
            printf("UTC time: %s\n", buf);
            printf("Recovered key (hex): ");
            print_hex(key, KEYLEN);
            return 0;
        }

        // optional progress print
        if ((seed - start) % 100000 == 0) {
            printf("tried seed %lu ...\n", seed);
        }
    }

    printf("No matching seed found in the given range.\n");
    return 0;
}
