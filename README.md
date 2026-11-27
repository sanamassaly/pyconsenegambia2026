# La fin du GIL ? Free-threading et JIT dans Python 3.14

Slides et code des démos du talk donné à **PyCon Senegambia 2026** (Dakar, 27-28 novembre 2026) par **Sana Massaly**.

> Ce qui marche vraiment, ce qui reste du marketing.

## Résumé

Depuis 1992, le GIL (Global Interpreter Lock) impose une règle à CPython : un seul thread exécute du bytecode Python à la fois, quel que soit le nombre de cœurs. Avec Python 3.13 puis 3.14, cette règle devient optionnelle.

Le talk répond à trois questions, démos à l'appui :

1. **Le free-threading fonctionne-t-il ?** Oui. Sur du calcul pur, le build `python3.14t` utilise réellement plusieurs cœurs, sans `multiprocessing` et sans C.
2. **Le JIT accélère-t-il Python ?** Pas encore de façon fiable en 3.14 : il est expérimental, désactivé par défaut, et le gain dépend de la charge (il peut être négatif).
3. **Faut-il migrer ?** Cela dépend du type de projet. Voir la grille de décision plus bas.

## Contenu du dépôt

| Fichier | Rôle |
| --- | --- |
| `PyConSenegambia2026_Slides_SanaMassaly_v2.pptx` | Les 20 slides du talk |
| `1_gil_status.py` | Démo 1 : le GIL est-il actif ? |
| `2_benchmark_threads.py` | Démo 2 : calcul séquentiel contre 8 threads |
| `3_benchmark_jit.py` | Démo 3 : JIT désactivé contre JIT activé |

Les scripts n'utilisent que la bibliothèque standard.

## Installation

Il faut deux interpréteurs : le build standard et le build free-threaded (suffixe `t`).

```bash
uv python install 3.14 3.14t
```

Sans `uv`, l'installeur de python.org propose une option « free-threaded » à cocher.

## Lancer les démos

### Démo 1 : le GIL est-il actif ?

```bash
python3.14  1_gil_status.py    # GIL : ACTIVÉ
python3.14t 1_gil_status.py    # GIL : DÉSACTIVÉ
```

Le script affiche aussi le type de build, le nombre de cœurs et l'état du JIT.

### Démo 2 : séquentiel contre multi-thread

Compte les nombres premiers jusqu'à 2 000 000, d'abord sur un thread, puis sur 8.

```bash
python3.14  2_benchmark_threads.py    # accélération proche de 1x
python3.14t 2_benchmark_threads.py    # accélération proche du nombre de cœurs
```

Options : `--limite 1000000` pour un calcul plus court, `--threads 4` pour changer le nombre de threads.

### Démo 3 : le JIT

```bash
python3.14 3_benchmark_jit.py --comparer
```

Le script se relance deux fois (`PYTHON_JIT=0` puis `PYTHON_JIT=1`) et affiche le gain sur trois charges : boucle sur des entiers, boucle sur des flottants, récursion. À lancer avec le build standard : dans les builds testés, `python3.14t` n'embarque pas le JIT.

### Sous Windows

Remplacer `python3.14` par `py -3.14` et `python3.14t` par `py -3.14t`.

## Exemple de résultats

Mesures sur une machine de test à 2 cœurs (Linux x86-64, Python 3.14.6). Vos chiffres dépendront de votre machine : l'accélération maximale est le plus petit des deux nombres, threads ou cœurs.

| Build | Séquentiel | 8 threads | Accélération |
| --- | --- | --- | --- |
| `python3.14` (GIL actif) | 3,11 s | 3,25 s | 0,96x |
| `python3.14t` (sans GIL) | 3,36 s | 1,83 s | 1,84x |

Sur cette même machine, activer le JIT de 3.14 ralentissait les deux boucles de 10 à 20 %.

## Ce qu'il faut retenir

1. **Le GIL n'a pas disparu, il est devenu optionnel.** Le build free-threaded est officiellement supporté depuis Python 3.14 (PEP 779).
2. **Les gains dépendent du type de charge.** Le free-threading coûte environ 5 à 10 % en mono-thread. Mesurez avant de migrer.
3. **Le free-threading par défaut n'a pas de calendrier.** Il reste tôt pour l'adopter partout en production.

## Faut-il migrer ?

| Type de projet | Verdict | Pourquoi |
| --- | --- | --- |
| Web I/O-bound (Django, FastAPI) | Attendre | Le GIL n'était déjà pas le goulot d'étranglement |
| Calcul parallèle (data, ML, batch) | Tester maintenant | C'est le cas d'usage visé |
| Dépendances C (NumPy, pandas, extensions maison) | Vérifier d'abord | Toutes ne sont pas encore compatibles |
| Systèmes critiques, fintech en production | Prudence | Mesurer en environnement de test avant tout |

## Pour aller plus loin

- [PEP 703 : rendre le GIL optionnel dans CPython](https://peps.python.org/pep-0703/)
- [PEP 779 : critères du support officiel du free-threading](https://peps.python.org/pep-0779/)
- [PEP 744 : compilation JIT](https://peps.python.org/pep-0744/)
- [Nouveautés de Python 3.14](https://docs.python.org/3.14/whatsnew/3.14.html)
- [Nouveautés de Python 3.15](https://docs.python.org/3.15/whatsnew/3.15.html)

## Auteur

**Sana Massaly**, Direction Systemes d'informations chez Save Finance Digital, fondateur de Tektriom (Dakar, Sénégal).
