"""
Tests unitaires pour breakthrough.py
Lancer avec : python3 test_breakthrough.py
"""

import unittest
import sys
import time

from breakthrough import (
    Board, AIEngine, ZobristHasher,
    WHITE, BLACK, EMPTY, WIN_SCORE,
    EASY, MEDIUM, HARD, STRONG, EXPERT,
    _min_run_distance, _is_hanging,
)


class TestBoard(unittest.TestCase):
    """Tests du moteur de jeu (génération coups, application, détection)"""

    def test_initial_position_piece_count(self):
        b = Board()
        whites  = sum(1 for x in b.board if x == WHITE)
        blacks  = sum(1 for x in b.board if x == BLACK)
        empties = sum(1 for x in b.board if x == EMPTY)
        self.assertEqual(whites,  16)
        self.assertEqual(blacks,  16)
        self.assertEqual(empties, 32)

    def test_initial_legal_moves_count(self):
        """En position initiale : 22 coups légaux par camp.

        Seuls les pions de la deuxième rangée peuvent bouger (la première
        est bloquée par la deuxième).
        - 2 pions de bord  × 2 coups (avant + 1 diagonale) = 4
        - 6 pions internes × 3 coups (avant + 2 diagonales) = 18
        Total : 22 coups.
        """
        b = Board()
        self.assertEqual(len(b.get_legal_moves(WHITE)), 22)
        self.assertEqual(len(b.get_legal_moves(BLACK)), 22)

    def test_apply_undo_identity(self):
        """apply_move + undo_move doit restaurer exactement le plateau."""
        b = Board()
        snapshot_board = b.board.copy()
        snapshot_hash  = b.hash
        snapshot_turn  = b.turn
        for move in b.get_legal_moves(WHITE):
            cap = b.apply_move(move)
            b.undo_move(move, cap)
            self.assertEqual(b.board, snapshot_board, f"Plateau altéré après {move}")
            self.assertEqual(b.hash,  snapshot_hash,  f"Hash incohérent après {move}")
            self.assertEqual(b.turn,  snapshot_turn)

    def test_apply_undo_with_capture(self):
        b = Board()
        b.board = [EMPTY] * 64
        b.set_piece(3, 3, WHITE)
        b.set_piece(4, 4, BLACK)
        b.set_turn(WHITE)
        snapshot      = b.board.copy()
        snapshot_hash = b.hash

        move = ((3, 3), (4, 4))
        cap  = b.apply_move(move)
        self.assertEqual(cap,                  BLACK)
        self.assertEqual(b.get_piece(4, 4),    WHITE)
        self.assertEqual(b.get_piece(3, 3),    EMPTY)

        b.undo_move(move, cap)
        self.assertEqual(b.board, snapshot)
        self.assertEqual(b.hash,  snapshot_hash)

    def test_breakthrough_win_white(self):
        """Un blanc qui atteint la rangée 8 gagne par percée."""
        b = Board()
        b.board = [EMPTY] * 64
        b.set_piece(6, 0, WHITE)
        b.set_piece(0, 0, BLACK)
        b.set_turn(WHITE)
        win, _ = b.is_win(WHITE)
        self.assertFalse(win)
        b.apply_move(((6, 0), (7, 0)))
        win, reason = b.is_win(WHITE)
        self.assertTrue(win)
        self.assertEqual(reason, "Percée")

    def test_breakthrough_win_black(self):
        b = Board()
        b.board = [EMPTY] * 64
        b.set_piece(1, 3, BLACK)
        b.set_piece(7, 0, WHITE)
        b.set_turn(BLACK)
        b.apply_move(((1, 3), (0, 3)))
        win, reason = b.is_win(BLACK)
        self.assertTrue(win)
        self.assertEqual(reason, "Percée")

    def test_elimination_win(self):
        b = Board()
        b.board = [EMPTY] * 64
        b.set_piece(3, 3, WHITE)
        win, reason = b.is_win(WHITE)
        self.assertTrue(win)
        self.assertEqual(reason, "Élimination")

    def test_legal_move_diagonal_capture_only(self):
        """Un pion ne peut capturer qu'en diagonale, pas tout droit."""
        b = Board()
        b.board = [EMPTY] * 64
        b.set_piece(3, 3, WHITE)
        b.set_piece(4, 3, BLACK)  # devant — bloque sans permettre la capture
        b.set_piece(4, 4, BLACK)  # diagonale droite — capture autorisée
        b.set_turn(WHITE)
        moves = b.get_legal_moves(WHITE)
        self.assertNotIn(((3, 3), (4, 3)), moves)   # capture droite interdite
        self.assertIn(((3, 3), (4, 4)),    moves)   # capture diagonale autorisée
        self.assertIn(((3, 3), (4, 2)),    moves)   # avance diagonale gauche (vide)


