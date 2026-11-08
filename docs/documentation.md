# Architecture et Documentation du Projet — Manic Minelayers

Ce document sert de contrat technique, de spécification des règles et de référence complète avec le **pseudo-code détaillé** de chaque classe et méthode implémentée.

---

## 1. Règles officielles du jeu

`ManicMinelayers` est un jeu à deux joueurs à information parfaite et à somme nulle inspiré du déplacement du cavalier aux échecs et du jeu d'Isolation.

1. **Plateau & Coordonnées** :
   - Le plateau est une grille rectangulaire de dimensions $L \times C$ (par défaut 5 lignes et 10 colonnes).
   - Une coordonnée est un tuple `(ligne, colonne)` avec des indices commençant à `0`.
2. **Phase 1 — Pose initiale** :
   - Le **Joueur 1** choisit une case vide sur la **première colonne** (`colonne = 0`).
   - Le **Joueur 2** choisit une case vide sur la **dernière colonne** (`colonne = C - 1`).
3. **Phase 2 — Déplacements en cavalier** :
   - Les joueurs jouent alternativement à chaque tour.
   - Un déplacement valide correspond strictement à un saut de **cavalier** :
     $$\Delta \text{ligne}^2 + \Delta \text{colonne}^2 = 5 \quad \iff \quad (\pm 1, \pm 2) \text{ ou } (\pm 2, \pm 1)$$
   - Le saut doit atterrir sur une case vide (`CellState.EMPTY`) située à l'intérieur du plateau.
4. **Dépôt des marques (mines)** :
   - Dès qu'un joueur quitte une case, celle-ci devient une marque (`CellState.MARK`).
   - Une case marquée ne peut plus jamais être traversée ni réoccupée jusqu'à la fin de la partie.
