import sys
import time
from concurrent.futures import ThreadPoolExecutor

TOTAL_RANGE = 2_000_000
CHUNKS = 8


def count_primes(n_start, n_end):
    count = 0
    for n in range(n_start, n_end):
        if n < 2:
            continue
        is_prime = True
        for i in range(2, int(n ** 0.5) + 1):
            if n % i == 0:
                is_prime = False
                break
        if is_prime:
            count += 1
    return count


def run_sequential(total_range, chunks):
    start = time.perf_counter()
    chunk_size = total_range // chunks
    total = sum(
        count_primes(i * chunk_size, (i + 1) * chunk_size)
        for i in range(chunks)
    )
    return total, time.perf_counter() - start


def run_threaded(total_range, chunks):
    start = time.perf_counter()
    chunk_size = total_range // chunks
    ranges = [(i * chunk_size, (i + 1) * chunk_size) for i in range(chunks)]
    with ThreadPoolExecutor(max_workers=chunks) as executor:
        results = list(executor.map(lambda r: count_primes(*r), ranges))
    return sum(results), time.perf_counter() - start


def main():
    gil_status = "inconnu"
    if hasattr(sys, "_is_gil_enabled"):
        gil_status = "activé" if sys._is_gil_enabled() else "désactivé"

    print(f"Python {sys.version.split()[0]} — GIL {gil_status}")
    print(f"Comptage des nombres premiers jusqu'à {TOTAL_RANGE:,} "
          f"sur {CHUNKS} threads\n")

    result_seq, t_seq = run_sequential(TOTAL_RANGE, CHUNKS)
    print(f"Séquentiel (1 thread)      : {t_seq:6.2f}s  "
          f"({result_seq} nombres premiers)")

    result_th, t_th = run_threaded(TOTAL_RANGE, CHUNKS)
    print(f"Multi-thread ({CHUNKS} workers)   : {t_th:6.2f}s  "
          f"({result_th} nombres premiers)")

    speedup = t_seq / t_th if t_th > 0 else 0
    print(f"\nAccélération observée : {speedup:.2f}x")
    print("Repère : proche de 1x = le GIL bloque le parallélisme.")
    print("         proche du nombre de cœurs = le free-threading fonctionne.")


if __name__ == "__main__":
    main()
