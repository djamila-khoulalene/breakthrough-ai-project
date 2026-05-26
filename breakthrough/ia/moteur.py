"""Moteur de recherche IA — minimax avec alpha-beta, TT et approfondissement itératif."""

import math
import time
import random

from ..constantes import (
    WHITE, BLACK, EMPTY, WIN_SCORE,
    EASY, MEDIUM, HARD, MAX_PLY,
    TT_EXACT, TT_UPPER, TT_LOWER,
)
from .table_transposition import TranspositionTable
from .evaluation import _BASE_EVALUATOR, eval_medium_v1, eval_hard_v3


class AIEngine:
    def __init__(self, difficulty=MEDIUM, rng=None, verbose=False):
        self.difficulty    = difficulty
        self.tt            = TranspositionTable()
        self.evaluator     = _BASE_EVALUATOR
        self.timeout       = 4.7
        self.start_time    = 0
        self.nodes_visited = 0
        self.killer_moves  = [[None] * 2 for _ in range(MAX_PLY)]
        self.history_table = {}
        self.timed_out     = False
        self.depth_reached = 0
        self.rng           = rng
        self.verbose       = verbose

    def _eval(self, board_obj, player, phase):
        if self.difficulty == MEDIUM:
            return eval_medium_v1(board_obj, player, phase)
        if self.difficulty == HARD:
            return eval_hard_v3(board_obj, player, phase)
        return self.evaluator.evaluate(board_obj, player, phase)

    def _ensure_killer_size(self, ply):
        while len(self.killer_moves) <= ply:
            self.killer_moves.append([None, None])

    def _check_timeout(self):
        if self.difficulty in (MEDIUM, HARD):
            if time.time() - self.start_time > self.timeout:
                self.timed_out = True
                return True
        return False

    def get_best_move(self, board_obj, player):
        self.nodes_visited = 0
        self.depth_reached = 0
        self.start_time    = time.time()
        self.history_table = {}
        self.timed_out     = False
        best_move          = None

        depth_limit = {EASY: 3, MEDIUM: 4, HARD: 14}.get(self.difficulty, 4)
        self.timeout = {EASY: 1.0, MEDIUM: 1.0, HARD: 5.0}.get(self.difficulty, 1.0)

        legal_moves = board_obj.get_legal_moves(player)
        if not legal_moves: return None
        if len(legal_moves) == 1: return legal_moves[0]
        if self.rng is not None:
            legal_moves = legal_moves[:]
            self.rng.shuffle(legal_moves)

        pawn_count = sum(1 for x in board_obj.board if x != EMPTY)
        phase = "END" if pawn_count < 10 else ("MID" if pawn_count < 24 else "OPENING")

        alpha = -math.inf
        beta  =  math.inf

        for depth in range(1, depth_limit + 1):
            if self.difficulty in (MEDIUM, HARD) and \
               time.time() - self.start_time > self.timeout:
                break

            if depth > 3:
                score, move = self.minimax(board_obj, depth, alpha, beta,
                                           player, True, phase, 0)
                if not self.timed_out and (score <= alpha or score >= beta):
                    score, move = self.minimax(board_obj, depth, -math.inf, math.inf,
                                               player, True, phase, 0)
            else:
                score, move = self.minimax(board_obj, depth, -math.inf, math.inf,
                                           player, True, phase, 0)

            if self.timed_out:
                break

            if move is not None:
                best_move = move
                self.depth_reached = depth
                alpha = score - 50
                beta  = score + 50

            if self.verbose:
                elapsed = time.time() - self.start_time
                print(f"Profondeur {depth} | Score: {score} | "
                      f"Noeuds: {self.nodes_visited} | Temps: {elapsed:.2f}s")

            if self.difficulty == EASY   and depth >= 3:  break
            if self.difficulty == MEDIUM and depth >= 4:  break
            if abs(score) > 500_000: break

        return best_move

    def minimax(self, board_obj, depth, alpha, beta, player,
                is_maximizing, phase, ply):
        self.nodes_visited += 1

        if self.nodes_visited % 2048 == 0 and self._check_timeout():
            return self._eval(board_obj, player, phase), None

        alpha_orig = alpha
        beta_orig  = beta

        board_hash = board_obj.hash
        tt_entry = self.tt.lookup(board_hash)
        tt_move = None
        if tt_entry is not None:
            tt_move = tt_entry['best_move']
            if tt_entry['depth'] >= depth:
                flag, score = tt_entry['flag'], tt_entry['score']
                if   flag == TT_EXACT: return score, tt_move
                elif flag == TT_UPPER and score <= alpha: return score, tt_move
                elif flag == TT_LOWER and score >= beta:  return score, tt_move

        win_w, _ = board_obj.is_win(WHITE)
        if win_w:
            s = WIN_SCORE - ply
            return (s if player == WHITE else -s), None
        win_b, _ = board_obj.is_win(BLACK)
        if win_b:
            s = WIN_SCORE - ply
            return (s if player == BLACK else -s), None

        if depth == 0:
            return self.quiescence(board_obj, alpha, beta, player,
                                   is_maximizing, phase, ply), None

        self._ensure_killer_size(ply)
        curr_player = player if is_maximizing else (BLACK if player == WHITE else WHITE)
        legal = board_obj.get_legal_moves(curr_player)

        if not legal:
            s = WIN_SCORE - ply
            return (-s if curr_player == player else s), None

        moves = self.order_moves(board_obj, legal, curr_player, ply, tt_move)
        best_move = None
        use_lmr = False  # désactivé : trop agressif en Breakthrough (coups défensifs réduits)

        if is_maximizing:
            max_eval = -math.inf
            for move_idx, move in enumerate(moves):
                captured = board_obj.apply_move(move)

                if (use_lmr and move_idx >= 4 and captured == EMPTY
                        and move != tt_move
                        and move != self.killer_moves[ply][0]
                        and move != self.killer_moves[ply][1]):
                    ev, _ = self.minimax(board_obj, depth-2, alpha, beta,
                                         player, False, phase, ply+1)
                    if ev > alpha:
                        ev, _ = self.minimax(board_obj, depth-1, alpha, beta,
                                             player, False, phase, ply+1)
                else:
                    ev, _ = self.minimax(board_obj, depth-1, alpha, beta,
                                         player, False, phase, ply+1)

                board_obj.undo_move(move, captured)
                if self.timed_out:
                    return max_eval if best_move else ev, best_move
                if ev > max_eval:
                    max_eval = ev; best_move = move
                if ev > alpha:
                    alpha = ev
                if beta <= alpha:
                    if captured == EMPTY:
                        self.history_table[(curr_player, move)] = \
                            self.history_table.get((curr_player, move), 0) + depth*depth
                        if self.killer_moves[ply][0] != move:
                            self.killer_moves[ply][1] = self.killer_moves[ply][0]
                            self.killer_moves[ply][0] = move
                    break

            if max_eval <= alpha_orig:
                flag = TT_UPPER
            elif max_eval >= beta_orig:
                flag = TT_LOWER
            else:
                flag = TT_EXACT
            self.tt.store(board_hash, depth, max_eval, flag, best_move)
            return max_eval, best_move
        else:
            min_eval = math.inf
            for move_idx, move in enumerate(moves):
                captured = board_obj.apply_move(move)

                if (use_lmr and move_idx >= 4 and captured == EMPTY
                        and move != tt_move
                        and move != self.killer_moves[ply][0]
                        and move != self.killer_moves[ply][1]):
                    ev, _ = self.minimax(board_obj, depth-2, alpha, beta,
                                         player, True, phase, ply+1)
                    if ev < beta:
                        ev, _ = self.minimax(board_obj, depth-1, alpha, beta,
                                             player, True, phase, ply+1)
                else:
                    ev, _ = self.minimax(board_obj, depth-1, alpha, beta,
                                         player, True, phase, ply+1)

                board_obj.undo_move(move, captured)
                if self.timed_out:
                    return min_eval if best_move else ev, best_move
                if ev < min_eval:
                    min_eval = ev; best_move = move
                if ev < beta:
                    beta = ev
                if beta <= alpha:
                    if captured == EMPTY:
                        self.history_table[(curr_player, move)] = \
                            self.history_table.get((curr_player, move), 0) + depth*depth
                        if self.killer_moves[ply][0] != move:
                            self.killer_moves[ply][1] = self.killer_moves[ply][0]
                            self.killer_moves[ply][0] = move
                    break

            if min_eval <= alpha_orig:
                flag = TT_UPPER
            elif min_eval >= beta_orig:
                flag = TT_LOWER
            else:
                flag = TT_EXACT
            self.tt.store(board_hash, depth, min_eval, flag, best_move)
            return min_eval, best_move

    def quiescence(self, board_obj, alpha, beta, player, is_maximizing, phase, ply):
        if self.nodes_visited % 2048 == 0 and self._check_timeout():
            return self._eval(board_obj, player, phase)

        stand_pat = self._eval(board_obj, player, phase)
        if is_maximizing:
            if stand_pat >= beta: return beta
            alpha = max(alpha, stand_pat)
        else:
            if stand_pat <= alpha: return alpha
            beta = min(beta, stand_pat)

        if ply > 32:
            return stand_pat

        curr = player if is_maximizing else (BLACK if player == WHITE else WHITE)
        captures = [m for m in board_obj.get_legal_moves(curr)
                    if board_obj.get_piece(m[1][0], m[1][1]) != EMPTY]
        if not captures: return stand_pat
        captures = self.order_moves(board_obj, captures, curr, ply, None)
        if is_maximizing:
            for m in captures:
                cap = board_obj.apply_move(m)
                s   = self.quiescence(board_obj, alpha, beta, player, False, phase, ply+1)
                board_obj.undo_move(m, cap)
                if self.timed_out: return alpha
                alpha = max(alpha, s)
                if beta <= alpha: break
            return alpha
        else:
            for m in captures:
                cap = board_obj.apply_move(m)
                s   = self.quiescence(board_obj, alpha, beta, player, True, phase, ply+1)
                board_obj.undo_move(m, cap)
                if self.timed_out: return beta
                beta = min(beta, s)
                if beta <= alpha: break
            return beta

    def order_moves(self, board_obj, moves, player, ply, tt_move):
        if self.rng is not None:
            moves = moves[:]
            self.rng.shuffle(moves)
        scored = []
        self._ensure_killer_size(ply)
        k0, k1 = self.killer_moves[ply]
        for move in moves:
            s = 0
            (r1, c1), (r2, c2) = move
            if move == tt_move:                       s += 100000
            if board_obj.get_piece(r2, c2) != EMPTY:  s += 10000
            if move == k0:                            s += 5000
            elif move == k1:                          s += 3000
            s += self.history_table.get((player, move), 0)
            s += abs(r2 - (0 if player == WHITE else 7)) * 10
            scored.append((s, move))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [m[1] for m in scored]
