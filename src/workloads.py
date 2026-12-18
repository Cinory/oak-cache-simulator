"""Generator workload: daftar alamat memori (byte address)."""
import random

ELEM = 4  # ukuran elemen (byte)


def sequential(n=4096, base=0):
    """W1: baca array berurutan."""
    return [base + i * ELEM for i in range(n)]


def random_access(n=5000, span=8192, seed=42, base=0):
    """W2: alamat acak dalam rentang 'span' byte; seed tetap agar bisa diulang."""
    rng = random.Random(seed)
    return [base + rng.randrange(0, span, ELEM) for _ in range(n)]


def matmul(n=16, base_a=0x0000, base_b=0x0400, base_c=0x0800):
    """W3: perkalian matriks C = A x B (loop i,j,k), elemen 4 byte.
    Tiga matriks 16x16 (1 KB) sengaja diletakkan pada kelipatan 1 KB agar
    bisa menimbulkan conflict miss pada cache 1 KB."""
    trace = []
    for i in range(n):
        for j in range(n):
            for k in range(n):
                trace.append(base_a + (i * n + k) * ELEM)   # A[i][k]
                trace.append(base_b + (k * n + j) * ELEM)   # B[k][j]
            trace.append(base_c + (i * n + j) * ELEM)       # C[i][j]
    return trace


WORKLOADS = {
    "W1 sekuensial": sequential,
    "W2 acak": random_access,
    "W3 matmul": matmul,
}
