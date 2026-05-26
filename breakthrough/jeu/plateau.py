"""Représentation du plateau de jeu Breakthrough."""

from ..constantes import EMPTY, WHITE, BLACK
from .hachage_zobrist import ZobristHasher


class Board:
    _shared_hasher = ZobristHasher(seed=0xBADC0FFEE)

    def __init__(self, hasher=None):
        self.hasher = hasher or Board._shared_hasher
        self.board = [EMPTY] * 64
        self.hash = 0
        self.turn = WHITE
        self.reset()

    def reset(self):
        self.board = [EMPTY] * 64
        for i in range(16):
            self.board[i] = WHITE
        for i in range(48, 64):
            self.board[i] = BLACK
        self.turn = WHITE
        self.hash = self.hasher.compute_hash(self.board, self.turn)

    def get_piece(self, r, c):
        if 0 <= r < 8 and 0 <= c < 8:
            return self.board[r * 8 + c]
        return None

    def set_piece(self, r, c, piece):
        self.board[r * 8 + c] = piece
        self.hash = self.hasher.compute_hash(self.board, self.turn)

    def set_turn(self, turn):
        if turn != self.turn:
            self.hash ^= self.hasher.side_to_move
            self.turn = turn

    def get_legal_moves(self, player):
        moves = []
        direction = 1 if player == WHITE else -1
        get = self.get_piece
        for r in range(8):
            for c in range(8):
                if get(r, c) == player:
                    target_r = r + direction
                    if 0 <= target_r < 8:
                        if get(target_r, c) == EMPTY:
                            moves.append(((r, c), (target_r, c)))
                        for dc in (-1, 1):
                            target_c = c + dc
                            if 0 <= target_c < 8:
                                tp = get(target_r, target_c)
                                if tp != player:
                                    moves.append(((r, c), (target_r, target_c)))
        return moves

    def apply_move(self, move):
        """Applique le coup ET met à jour le hash incrémentalement."""
        (r1, c1), (r2, c2) = move
        idx1 = r1 * 8 + c1
        idx2 = r2 * 8 + c2
        piece = self.board[idx1]
        captured = self.board[idx2]
        h = self.hash
        T = self.hasher.table
        h ^= T[idx1][piece]
        if captured != EMPTY:
            h ^= T[idx2][captured]
        h ^= T[idx2][piece]
        h ^= self.hasher.side_to_move
        self.hash = h
        self.board[idx1] = EMPTY
        self.board[idx2] = piece
        self.turn = BLACK if self.turn == WHITE else WHITE
        return captured

    def undo_move(self, move, captured):
        """Annule le coup ET restaure le hash."""
        (r1, c1), (r2, c2) = move
        idx1 = r1 * 8 + c1
        idx2 = r2 * 8 + c2
        piece = self.board[idx2]
        h = self.hash
        T = self.hasher.table
        h ^= T[idx2][piece]
        if captured != EMPTY:
            h ^= T[idx2][captured]
        h ^= T[idx1][piece]
        h ^= self.hasher.side_to_move
        self.hash = h
        self.board[idx1] = piece
        self.board[idx2] = captured
        self.turn = BLACK if self.turn == WHITE else WHITE

    def is_win(self, player):
        """Vrai si `player` a gagné. Vérifie percée puis élimination."""
        target_rank = 7 if player == WHITE else 0
        for c in range(8):
            if self.get_piece(target_rank, c) == player:
                return True, "Percée"
        opponent = BLACK if player == WHITE else WHITE
        for i in range(64):
            if self.board[i] == opponent:
                return False, ""
        return True, "Élimination"