class TestZobrist(unittest.TestCase):
    """Le hash incrémental doit toujours coïncider avec le calcul complet."""

    def test_incremental_matches_full(self):
        b = Board()
        for _ in range(20):
            moves = b.get_legal_moves(b.turn)
            if not moves:
                break
            move = moves[len(moves) // 2]
            b.apply_move(move)
            recomputed = b.hasher.compute_hash(b.board, b.turn)
            self.assertEqual(b.hash, recomputed, "Hash incrémental désynchronisé")

    def test_different_positions_different_hashes(self):
        b1 = Board()
        b2 = Board()
        b2.apply_move(((1, 0), (2, 0)))
        self.assertNotEqual(b1.hash, b2.hash)

    def test_same_position_same_hash(self):
        b1 = Board()
        b2 = Board()
        for move in [((1, 0), (2, 0)), ((6, 1), (5, 1)), ((1, 7), (2, 7))]:
            b1.apply_move(move)
            b2.apply_move(move)
        self.assertEqual(b1.hash, b2.hash)


class TestRunDistance(unittest.TestCase):

    def test_pawn_at_goal(self):
        b = Board()
        b.board = [EMPTY] * 64
        b.set_piece(7, 0, WHITE)
        self.assertEqual(_min_run_distance(b, 7, 0, WHITE), 0)

    def test_open_run(self):
        b = Board()
        b.board = [EMPTY] * 64
        b.set_piece(5, 3, WHITE)
        self.assertEqual(_min_run_distance(b, 5, 3, WHITE), 2)

    def test_blocked_directly(self):
        """Un pion bloqué en colonne peut contourner par les diagonales."""
        b = Board()
        b.board = [EMPTY] * 64
        b.set_piece(5, 3, WHITE)
        b.set_piece(6, 3, WHITE)  # allié en (6,3) — colonne centrale bloquée
        b.set_piece(7, 3, BLACK)  # noir en (7,3)
        # Le pion en (5,3) contourne via (6,2) ou (6,4), puis atteint la rangée 7
        self.assertEqual(_min_run_distance(b, 5, 3, WHITE), 2)


class TestAI(unittest.TestCase):

    def test_mate_in_one_white(self):
        """L'IA doit jouer la victoire immédiate quand elle est disponible."""
        b = Board()
        b.board = [EMPTY] * 64
        b.set_piece(6, 3, WHITE)
        b.set_piece(5, 0, BLACK)
        b.set_turn(WHITE)
        ai   = AIEngine(MEDIUM)
        move = ai.get_best_move(b, WHITE)
        self.assertIsNotNone(move)
        self.assertEqual(move[1][0], 7, f"L'IA n'a pas joué la victoire : {move}")

    def test_avoid_immediate_loss(self):
        """L'IA doit renvoyer un coup légal même face à une menace immédiate."""
        b = Board()
        b.board = [EMPTY] * 64
        b.set_piece(1, 3, BLACK)
        b.set_piece(2, 3, WHITE)
        b.set_piece(0, 0, WHITE)
        b.set_turn(WHITE)
        ai   = AIEngine(HARD)
        move = ai.get_best_move(b, WHITE)
        self.assertIsNotNone(move)

    def test_ai_returns_legal_move(self):
        """L'IA doit toujours retourner un coup légal en position initiale."""
        b    = Board()
        ai   = AIEngine(MEDIUM)
        move = ai.get_best_move(b, WHITE)
        self.assertIn(move, b.get_legal_moves(WHITE))

    def test_ai_easy_respects_timeout(self):
        b  = Board()
        ai = AIEngine(EASY)
        t0 = time.time()
        ai.get_best_move(b, WHITE)
        dt = time.time() - t0
        self.assertLess(dt, 3.0, f"IA Facile trop lente : {dt:.2f}s")


class TestGameController(unittest.TestCase):

    def test_play_move_detects_win_by_breakthrough(self):
        """play_move doit détecter une victoire par percée."""
        from breakthrough import GameController
        gc = GameController()
        gc.board.board = [EMPTY] * 64
        gc.board.set_piece(6, 3, WHITE)
        gc.board.set_piece(0, 0, BLACK)
        gc.board.set_turn(WHITE)
        gc.turn = WHITE
        ended = gc.play_move(((6, 3), (7, 3)))
        self.assertTrue(ended)
        self.assertEqual(gc.winner,     WHITE)
        self.assertEqual(gc.win_reason, "Percée")

    def test_play_move_detects_blocking(self):
        """play_move doit détecter une victoire quand l'adversaire est bloqué."""
        from breakthrough import GameController
        gc = GameController()
        gc.board.board = [EMPTY] * 64
        # BLACK n'a qu'un pion en (1,0), sans issue :
        #   devant (0,0) : Blanc → avance droite impossible (pas de capture droite)
        #   diagonale gauche (0,−1) : hors plateau
        #   diagonale droite (0,1) : allié Noir → interdit
        gc.board.set_piece(1, 0, BLACK)
        gc.board.set_piece(0, 0, WHITE)
        gc.board.set_piece(0, 1, BLACK)
        gc.board.set_piece(3, 3, WHITE)
        gc.board.set_turn(WHITE)
        gc.turn = WHITE
        ended = gc.play_move(((3, 3), (4, 3)))
        self.assertTrue(ended)
        self.assertEqual(gc.winner,     WHITE)
        self.assertEqual(gc.win_reason, "Aucun coup légal")

    def test_undo_restores_state(self):
        """undo doit restaurer exactement le plateau et le tour."""
        from breakthrough import GameController
        gc = GameController()
        gc.reset("Humain", "Humain", "medium")
        initial_board = gc.board.board.copy()
        initial_hash  = gc.board.hash
        gc.play_move(((1, 0), (2, 0)))
        gc.undo()
        self.assertEqual(gc.board.board, initial_board)
        self.assertEqual(gc.board.hash,  initial_hash)
        self.assertEqual(gc.turn,        WHITE)


def run():
    suite  = unittest.TestLoader().loadTestsFromModule(sys.modules[__name__])
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(run())
