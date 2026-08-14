import math
import random
import tkinter as tk
from tkinter import ttk, messagebox
from collections import deque

# ==========================================
# THEME CONFIGURATION (Catppuccin Dark)
# ==========================================
COLOR_BG = "#181825"          # Main window background
COLOR_CARD = "#1e1e2e"        # Card background
COLOR_BTN = "#313244"         # Default grid cell
COLOR_BTN_HOVER = "#45475a"   # Grid cell hover
COLOR_X = "#89b4fa"           # Neon Blue for X
COLOR_O = "#f38ba8"           # Neon Pink for O
COLOR_TEXT = "#cdd6f4"        # Main text
COLOR_SUBTEXT = "#a6adc8"     # Subtitle text
COLOR_WIN = "#a6e3a1"         # Mint Green for victory
COLOR_LOSE = "#f38ba8"        # Soft Red for defeat
COLOR_ACCENT = "#cba6f7"      # Accent Purple

FONT_TITLE = ("Helvetica", 20, "bold")
FONT_STATUS = ("Helvetica", 14, "bold")
FONT_GRID = ("Helvetica", 28, "bold")
FONT_LOG = ("Consolas", 9)


# ==========================================
# CORE GAME LOGIC & ALGORITHMS
# ==========================================
class TicTacToeEngine:
    def __init__(self):
        # Data Structure 1: 2D Matrix representing the 3x3 board
        self.board = [[None for _ in range(3)] for _ in range(3)]

        # Data Structure 2: Stack for Move History (Supports Undo)
        self.move_stack = []

        # Data Structure 3: Queue for Real-Time Event Logging
        self.action_queue = deque(maxlen=6)

    def log(self, message):
        """Appends events to the Action Queue (FIFO)."""
        self.action_queue.append(message)

    def reset(self):
        """Resets board matrix and stack."""
        self.board = [[None for _ in range(3)] for _ in range(3)]
        self.move_stack.clear()
        self.log("Engine: Board state reset.")

    def get_empty_cells(self, b_state):
        """Returns list of empty (row, col) coordinates."""
        empty = []
        for r in range(3):
            for c in range(3):
                if b_state[r][c] is None:
                    empty.append((r, c))
        return empty

    def make_move(self, r, c, player):
        """Executes a move and pushes it onto the Undo Stack."""
        if self.board[r][c] is None:
            self.board[r][c] = player
            self.move_stack.append((r, c, player))  # Push to Stack
            self.log(f"Move: '{player}' placed at ({r}, {c})")
            return True
        return False

    def undo_move(self):
        """Pops the last move off the Undo Stack."""
        if self.move_stack:
            r, c, player = self.move_stack.pop()  # Pop from Stack
            self.board[r][c] = None
            self.log(f"Undo: Removed '{player}' from ({r}, {c})")
            return r, c, player
        return None

    def check_winner(self, b):
        """
        Pattern-matching algorithm to check 8 winning lines.
        Returns (winner_symbol, winning_line_coordinates).
        """
        # Check Rows & Columns
        for i in range(3):
            if b[i][0] and b[i][0] == b[i][1] == b[i][2]:
                return b[i][0], [(i, 0), (i, 1), (i, 2)]
            if b[0][i] and b[0][i] == b[1][i] == b[2][i]:
                return b[0][i], [(0, i), (1, i), (2, i)]

        # Check Diagonals
        if b[0][0] and b[0][0] == b[1][1] == b[2][2]:
            return b[0][0], [(0, 0), (1, 1), (2, 2)]
        if b[0][2] and b[0][2] == b[1][1] == b[2][0]:
            return b[0][2], [(0, 2), (1, 1), (2, 0)]

        # Check Draw
        if len(self.get_empty_cells(b)) == 0:
            return "Draw", []

        return None, []

    # --------------------------------------------------
    # AI ALGORITHMS
    # --------------------------------------------------
    def get_ai_move(self, difficulty, ai_symbol, human_symbol):
        """Routes AI calculation based on selected difficulty level."""
        if difficulty == "Easy":
            # Random Choice
            empty = self.get_empty_cells(self.board)
            self.log("AI (Easy): Random move evaluation.")
            return random.choice(empty) if empty else None

        elif difficulty == "Medium":
            # Algorithm: Breadth-First Search (BFS) for shallow tactical evaluation
            self.log("AI (Medium): Executing BFS for 1 & 2-ply tactics...")
            return self._bfs_tactical_move(ai_symbol, human_symbol)

        elif difficulty == "Hard":
            # Algorithm: Depth-First Search (DFS / Minimax with Alpha-Beta Pruning)
            self.log("AI (Hard): Executing DFS Minimax with Alpha-Beta...")
            return self._dfs_best_move(ai_symbol, human_symbol)

    def _bfs_tactical_move(self, ai_symbol, human_symbol):
        """
        Algorithm: Breadth-First Search (BFS)
        Uses a Queue to evaluate game states level by level:
        1. Level 1: Can AI win in 1 move?
        2. Level 2: Does Human need to be blocked in 1 move?
        3. Fallback: Center cell, corners, or random empty cell.
        """
        empty_cells = self.get_empty_cells(self.board)

        # Queue for Level 1 evaluation (Immediate Wins)
        bfs_queue = deque([(r, c, ai_symbol) for r, c in empty_cells])
        while bfs_queue:
            r, c, symbol = bfs_queue.popleft()
            self.board[r][c] = symbol
            winner, _ = self.check_winner(self.board)
            self.board[r][c] = None  # Reset state
            if winner == ai_symbol:
                self.log(f"BFS Found Win at ({r}, {c})")
                return (r, c)

        # Queue for Level 2 evaluation (Immediate Blocks)
        block_queue = deque([(r, c, human_symbol) for r, c in empty_cells])
        while block_queue:
            r, c, symbol = block_queue.popleft()
            self.board[r][c] = symbol
            winner, _ = self.check_winner(self.board)
            self.board[r][c] = None  # Reset state
            if winner == human_symbol:
                self.log(f"BFS Found Block at ({r}, {c})")
                return (r, c)

        # Level 3 heuristics: Prefer Center -> Corners -> Others
        if (1, 1) in empty_cells:
            return (1, 1)
        corners = [cell for cell in [(0, 0), (0, 2), (2, 0), (2, 2)] if cell in empty_cells]
        if corners:
            return random.choice(corners)

        return random.choice(empty_cells)

    def _dfs_best_move(self, ai_symbol, human_symbol):
        """Master wrapper for DFS-Minimax execution."""
        best_score = -math.inf
        best_move = None
        for r, c in self.get_empty_cells(self.board):
            self.board[r][c] = ai_symbol
            score = self._dfs_minimax(self.board, 0, False, -math.inf, math.inf, ai_symbol, human_symbol)
            self.board[r][c] = None
            if score > best_score:
                best_score = score
                best_move = (r, c)
        return best_move

    def _dfs_minimax(self, b, depth, is_maximizing, alpha, beta, ai_sym, hum_sym):
        """
        Algorithm: Depth-First Search (DFS) Minimax Tree Traversal
        Recursively explores paths down to leaf/terminal states.
        """
        winner, _ = self.check_winner(b)
        if winner == ai_sym:
            return 10 - depth
        elif winner == hum_sym:
            return depth - 10
        elif winner == "Draw":
            return 0

        if is_maximizing:
            max_eval = -math.inf
            for r, c in self.get_empty_cells(b):
                b[r][c] = ai_sym
                eval_score = self._dfs_minimax(b, depth + 1, False, alpha, beta, ai_sym, hum_sym)
                b[r][c] = None  # Backtrack
                max_eval = max(max_eval, eval_score)
                alpha = max(alpha, eval_score)
                if beta <= alpha:
                    break  # Prune branch
            return max_eval
        else:
            min_eval = math.inf
            for r, c in self.get_empty_cells(b):
                b[r][c] = hum_sym
                eval_score = self._dfs_minimax(b, depth + 1, True, alpha, beta, ai_sym, hum_sym)
                b[r][c] = None  # Backtrack
                min_eval = min(min_eval, eval_score)
                beta = min(beta, eval_score)
                if beta <= alpha:
                    break  # Prune branch
            return min_eval


