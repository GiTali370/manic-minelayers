# Manic Minelayers – Jeu du cavalier et intelligences artificielles

Jeu de stratégie à deux joueurs inspiré du déplacement du cavalier aux échecs, avec une interface graphique Tkinter, plusieurs IA (aléatoire, gloutonne, MinMax Alpha-Bêta, MCTS) et un mode tournoi qui les compare.

Projet réalisé dans le cadre du cours **3AINT – Introduction à l'Intelligence Artificielle** (SUPINFO, B3).

## Règles du jeu

| Étape | Règle |
| --- | --- |
| Plateau | Grille de 5 lignes × 10 colonnes par défaut (de 3×4 à 8×15 depuis le menu) |
| Pose initiale | Le joueur 1 se place sur la première colonne, le joueur 2 sur la dernière |
| Déplacement | Chaque tour, le pion saute comme un cavalier aux échecs : (±1, ±2) ou (±2, ±1), vers une case vide |
| Mines | La case quittée devient une mine : plus personne ne peut y aller |
| Fin de partie | Le joueur qui ne peut plus bouger perd. Si les deux sont bloqués en même temps : match nul |

## Les joueurs

| Joueur | Fichier | Principe |
| --- | --- | --- |
| Human | `players/human.py` | Joue à la souris depuis l'interface |
| StupidBot | `players/stupid_bot.py` | Choisit un coup légal au hasard |
| Tactic | `players/tactic.py` | Glouton : prend le coup qui lui laisse le plus de mobilité |
| MinMax-H1 | `players/minmax.py` | MinMax avec élagage Alpha-Bêta (profondeur 3), heuristique de mobilité immédiate |
| MinMax-H2 | `players/minmax.py` | MinMax Alpha-Bêta (profondeur 3), heuristique de territoire : parcours BFS + partage de Voronoï |
| MCTS | `players/mcts.py`, `players/sommet.py` | Monte Carlo Tree Search : sélection UCB1, expansion, simulations aléatoires, rétropropagation |

## Prérequis

- Python 3.10 ou plus récent (testé avec Python 3.13).
- Aucune bibliothèque à installer : le projet n'utilise que la bibliothèque standard (`tkinter`, `random`, `math`…).

## Lancer le projet

1. Se placer dans le dossier du projet.

2. Lancer le jeu avec l'interface graphique :
   ```
   python main.py
   ```
   Le menu permet de choisir :
   - le mode de jeu : joueur contre joueur, joueur contre IA, ou IA contre IA ;
   - l'IA de chaque joueur (joueur 1 en bleu, joueur 2 en rouge) ;
   - la taille du plateau.

3. Lancer un tournoi entre toutes les IA (dans le terminal) :
   ```
   python main.py --tournament              # tournoi complet : 126 parties par couple, 1 260 parties
   python main.py --tournament --games 5    # tournoi rapide : 10 parties par couple
   python main.py --tournament --results    # affiche directement les résultats officiels
   ```
   On peut aussi passer par `tournament.py` :
   ```
   python tournament.py              # résultats officiels
   python tournament.py --run        # relance la simulation complète
   ```

## Résultats du tournoi

1 260 parties : chaque couple d'IA s'affronte 126 fois, dont 63 fois avec chaque IA en premier joueur.

| Rang | IA | Taux de victoire | Temps moyen par coup |
| --- | --- | --- | --- |
| 1 | MinMax-H2 | 78,0 % | 8,68 ms |
| 2 | MCTS | 74,6 % | 20,94 ms |
| 3 | MinMax-H1 | 49,0 % | 0,41 ms |
| 4 | Tactic | 34,9 % | 0,05 ms |
| 5 | StupidBot | 7,9 % | < 0,01 ms |

Ce qu'on en retient :
- **MinMax-H2** gagne grâce à son heuristique de territoire : elle voit quelles zones du plateau chaque joueur peut atteindre en premier et évite les culs-de-sac.
- **MCTS** arrive juste derrière sans aucune heuristique, uniquement par simulations.
- **MinMax-H1** plafonne : maximiser la mobilité immédiate mène souvent à se faire enfermer.
- **Le joueur 2 est avantagé** (52,5 % de victoires contre 45,2 % pour le joueur 1, 2,2 % de nuls).

## Choix techniques

- **Séparation des responsabilités** : les règles (`core/board.py`), l'affichage (`core/gui/`) et les joueurs (`players/`) sont indépendants. Toutes les IA héritent de la classe abstraite `Player` et implémentent une seule méthode, `choose_move()`.
- **Moteur de règles** : la classe `ManicMinelayers` est la seule source de vérité (coups légaux, mines, fin de partie). Sa méthode `clone()` crée une copie légère du plateau, utilisée par MinMax et MCTS pour simuler des coups sans toucher à la vraie partie.
- **MinMax** : élagage Alpha-Bêta pour réduire l'arbre exploré, coups mélangés au départ pour éviter de toujours jouer la même partie, victoire immédiate jouée directement.
- **MCTS** : arbre de `Sommet` avec score UCB1 (constante d'exploration √2), limité à 200 itérations ou 0,15 s par coup pendant le tournoi.
- **Tournoi reproductible** : chaque partie utilise une graine aléatoire fixe, et chaque couple joue en aller-retour pour mesurer l'effet du premier joueur.
- **Interface** : Tkinter découpé en composants (`MenuView`, `BoardView`, `StatusBanner`, `GameGUI`), avec les coups possibles mis en évidence sur le plateau.

## Documentation

La documentation complète (règles détaillées, rôle de chaque classe et pseudo-code de chaque méthode) est dans [docs/documentation.md](docs/documentation.md).

## Structure du projet

```
.
├── core/
│   ├── board.py           # règles du jeu et état du plateau
│   └── gui/               # interface Tkinter : menu, plateau, bandeau d'état
├── players/
│   ├── base.py            # classe abstraite Player
│   ├── human.py           # joueur humain (souris)
│   ├── stupid_bot.py      # IA aléatoire
│   ├── tactic.py          # IA gloutonne
│   ├── minmax.py          # IA MinMax Alpha-Bêta (2 heuristiques)
│   ├── mcts.py            # IA Monte Carlo Tree Search
│   └── sommet.py          # nœud de l'arbre MCTS
├── docs/
│   ├── documentation.md   # documentation technique
│   └── documentation.docx
├── main.py                # point d'entrée : jeu graphique et tournoi
├── tournament.py          # résultats et relance du tournoi
└── README.md
```
