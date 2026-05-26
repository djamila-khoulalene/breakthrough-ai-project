"""Interface en ligne de commande — Humain vs IA et menu principal."""

import time

from ..constantes import WHITE, BLACK, MEDIUM, PUBLIC_LEVELS
from ..jeu.plateau import Board
from ..ia.moteur import AIEngine
from ..tournoi.statistiques import tournoi, tournoi_complet, export_csv, estimate_branching_factor


def _print_board_ascii(board_obj, turn):
    print()
    print("     A   B   C   D   E   F   G   H")
    print("   ┌───┬───┬───┬───┬───┬───┬───┬───┐")
    for r in range(7, -1, -1):
        row = f" {r+1} │"
        for c in range(8):
            piece = board_obj.get_piece(r, c)
            if piece == WHITE:   row += " ○ │"
            elif piece == BLACK: row += " ● │"
            else:                row += "   │"
        row += f" {r+1}"
        print(row)
        if r > 0:
            print("   ├───┼───┼───┼───┼───┼───┼───┼───┤")
    print("   └───┴───┴───┴───┴───┴───┴───┴───┘")
    print("     A   B   C   D   E   F   G   H")
    turn_str = "Blancs ○" if turn == WHITE else "Noirs ●"
    print(f"\n  Tour : {turn_str}\n")


def _parse_move(text):
    text = text.strip().lower().replace("-", " ").replace(",", " ")
    if " " not in text and len(text) == 4:
        text = text[:2] + " " + text[2:]
    parts = text.split()
    if len(parts) != 2: return None
    try:
        c1 = ord(parts[0][0]) - ord('a'); r1 = int(parts[0][1]) - 1
        c2 = ord(parts[1][0]) - ord('a'); r2 = int(parts[1][1]) - 1
        if not (0 <= c1 < 8 and 0 <= r1 < 8 and 0 <= c2 < 8 and 0 <= r2 < 8):
            return None
        return ((r1, c1), (r2, c2))
    except (ValueError, IndexError):
        return None


def _move_to_str(move):
    (r1, c1), (r2, c2) = move
    return f"{chr(ord('a')+c1)}{r1+1}-{chr(ord('a')+c2)}{r2+1}"


def _ask_n(msg, default):
    try: return max(1, int(input(msg).strip()))
    except ValueError: return default


def jouer_cli():
    niveaux = PUBLIC_LEVELS

    print("\n=== HUMAIN vs IA — mode CLI ===")
    for i, (n, _) in enumerate(niveaux):
        print(f"  {i+1}. {n}")
    try:
        idx = int(input("Niveau de l'IA : ").strip()) - 1
        diff_name, diff = niveaux[idx]
    except (ValueError, IndexError):
        print("Choix invalide, niveau Moyen par défaut.")
        diff_name = PUBLIC_LEVELS[1][0]
        diff = MEDIUM

    couleur = input("Vous jouez (b)lancs ou (n)oirs ? [b] : ").strip().lower()
    human_player = BLACK if couleur.startswith("n") else WHITE

    board = Board()
    ai = AIEngine(diff, verbose=True)
    history = []

    print("\nFormat des coups : 'e2 e3' ou 'e2-e3' ou 'e2e3'")
    print("Commandes : 'q' = quitter, 'u' = annuler, 'l' = lister les coups légaux\n")

    while True:
        turn = board.turn
        _print_board_ascii(board, turn)

        prev = BLACK if turn == WHITE else WHITE
        win, reason = board.is_win(prev)
        if win:
            gagnant = "Blancs" if prev == WHITE else "Noirs"
            print(f"\n*** Victoire des {gagnant} par {reason} ! ***\n")
            return

        legal = board.get_legal_moves(turn)
        if not legal:
            gagnant = "Blancs" if turn == BLACK else "Noirs"
            print(f"\n*** {gagnant} gagnent (l'adversaire n'a plus de coups) ! ***\n")
            return

        if turn == human_player:
            entry = input("Votre coup > ").strip().lower()
            if entry in ("q", "quit", "exit"):
                print("Partie abandonnée."); return
            if entry in ("u", "undo"):
                if len(history) >= 2:
                    for _ in range(2):
                        m, cap = history.pop()
                        board.undo_move(m, cap)
                    print("(2 derniers coups annulés)")
                else:
                    print("Rien à annuler.")
                continue
            if entry in ("l", "list"):
                print("Coups légaux :", ", ".join(_move_to_str(m) for m in legal))
                continue
            move = _parse_move(entry)
            if move is None:
                print("Format invalide. Exemple : e2 e3"); continue
            if move not in legal:
                print("Coup illégal. Tape 'l' pour lister les coups possibles."); continue
            cap = board.apply_move(move)
            history.append((move, cap))
        else:
            print(f"L'IA ({diff_name}) réfléchit...")
            t0 = time.time()
            move = ai.get_best_move(board, turn)
            dt = time.time() - t0
            if move is None:
                print("L'IA n'a pas de coup — vous gagnez !"); return
            cap = board.apply_move(move)
            history.append((move, cap))
            print(f"  → IA joue {_move_to_str(move)}  ({dt:.2f}s)")


def menu_cli():
    niveaux = PUBLIC_LEVELS
    while True:
        print(f"\n{'═'*44}")
        print("  BREAKTHROUGH — Menu CLI")
        print(f"{'═'*44}")
        print("  1. Tournoi complet (toutes les IA)")
        print("  2. Duel personnalisé")
        print("  3. Estimer le facteur de branchement")
        print("  4. Jouer Humain vs IA")
        print("  5. Quitter")
        c = input("Choix : ").strip()

        if c == "1":
            n = _ask_n("Parties par duel (défaut 50) : ", 50)
            all_stats = tournoi_complet(n=n, verbose=True)
            if input("Exporter CSV ? (o/n) : ").strip().lower() == "o":
                export_csv("tournoi_resultats.csv", all_stats)

        elif c == "2":
            print("Niveaux :", ", ".join(f"{i+1}.{n}" for i,(n,_) in enumerate(niveaux)))
            try:
                ia = int(input("IA A : ").strip()) - 1
                ib = int(input("IA B : ").strip()) - 1
                n  = _ask_n("Parties (défaut 50) : ", 50)
                na, da = niveaux[ia]; nb_, db = niveaux[ib]
                s = tournoi(na, da, nb_, db, n=n, verbose=True)
                from ..tournoi.statistiques import print_stats
                print_stats(s)
                if input("Exporter CSV ? (o/n) : ").strip().lower() == "o":
                    export_csv("duel_resultats.csv", [s])
            except (ValueError, IndexError):
                print("Choix invalide.")

        elif c == "3":
            estimate_branching_factor()

        elif c == "4":
            jouer_cli()

        elif c == "5":
            print("Au revoir."); break
        else:
            print("Choix invalide.")
