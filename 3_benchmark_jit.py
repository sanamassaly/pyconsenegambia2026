import os
import sys
import time


def fibonacci(n):
    if n < 2:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)


def hot_loop(iterations):
    total = 0
    for i in range(iterations):
        total += (i * i) % 7919
    return total


def main():
    jit_env = os.environ.get("PYTHON_JIT", "non défini")
    print(f"Python {sys.version.split()[0]} — PYTHON_JIT={jit_env}\n")

    start = time.perf_counter()
    result = hot_loop(20_000_000)
    elapsed = time.perf_counter() - start
    print(f"Boucle chaude (20M itérations) : {elapsed:6.3f}s  "
          f"(résultat={result})")

    start = time.perf_counter()
    result = fibonacci(30)
    elapsed = time.perf_counter() - start
    print(f"Fibonacci récursif (n=30)      : {elapsed:6.3f}s  "
          f"(résultat={result})")


if __name__ == "__main__":
    main()
