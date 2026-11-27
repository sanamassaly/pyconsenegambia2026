import json
import os
import subprocess
import sys
import time

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

REPETITIONS = 5


# --- Les trois charges de travail ------------------------------------------

def boucle_entiers(n: int = 6_000_000) -> int:
    """Boucle chaude simple sur des entiers : le cas idéal pour un JIT."""
    total = 0
    for i in range(n):
        total += (i * 3) ^ (i >> 2)
    return total


def boucle_flottants(n: int = 8_000_000) -> float:
    """Boucle chaude numérique sur des flottants."""
    x, total = 0.5, 0.0
    for _ in range(n):
        x = x * 1.0000001 + 0.000001
        total += x * x
    return total


def fibonacci(n: int = 32) -> int:
    """Récursion pure : beaucoup d'appels de fonction, peu de boucles."""
    return n if n < 2 else fibonacci(n - 1) + fibonacci(n - 2)


CHARGES = [
    ("Boucle chaude (entiers)", boucle_entiers),
    ("Boucle chaude (flottants)", boucle_flottants),
    ("Récursion (fibonacci 32)", fibonacci),
]


# --- Outils -----------------------------------------------------------------

def etat_jit() -> str:
    jit = getattr(sys, "_jit", None)  # module ajouté en Python 3.14
    if jit is None:
        return "inconnu"
    if not jit.is_available():
        return "absent"
    return "activé" if jit.is_enabled() else "désactivé"


def mesurer() -> dict:
    """Meilleur temps sur REPETITIONS passages, pour chaque charge."""
    temps = {}
    for nom, fonction in CHARGES:
        meilleur = float("inf")
        for _ in range(REPETITIONS):
            t0 = time.perf_counter()
            fonction()
            meilleur = min(meilleur, time.perf_counter() - t0)
        temps[nom] = meilleur
    return temps


def executer_seul() -> None:
    v = sys.version_info
    ligne = "=" * 56
    print(ligne)
    print(f"  Python {v.major}.{v.minor}.{v.micro}  |  JIT : {etat_jit().upper()}")
    print(ligne)
    for nom, t in mesurer().items():
        print(f"  {nom:<28}: {t:6.3f} s")
    print(ligne)


def comparer() -> None:
    """Relance ce script deux fois (JIT=0 puis JIT=1) et compare."""
    v = sys.version_info
    resultats = {}
    for valeur in ("0", "1"):
        print(f"  Mesure avec PYTHON_JIT={valeur} ...", flush=True)
        env = dict(os.environ, PYTHON_JIT=valeur)
        sortie = subprocess.run(
            [sys.executable, __file__, "--json"],
            env=env, capture_output=True, text=True, encoding="utf-8", check=True,
        ).stdout
        resultats[valeur] = json.loads(sortie)

    if resultats["1"]["jit"] != "activé":
        print()
        print(f"  ATTENTION : JIT {resultats['1']['jit']} dans ce build "
              f"-> les deux colonnes mesurent la même chose.")

    ligne = "=" * 66
    print()
    print(ligne)
    print(f"  Python {v.major}.{v.minor}.{v.micro}  |  meilleur temps sur {REPETITIONS} passages")
    print(ligne)
    print(f"  {'Charge':<28}{'JIT off':>10}{'JIT on':>10}{'Gain':>12}")
    print("  " + "-" * 60)
    for nom, _ in CHARGES:
        t0, t1 = resultats["0"]["temps"][nom], resultats["1"]["temps"][nom]
        gain = (t0 / t1 - 1) * 100
        print(f"  {nom:<28}{t0:>8.3f} s{t1:>8.3f} s{gain:>+10.1f} %")
    print(ligne)
    print("  Gain > 0 : le JIT accélère.  Gain < 0 : le JIT ralentit.")


if __name__ == "__main__":
    if "--json" in sys.argv:
        print(json.dumps({"jit": etat_jit(), "temps": mesurer()}))
    elif "--comparer" in sys.argv:
        comparer()
    else:
        executer_seul()