
import sys


def main():
    print(f"Python {sys.version.split()[0]}")
    print(f"Implémentation : {sys.implementation.name}")

    if hasattr(sys, "_is_gil_enabled"):
        gil_actif = sys._is_gil_enabled()
        etat = "ACTIVÉ" if gil_actif else "DÉSACTIVÉ (free-threaded)"
        print(f"\nGIL : {etat}")
    else:
        print("\nCette version de Python ne supporte pas la vérification "
              "du GIL (nécessite 3.13+).")


if __name__ == "__main__":
    main()