# ==========================================
# GUI PRESENTATION LAYER (Tkinter)
# ==========================================
class TicTacToeGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Tic-Tac-Toe • DSA & AI Showcase")
        self.root.configure(bg=COLOR_BG)
        self.root.resizable(True, True)
        self.root.minsize(400, 600)
        self._center_window(500, 720)

        self.engine = TicTacToeEngine()
        self.human_player = 'X'
        self.current_player = 'X'
        self.game_active = True

        self._build_ui()
        self._update_log_display()

    def _center_window(self, width, height):
        """Centers the window on the screen at the given size."""
        self.root.update_idletasks()
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        x = (screen_w // 2) - (width // 2)
        y = (screen_h // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def _build_ui(self):
        # App Title Header
        title_lbl = tk.Label(
            self.root, text="TIC TAC TOE", font=FONT_TITLE,
            bg=COLOR_BG, fg=COLOR_TEXT
        )
        title_lbl.pack(pady=(15, 2))

        subtitle = tk.Label(
            self.root, text="Stack • Queue • BFS • DFS (Minimax)",
            font=("Helvetica", 9, "bold"), bg=COLOR_BG, fg=COLOR_ACCENT
        )
        subtitle.pack(pady=(0, 15))

        # Control Settings Frame
        settings_frame = tk.Frame(self.root, bg=COLOR_CARD, padx=15, pady=10)
        settings_frame.pack(fill="x", padx=25, pady=5)

        # Mode Selector (PvP vs PvC)
        tk.Label(settings_frame, text="Mode:", bg=COLOR_CARD, fg=COLOR_TEXT, font=("Helvetica", 10, "bold")).grid(row=0, column=0, sticky="w")
        self.mode_var = tk.StringVar(value="Computer")
        mode_dropdown = ttk.Combobox(settings_frame, textvariable=self.mode_var, values=["Computer", "Player vs Player"], state="readonly", width=15)
        mode_dropdown.grid(row=0, column=1, padx=5, pady=2)
        mode_dropdown.bind("<<ComboboxSelected>>", self._on_settings_changed)

        # AI Difficulty Selector
        tk.Label(settings_frame, text="Difficulty:", bg=COLOR_CARD, fg=COLOR_TEXT, font=("Helvetica", 10, "bold")).grid(row=1, column=0, sticky="w")
        self.diff_var = tk.StringVar(value="Hard")
        self.diff_dropdown = ttk.Combobox(settings_frame, textvariable=self.diff_var, values=["Easy", "Medium", "Hard"], state="readonly", width=15)
        self.diff_dropdown.grid(row=1, column=1, padx=5, pady=2)

        # Game Status Display Banner
        self.status_lbl = tk.Label(
            self.root, text="Your Turn (X)", font=FONT_STATUS,
            bg=COLOR_BG, fg=COLOR_X
        )
        self.status_lbl.pack(pady=12)

        # 3x3 Grid Frame
        grid_card = tk.Frame(self.root, bg=COLOR_CARD, padx=12, pady=12)
        grid_card.pack()

        self.buttons = [[None for _ in range(3)] for _ in range(3)]
        for r in range(3):
            for c in range(3):
                btn = tk.Button(
                    grid_card, text="", font=FONT_GRID, width=3, height=1,
                    bg=COLOR_BTN, fg=COLOR_TEXT, activebackground=COLOR_BTN_HOVER,
                    bd=0, relief="flat", cursor="hand2",
                    command=lambda row=r, col=c: self.handle_cell_click(row, col)
                )
                btn.grid(row=r, column=c, padx=4, pady=4)
                btn.bind("<Enter>", lambda e, b=btn: self._hover_effect(b, True))
                btn.bind("<Leave>", lambda e, b=btn: self._hover_effect(b, False))
                self.buttons[r][c] = btn

        # Utility Buttons (Undo / Reset)
        btn_frame = tk.Frame(self.root, bg=COLOR_BG)
        btn_frame.pack(pady=12)

        undo_btn = tk.Button(
            btn_frame, text="↩ Undo (Stack)", font=("Helvetica", 10, "bold"),
            bg=COLOR_CARD, fg=COLOR_TEXT, activebackground=COLOR_BTN_HOVER,
            bd=0, padx=15, pady=6, cursor="hand2", command=self.undo_action
        )
        undo_btn.pack(side="left", padx=5)

        reset_btn = tk.Button(
            btn_frame, text="🔄 New Game", font=("Helvetica", 10, "bold"),
            bg=COLOR_ACCENT, fg=COLOR_BG, activebackground="#b4befe",
            bd=0, padx=15, pady=6, cursor="hand2", command=self.reset_game
        )
        reset_btn.pack(side="left", padx=5)

        # Real-time Algorithm Execution Log Box (Queue Visualizer)
        log_frame = tk.LabelFrame(self.root, text=" Action Queue & Algorithm Log ", bg=COLOR_BG, fg=COLOR_SUBTEXT, font=("Helvetica", 9))
        log_frame.pack(fill="both", expand=True, padx=25, pady=(0, 15))

        self.log_text = tk.Text(log_frame, bg=COLOR_CARD, fg=COLOR_TEXT, font=FONT_LOG, bd=0, state="disabled", height=5)
        self.log_text.pack(fill="both", expand=True, padx=5, pady=5)

    def _hover_effect(self, btn, is_entering):
        if btn['text'] == "" and btn['state'] == 'normal':
            btn.config(bg=COLOR_BTN_HOVER if is_entering else COLOR_BTN)

    def _on_settings_changed(self, event=None):
        if self.mode_var.get() == "Player vs Player":
            self.diff_dropdown.config(state="disabled")
        else:
            self.diff_dropdown.config(state="readonly")
        self.reset_game()

    def _update_log_display(self):
        """Refreshes the log window with items from the Engine's Action Queue."""
        self.log_text.config(state="normal")
        self.log_text.delete("1.0", tk.END)
        for log_entry in self.engine.action_queue:
            self.log_text.insert(tk.END, f"> {log_entry}\n")
        self.log_text.see(tk.END)
        self.log_text.config(state="disabled")

    def handle_cell_click(self, r, c):
        if not self.game_active or self.engine.board[r][c] is not None:
            return

        # Execute Human Move
        self.execute_move(r, c, self.current_player)

        # Check for Terminal State
        if self.check_and_handle_game_over():
            return

        # Handle Next Turn
        if self.mode_var.get() == "Computer":
            self.current_player = 'O'
            self.status_lbl.config(text="AI is calculating move...", fg=COLOR_O)
            self.root.update_idletasks()

            # Execute AI Move based on selected level
            ai_move = self.engine.get_ai_move(
                self.diff_var.get(), ai_symbol='O', human_symbol='X'
            )
            if ai_move:
                self.execute_move(ai_move[0], ai_move[1], 'O')
                self.check_and_handle_game_over()

            if self.game_active:
                self.current_player = 'X'
                self.status_lbl.config(text="Your Turn (X)", fg=COLOR_X)
        else:
            # Switch PvP Player
            self.current_player = 'O' if self.current_player == 'X' else 'X'
            color = COLOR_X if self.current_player == 'X' else COLOR_O
            self.status_lbl.config(text=f"Turn: Player ({self.current_player})", fg=color)

    def execute_move(self, r, c, player):
        if self.engine.make_move(r, c, player):
            color = COLOR_X if player == 'X' else COLOR_O
            self.buttons[r][c].config(text=player, fg=color)
            self._update_log_display()

    def check_and_handle_game_over(self):
        winner, win_line = self.engine.check_winner(self.engine.board)
        if not winner:
            return False

        self.game_active = False

        # Disable grid buttons
        for r in range(3):
            for c in range(3):
                self.buttons[r][c].config(state='disabled')

        # Handle Display Outcomes
        if winner == "Draw":
            self.status_lbl.config(text="Game Over — It's a Draw!", fg=COLOR_SUBTEXT)
            self.engine.log("Game Outcome: Draw")
            messagebox.showinfo("Game Over", "It's a Draw!")
        else:
            self._highlight_win_line(win_line)
            is_computer_mode = (self.mode_var.get() == "Computer")

            if is_computer_mode:
                if winner == self.human_player:
                    # Player Victory Message
                    self.status_lbl.config(text="VICTORY!", fg=COLOR_WIN)
                    self.engine.log("Game Outcome: VICTORY!")
                    messagebox.showinfo("VICTORY!", "🎉 Congratulations! You achieved Victory!")
                else:
                    # Player Defeated Message
                    self.status_lbl.config(text="DEFEATED!", fg=COLOR_LOSE)
                    self.engine.log("Game Outcome: DEFEATED!")
                    messagebox.showerror("DEFEATED!", "❌ You have been Defeated by the AI!")
            else:
                self.status_lbl.config(text=f"Player {winner} Wins!", fg=COLOR_WIN)
                self.engine.log(f"Game Outcome: Player {winner} Wins!")
                messagebox.showinfo("Game Over", f"Player {winner} Wins!")

        self._update_log_display()
        return True

    def _highlight_win_line(self, line):
        for r, c in line:
            self.buttons[r][c].config(bg=COLOR_WIN, fg=COLOR_BG)

    def undo_action(self):
        """Triggers stack-based Undo operation."""
        if not self.game_active:
            return

        # Undo last move (or 2 moves if playing vs Computer)
        moves_to_undo = 2 if (self.mode_var.get() == "Computer" and len(self.engine.move_stack) >= 2) else 1

        for _ in range(moves_to_undo):
            undone = self.engine.undo_move()
            if undone:
                r, c, _ = undone
                self.buttons[r][c].config(text="", bg=COLOR_BTN)

        self.current_player = 'X'
        self.status_lbl.config(text="Your Turn (X)", fg=COLOR_X)
        self._update_log_display()

    def reset_game(self):
        """Resets application and engine state."""
        self.engine.reset()
        self.current_player = 'X'
        self.game_active = True
        self.status_lbl.config(text="Your Turn (X)", fg=COLOR_X)

        for r in range(3):
            for c in range(3):
                self.buttons[r][c].config(text="", bg=COLOR_BTN, state='normal')

        self._update_log_display()


# ==========================================
# ENTRY POINT
# ==========================================
if __name__ == "__main__":
    root = tk.Tk()
    app = TicTacToeGUI(root)
    root.mainloop()
