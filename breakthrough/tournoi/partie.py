"""Exécution d'une partie unique entre deux IA."""

import random
import time

from ..constantes import WHITE, BLACK, MAX_PLY
from ..jeu.plateau import Board
from ..ia.moteur import AIEngine

MAX_TURNS_TOURNAMENT = 200


def _jouer_partie(diff_white, diff_black, seed=None, verbose=False):
    """Joue une partie complète entre deux IA et retourne les statistiques.

    Paramètres
    ----------
    diff_white : str
        Niveau de difficulté de l'IA jouant les Blancs.
    diff_black : str
        Niveau de difficulté de l'IA jouant les Noirs.
    seed : int, optionnel
        Graine aléatoire pour la reproductibilité.
    verbose : bool
        Affiche chaque coup si True.

    Retourne
    --------
    tuple (winner, nb_moves, elapsed_time, total_nodes)
        winner       : WHITE, BLACK ou 0 (nul / limite atteinte)
        nb_moves     : nombre de coups joués
        elapsed_time : durée totale en secondes
        total_nodes  : nombre total de nœuds explorés par les deux IA
    """
    rng = random.Random(seed) if seed is not None else random.Random()

    board      = Board()
    ai_white   = AIEngine(diff_white, rng=random.Random(rng.getrandbits(64)), verbose=False)
    ai_black   = AIEngine(diff_black, rng=random.Random(rng.getrandbits(64)), verbose=False)
    nb_moves   = 0
    total_nodes = 0
    winner     = 0
    t0         = time.perf_counter()

    while nb_moves < MAX_TURNS_TOURNAMENT:
        turn  = board.turn
        legal = board.get_legal_moves(turn)
        if not legal:
            winner = BLACK if turn == WHITE else WHITE
            break

        ai        = ai_white if turn == WHITE else ai_black
        ai.tt.clear()
        ai.killer_moves  = [[None] * 2 for _ in range(MAX_PLY)]
        ai.history_table = {}

        move_start = time.perf_counter()
        move       = ai.get_best_move(board, turn)
        move_time  = time.perf_counter() - move_start
        total_nodes += ai.nodes_visited

        if move is None or move not in legal:
            winner = BLACK if turn == WHITE else WHITE
            break

        if verbose:
            side   = "B" if turn == WHITE else "N"
            (r1, c1), (r2, c2) = move
            mv_str = f"{chr(ord('a')+c1)}{r1+1}-{chr(ord('a')+c2)}{r2+1}"
            print(f"  Coup {nb_moves+1:>3} [{side}] {mv_str}  "
                  f"prof={ai.depth_reached}  {ai.nodes_visited:>7} nœuds  {move_time:.2f}s",
                  flush=True)

        board.apply_move(move)
        nb_moves += 1

        win, _ = board.is_win(turn)
        if win:
            winner = turn
            break

    return winner, nb_moves, time.perf_counter() - t0, total_nodes
