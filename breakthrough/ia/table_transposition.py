"""Table de transposition avec clé Zobrist."""


class TranspositionTable:
    def __init__(self, size=200_000):
        self.table = {}
        self.max_size = size

    def store(self, hash_val, depth, score, flag, best_move):
        existing = self.table.get(hash_val)
        if existing is not None and existing['depth'] > depth:
            return
        if len(self.table) >= self.max_size and existing is None:
            self.table.pop(next(iter(self.table)))
        self.table[hash_val] = {
            'depth': depth,
            'score': score,
            'flag': flag,
            'best_move': best_move,
        }

    def lookup(self, hash_val):
        return self.table.get(hash_val)

    def clear(self):
        self.table.clear()
