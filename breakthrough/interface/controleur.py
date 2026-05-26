"""Contrôleur de partie et sauvegarde de partie."""

import datetime

from ..constantes import WHITE, BLACK, PUBLIC_LEVELS
from ..jeu.plateau import Board
from ..ia.moteur import AIEngine


class GameController:
    def __init__(self):
        self.board      = Board()
        self.history    = []
        self.turn       = WHITE
        self.players    = {WHITE: "Humain", BLACK: "IA"}
        self.difficulty = PUBLIC_LEVELS[1][1]
        self.ai         = AIEngine(self.difficulty, verbose=True)
        self.winner     = None
        self.win_reason = ""

    def reset(self, white_type, black_type, difficulty):
        self.board.reset()
        self.history    = []
        self.turn       = WHITE
        self.players    = {WHITE: white_type, BLACK: black_type}
        self.difficulty = difficulty
        self.ai         = AIEngine(difficulty, verbose=True)
        self.winner     = None
        self.win_reason = ""

    def play_move(self, move):
        captured = self.board.apply_move(move)
        self.history.append((move, captured))
        win, reason = self.board.is_win(self.turn)
        if win:
            self.winner     = self.turn
            self.win_reason = reason
            return True
        self.turn = BLACK if self.turn == WHITE else WHITE
        if not self.board.get_legal_moves(self.turn):
            self.winner = BLACK if self.turn == WHITE else WHITE
            self.win_reason = "Aucun coup légal"
            return True
        return False

    def undo(self):
        if not self.history: return False
        count = 2 if ((self.players[WHITE] == "Humain" and self.players[BLACK] != "Humain") or
                      (self.players[BLACK] == "Humain" and self.players[WHITE] != "Humain")) else 1
        for _ in range(count):
            if not self.history: break
            move, captured = self.history.pop()
            self.turn = BLACK if self.turn == WHITE else WHITE
            self.board.undo_move(move, captured)
        self.winner = None
        self.win_reason = ""
        return True


class GameSaver:
    @staticmethod
    def save(controller):
        try:
            from tkinter import filedialog, messagebox
        except ImportError:
            return

        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Fichier texte", "*.txt")],
            title="Sauvegarder la partie")
        if not filename: return
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("=== PARTIE DE BREAKTHROUGH ===\n")
            f.write(f"Date : {datetime.datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n")
            f.write(f"Joueur Blanc : {controller.players[WHITE]} (Diff: {controller.difficulty})\n")
            f.write(f"Joueur Noir  : {controller.players[BLACK]} (Diff: {controller.difficulty})\n")
            result_str = ("Blanc gagne" if controller.winner == WHITE
                          else ("Noir gagne" if controller.winner == BLACK else "Partie en cours"))
            f.write(f"Résultat : {result_str} par {controller.win_reason}\n")
            f.write(f"Nombre de coups : {len(controller.history)}\n")
            f.write("=== COUPS JOUÉS ===\n\n")
            for i in range(0, len(controller.history), 2):
                m1 = controller.history[i][0]
                s1 = f"{chr(65+m1[0][1])}{m1[0][0]+1} → {chr(65+m1[1][1])}{m1[1][0]+1}"
                s2 = ""
                if i + 1 < len(controller.history):
                    m2 = controller.history[i+1][0]
                    s2 = f"    {chr(65+m2[0][1])}{m2[0][0]+1} → {chr(65+m2[1][1])}{m2[1][0]+1}"
                f.write(f"{s1}{s2}\n")
            f.write("\n=== FIN DE PARTIE ===\n")
        messagebox.showinfo("Sauvegarde", "Partie sauvegardée avec succès !")
