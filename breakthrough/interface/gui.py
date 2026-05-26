"""Interface graphique Tkinter pour le jeu Breakthrough."""

try:
    import tkinter as tk
    from tkinter import messagebox
    HAS_TKINTER = True
except ImportError:
    HAS_TKINTER = False

from ..constantes import (
    WHITE, BLACK, EMPTY, PUBLIC_LEVELS,
    COLOR_LIGHT, COLOR_DARK, COLOR_HIGHLIGHT,
    COLOR_PIECE_WHITE, COLOR_PIECE_BLACK, COLOR_PIECE_OUTLINE,
)
from .controleur import GameController, GameSaver

if HAS_TKINTER:
    class BreakthroughGUI:
        def __init__(self, root):
            self.root = root
            self.root.title("Breakthrough")
            self.controller = GameController()
            self.selected_square = None
            self.legal_moves_for_selected = []
            self.setup_ui()
            self.draw_board()

        def setup_ui(self):
            self.control_panel = tk.Frame(self.root, padx=10, pady=10)
            self.control_panel.pack(side=tk.RIGHT, fill=tk.Y)
            tk.Label(self.control_panel, text="Breakthrough",
                     font=("Arial", 20, "bold")).pack(pady=10)

            tk.Label(self.control_panel, text="Joueur Blanc :").pack()
            self.white_player_var = tk.StringVar(value="Humain")
            tk.OptionMenu(self.control_panel, self.white_player_var, "Humain", "IA").pack()

            tk.Label(self.control_panel, text="Joueur Noir :").pack()
            self.black_player_var = tk.StringVar(value="IA")
            tk.OptionMenu(self.control_panel, self.black_player_var, "Humain", "IA").pack()

            tk.Label(self.control_panel, text="Difficulté IA :").pack()
            self.difficulty_var = tk.StringVar(value=PUBLIC_LEVELS[1][0])
            tk.OptionMenu(self.control_panel, self.difficulty_var,
                          *(name for name, _ in PUBLIC_LEVELS)).pack()

            tk.Button(self.control_panel, text="Nouvelle Partie",
                      command=self.new_game).pack(pady=10)
            tk.Button(self.control_panel, text="Annuler le coup",
                      command=self.undo).pack(pady=5)
            tk.Button(self.control_panel, text="Sauvegarder",
                      command=self.save_game).pack(pady=5)

            self.status_label = tk.Label(self.control_panel, text="Tour : Blancs",
                                         font=("Arial", 12))
            self.status_label.pack(pady=20)
            self.info_label = tk.Label(self.control_panel, text="",
                                       font=("Arial", 10), justify=tk.LEFT)
            self.info_label.pack()

            self.canvas_size = 600
            self.sq_size     = self.canvas_size // 9  # 8 cases + 1 colonne pour les labels
            self.canvas = tk.Canvas(self.root, width=self.canvas_size,
                                    height=self.canvas_size, bg="white")
            self.canvas.pack(side=tk.LEFT)
            self.canvas.bind("<Button-1>", self.on_click)

        def draw_board(self):
            """Redessine intégralement le plateau, les pièces et les surbrillances."""
            self.canvas.delete("all")
            for i in range(8):
                self.canvas.create_text(self.sq_size*(i+1.5), self.sq_size*8.5, text=chr(65+i))
                self.canvas.create_text(self.sq_size*0.5, self.sq_size*(7.5-i), text=str(i+1))
            for r in range(8):
                for c in range(8):
                    display_r = 7 - r
                    x1 = (c+1)*self.sq_size;  y1 = display_r*self.sq_size
                    x2 = x1+self.sq_size;     y2 = y1+self.sq_size
                    color = COLOR_LIGHT if (r+c) % 2 == 1 else COLOR_DARK
                    if self.selected_square == (r, c):
                        color = COLOR_HIGHLIGHT
                    self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="gray")
                    for move in self.legal_moves_for_selected:
                        if move[1] == (r, c):
                            self.canvas.create_oval(
                                x1+self.sq_size*0.3, y1+self.sq_size*0.3,
                                x2-self.sq_size*0.3, y2-self.sq_size*0.3,
                                fill="#00ff00", stipple="gray50")
                    piece = self.controller.board.get_piece(r, c)
                    if piece != EMPTY:
                        p_color = COLOR_PIECE_WHITE if piece == WHITE else COLOR_PIECE_BLACK
                        self.canvas.create_oval(x1+5, y1+5, x2-5, y2-5,
                                                fill=p_color, outline=COLOR_PIECE_OUTLINE, width=2)
            turn_str    = "Blancs" if self.controller.turn == WHITE else "Noirs"
            white_count = sum(1 for x in self.controller.board.board if x == WHITE)
            black_count = sum(1 for x in self.controller.board.board if x == BLACK)
            self.status_label.config(text=f"Tour : {turn_str}")
            self.info_label.config(text=f"Pions Blancs : {white_count}\nPions Noirs : {black_count}")

        def on_click(self, event):
            """Gère un clic : sélection d'un pion ou exécution d'un coup."""
            if self.controller.winner: return
            c = (event.x // self.sq_size) - 1
            r = 7 - (event.y // self.sq_size)
            if not (0 <= r < 8 and 0 <= c < 8): return
            for move in self.legal_moves_for_selected:
                if move[1] == (r, c):
                    self.make_move(move); return
            piece = self.controller.board.get_piece(r, c)
            if piece == self.controller.turn and \
                    self.controller.players[self.controller.turn] == "Humain":
                self.selected_square = (r, c)
                all_moves = self.controller.board.get_legal_moves(self.controller.turn)
                self.legal_moves_for_selected = [m for m in all_moves if m[0] == (r, c)]
            else:
                self.selected_square = None
                self.legal_moves_for_selected = []
            self.draw_board()

        def make_move(self, move):
            finished = self.controller.play_move(move)
            self.selected_square = None
            self.legal_moves_for_selected = []
            self.draw_board()
            if finished:
                self.game_over(); return
            if self.controller.players[self.controller.turn] == "IA":
                self.root.after(100, self.ai_turn)

        def ai_turn(self):
            if self.controller.winner: return
            best_move = self.controller.ai.get_best_move(
                self.controller.board, self.controller.turn)
            if best_move:
                finished = self.controller.play_move(best_move)
                self.draw_board()
                if finished:
                    self.game_over()
                elif self.controller.players[self.controller.turn] == "IA":
                    self.root.after(100, self.ai_turn)

        def game_over(self):
            winner_name = "Blancs" if self.controller.winner == WHITE else "Noirs"
            messagebox.showinfo("Fin de partie",
                                f"Victoire des {winner_name} !\nRaison : {self.controller.win_reason}")

        def new_game(self):
            white_type = self.white_player_var.get()
            black_type = self.black_player_var.get()
            diff_name  = self.difficulty_var.get()
            diff       = dict(PUBLIC_LEVELS)[diff_name]
            self.controller.reset(white_type, black_type, diff)
            self.selected_square = None
            self.legal_moves_for_selected = []
            self.draw_board()
            if self.controller.players[WHITE] == "IA":
                self.ai_turn()

        def undo(self):
            self.controller.undo()
            self.selected_square = None
            self.legal_moves_for_selected = []
            self.draw_board()

        def save_game(self):
            GameSaver.save(self.controller)
