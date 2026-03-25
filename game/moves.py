"""
game/moves.py — Move Generation for Tic-Tac-Toe
================================================

This module answers two key questions:
  1. "What moves can I make right now?" (get_available_moves)
  2. "Is the game over?" (is_terminal, check_winner)

ANALOGY: Imagine you're looking at a parking lot from above.
- get_available_moves() finds all the EMPTY parking spots
- is_terminal() checks if the lot is full or someone already won

These functions are used by the AI to explore all possible
futures: "If I play here, then they play there, then I play..."
"""


# All possible ways to win in Tic-Tac-Toe (8 total)
# Each tuple contains 3 board indices that form a winning line
WIN_COMBINATIONS = [
    (0, 1, 2),  # Top row      →  X | X | X
    (3, 4, 5),  # Middle row
    (6, 7, 8),  # Bottom row
    (0, 3, 6),  # Left column  ↓
    (1, 4, 7),  # Center column
    (2, 5, 8),  # Right column
    (0, 4, 8),  # Diagonal     ↘
    (2, 4, 6),  # Diagonal     ↙
]


def get_available_moves(state):
    """
    Find all empty cells on the board where a move can be made.
    
    Args:
        state: A GameState object representing the current board.
        
    Returns:
        List of positions (0-8) that are still empty.
        
    Example:
        If the board is [X, None, O, None, X, None, None, None, O],
        the available moves are [1, 3, 5, 6, 7] (the empty spots).
    """
    # List comprehension: "give me position i if the cell is empty"
    return [i for i in range(9) if state.board[i] is None]


def check_winner(state):
    """
    Check if someone has won the game.
    
    How winning works: A player wins if they have their mark (X or O)
    in all THREE cells of any winning combination (row/column/diagonal).
    
    Args:
        state: A GameState object.
        
    Returns:
        'X' if X has won, 'O' if O has won, None if no winner yet.
        
    ANALOGY: Like checking a bingo card — we look at every possible
    line and see if all three spots belong to the same player.
    """
    for combo in WIN_COMBINATIONS:
        a, b, c = combo
        # Check if all three positions have the same non-empty mark
        if (state.board[a] is not None and 
            state.board[a] == state.board[b] == state.board[c]):
            return state.board[a]  # Return the winner ('X' or 'O')
    
    return None  # No winner yet


def is_terminal(state):
    """
    Check if the game is over (someone won OR the board is full).
    
    A "terminal state" in game theory means the game has ended.
    The AI stops exploring once it hits a terminal state.
    
    Args:
        state: A GameState object.
        
    Returns:
        True if the game is over, False if moves remain.
        
    ANALOGY: In chess, a terminal state is either checkmate, 
    stalemate, or draw. Here, it's either a win or a full board.
    """
    # Game is over if someone won
    if check_winner(state) is not None:
        return True
    
    # Game is over if no empty cells remain (draw)
    if len(get_available_moves(state)) == 0:
        return True
    
    # Otherwise, the game continues!
    return False


def get_game_result(state):
    """
    Get the final result of a completed game.
    
    Args:
        state: A GameState object (should be terminal).
        
    Returns:
        Dictionary with 'winner' ('X', 'O', or None for draw)
        and 'winning_line' (the 3 positions, or None).
    """
    winner = check_winner(state)
    winning_line = None
    
    if winner:
        # Find which line was the winning one
        for combo in WIN_COMBINATIONS:
            a, b, c = combo
            if (state.board[a] == state.board[b] == state.board[c] == winner):
                winning_line = list(combo)
                break
    
    return {
        'winner': winner,
        'is_draw': winner is None and len(get_available_moves(state)) == 0,
        'winning_line': winning_line
    }
