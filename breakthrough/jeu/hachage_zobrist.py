"""Hachage de Zobrist pour les positions du plateau."""

import random
from ..constantes import EMPTY


class ZobristHasher:
    def __init__(self, seed=None):
        rng = random.Random(seed)
        self.table = [[rng.getrandbits(64) for _ in range(3)] for _ in range(64)]
        self.side_to_move = rng.getrandbits(64)

    def compute_hash(self, board_array, turn):
        """Calcul complet (utilisé une seule fois à l'init / pour validation)."""
        h = 0
        from ..constantes import BLACK
        for i in range(64):
            piece = board_array[i]
            if piece != EMPTY:
                h ^= self.table[i][piece]
        if turn == BLACK:
            h ^= self.side_to_move
        return h
