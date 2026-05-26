"""Agents de comparaison pour analyse expérimentale.

Ces agents NE remplacent PAS AIEngine — ils servent uniquement à mesurer
empiriquement le gain apporté par chaque optimisation algorithmique.
"""

import math

from ..constantes import WHITE, BLACK, WIN_SCORE, TT_EXACT, TT_UPPER, TT_LOWER
from ..ia.evaluation import Evaluator
from ..ia.table_transposition import TranspositionTable


class GreedyAgent:
    """Agent glouton : choisit le coup maximisant l'évaluation à profondeur 1."""
    def __init__(self):
        self.evaluator = Evaluator()
        self.nodes_visited = 0

    def get_best_move(self, board_obj, player):
        self.nodes_visited = 0
        legal = board_obj.get_legal_moves(player)
        if not legal: return None
        best_move, best_score = None, -math.inf
        for move in legal:
            self.nodes_visited += 1
            captured = board_obj.apply_move(move)
            score = self.evaluator.evaluate(board_obj, player, "OPENING")
            board_obj.undo_move(move, captured)
            if score > best_score:
                best_score, best_move = score, move
        return best_move


class MinimaxAgent:
    """Minimax pur sans élagage, profondeur fixe."""
    def __init__(self, depth=3):
        self.depth = depth
        self.evaluator = Evaluator()
        self.nodes_visited = 0

    def get_best_move(self, board_obj, player):
        self.nodes_visited = 0
        legal = board_obj.get_legal_moves(player)
        if not legal: return None
        best_score, best_move = -math.inf, None
        for move in legal:
            captured = board_obj.apply_move(move)
            score = self._mm(board_obj, self.depth - 1, player, False)
            board_obj.undo_move(move, captured)
            if score > best_score:
                best_score, best_move = score, move
        return best_move

    def _mm(self, board, depth, player, is_max):
        self.nodes_visited += 1
        opp = BLACK if player == WHITE else WHITE
        win, _ = board.is_win(player)
        if win: return WIN_SCORE
        win, _ = board.is_win(opp)
        if win: return -WIN_SCORE
        if depth == 0:
            return self.evaluator.evaluate(board, player, "OPENING")
        curr = player if is_max else opp
        legal = board.get_legal_moves(curr)
        if not legal:
            return -WIN_SCORE if is_max else WIN_SCORE
        if is_max:
            best = -math.inf
            for m in legal:
                cap = board.apply_move(m)
                s = self._mm(board, depth - 1, player, False)
                board.undo_move(m, cap)
                if s > best: best = s
            return best
        else:
            best = math.inf
            for m in legal:
                cap = board.apply_move(m)
                s = self._mm(board, depth - 1, player, True)
                board.undo_move(m, cap)
                if s < best: best = s
            return best


class AlphaBetaAgent:
    """Minimax + élagage alpha-beta (sans TT, sans iterative deepening)."""
    def __init__(self, depth=3):
        self.depth = depth
        self.evaluator = Evaluator()
        self.nodes_visited = 0

    def get_best_move(self, board_obj, player):
        self.nodes_visited = 0
        legal = board_obj.get_legal_moves(player)
        if not legal: return None
        best_score, best_move = -math.inf, None
        alpha, beta = -math.inf, math.inf
        for move in legal:
            captured = board_obj.apply_move(move)
            score = self._ab(board_obj, self.depth - 1, alpha, beta, player, False)
            board_obj.undo_move(move, captured)
            if score > best_score:
                best_score, best_move = score, move
            alpha = max(alpha, score)
        return best_move

    def _ab(self, board, depth, alpha, beta, player, is_max):
        self.nodes_visited += 1
        opp = BLACK if player == WHITE else WHITE
        win, _ = board.is_win(player)
        if win: return WIN_SCORE
        win, _ = board.is_win(opp)
        if win: return -WIN_SCORE
        if depth == 0:
            return self.evaluator.evaluate(board, player, "OPENING")
        curr = player if is_max else opp
        legal = board.get_legal_moves(curr)
        if not legal:
            return -WIN_SCORE if is_max else WIN_SCORE
        if is_max:
            v = -math.inf
            for m in legal:
                cap = board.apply_move(m)
                s = self._ab(board, depth - 1, alpha, beta, player, False)
                board.undo_move(m, cap)
                if s > v: v = s
                alpha = max(alpha, v)
                if beta <= alpha: break
            return v
        else:
            v = math.inf
            for m in legal:
                cap = board.apply_move(m)
                s = self._ab(board, depth - 1, alpha, beta, player, True)
                board.undo_move(m, cap)
                if s < v: v = s
                beta = min(beta, v)
                if beta <= alpha: break
            return v


class AlphaBetaTTAgent:
    """Minimax + alpha-beta + table de transposition Zobrist."""
    def __init__(self, depth=3):
        self.depth = depth
        self.evaluator = Evaluator()
        self.tt = TranspositionTable()
        self.nodes_visited = 0

    def get_best_move(self, board_obj, player):
        self.nodes_visited = 0
        self.tt.clear()
        legal = board_obj.get_legal_moves(player)
        if not legal: return None
        best_score, best_move = -math.inf, None
        alpha, beta = -math.inf, math.inf
        for move in legal:
            captured = board_obj.apply_move(move)
            score = self._abtt(board_obj, self.depth - 1, alpha, beta, player, False)
            board_obj.undo_move(move, captured)
            if score > best_score:
                best_score, best_move = score, move
            alpha = max(alpha, score)
        return best_move

    def _abtt(self, board, depth, alpha, beta, player, is_max):
        self.nodes_visited += 1
        alpha_orig, beta_orig = alpha, beta
        h = board.hash
        entry = self.tt.lookup(h)
        if entry and entry['depth'] >= depth:
            f, s = entry['flag'], entry['score']
            if f == TT_EXACT: return s
            elif f == TT_UPPER and s <= alpha: return s
            elif f == TT_LOWER and s >= beta: return s
        opp = BLACK if player == WHITE else WHITE
        win, _ = board.is_win(player)
        if win: return WIN_SCORE
        win, _ = board.is_win(opp)
        if win: return -WIN_SCORE
        if depth == 0:
            return self.evaluator.evaluate(board, player, "OPENING")
        curr = player if is_max else opp
        legal = board.get_legal_moves(curr)
        if not legal:
            return -WIN_SCORE if is_max else WIN_SCORE
        if is_max:
            v = -math.inf
            for m in legal:
                cap = board.apply_move(m)
                s = self._abtt(board, depth - 1, alpha, beta, player, False)
                board.undo_move(m, cap)
                if s > v: v = s
                alpha = max(alpha, v)
                if beta <= alpha: break
            flag = TT_UPPER if v <= alpha_orig else (TT_LOWER if v >= beta_orig else TT_EXACT)
        else:
            v = math.inf
            for m in legal:
                cap = board.apply_move(m)
                s = self._abtt(board, depth - 1, alpha, beta, player, True)
                board.undo_move(m, cap)
                if s < v: v = s
                beta = min(beta, v)
                if beta <= alpha: break
            flag = TT_UPPER if v <= alpha_orig else (TT_LOWER if v >= beta_orig else TT_EXACT)
        self.tt.store(h, depth, v, flag, None)
        return v
