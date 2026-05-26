"""Breakthrough — moteur de jeu, IA, GUI et outils CLI.

Ce module réexporte tous les symboles publics pour la compatibilité
avec les scripts existants (run_matchup.py, run_tournoi.py, test_breakthrough.py).
"""

try:
    import tkinter as tk
    HAS_TKINTER = True
except ImportError:
    HAS_TKINTER = False

# Constantes
from .constantes import (
    BOARD_SIZE, WHITE, BLACK, EMPTY,
    COLOR_LIGHT, COLOR_DARK, COLOR_HIGHLIGHT,
    COLOR_PIECE_WHITE, COLOR_PIECE_BLACK, COLOR_PIECE_OUTLINE,
    EASY, MEDIUM, HARD, STRONG, EXPERT,
    PUBLIC_LEVELS,
    TT_EXACT, TT_UPPER, TT_LOWER,
    MAX_PLY,
    PST, PROXIMITY, RUN_BONUS_ME, RUN_PENALTY_OPP,
    WIN_SCORE,
)

# Jeu
from .jeu.hachage_zobrist import ZobristHasher
from .jeu.plateau import Board

# IA
from .ia.table_transposition import TranspositionTable
from .ia.evaluation import (
    Evaluator, _BASE_EVALUATOR,
    eval_medium_v1, eval_hard_v3, eval_strong_v2, eval_expert_v2,
    _dir, _min_run_distance, _best_run, _count_runners, _count_advanced,
    _defenders_behind, _is_hanging, _race_score_v2,
    _multi_threat_penalty, _wing_runner_bonus, _pawn_structure_score,
)
from .ia.moteur import AIEngine

# Tournoi
from .tournoi.partie import _jouer_partie, MAX_TURNS_TOURNAMENT
from .tournoi.statistiques import (
    tournoi, tournoi_complet, print_stats, export_csv, estimate_branching_factor,
)

# Interface
from .interface.controleur import GameController, GameSaver
from .interface.cli import (
    jouer_cli, menu_cli, _print_board_ascii, _parse_move, _move_to_str, _ask_n,
)

# Agents de comparaison
from .agents.comparaison import (
    GreedyAgent, MinimaxAgent, AlphaBetaAgent, AlphaBetaTTAgent,
)

# GUI (conditionnelle)
if HAS_TKINTER:
    from .interface.gui import BreakthroughGUI
