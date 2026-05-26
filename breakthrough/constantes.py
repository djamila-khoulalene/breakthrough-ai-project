"""Constantes globales du jeu Breakthrough."""

BOARD_SIZE = 8
WHITE = 1
BLACK = 2
EMPTY = 0

# Couleurs GUI
COLOR_LIGHT = "#ebecd0"
COLOR_DARK = "#779556"
COLOR_HIGHLIGHT = "#f6f669"
COLOR_PIECE_WHITE = "#ffffff"
COLOR_PIECE_BLACK = "#303030"
COLOR_PIECE_OUTLINE = "#000000"

# Niveaux de difficulté
EASY   = "easy"
MEDIUM = "medium"
HARD   = "hard"
STRONG = "strong"
EXPERT = "expert"

# Niveaux visibles dans l'interface et le tournoi
PUBLIC_LEVELS = [
    ("Facile",    EASY),
    ("Moyen",     MEDIUM),
    ("Difficile", HARD),
]

# Flags table de transposition
TT_EXACT = 0
TT_UPPER = 1   # score <= alpha (fail-low)
TT_LOWER = 2   # score >= beta  (fail-high)

MAX_PLY = 256

# Tables de valeurs positionnelles (Piece-Square Tables)
PST = [
    [   0,   0,   0,   0,   0,   0,   0,   0],
    [   5,  10,  10,  10,  10,  10,  10,   5],
    [  10,  15,  20,  25,  25,  20,  15,  10],
    [  15,  25,  35,  40,  40,  35,  25,  15],
    [  20,  30,  45,  55,  55,  45,  30,  20],
    [  30,  45,  70,  90,  90,  70,  45,  30],
    [  50,  80, 120, 180, 180, 120,  80,  50],
    [1000,1000,1000,1000,1000,1000,1000,1000],
]
PROXIMITY = [0, 10, 30, 80, 200, 600, 2000, 10000]

# Récompense/pénalité pour la distance de course à la ligne adverse
RUN_BONUS_ME    = {1: 2200, 2: 900,  3: 320,  4: 130, 5: 50}
RUN_PENALTY_OPP = {1: 3500, 2: 1800, 3: 650,  4: 220, 5: 80}

WIN_SCORE = 1_000_000