5. **Conditions de fin et victoire** :
   - Dès que les deux pions sont placés et après chaque coup, le moteur évalue les coups possibles des deux joueurs :
     - **Match nul** : si les deux joueurs sont simultanément bloqués (aucun coup légal pour chacun).
     - **Victoire** : si un seul joueur a encore des coups légaux, ce joueur est déclaré **vainqueur**. Si un joueur n'a plus de coup au moment où c'est à lui de jouer (ou s'est auto-bloqué), son adversaire gagne.

---

## 2. Tableau des classes et responsabilités

| Classe | Fichier | Rôle principal | État d'avancement |
| --- | --- | --- | --- |
| `ManicMinelayers` | `core/board.py` | Source de vérité des règles, état de la grille, coups légaux, fin | **Implémenté & Testé** |
| `CellState` | `core/board.py` | Enum des états possibles d'une case (`EMPTY`, `MARK`, `P1`, `P2`) | **Implémenté** |
| `GameGUI` | `core/gui/` | Interface graphique Tkinter modulaire (menu, plateau, bannières, clics) | **Implémenté & Testé** |
| `Player` | `players/base.py` | Classe abstraite définissant l'interface `choose_move()` | **Défini** |
| `Human` | `players/human.py` | Joueur humain relayant les sélections souris depuis la GUI | **Implémenté & Testé** |
| `StupidBot` | `players/stupid_bot.py` | Joueur aléatoire uniforme sur les coups légaux | **Implémenté & Testé** |
| `MinMax` | `players/minmax.py` | IA MinMax avec élagage Alpha-Bêta et heuristiques | *À compléter* |
| `Sommet` | `players/sommet.py` | Nœud de l'arbre MCTS (visites, victoires, formule UCB1) | **Implémenté & Testé** |
| `MCTS` | `players/mcts.py` | IA Monte Carlo Tree Search (sélection, expansion, rollouts) | **Implémenté & Testé** |
| `Tactic` | `players/tactic.py` | Joueur glouton à 1 coup d'anticipation | *À compléter* |

---

## 3. Pseudo-code détaillé des classes et fonctions

---

### A. Module des règles : `core/board.py`

#### 1. Énumération `CellState`
```text
Énumération CellState:
    EMPTY      = 0   // Case vide
    MARK       = 1   // Marque infranchissable (mine)
    PLAYER_ONE = 2   // Pion du joueur 1
    PLAYER_TWO = 3   // Pion du joueur 2
```

---

#### 2. Classe `ManicMinelayers`

##### `__init__(rows, columns)`
```text
Fonction __init__(rows=5, columns=10):
    Si rows < 1 : lever ValueError("Au moins une ligne requise")
    Si columns < 2 : lever ValueError("Au moins deux colonnes requises")

    self._rows = rows
    self._columns = columns
    self._board = Grille de dimensions (rows x columns) initialisée à CellState.EMPTY
    self._player_positions = { 1: None, 2: None }
    self._current_player = 1
    self._winner = None
    self._is_draw = Faux
    self._game_over = Faux
Fin Fonction
```

##### `get_cell(position)`
```text
Fonction get_cell(position):
    (row, column) = valider_position(position)
    Retourner self._board[row][column]
Fin Fonction
```

##### `get_player_position(player_id)`
```text
Fonction get_player_position(player_id):
    valider_player_id(player_id)
    Retourner self._player_positions[player_id]
Fin Fonction
```

##### `get_legal_moves(player_id)`
```text
Fonction get_legal_moves(player_id=None):
    Si player_id est None : player_id = self._current_player
    valider_player_id(player_id)

    Si self._game_over est Vrai :
        Retourner []

    pos = self._player_positions[player_id]

    // Cas 1 : Pose initiale du pion
    Si pos est None :
        colonne_cible = (0 si player_id == 1 sinon self._columns - 1)
        Retourner toutes les cases (r, colonne_cible) telles que self._board[r][colonne_cible] == CellState.EMPTY

    // Cas 2 : Déplacement en cavalier
    (r, c) = pos
    coups_possibles = []
    Pour chaque (dr, dc) parmi [(-2,-1), (-2,1), (-1,-2), (-1,2), (1,-2), (1,2), (2,-1), (2,1)] :
        cible = (r + dr, c + dc)
        Si est_dans_plateau(cible) et self._board[cible.r][cible.c] == CellState.EMPTY :
            Ajouter cible à coups_possibles

    Retourner coups_possibles
Fin Fonction
```

##### `play_move(position)`
```text
Fonction play_move(position):
    Si self._game_over est Vrai :
        lever ValueError("La partie est déjà terminée")

    (row, column) = valider_position(position)
    joueur_actuel = self._current_player

    Si position n'est pas dans get_legal_moves(joueur_actuel) :
        lever ValueError("Coup illégal")

    // Si le pion était déjà sur le plateau, l'ancienne case devient une marque
    ancienne_pos = self._player_positions[joueur_actuel]
    Si ancienne_pos n'est pas None :
        self._board[ancienne_pos.row][ancienne_pos.col] = CellState.MARK

    // Déplacer le pion sur la nouvelle case
    self._board[row][column] = (CellState.PLAYER_ONE si joueur_actuel == 1 sinon CellState.PLAYER_TWO)
    self._player_positions[joueur_actuel] = position

    joueur_suivant = (2 si joueur_actuel == 1 sinon 1)

    // Vérifier la fin de partie si les deux pions sont posés
    Si les deux joueurs ont posé leur pion :
        verifier_fin_de_partie(joueur_actuel, joueur_suivant)

    // Passer la main si la partie continue
    Si self._game_over est Faux :
        self._current_player = joueur_suivant
Fin Fonction
```

##### `_check_end_of_turn(current_player, next_player)`
```text
Fonction _check_end_of_turn(current_player, next_player):
    courant_peut_bouger = (longueur(get_legal_moves(current_player)) > 0)
    suivant_peut_bouger = (longueur(get_legal_moves(next_player)) > 0)

    Si non courant_peut_bouger et non suivant_peut_bouger :
        self._is_draw = Vrai
        self._game_over = Vrai
    Sinon Si non suivant_peut_bouger :
        self._winner = current_player
        self._game_over = Vrai
    Sinon Si non courant_peut_bouger :
        self._winner = next_player
        self._game_over = Vrai
Fin Fonction
```

##### `clone()`
```text
Fonction clone():
    // Crée une copie indépendante rapide pour les arbres de recherche
    nouvelle_instance = nouvelle instance vide de ManicMinelayers
    nouvelle_instance._rows = self._rows
    nouvelle_instance._columns = self._columns
    nouvelle_instance._board = copie en profondeur de self._board (ligne par ligne)
    nouvelle_instance._player_positions = copie superficielle du dictionnaire
    nouvelle_instance._current_player = self._current_player
    nouvelle_instance._winner = self._winner
    nouvelle_instance._is_draw = self._is_draw
    nouvelle_instance._game_over = self._game_over
    Retourner nouvelle_instance
Fin Fonction
```

##### Méthodes utilitaires : `_validate_position`, `_is_inside`, `_validate_player_id`
```text
Fonction _is_inside(position):
    Retourner (0 <= position.row < self._rows) et (0 <= position.col < self._columns)
Fin Fonction

Fonction _validate_position(position):
    Si position n'est pas un tuple de 2 entiers : lever ValueError
    Si non _is_inside(position) : lever ValueError("Position hors plateau")
    Retourner position
Fin Fonction

Fonction _validate_player_id(player_id):
    Si player_id n'est ni 1 ni 2 : lever ValueError("L'identifiant doit être 1 ou 2")
Fin Fonction
```

---

### B. Interface Graphique Modulaire : `core/gui/`

Pour assurer un code clair, maintenable et découplé, l'interface Tkinter est découpée en **5 modules spécialisés** au sein du package `core/gui/` :

* **`constants.py`** : Palette de couleurs (Bleu J1, Rouge J2, damier, mines, points verts), typographie et dimensions standards.
* **`menu_view.py`** : Écran d'accueil interactif avec sélection des modes (JcJ, JcE, Bots vs Bots), choix des types de bots et dimensions du plateau.
* **`board_view.py`** : Composant Canvas spécialisé dans le dessin de la grille, des pièces, des mines et de la surbrillance verte des coups légaux.
* **`status_banner.py`** : Bannières haute (joueur actif, annonce du vainqueur) et basse (messages d'aide, boutons "Menu" et "Rejouer").
* **`game_gui.py`** : Coordinateur principal (`GameGUI`) gérant la fenêtre Tkinter, la navigation entre le menu et le jeu, ainsi que l'attente événementielle des coups.

---

#### 1. Classe `MenuView` (`core/gui/menu_view.py`)

##### `__init__(parent, on_start_game, on_quit)`
```text
Fonction __init__(parent, on_start_game, on_quit):
    Initialiser le cadre (tk.Frame)
    self._game_mode = "pve"     // "pvp", "pve", "eve"
    self._p1_choice = "Humain"
    self._p2_choice = "StupidBot (Aléatoire)"
    self._rows = 5
    self._cols = 10
    Construire l'interface graphique (titre, boutons radio, sélecteurs de bots, spinbox des dimensions)
Fin Fonction
```

##### `_on_mode_changed()`
```text
Fonction _on_mode_changed():
    Si mode == "pvp" (JcJ) :
        p1 = "Humain", p2 = "Humain"
    Sinon Si mode == "pve" (JcE) :
        p1 = "Humain", p2 = premier bot de la liste
    Sinon Si mode == "eve" (Spectateur) :
        p1 = premier bot, p2 = premier bot
Fin Fonction
```

##### `_launch_game()`
```text
Fonction _launch_game():
    config = {
        "mode": self._game_mode,
        "player_1": self._p1_choice,
        "player_2": self._p2_choice,
        "rows": self._rows,
        "columns": self._cols
    }
    Appeler on_start_game(config)
Fin Fonction
```

---

#### 2. Classe `BoardView` (`core/gui/board_view.py`)

##### `draw(game, legal_moves)`
```text
Fonction draw(game, legal_moves):
    Ajuster dimensions du canvas (columns * cell_size, rows * cell_size)
    Effacer tous les éléments du canvas (delete "all")

    Pour chaque ligne de 0 à game.rows - 1 :
        Pour chaque colonne de 0 à game.columns - 1 :
            Calculer les coordonnées pixels (x1, y1, x2, y2) et le centre (cx, cy)
            Tracer le rectangle de la case avec damier alterné

            etat = game.get_cell((ligne, colonne))
            Si etat == CellState.MARK :
                Dessiner le fond gris foncé et la croix "✕" (mine)
            Sinon Si etat == CellState.PLAYER_ONE :
                Dessiner le disque bleu avec "♞ J1"
            Sinon Si etat == CellState.PLAYER_TWO :
                Dessiner le disque rouge avec "♞ J2"

            Si (ligne, colonne) dans legal_moves :
                Dessiner un point vert au centre (cx, cy)
Fin Fonction
```

##### `_handle_click(event)`
```text
Fonction _handle_click(event):
    colonne = event.x // self._cell_size
    ligne = event.y // self._cell_size
    Si callback on_cell_clicked présent :
        Appeler on_cell_clicked((ligne, colonne))
Fin Fonction
```

---

#### 3. Classe `StatusBanner` (`core/gui/status_banner.py`)

##### `update_status(game)`
```text
Fonction update_status(game):
    Si game.game_over :
        Afficher le bouton " Rejouer"
        Si game.is_draw() :
            Bannière en gris ardoise : "Partie terminée — Match Nul !"
        Sinon Si game.get_winner() == 1 :
            Bannière en bleu : "Partie terminée — Victoire du Joueur 1 (Bleu) !"
        Sinon :
            Bannière en rouge : "Partie terminée — Victoire du Joueur 2 (Rouge) !"
    Sinon :
        Cacher le bouton " Rejouer"
        curr = game.current_player
        Si curr == 1 :
            Bannière en bleu : "Tour du Joueur 1 (Bleu)"
        Sinon :
            Bannière en rouge : "Tour du Joueur 2 (Rouge)"
Fin Fonction
```

---

#### 4. Classe `GameGUI` (`core/gui/game_gui.py`)

##### `show()` & `run_with_menu()`
```text
Fonction show():
    Si fenêtre Tkinter n'existe pas :
        Créer self._root = tk.Tk()
        Instancier self._menu_view = MenuView(...)
        Instancier self._status_banner = StatusBanner(...)
        Instancier self._board_view = BoardView(...)

    Si mode menu activé :
        Afficher self._menu_view (cacher le plateau)
    Sinon :
        Afficher le conteneur de jeu (cacher le menu)
Fin Fonction

Fonction run_with_menu():
    self._is_menu_mode = Vrai
    show()
    self._root.mainloop()
Fin Fonction
```

##### `_start_game_from_menu(config)`
```text
Fonction _start_game_from_menu(config):
    self._game = ManicMinelayers(rows=config.rows, columns=config.cols)
    self._player_one = créer_joueur(config.player_1, id=1)
    self._player_two = créer_joueur(config.player_2, id=2)
    Afficher le plateau (cacher le menu)
    Planifier la première étape : root.after(200, self._step_menu_game)
Fin Fonction
```

##### `_step_menu_game()`
```text
Fonction _step_menu_game():
    Si game.game_over ou fenêtre fermée :
        draw_board()
        Retourner

    joueur_actuel = (player_one si current_player == 1 sinon player_two)
    Si joueur_actuel est un Bot :
        coup = joueur_actuel.choose_move()
        game.play_move(coup)
        draw_board()
        Planifier l'étape suivante : root.after(350, self._step_menu_game)
    Sinon :
        // Humain : on attend le clic souris via _on_cell_clicked
        draw_board()
Fin Fonction
```

##### `wait_for_move(player_id)` & `close()`
```text
Fonction wait_for_move(player_id):
    Si fenêtre non ouverte : show()
    draw_board()
    self._selected_move = None
    self._move_ready.set(Faux)

    Attendre via self._root.wait_variable(self._move_ready)

    Si fenêtre fermée ou move est None :
        lever KeyboardInterrupt
    Retourner self._selected_move
Fin Fonction

Fonction close():
    self._is_closed = Vrai
    Débloquer l'attente si présente (move_ready = Vrai)
    Détruire la fenêtre Tkinter si elle existe
Fin Fonction
```

---

### C. Contrôleurs de Joueurs : `players/`

#### 1. Joueur Humain (`players/human.py`)
```text
Classe Human hérite de Player:
    Fonction choose_move():
        // Transmet la demande à la GUI et bloque jusqu'au clic valide
        Retourner self._gui.wait_for_move(self._player_id)
    Fin Fonction
```

#### 2. Joueur Aléatoire (`players/stupid_bot.py`)
```text
Classe StupidBot hérite de Player:
    Fonction choose_move():
        coups_legaux = self._game.get_legal_moves(self._player_id)
        Si aucun coup légal :
            lever RuntimeError("Aucun coup légal")
        Retourner un coup choisi uniformément au hasard dans coups_legaux
    Fin Fonction
```

#### 3. Nœud de l'arbre MCTS (`players/sommet.py`)

#### `__init__`(`game, player_to_move, parent, move`)
```text 
Fonction __init__(game, player_to_move, parent=None, move=None):
    self._game = game
    self._player_to_move = player_to_move
    self._parent = parent
    self._move = move
    self._children = []
    self._untried_moves = copie de game.get_legal_moves()   // vide si la partie est finie
    self._visits = 0
    self._wins = 0.0
Fin Fonction
```

#### `player_who_moved`
```text 
Fonction player_who_moved():
    Si self._parent n'est pas None :
        Retourner self._parent.player_to_move
    // Racine par convention, l'adversaire du joueur qui doit jouer
    Retourner (2 si self._player_to_move == 1 sinon 1)
Fin Fonction
```

#### `add_child(child)`
```text 
Fonction add_child(child):
    Ajouter child à self._children
    Si child.move est dans self._untried_moves :
        Retirer child.move de self._untried_moves
Fin Fonction
```

#### `is_fully_expanded()` et `is_terminal()`
```text 

Fonction is_fully_expanded():
    Retourner (self._untried_moves est vide)
Fin Fonction

Fonction is_terminal():
    Retourner self._game.game_over
Fin Fonction
```

#### `ucb_score(exploration_constant)`
```text
Fonction ucb_score(exploration_constant):
    Si self._visits == 0 :
        Retourner +infini                     // priorité au sommet jamais visité 

    exploitation = self._wins / self._visits

    Si self._parent est None ou self._parent.visits == 0 :
        Retourner exploitation

    exploration = exploration_constant * racine_carree( ln(self._parent.visits) / self._visits )
    Retourner exploitation + exploration
Fin Fonction
```

#### `update(result)`
```text
Fonction update(result):
    self._visits = self._visits + 1
    self._wins = self._wins + result
Fin Fonction
```

#### 4. Joueur Monte Carlo Tree Search `(players/mcts.py)`

#### `choose_move()`
```text
Fonction choose_move():
    coups = self._game.get_legal_moves(self._player_id)
    Si coups est vide : lever RuntimeError("Aucun coup légal")
    Si longueur(coups) == 1 : Retourner coups[0]            // inutile de chercher

    racine = Sommet(self._game.clone(), self._game.current_player)
    self._root = racine
    debut = horloge()

    Pour i de 1 à self._max_iterations :
        Si (horloge() - debut) >= self._max_time_seconds : sortir de la boucle

        noeud = _select(racine)                              // Sélection
        Si non noeud.is_terminal() :
            noeud = _expand(noeud)                           // Expansion
        resultat = _random_rollout(noeud)                    // Simulation
        _backpropagate(noeud, resultat)                      // Rétropropagation

    meilleur = enfant de racine ayant le plus de visites
    Retourner meilleur.move
Fin Fonction
```

#### `_select(node)`
```text
Fonction _select(node):
    Tant que non node.is_terminal() et node.is_fully_expanded() :
        node = enfant de node avec le plus grand ucb_score(self._exploration_constant)
    Retourner node
Fin Fonction
```

#### `_expand(node)`
```text
Fonction _expand(node):
    coup = coup choisi au hasard dans node.untried_moves
    jeu_enfant = node.game.clone()
    jeu_enfant.play_move(coup)

    enfant = Sommet(jeu_enfant, jeu_enfant.current_player, parent=node, move=coup)
    node.add_child(enfant)
    Retourner enfant
Fin Fonction
```

#### `_random_rollout(node)`
```text
Fonction _random_rollout(node):
    jeu = node.game.clone()
    Tant que non jeu.game_over :
        jeu.play_move( coup choisi au hasard dans jeu.get_legal_moves() )

    gagnant = jeu.get_winner()
    Si gagnant est None :
        Retourner 0.5                                        // match nul
    Si gagnant == node.player_who_moved :
        Retourner 1.0                                        // victoire
    Retourner 0.0                                            // défaite
Fin Fonction
```

#### `_backpropagate(node, result)`
```text
Fonction _backpropagate(node, result):
    courant = node
    Tant que courant n'est pas None :
        courant.update(result)
        result = 1.0 - result                                // changement de point de vue
        courant = courant.parent
Fin Fonction
```

---

### D. Boucle de Jeu & Tournoi : `main.py`

##### `play_match(game, player_one, player_two, gui=None, bot_delay=0.25)`
```text
Fonction play_match(game, player_one, player_two, gui, bot_delay):
    Si gui est fourni :
        gui.show()
        gui.draw_board()

    Tant que game.game_over est Faux :
        joueur_courant = (player_one si game.current_player == 1 sinon player_two)

        Si gui est fourni et joueur_courant est un Bot :
            attendre bot_delay secondes (pour visualiser le coup)

        coup = joueur_courant.choose_move()
        game.play_move(coup)

        Si gui est fourni :
            gui.draw_board()
            gui.update()

    Retourner game.get_winner()

Fin Fonction


```

##### `run_tournament(games_per_pair=100)`
```text
Fonction run_tournament(games_per_pair):
    Pour i de 0 à games_per_pair - 1 :
        Créer une partie
        Instancier les deux bots (ex: StupidBot vs StupidBot)
        winner = play_match(game, p1, p2, gui=None, bot_delay=0)
        Comptabiliser victoires P1, victoires P2 ou nuls
    Retourner statistiques
Fin Fonction
```