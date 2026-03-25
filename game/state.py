"""
game/state.py — Game State Representation for Tic-Tac-Toe
=========================================================

Think of the game board like a 3×3 grid of boxes.
Each box can be:
  - Empty (None)  — no one has played here yet
  - 'X'           — Player X placed their mark
  - 'O'           — Player O placed their mark

The board is stored as a simple list of 9 elements:
  Index:  0 | 1 | 2
          ---------
          3 | 4 | 5
          ---------
          6 | 7 | 8

ANALOGY: Think of the board like a phone's number pad (1-9),
but starting from 0. Each position is a "slot" you can fill.
"""

import copy


class GameState:
    """
    Represents the current state of a Tic-Tac-Toe game.
    
    This class is IMMUTABLE-SAFE: making a move returns a NEW state,
    so we never accidentally corrupt the original. This is crucial
    for the search algorithm which explores many possible futures.
    
    Analogy: Think of each GameState as a "snapshot" or "photo"
    of the board at one moment in time. The AI looks at thousands
    of these snapshots to decide the best move.
    """

    def __init__(self, board=None, current_player='X', move_history=None):
        """
        Create a new game state.
        
        Args:
            board: List of 9 cells (None, 'X', or 'O'). 
                   If not given, starts with an empty board.
            current_player: Whose turn is it? ('X' or 'O')
            move_history: List of moves made so far (cell indices).
        """
        # If no board given, create an empty 3×3 board (9 cells)
        self.board = board if board is not None else [None] * 9
        
        # Track whose turn it is
        self.current_player = current_player
        
        # Keep a history of all moves (useful for undo and replay)
        self.move_history = move_history if move_history is not None else []

    def clone(self):
        """
        Create an exact copy of this game state.
        
        Why? The AI needs to "try out" moves without changing
        the real board. Cloning lets it explore safely.
        
        Analogy: Like making a photocopy of a chess position
        so you can draw on the copy without ruining the original.
        """
        return GameState(
            board=copy.deepcopy(self.board),
            current_player=self.current_player,
            move_history=copy.deepcopy(self.move_history)
        )

    def make_move(self, position):
        """
        Place the current player's mark at the given position.
        Returns a NEW GameState (doesn't modify this one).
        
        Args:
            position: Integer 0-8 indicating which cell to play.
            
        Returns:
            A new GameState with the move applied.
            
        Raises:
            ValueError: If the position is already occupied.
            
        Analogy: Like saying "what if X plays in the center?"
        We create a new "photo" of that possible future.
        """
        if self.board[position] is not None:
            raise ValueError(f"Position {position} is already occupied by {self.board[position]}")
        
        # Create a new state (don't modify the current one!)
        new_state = self.clone()
        new_state.board[position] = self.current_player
        new_state.move_history.append(position)
        
        # Switch turns: X → O, O → X
        new_state.current_player = 'O' if self.current_player == 'X' else 'X'
        
        return new_state

    def get_board_2d(self):
        """
        Convert the flat list into a 2D grid for display.
        
        Returns:
            List of 3 rows, each containing 3 cells.
        """
        return [
            self.board[0:3],
            self.board[3:6],
            self.board[6:9]
        ]

    def to_dict(self):
        """Convert state to a dictionary (for sending to the web UI)."""
        return {
            'board': [cell if cell else '' for cell in self.board],
            'current_player': self.current_player,
            'move_history': self.move_history
        }

    def board_hash(self):
        """
        Create a unique string representing this board.
        Used for the transposition table (caching results).
        
        Analogy: Like giving each board position a unique 
        "fingerprint" so we can recognize if we've seen it before.
        """
        return ''.join(cell if cell else '.' for cell in self.board)

    def __str__(self):
        """Pretty print the board for console output."""
        rows = self.get_board_2d()
        lines = []
        for i, row in enumerate(rows):
            cells = [cell if cell else '·' for cell in row]
            lines.append(f"  {cells[0]} │ {cells[1]} │ {cells[2]}")
            if i < 2:
                lines.append("  ──┼───┼──")
        return '\n'.join(lines)
