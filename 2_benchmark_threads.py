import argparse
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def est_premier(n: int) -> bool:
    """Test de primalité naïf : du pur Python, 100 % CPU, aucune E/S."""
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


def compter_premiers(debut: int, fin: int, pas: int) -> int:
    """Compte les nombres premiers parmi debut, debut+pas, debut+2*pas... < fin."""
    total = 0
    for n in range(debut, fin, pas):
        if est_premier(n):
            total += 1
    return total


def sequentiel(limite: int) -> int:
    return compter_premiers(0, limite, 1)


def multi_thread(limite: int, nb_threads: int) -> int:
    # Le thread i traite i, i+N, i+2N... : chaque thread reçoit la même
    # quantité de travail (des plages contiguës seraient déséquilibrées,
    # les grands nombres coûtant plus cher à tester).
    with ThreadPoolExecutor(max_workers=nb_threads) as pool:
        futurs = [
            pool.submit(compter_premiers, i, limite, nb_threads)
            for i in range(nb_threads)
        ]
        return sum(f.result() for f in futurs)


def chrono(fonction, *args):
    t0 = time.perf_counter()
    resultat = fonction(*args)
    return resultat, time.perf_counter() - t0


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark threads CPU-bound")
    parser.add_argument("--limite", type=int, default=2_000_000)
    parser.add_argument("--threads", type=int, default=8)
    args = parser.parse_args()

    gil = sys._is_gil_enabled() if hasattr(sys, "_is_gil_enabled") else True
    coeurs = os.cpu_count() or 1
    v = sys.version_info

    ligne = "=" * 56
    print(ligne)
    print(f"  Python {v.major}.{v.minor}.{v.micro}  |  GIL : {'ACTIVÉ' if gil else 'DÉSACTIVÉ'}"
          f"  |  {coeurs} coeurs")
    print(f"  Nombres premiers < {args.limite:,}".replace(",", " "))
    print(ligne)

    print("  Séquentiel (1 thread)     : ", end="", flush=True)
    r1, t_seq = chrono(sequentiel, args.limite)
    print(f"{t_seq:6.2f} s")

    print(f"  Multi-thread ({args.threads} threads)  : ", end="", flush=True)
    r2, t_mt = chrono(multi_thread, args.limite, args.threads)
    print(f"{t_mt:6.2f} s")

    assert r1 == r2, "Les deux méthodes doivent trouver le même résultat"

    acceleration = t_seq / t_mt
    print()
    print(f"  Résultat                  : {r1:,} nombres premiers".replace(",", " "))
    print(f"  Accélération observée     : {acceleration:5.2f}x"
          f"   (maximum théorique : {min(args.threads, coeurs)}x)")
    print(ligne)
    if acceleration < 1.3:
        print("  -> Les threads n'apportent rien : le GIL bloque le parallélisme.")
    else:
        print("  -> Vrai parallélisme : plusieurs coeurs exécutent du Python.")


if __name__ == "__main__":
    main()