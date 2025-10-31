import tkinter as tk
from tkinter import font as tkFont
import numpy as np
import random
import time

ROWS, COLS = 6, 7
PLAYER = 1
AI = 2
EMPTY = 0
WINDOW = 4
DEPTH = 5  # Increased depth slightly for a better challenge

class ConnectFour:
    def __init__(self, master):
        self.master = master
        self.master.title("🎮 Connect Four - Improved AI")
        self.master.config(bg="#001f3f")
        
        # --- GUI Setup ---
        self.status_font = tkFont.Font(family="Arial", size=24, weight="bold")
        self.status_label = tk.Label(master, text="Your Turn", font=self.status_font, bg="#001f3f", fg="white", pady=10)
        self.status_label.pack()

        self.canvas = tk.Canvas(master, width=COLS * 100, height=ROWS * 100, bg="#001f3f", highlightthickness=0)
        self.canvas.pack(padx=10)

        self.button_frame = tk.Frame(master, bg="#001f3f")
        self.button_frame.pack(pady=10)
        
        self.restart_button = tk.Button(self.button_frame, text="Restart", font=("Arial", 14), command=self.restart_game)
        self.restart_button.pack()

        # --- Game Variables ---
        self.board = np.zeros((ROWS, COLS), int)
        self.turn = PLAYER
        self.colors = {PLAYER: "#FFD600", AI: "#D50000"} # Yellow, Red
        self.hover_coin = None
        self.game_over = False

        # --- Bindings ---
        self.canvas.bind("<Motion>", self.handle_mouse_move)
        self.canvas.bind("<Leave>", self.handle_mouse_leave)
        self.canvas.bind("<Button-1>", self.handle_click)

        self.restart_game()

    def restart_game(self):
        """Resets the game to its initial state."""
        self.board = np.zeros((ROWS, COLS), int)
        self.turn = PLAYER
        self.game_over = False
        self.status_label.config(text="Your Turn")
        self.draw_board()
        self.canvas.bind("<Motion>", self.handle_mouse_move)
        self.canvas.bind("<Leave>", self.handle_mouse_leave)
        self.canvas.bind("<Button-1>", self.handle_click)

    def draw_board(self):
        """Draws the board as a blue frame with empty white circles."""
        self.canvas.delete("all")
        # Create the blue board "frame"
        self.canvas.create_rectangle(0, 0, COLS * 100, ROWS * 100, fill="#0D47A1", outline="")
        
        # "Cut out" the holes
        for r in range(ROWS):
            for c in range(COLS):
                x0, y0 = c * 100 + 10, r * 100 + 10
                x1, y1 = x0 + 80, y0 + 80
                self.canvas.create_oval(x0, y0, x1, y1, fill="#001f3f", outline="") # Fill with bg color
        
        # Redraw any existing pieces
        for r in range(ROWS):
            for c in range(COLS):
                if self.board[r][c] != EMPTY:
                    self.draw_piece(r, c, self.colors[self.board[r][c]])
        
        self.master.update()

    def draw_piece(self, row, col, color):
        """Draws a single piece at a specific location."""
        x0, y0 = col * 100 + 10, row * 100 + 10
        x1, y1 = x0 + 80, y0 + 80
        self.canvas.create_oval(x0, y0, x1, y1, fill=color, outline="")

    def handle_mouse_move(self, event):
        """Draws a 'ghost' coin to show where the player can drop."""
        if self.game_over or self.turn != PLAYER:
            return
        
        self.canvas.delete("hover") # Remove old hover coin
        col = event.x // 100
        
        if 0 <= col < COLS and self.board[0][col] == EMPTY:
            x = col * 100 + 50
            # Use a semi-transparent color for the hover
            self.canvas.create_oval(x - 40, 10, x + 40, 90, 
                                      fill=self.colors[PLAYER], 
                                      stipple="gray50", # Creates a semi-transparent effect
                                      outline="", 
                                      tags="hover")

    def handle_mouse_leave(self, event):
        """Removes the hover coin when the mouse leaves the canvas."""
        self.canvas.delete("hover")

    def handle_click(self, event):
        """Handles the player's move."""
        if self.game_over or self.turn != PLAYER:
            return

        col = event.x // 100
        if 0 <= col < COLS and self.board[0][col] == EMPTY:
            self.canvas.delete("hover")
            # Unbind events during animation
            self.canvas.unbind("<Button-1>")
            self.canvas.unbind("<Motion>")
            self.canvas.unbind("<Leave>")
            
            row = self._get_next_open_row(self.board, col)
            if row is not None:
                self.animate_drop(col, row, self.colors[PLAYER], PLAYER)

    def animate_drop(self, col, target_row, color, piece):
        """Animates a coin falling with gravity."""
        x = col * 100 + 50
        y = 50
        dy = 1  # Initial velocity
        gravity = 1.05 # Acceleration
        target_y = target_row * 100 + 50
        
        coin = self.canvas.create_oval(x - 40, y - 40, x + 40, y + 40, fill=color, outline="")

        def _step():
            nonlocal y, dy
            y += dy
            dy *= gravity
            
            if y >= target_y:
                self.canvas.coords(coin, x - 40, target_y - 40, x + 40, target_y + 40)
                # Model update
                self.board[target_row][col] = piece
                # Check for win after animation
                self.check_game_over(piece)
            else:
                self.canvas.coords(coin, x - 40, y - 40, x + 40, y + 40)
                self.master.after(10, _step) # ~100 FPS

        _step()

    def check_game_over(self, piece):
        """Checks for win/draw, updates status, and switches turns."""
        win_coords = self._winning_move(self.board, piece)
        if win_coords:
            self.game_over = True
            self.highlight_winning_line(win_coords)
            msg = "🎉 You Win! 🎉" if piece == PLAYER else "🤖 AI Wins!"
            self.status_label.config(text=msg)
            self.canvas.unbind("<Motion>")
            self.canvas.unbind("<Leave>")
        elif len(self._get_valid_locations(self.board)) == 0:
            self.game_over = True
            self.status_label.config(text="🤝 It's a Draw!")
        else:
            # Game continues, switch turn
            self.turn = AI if self.turn == PLAYER else PLAYER
            
            if self.turn == AI:
                self.status_label.config(text="AI is thinking...")
                self.master.after(500, self.ai_move) # Short delay before AI moves
            else:
                self.status_label.config(text="Your Turn")
                # Re-bind player controls
                self.canvas.bind("<Motion>", self.handle_mouse_move)
                self.canvas.bind("<Leave>", self.handle_mouse_leave)
                self.canvas.bind("<Button-1>", self.handle_click)

    def highlight_winning_line(self, coords):
        """Draws a line through the winning pieces."""
        r_start, c_start, r_end, c_end = coords
        
        x0 = c_start * 100 + 50
        y0 = r_start * 100 + 50
        x1 = c_end * 100 + 50
        y1 = r_end * 100 + 50
        
        self.canvas.create_line(x0, y0, x1, y1, fill="white", width=10, tags="win_line")

    def ai_move(self):
        """AI calculates and performs its move."""
        self.master.update() # Force update the "thinking..." label
        col, _ = self.minimax(self.board, DEPTH, -np.inf, np.inf, True)

        if col is not None:
            row = self._get_next_open_row(self.board, col)
            if row is not None:
                self.animate_drop(col, row, self.colors[AI], AI)
        else:
            # This should rarely happen, but as a fallback
            self.check_game_over(AI) 

    # --- AI LOGIC (Refactored to be static-like) ---
    # These functions now take 'board' as an argument and DO NOT touch 'self.board'

    def _get_valid_locations(self, board):
        return [c for c in range(COLS) if board[0][c] == EMPTY]

    def _get_next_open_row(self, board, col):
        for r in range(ROWS - 1, -1, -1):
            if board[r][col] == EMPTY:
                return r
        return None

    def _winning_move(self, board, piece):
        """Checks for a win and returns the coordinates of the line."""
        # Check horizontal
        for c in range(COLS - 3):
            for r in range(ROWS):
                if all(board[r][c + i] == piece for i in range(4)):
                    return (r, c, r, c + 3)
        # Check vertical
        for c in range(COLS):
            for r in range(ROWS - 3):
                if all(board[r + i][c] == piece for i in range(4)):
                    return (r, c, r + 3, c)
        # Check positive diagonal
        for c in range(COLS - 3):
            for r in range(ROWS - 3):
                if all(board[r + i][c + i] == piece for i in range(4)):
                    return (r, c, r + 3, c + 3)
        # Check negative diagonal
        for c in range(COLS - 3):
            for r in range(3, ROWS):
                if all(board[r - i][c + i] == piece for i in range(4)):
                    return (r, c, r - 3, c + 3)
        return None

    def _evaluate_window(self, window, piece):
        score = 0
        opp_piece = PLAYER if piece == AI else AI

        if window.count(piece) == 4:
            score += 10000 # Prioritize winning
        elif window.count(piece) == 3 and window.count(EMPTY) == 1:
            score += 50
        elif window.count(piece) == 2 and window.count(EMPTY) == 2:
            score += 10

        if window.count(opp_piece) == 3 and window.count(EMPTY) == 1:
            score -= 75 # Block opponent's 3-in-a-row
            
        return score

    def _score_position(self, board, piece):
        score = 0
        
        # Center preference
        center_col = COLS // 2
        center_array = [int(board[r][center_col]) for r in range(ROWS)]
        score += center_array.count(piece) * 3

        # Horizontal
        for r in range(ROWS):
            row_array = [int(i) for i in list(board[r, :])]
            for c in range(COLS - 3):
                window = row_array[c:c + WINDOW]
                score += self._evaluate_window(window, piece)

        # Vertical
        for c in range(COLS):
            col_array = [int(i) for i in list(board[:, c])]
            for r in range(ROWS - 3):
                window = col_array[r:r + WINDOW]
                score += self._evaluate_window(window, piece)

        # Diagonals
        for r in range(ROWS - 3):
            for c in range(COLS - 3):
                window = [board[r + i][c + i] for i in range(WINDOW)]
                score += self._evaluate_window(window, piece)
        for r in range(ROWS - 3):
            for c in range(COLS - 3):
                window = [board[r + 3 - i][c + i] for i in range(WINDOW)]
                score += self._evaluate_window(window, piece)
        return score

    def _is_terminal_node(self, board):
        return self._winning_move(board, PLAYER) or self._winning_move(board, AI) or len(self._get_valid_locations(board)) == 0

    def minimax(self, board, depth, alpha, beta, maximizingPlayer):
        valid_locations = self._get_valid_locations(board)
        terminal = self._is_terminal_node(board)

        if depth == 0 or terminal:
            if terminal:
                if self._winning_move(board, AI):
                    return (None, 1e7)
                elif self._winning_move(board, PLAYER):
                    return (None, -1e7)
                else: # Draw
                    return (None, 0)
            else: # Depth is zero
                return (None, self._score_position(board, AI))

        if maximizingPlayer:
            value = -np.inf
            column = random.choice(valid_locations)
            for col in valid_locations:
                row = self._get_next_open_row(board, col)
                if row is None: continue
                b_copy = board.copy()
                b_copy[row][col] = AI
                
                new_score = self.minimax(b_copy, depth - 1, alpha, beta, False)[1]
                
                if new_score > value:
                    value = new_score
                    column = col
                alpha = max(alpha, value)
                if alpha >= beta:
                    break
            return column, value
        else: # Minimizing player
            value = np.inf
            column = random.choice(valid_locations)
            for col in valid_locations:
                row = self._get_next_open_row(board, col)
                if row is None: continue
                b_copy = board.copy()
                b_copy[row][col] = PLAYER
                
                new_score = self.minimax(b_copy, depth - 1, alpha, beta, True)[1]
                
                if new_score < value:
                    value = new_score
                    column = col
                beta = min(beta, value)
                if alpha >= beta:
                    break
            return column, value


if __name__ == "__main__":
    root = tk.Tk()
    game = ConnectFour(root)
    root.mainloop()