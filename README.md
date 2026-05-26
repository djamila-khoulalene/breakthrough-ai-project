# Breakthrough — Agent de jeu par recherche adversariale

**Auteurs** : Djamila Khoulalene & Massilva Djennadi  
**UE** : Intelligence Artificielle — L3 Informatique  
**Université** : Université Paris Cité  
**Année universitaire** : 2025–2026

---

## Table des matières

1. [Présentation du projet](#1-présentation-du-projet)
2. [Règles du jeu Breakthrough](#2-règles-du-jeu-breakthrough)
3. [Architecture du projet](#3-architecture-du-projet)
4. [Techniques d'IA implémentées](#4-techniques-dia-implémentées)
5. [Heuristiques d'évaluation](#5-heuristiques-dévaluation)
6. [Niveaux de difficulté](#6-niveaux-de-difficulté)
7. [Prérequis et installation](#7-prérequis-et-installation)
8. [Lancer le projet](#8-lancer-le-projet)
9. [Scripts expérimentaux](#9-scripts-expérimentaux)
10. [Tests unitaires](#10-tests-unitaires)
11. [Résultats expérimentaux](#11-résultats-expérimentaux)
12. [Figures générées](#12-figures-générées)
13. [Sauvegarde de partie](#13-sauvegarde-de-partie)
14. [Conseils pour macOS](#14-conseils-pour-macos)

---

## 1. Présentation du projet

Ce projet propose une implémentation complète et jouable du jeu de plateau **Breakthrough**, avec une intelligence artificielle à plusieurs niveaux reposant sur des techniques classiques de l'IA pour les jeux à deux joueurs à information parfaite.

**Objectifs du projet :**

- Implémenter les règles complètes du jeu Breakthrough sur un plateau 8×8 ;
- Concevoir un moteur de recherche adversariale (Minimax + Alpha-Bêta) avec les optimisations standard de la littérature : table de transposition, approfondissement itératif, fenêtre d'aspiration, killer moves, history heuristic, quiescence search ;
- Comparer expérimentalement plusieurs algorithmes et plusieurs heuristiques à travers des tournois automatisés ;
- Proposer une interface jouable — graphique (Tkinter) et ligne de commande.

Le projet est organisé autour d'un package Python `breakthrough/` découpé en modules cohérents et indépendants.

---

## 2. Règles du jeu Breakthrough

Breakthrough se joue sur un plateau **8 × 8**.

**Disposition initiale :**
- Chaque joueur possède **16 pions** placés sur ses deux premières rangées.
- Les Blancs (○) occupent les rangées 1 et 2 ; les Noirs (●) occupent les rangées 7 et 8.

**Déplacements autorisés :**

| Type de coup | Condition |
|---|---|
| Avance droite | La case devant est vide |
| Avance diagonale | La case en diagonale avant est vide **ou** occupée par un pion adverse (capture) |

Un pion **ne peut pas capturer en avançant tout droit** — seul le déplacement diagonal capture.

**Conditions de victoire :**

| Condition | Description |
|---|---|
| **Percée** | Un pion atteint la dernière rangée adverse |
| **Élimination** | L'adversaire n'a plus aucun pion sur le plateau |
| **Blocage** | L'adversaire n'a plus de coup légal disponible |

Le jeu est à somme nulle, à information parfaite, et sans possibilité de nul en pratique.

---

## 3. Architecture du projet

```text
Game_Breakthrough/
.
├── Djennadi_Khoulalene.pdf
├── README.md
├── benchmark_agents.py
├── breakthrough
│   ├── __init__.py
│   ├── __main__.py
│   ├── agents
│   │   ├── __init__.py
│   │   └── comparaison.py
│   ├── constantes.py
│   ├── ia
│   │   ├── __init__.py
│   │   ├── evaluation.py
│   │   ├── moteur.py
│   │   └── table_transposition.py
│   ├── interface
│   │   ├── __init__.py
│   │   ├── cli.py
│   │   ├── controleur.py
│   │   └── gui.py
│   ├── jeu
│   │   ├── __init__.py
│   │   ├── hachage_zobrist.py
│   │   └── plateau.py
│   └── tournoi
│       ├── __init__.py
│       ├── partie.py
│       └── statistiques.py
├── figures
│   ├── Interface_graphique.png
│   ├── logo_paris_cite.png
│   ├── nodes_vs_depth.png
│   ├── pst_heatmap.png
│   ├── time_vs_depth.png
│   └── winrate_matrix.png
├── plots
│   ├── plot_nodes_vs_depth.py
│   ├── plot_pst.py
│   └── plot_winrate_matrix.py
├── resultats_tournoi
│   ├── duel_Difficile_vs_Difficile_20260510_000810.txt
│   ├── duel_Facile_vs_Facile_20260509_212122.txt
│   ├── duel_Facile_vs_Moyen_20260509_235958.txt
│   ├── duel_Moyen_vs_Difficile_20260510_001022.txt
│   └── duel_Moyen_vs_Moyen_20260509_232502.txt
├── run_matchup.py
├── run_tournoi.py
├── test_breakthrough.py
└── tournoi_resultats.csv

### Séparation des responsabilités

| Module | Responsabilité |
|---|---|
| `jeu/` | Représentation du plateau, coups légaux, conditions de victoire, hash Zobrist |
| `ia/` | Algorithme de recherche, évaluation, table de transposition |
| `interface/` | Interaction avec l'utilisateur (GUI + CLI) |
| `tournoi/` | Automatisation des parties, statistiques, export CSV |
| `agents/` | Agents simplifiés pour les expériences de benchmark |

Cette architecture modulaire sépare clairement le moteur de jeu, l'IA et les interfaces, ce qui rend le code maintenable et testable indépendamment.

---

## 4. Techniques d'IA implémentées

### 4.1 Minimax

L'algorithme **Minimax** explore l'arbre de jeu en supposant que les deux joueurs jouent de façon optimale. Le joueur maximisant cherche à maximiser son score ; le joueur minimisant cherche à le minimiser.

Complexité sans optimisation : **O(b^d)** où b est le facteur de branchement moyen et d la profondeur de recherche. Dans Breakthrough, b ≈ 14–17 en début de partie.

### 4.2 Élagage alpha-bêta

L'**élagage alpha-bêta** réduit l'arbre exploré sans modifier le résultat. Il maintient deux bornes :
- **alpha** : le meilleur score garanti pour le maximisant ;
- **beta** : le meilleur score garanti pour le minimisant.

Toute branche dont le score ne peut pas améliorer ces bornes est élagée. Dans le meilleur cas, la complexité descend à **O(b^(d/2))**, ce qui double la profondeur atteignable pour un même budget de calcul.

### 4.3 Table de transposition (hachage Zobrist)

La **table de transposition** mémorise les positions déjà évaluées pour éviter de les recalculer. Chaque position est identifiée par un **hash de Zobrist** : un entier 64 bits calculé en XOR-ant des valeurs aléatoires associées à chaque (case, pièce).

L'hash est mis à jour **incrémentalement** à chaque `apply_move` / `undo_move` en O(1), sans recalcul complet du plateau.

Chaque entrée stocke :
- la profondeur à laquelle la position a été évaluée ;
- le score ;
- un flag (`EXACT`, `UPPER`, `LOWER`) selon le type de coupure alpha-bêta ;
- le meilleur coup trouvé (utilisé pour l'ordonnancement).

### 4.4 Approfondissement itératif (Iterative Deepening)

Le moteur explore successivement les profondeurs 1, 2, 3, …, d au lieu d'aller directement à la profondeur maximale. Avantages :
- on dispose toujours d'un meilleur coup de la recherche précédente ;
- on peut interrompre la recherche proprement si le temps est écoulé ;
- les nœuds des profondeurs précédentes sont réutilisés via la table de transposition.

Le coût supplémentaire de re-explorer les profondeurs inférieures est marginal (la quasi-totalité des nœuds se trouve à la dernière profondeur).

### 4.5 Fenêtre d'aspiration (Aspiration Window)

À partir de la profondeur 4, le moteur commence la recherche avec une **fenêtre étroite** autour du score de la profondeur précédente :

```
alpha = score_précédent - 50
beta  = score_précédent + 50
```

Si le score sort de la fenêtre (fail-low ou fail-high), la recherche reprend avec une fenêtre infinie. Cette technique réduit le nombre de nœuds explorés dans les cas fréquents où le score varie peu d'une profondeur à l'autre.

### 4.6 Ordonnancement des coups (Move Ordering)

Un bon ordonnancement permet à l'élagage alpha-bêta d'éliminer un maximum de branches. Le moteur ordonne les coups dans l'ordre suivant :

| Priorité | Source |
|---|---|
| 1 | Coup de la table de transposition (`+100 000`) |
| 2 | Captures (`+10 000`) |
| 3 | Premier killer move (`+5 000`) |
| 4 | Deuxième killer move (`+3 000`) |
| 5 | History heuristic (score cumulé des coupures bêta) |
| 6 | Proximité de la ligne adverse (heuristique positionnelle) |

### 4.7 Killer Moves

Les **killer moves** sont des coups non-capturants qui ont provoqué une coupure bêta à la même profondeur dans une autre branche. L'hypothèse est qu'un coup réfutant dans un contexte a de bonnes chances de réfuter dans un contexte voisin. On en mémorise deux par niveau de profondeur.

### 4.8 History Heuristic

La **history heuristic** maintient un compteur pour chaque couple `(joueur, coup)` qui a provoqué une coupure bêta, en ajoutant `depth²` à chaque fois. Les coups avec un score élevé sont placés en tête de liste lors de l'ordonnancement.

### 4.9 Quiescence Search

La **quiescence search** (recherche de quiescence) s'applique aux feuilles de l'arbre principal. Elle prolonge la recherche sur les captures uniquement, jusqu'à atteindre une position stable (sans capture immédiate disponible). Cela évite l'**effet d'horizon** — évaluer une position juste avant une capture désavantageuse.

Le stand-pat (évaluation statique sans coups) sert de borne inférieure pour le maximisant : si la position statique est déjà meilleure que beta, on élagua immédiatement.

---

## 5. Heuristiques d'évaluation

### 5.1 Évaluateur de base (utilisé par Facile)

L'évaluateur de base (`Evaluator`) effectue un parcours complet du plateau et additionne pour chaque camp :

| Composante | Poids |
|---|---|
| Matériel (nombre de pions) | +200 par pion |
| Table positionnelle PST | Variable (0 à 1000 selon rangée et colonne) |
| Proximité de la ligne adverse | Exponentiel (0 à 10 000) |
| Protection arrière (pion soutenu) | +25 |
| Mur défensif (pion voisin latéralement) | +40 |
| Pion bloqué par un allié devant | −20 |
| Pion passé (aucun adversaire devant) | +60 × distance |

La **table positionnelle (PST)** valorise les cases centrales et les rangées avancées :

```
Rangée 8 (but)  : 1000  pour toutes les colonnes
Rangée 7        :  50,  80, 120, 180, 180, 120,  80,  50
Rangée 6        :  30,  45,  70,  90,  90,  70,  45,  30
…
```

### 5.2 Niveau Moyen — `eval_medium_v1`

Réutilise l'évaluateur de base et ajoute une valorisation des pions avancés (rangée ≥ 4) :

```python
score += 35 × (nb_pions_avancés_moi - nb_pions_avancés_adversaire)
```

Cela produit un comportement plus agressif en favorisant l'avance rapide des pions, sans surcoût de calcul significatif.

### 5.3 Niveau Difficile — `eval_hard_v3`

Renforce le coefficient des pions avancés (35 → 60) et ajoute une pénalité pour les pions adverses très avancés (rangée ≥ 5) :

```python
score += 60 × (pions_avancés_moi - pions_avancés_adversaire)
score -= 120 × pions_adverses_très_avancés
```

Couplé à une recherche plus profonde (profondeur max 14, timeout 5 s), ce niveau reconnaît mieux les menaces de course à la promotion.

### 5.4 Heuristiques avancées (expérimentales)

Le code contient deux heuristiques supplémentaires expérimentées pendant le développement :

**`eval_strong_v2`** — un seul parcours du plateau complet, calcule en parallèle :
- la distance BFS à la ligne adverse pour les pions candidats à la course ;
- un score de course comparatif (my_best_run vs opp_best_run) ;
- une pénalité multi-menaces (lorsque l'adversaire a plusieurs coureurs simultanés) ;
- une valorisation des pions en aile (colonnes A et H) difficiles à bloquer ;
- une pénalité pour les pions exposés sans soutien.

**`eval_expert_v2`** — étend `eval_strong_v2` avec :
- la mobilité (nombre de coups légaux) ;
- la structure de pions (protection, phalange, pions isolés) ;
- une analyse des pions accrochés (hanging pawns) ;
- un comptage des coureurs multiples avec bonus/pénalité exponentiels.

Ces heuristiques sont réexportées pour les expériences mais ne sont pas utilisées par les trois niveaux publics de l'interface.

---

## 6. Niveaux de difficulté

| Niveau | Identifiant | Profondeur max | Timeout | Heuristique |
|---|---|---:|---:|---|
| **Facile** | `easy` | 3 | 1,0 s | `Evaluator` (base) |
| **Moyen** | `medium` | 4 | 1,0 s | `eval_medium_v1` |
| **Difficile** | `hard` | 14 | 5,0 s | `eval_hard_v3` |

**Note importante :** la profondeur maximale est une borne théorique. Grâce à l'approfondissement itératif, le moteur explore progressivement les profondeurs 1, 2, 3, … et s'interrompt proprement au dépassement du timeout en restituant le meilleur coup de la dernière profondeur complète.

En pratique, le niveau Difficile atteint typiquement des profondeurs de 6 à 10 selon la complexité de la position.

---

## 7. Prérequis et installation

### Dépendances

- **Python 3.8 ou supérieur** (testé sur Python 3.14) ;
- `tkinter` — inclus dans la distribution standard Python (interface graphique) ;
- `matplotlib` et `numpy` — pour la génération des figures uniquement.

Le moteur de jeu et l'IA ne dépendent **d'aucune bibliothèque externe** : tout repose sur la bibliothèque standard Python.

### Installation des dépendances optionnelles

```bash
pip install matplotlib numpy
```

Ou via l'environnement virtuel fourni :

```bash
python3 -m venv venv
source venv/bin/activate
pip install matplotlib numpy
```

### Positionnement

Toutes les commandes ci-dessous doivent être exécutées depuis **le répertoire racine du projet** :

```bash
cd Game_Breakthrough/
```

---

## 8. Lancer le projet

### 8.0 Via le script shell (recommandé)

Un script shell `run.sh` est fourni pour lancer toutes les fonctionnalités sans avoir à retenir les commandes :

```bash
bash run.sh gui          # Interface graphique (défaut)
bash run.sh play         # Humain vs IA en ligne de commande
bash run.sh cli          # Menu CLI complet
bash run.sh test         # Tests unitaires
bash run.sh tournoi      # Tournoi round-robin
bash run.sh matchup Moyen Difficile 20   # Duel personnalisé
bash run.sh benchmark    # Benchmark des algorithmes
bash run.sh figures      # Générer les figures
bash run.sh install      # Installer matplotlib et numpy
bash run.sh help         # Afficher l'aide
```

### 8.1 Interface graphique (Tkinter)

```bash
python3 -m breakthrough
```

L'interface permet de :
- choisir le type de joueur (Humain ou IA) pour les Blancs et les Noirs ;
- sélectionner le niveau de difficulté de l'IA ;
- afficher le plateau avec les coups légaux mis en surbrillance ;
- utiliser les boutons `Nouvelle Partie`, `Annuler le coup` et `Sauvegarder`.

### 8.2 Mode Humain vs IA en ligne de commande

```bash
python3 -m breakthrough --play
```

Affiche le plateau en ASCII :

```
     A   B   C   D   E   F   G   H
   ┌───┬───┬───┬───┬───┬───┬───┬───┐
 8 │ ● │ ● │ ● │ ● │ ● │ ● │ ● │ ● │ 8
   ├───┼───┼───┼───┼───┼───┼───┼───┤
 7 │ ● │ ● │ ● │ ● │ ● │ ● │ ● │ ● │ 7
   ├───┼───┼───┼───┼───┼───┼───┼───┤
   …
   └───┴───┴───┴───┴───┴───┴───┴───┘
     A   B   C   D   E   F   G   H
```

**Formats de coups acceptés :**

```
e2 e3      (espace)
e2-e3      (tiret)
e2e3       (collé)
```

**Commandes disponibles :**

| Commande | Action |
|---|---|
| `q` / `quit` / `exit` | Quitter |
| `u` / `undo` | Annuler le dernier coup |
| `l` / `list` | Lister les coups légaux |

### 8.3 Menu CLI complet

```bash
python3 -m breakthrough --cli
```

Le menu propose :
1. Tournoi complet entre les IA publiques ;
2. Duel personnalisé entre deux niveaux ;
3. Estimation du facteur de branchement moyen ;
4. Mode Humain vs IA ;
5. Quitter.

---

## 9. Scripts expérimentaux

### 9.1 Duel entre deux niveaux

```bash
python3 run_matchup.py <NiveauA> <NiveauB> [n_parties]
```

**Niveaux disponibles :** `Facile`, `Moyen`, `Difficile`

**Exemples :**

```bash
python3 run_matchup.py Facile Moyen 50
python3 run_matchup.py Moyen Difficile 50
python3 run_matchup.py Facile Difficile 10
```

Ce script :
- alterne automatiquement les couleurs (A joue Blanc les parties paires, Noir les parties impaires) ;
- affiche la progression toutes les 10 parties ;
- génère un rapport texte horodaté dans `resultats_tournoi/`.

Exemple de rapport généré :
```
resultats_tournoi/duel_Moyen_vs_Difficile_20260510_001022.txt
```

### 9.2 Tournoi complet round-robin

```bash
python3 run_tournoi.py
```

Lance un tournoi **round-robin** entre les trois niveaux publics (Facile, Moyen, Difficile), soit 3 duels de 50 parties chacun. Exporte automatiquement les résultats dans `tournoi_resultats.csv`.

### 9.3 Benchmark des algorithmes

```bash
python3 benchmark_agents.py
```

Compare empiriquement quatre variantes algorithmiques aux mêmes profondeurs :

| Agent | Description |
|---|---|
| `Greedy` | Sélection gloutonne à profondeur 1 |
| `Minimax` | Minimax pur, sans optimisation |
| `Alpha-Beta` | Minimax + élagage alpha-bêta |
| `Alpha-Beta+TT` | Alpha-bêta + table de transposition Zobrist |

Les résultats (temps de calcul, nœuds explorés) sont exportés dans `benchmark_agents.csv`.

### 9.4 Génération des figures

```bash
python3 plots/plot_pst.py            # Heatmap de la table positionnelle PST
python3 plots/plot_nodes_vs_depth.py # Comparaison nœuds et temps par profondeur
python3 plots/plot_winrate_matrix.py # Matrice des taux de victoire entre niveaux
```

Figures générées dans `figures/` :

| Fichier | Contenu |
|---|---|
| `pst_heatmap.png` | Visualisation de la PST (valeur positionnelle par case) |
| `nodes_vs_depth.png` | Nombre de nœuds explorés selon la profondeur et l'algorithme |
| `time_vs_depth.png` | Temps de calcul selon la profondeur et l'algorithme |
| `winrate_matrix.png` | Taux de victoire croisé entre Facile, Moyen et Difficile |

---

## 10. Tests unitaires

```bash
python3 test_breakthrough.py
```

La suite compte **21 tests** répartis en cinq classes :

| Classe | Cas testés |
|---|---|
| `TestBoard` | Comptage initial des pièces, nombre de coups légaux (22 par camp), identité apply/undo avec et sans capture, percée blanche et noire, élimination, interdiction de capture droite |
| `TestZobrist` | Hash incrémental cohérent avec le calcul complet, deux positions distinctes ont des hashs différents, deux chemins menant à la même position ont le même hash |
| `TestRunDistance` | Pion déjà à la ligne adverse (distance 0), chemin libre (distance 2), contournement d'un allié bloquant la colonne |
| `TestAI` | Mat en un coup détecté, coup légal toujours renvoyé en position initiale, respect du timeout sur le niveau Facile |
| `TestGameController` | Victoire par percée détectée via `play_move`, victoire par blocage détectée via `play_move`, `undo` restaure exactement le plateau et le tour |

Ces tests constituent un filet de sécurité pour valider les invariants fondamentaux du moteur avant les expériences de tournoi.

---

## 11. Résultats expérimentaux

### 11.1 Facteur de branchement

Le facteur de branchement moyen mesuré sur 100 états de parties aléatoires est d'environ **14 à 17 coups par position**. Il est plus élevé en ouverture (nombreux pions actifs) et décroît en milieu et fin de partie à mesure que les pions sont capturés.

### 11.2 Benchmark des algorithmes

Comparaison empirique des quatre variantes à profondeur croissante (position initiale, `benchmark_agents.py`) :

| Agent | Profondeur | Temps (s) | Nœuds |
|---|---:|---:|---:|
| Greedy | 1 | 0,002 | 22 |
| Minimax pur | 3 | 0,778 | 11 638 |
| Alpha-Beta | 3 | 0,056 | 878 |
| Alpha-Beta + TT | 3 | 0,058 | 878 |
| Minimax pur | 4 | 18,494 | 267 674 |
| Alpha-Beta | 4 | 0,222 | 3 784 |
| Alpha-Beta + TT | 4 | 0,196 | 3 472 |
| Alpha-Beta | 6 | 6,723 | 132 097 |
| Alpha-Beta + TT | 6 | 3,163 | 74 195 |

L'élagage alpha-bêta réduit le nombre de nœuds d'un facteur **×13** à profondeur 3 et **×70** à profondeur 4 par rapport au Minimax pur. La table de transposition apporte un gain supplémentaire visible à partir de la profondeur 5 : **×1,8 en nœuds** et **×2,1 en temps** à profondeur 6, grâce à la réutilisation des positions déjà évaluées via le hachage Zobrist.

### 11.3 Tournoi complet round-robin

Tournoi entre les trois niveaux publics — 50 parties par duel, alternance des couleurs (script `run_tournoi.py`) :

#### Facile vs Moyen

| Victoires Facile | Victoires Moyen | Coups moy. | Temps moy./partie | Nœuds moy. | Temps moy./coup |
|---:|---:|---:|---:|---:|---:|
| 7 / 50 | 43 / 50 | 58,4 | 10,15 s | 121 784 | 173,64 ms |

#### Facile vs Difficile

| Victoires Facile | Victoires Difficile | Coups moy. | Temps moy./partie | Nœuds moy. | Temps moy./coup |
|---:|---:|---:|---:|---:|---:|
| 3 / 50 | 47 / 50 | 51,2 | 118,95 s | 1 788 232 | 2 321,39 ms |

#### Moyen vs Difficile

| Victoires Moyen | Victoires Difficile | Coups moy. | Temps moy./partie | Nœuds moy. | Temps moy./coup |
|---:|---:|---:|---:|---:|---:|
| 10 / 50 | 40 / 50 | 64,0 | 158,41 s | 2 518 645 | 2 476,00 ms |

#### Classement final

| Classement | Niveau | Victoires totales |
|---:|---|---:|
| 1 | **Difficile** | **87 / 100** |
| 2 | **Moyen** | **53 / 100** |
| 3 | **Facile** | **10 / 100** |

La hiérarchie est nette et sans ambiguïté : chaque niveau supérieur domine le niveau inférieur de façon très marquée.

### 11.4 Duels miroir — mesure de l'équilibre du jeu

Les duels entre deux instances identiques permettent de vérifier que le jeu est équilibré et que l'implémentation ne favorise pas artificiellement un camp.

#### Facile vs Facile (50 parties)

| Victoires A | Victoires B | Blancs A | Noirs A | Coups moy. | Temps moy./partie | Nœuds moy. | Temps moy./coup |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 25 / 50 | 25 / 50 | 15 | 10 | 60,4 | 3,22 s | 53 679 | 53,24 ms |

Équilibre parfait 25–25 sur 50 parties. L'avantage des Blancs existe (15 victoires contre 10) mais se compense symétriquement sur l'ensemble du duel.

#### Moyen vs Moyen (50 parties)

| Victoires A | Victoires B | Blancs A | Noirs A | Coups moy. | Temps moy./partie | Nœuds moy. | Temps moy./coup |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 31 / 50 | 19 / 50 | 18 | 13 | 53,8 | 15,29 s | 169 266 | 283,91 ms |

L'avantage du premier joueur est plus marqué à ce niveau (62 % pour A). À profondeur 4, l'IA qui joue en premier impose plus tôt la pression offensive.

#### Difficile vs Difficile (50 parties)

| Victoires A | Victoires B | Blancs A | Noirs A | Coups moy. | Temps moy./partie | Nœuds moy. | Temps moy./coup |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 29 / 50 | 21 / 50 | 7 | 22 | 53,6 | 241,10 s | 4 322 070 | 4 501 ms |

Résultat contre-intuitif : les Noirs remportent **80 %** de leurs parties en tant que Noirs (22/29 victoires de A proviennent du camp Noir). À profondeur élevée, l'IA anticipe mieux les courses à la promotion et l'avantage classique du premier joueur s'inverse : jouer en second permet de répondre plus précisément aux menaces.

### 11.5 Synthèse

| Duel | Taux de victoire du niveau supérieur | Nœuds moy. |
|---|---:|---:|
| Facile vs Facile | 50 % (équilibre parfait) | 53 679 |
| Facile vs Moyen | 86 % pour Moyen | 121 784 |
| Moyen vs Moyen | 62 % (avantage du trait) | 169 266 |
| Moyen vs Difficile | 80 % pour Difficile | 2 518 645 |
| Facile vs Difficile | 94 % pour Difficile | 1 788 232 |
| Difficile vs Difficile | 58 % (A=29, B=21) | 4 322 070 |

- **La hiérarchie est robuste** : chaque amélioration heuristique produit un gain de victoires significatif et reproductible.
- **Le nombre de nœuds explorés croît fortement avec le niveau** : de 53 679 (Facile) à 4 322 070 (Difficile dans le duel miroir), soit un facteur ×80.
- **L'avantage du premier joueur s'inverse à haut niveau** : à Difficile, les Noirs remportent 80 % de leurs parties (Noirs A = 22/29), contre un avantage blanc habituel aux niveaux inférieurs.
- **Le saut qualitatif le plus important** se situe entre Moyen et Difficile, où la profondeur de recherche multipliée permet de détecter les courses à la promotion que Moyen manque systématiquement.

### 11.6 Comportement observé par niveau

- **Facile** (53 ms/coup, ~54k nœuds) : réactions immédiates correctes mais incapacité à anticiper les menaces au-delà de 3 coups. Vulnérable aux sacrifices tactiques à moyen terme.
- **Moyen** (174–284 ms/coup, ~122–169k nœuds) : jeu offensif grâce à la valorisation des pions avancés. Profondeur 4, répond correctement aux menaces directes mais manque les plans profonds.
- **Difficile** (~4,5 s/coup, ~4,3M nœuds en duel miroir) : exploration profonde (7 à 10 niveaux effectifs selon la position), pénalise activement les pions adverses très avancés et détecte les courses à la promotion que les autres niveaux manquent.

---

## 12. Figures générées

Les figures suivantes sont disponibles dans le dossier `figures/` :

| Figure | Description |
|---|---|
| `pst_heatmap.png` | Heatmap de la table positionnelle (PST) — visualise la valeur accordée à chaque case du plateau selon la rangée et la colonne |
| `nodes_vs_depth.png` | Courbes comparatives du nombre de nœuds explorés (Greedy / Minimax / Alpha-Beta / Alpha-Beta+TT) en fonction de la profondeur |
| `time_vs_depth.png` | Courbes du temps de calcul correspondant |
| `winrate_matrix.png` | Matrice des taux de victoire entre Facile, Moyen et Difficile |

---

## 13. Sauvegarde de partie

Depuis l'interface graphique, le bouton **Sauvegarder** exporte la partie en cours dans un fichier texte contenant :
- la date et l'heure ;
- la configuration des joueurs (Humain / IA, niveau) ;
- le résultat de la partie ;
- la séquence complète des coups joués.

---

## 14. Conseils pour macOS

Pour lancer un duel long en arrière-plan sans mise en veille du système :

```bash
nohup caffeinate -i python3 run_matchup.py Moyen Difficile 50 \
    > moyen_vs_difficile.log 2>&1 &
```

Pour suivre la progression en temps réel :

```bash
tail -f moyen_vs_difficile.log
```

> `Ctrl+C` sur `tail -f` n'interrompt **pas** le tournoi, seulement l'affichage du log.  
> `caffeinate` empêche la mise en veille système pendant toute la durée de l'exécution.

---

## Récapitulatif des techniques implémentées

| Technique | Module | Rôle |
|---|---|---|
| Minimax | `ia/moteur.py` | Recherche adversariale de base |
| Élagage alpha-bêta | `ia/moteur.py` | Réduction de l'arbre (O(b^d) → O(b^(d/2))) |
| Hachage Zobrist | `jeu/hachage_zobrist.py` | Identification unique des positions en O(1) |
| Table de transposition | `ia/table_transposition.py` | Mémorisation des positions déjà évaluées |
| Approfondissement itératif | `ia/moteur.py` | Recherche anytime avec meilleur coup disponible |
| Fenêtre d'aspiration | `ia/moteur.py` | Réduction du nombre de nœuds explorés |
| Killer moves | `ia/moteur.py` | Ordonnancement des coups non-capturants réfutants |
| History heuristic | `ia/moteur.py` | Ordonnancement basé sur l'historique des coupures |
| Quiescence search | `ia/moteur.py` | Élimination de l'effet d'horizon sur les captures |
| PST (Piece-Square Table) | `constantes.py` | Valeur positionnelle par case |
| Pions passés | `ia/evaluation.py` | Valorisation des pions sans adversaire devant eux |
| BFS de course | `ia/evaluation.py` | Distance minimale à la ligne adverse (heuristiques avancées) |
