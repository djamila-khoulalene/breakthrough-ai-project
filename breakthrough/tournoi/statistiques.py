"""Gestion des tournois, statistiques et export CSV."""

import csv
import random

from ..constantes import WHITE, BLACK, PUBLIC_LEVELS
from ..jeu.plateau import Board
from .partie import _jouer_partie


def tournoi(name_a, diff_a, name_b, diff_b, n=50, seed_base=0, verbose=True):
    stats = {
        "name_a": name_a, "diff_a": diff_a,
        "name_b": name_b, "diff_b": diff_b,
        "n_games": n,
        "A_wins": 0,          "B_wins": 0,         "draws": 0,
        "A_wins_as_white": 0, "A_wins_as_black": 0,
        "B_wins_as_white": 0, "B_wins_as_black": 0,
        "avg_moves": 0.0,     "avg_time_s": 0.0,
        "avg_nodes": 0.0,     "avg_ms_per_move": 0.0,
    }
    total_moves = total_time = total_nodes = 0

    for k in range(n):
        a_is_white = (k % 2 == 0)
        seed       = seed_base + k

        if a_is_white:
            w, nb, dt, nodes = _jouer_partie(diff_a, diff_b, seed, verbose=False)
            if w == WHITE:
                stats["A_wins"] += 1; stats["A_wins_as_white"] += 1
            elif w == BLACK:
                stats["B_wins"] += 1; stats["B_wins_as_black"] += 1
            else:
                stats["draws"] += 1
        else:
            w, nb, dt, nodes = _jouer_partie(diff_b, diff_a, seed, verbose=False)
            if w == WHITE:
                stats["B_wins"] += 1; stats["B_wins_as_white"] += 1
            elif w == BLACK:
                stats["A_wins"] += 1; stats["A_wins_as_black"] += 1
            else:
                stats["draws"] += 1

        total_moves += nb; total_time += dt; total_nodes += nodes

        if verbose and (n <= 5 or (k + 1) % 10 == 0):
            gagnant = (name_a if (a_is_white and w == WHITE) or
                                 (not a_is_white and w == BLACK)
                       else name_b if w != 0 else "—")
            print(f"  [{k+1}/{n}] A={stats['A_wins']} B={stats['B_wins']} nuls={stats['draws']}"
                  f"  |  vainqueur={gagnant}  coups={nb}  {dt:.1f}s", flush=True)

    stats["avg_moves"]       = round(total_moves / n, 1)
    stats["avg_time_s"]      = round(total_time  / n, 4)
    stats["avg_nodes"]       = round(total_nodes / n)
    stats["avg_ms_per_move"] = round(
        (total_time / total_moves * 1000) if total_moves else 0, 2)
    return stats


def print_stats(stats):
    a, b = stats["name_a"], stats["name_b"]
    print(f"\n{'═'*56}")
    print(f"  {a} ({stats['diff_a']})  vs  {b} ({stats['diff_b']})")
    print(f"{'─'*56}")
    print(f"  Parties          : {stats['n_games']}")
    print(f"  Victoires {a[:8]:<8}: {stats['A_wins']:>4}  "
          f"(blancs={stats['A_wins_as_white']} / noirs={stats['A_wins_as_black']})")
    print(f"  Victoires {b[:8]:<8}: {stats['B_wins']:>4}  "
          f"(blancs={stats['B_wins_as_white']} / noirs={stats['B_wins_as_black']})")
    print(f"  Nuls             : {stats['draws']:>4}")
    print(f"{'─'*56}")
    print(f"  Coups moy.       : {stats['avg_moves']}")
    print(f"  Temps moy/partie : {stats['avg_time_s']:.4f}s")
    print(f"  Nœuds moy.       : {stats['avg_nodes']:,}")
    print(f"  Temps moy/coup   : {stats['avg_ms_per_move']:.2f}ms")
    print(f"{'═'*56}")


def tournoi_complet(n=50, verbose=True):
    niveaux  = PUBLIC_LEVELS
    all_stats = []
    nb_duels  = len(niveaux) * (len(niveaux)-1) // 2
    duel_num  = 0

    print(f"\n{'═'*56}")
    print(f"  TOURNOI BREAKTHROUGH — {n} parties par duel")
    print(f"{'═'*56}")

    for i in range(len(niveaux)):
        for j in range(i+1, len(niveaux)):
            name_a, diff_a = niveaux[i]
            name_b, diff_b = niveaux[j]
            duel_num += 1
            print(f"\n[{duel_num}/{nb_duels}] {name_a} vs {name_b}…", flush=True)
            s = tournoi(name_a, diff_a, name_b, diff_b, n=n,
                        seed_base=duel_num*1000, verbose=verbose)
            print_stats(s)
            all_stats.append(s)

    print(f"\n{'═'*56}")
    print("  CLASSEMENT FINAL")
    print(f"{'─'*56}")
    points = {}
    for s in all_stats:
        points[s["name_a"]] = points.get(s["name_a"], 0) + s["A_wins"]
        points[s["name_b"]] = points.get(s["name_b"], 0) + s["B_wins"]
    for rank, (name, wins) in enumerate(
            sorted(points.items(), key=lambda x: x[1], reverse=True), 1):
        print(f"  {rank}. {name:<12} {wins} victoires")
    print(f"{'═'*56}")

    return all_stats


def export_csv(filename, all_stats):
    fields = [
        "IA_A", "Diff_A", "IA_B", "Diff_B", "N_parties",
        "A_wins", "B_wins", "Nuls",
        "A_wins_blancs", "A_wins_noirs",
        "B_wins_blancs", "B_wins_noirs",
        "Coups_moy", "Temps_moy_s", "Noeuds_moy", "Temps_par_coup_ms",
    ]
    with open(filename, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for s in all_stats:
            w.writerow({
                "IA_A": s["name_a"],   "Diff_A": s["diff_a"],
                "IA_B": s["name_b"],   "Diff_B": s["diff_b"],
                "N_parties": s["n_games"],
                "A_wins": s["A_wins"], "B_wins": s["B_wins"],
                "Nuls":   s["draws"],
                "A_wins_blancs": s["A_wins_as_white"],
                "A_wins_noirs":  s["A_wins_as_black"],
                "B_wins_blancs": s["B_wins_as_white"],
                "B_wins_noirs":  s["B_wins_as_black"],
                "Coups_moy":     s["avg_moves"],
                "Temps_moy_s":   s["avg_time_s"],
                "Noeuds_moy":    s["avg_nodes"],
                "Temps_par_coup_ms": s["avg_ms_per_move"],
            })
    print(f"\nExporté → {filename}")


def estimate_branching_factor(n_steps=100):
    rng = random.Random(42)
    board = Board(); total = 0; count = 0
    for _ in range(n_steps):
        moves = board.get_legal_moves(board.turn)
        if not moves: break
        total += len(moves); count += 1
        board.apply_move(rng.choice(moves))
    bf = total / count if count else 0
    print(f"Facteur de branchement moyen : {bf:.2f}  (sur {count} états)")
    return bf
