"""
game/evaluation.py — Board Evaluation Function
===============================================

The evaluation function assigns a NUMERICAL SCORE to a board position.
This tells the AI: "How good is this position?"

SCORING:
  +10 = X wins  (great for the Maximizer)
  -10 = O wins  (great for the Minimizer)
    0 = Draw    (neutral)

We also add a DEPTH PENALTY so the AI prefers:
  - Winning SOONER (fewer moves to win = higher score)
  - Losing LATER   (more moves before losing = less negative)

ANALOGY: Think of it like a GPS giving directions.
  - "+10" means "you've reached your destination!" 
  - "-10" means "you went the wrong way entirely!"
  - The depth penalty is like preferring a shorter route.

WHY DEPTH MATTERS:
  Without depth penalty, the AI might see that it can win in 
  1 move OR in 5 moves and think "both are equally good."
  But winning in 1 move is clearly better! The depth penalty
  makes the AI prefer faster wins.
"""

from game.moves import check_winner, is_terminal, get_available_moves


def evaluate(state, depth=0):
    """
    Evaluate the board and return a score.
    
    This is called at TERMINAL STATES (game over) to tell
    the AI algorithm how good or bad the outcome is.
    
    Args:
        state: A GameState object.
        depth: How deep in the search tree we are.
               Used to prefer faster wins.
               
    Returns:
        Integer score:
          Positive = good for X (Maximizer)
          Negative = good for O (Minimizer)
          Zero     = draw
          
    Example:
        If X wins at depth 3: returns +10 - 3 = +7
        If X wins at depth 1: returns +10 - 1 = +9
        → The AI will prefer the depth-1 win (score 9 > 7)
    """
    winner = check_winner(state)
    
    if winner == 'X':
        # X won! Higher depth = deeper search = less reward
        # This makes the AI prefer winning quickly
        return 10 - depth
    
    elif winner == 'O':
        # O won! Lower (more negative) if it took fewer moves
        # This makes the AI delay losses as long as possible  
        return depth - 10
    
    else:
        # Draw or game not over → neutral score
        return 0


def evaluate_heuristic(state, depth=0):
    """
    A HEURISTIC evaluation for non-terminal states.
    
    When using depth-limited search, we might stop exploring
    BEFORE the game ends. In that case, we need to GUESS 
    how good the position is based on what we can see.
    
    HEURISTIC SCORING:
      - Count how many "two-in-a-row" threats each player has
      - Value center control (position 4)
      - Value corner control (positions 0, 2, 6, 8)
    
    ANALOGY: In chess, even if you can't see checkmate yet,
    you can tell a position is good if you have more pieces,
    better positions, and more attacking chances.
    
    Args:
        state: A GameState object.
        depth: Current search depth.
        
    Returns:
        Float score estimating the position's value.
    """
    # First, check if the game is actually over
    winner = check_winner(state)
    if winner == 'X':
        return 10 - depth
    elif winner == 'O':
        return depth - 10
    elif is_terminal(state):
        return 0  # Draw
    
    score = 0
    
    # === Heuristic 1: Center control ===
    # The center (position 4) is the most valuable square
    # because it's part of 4 winning lines!
    if state.board[4] == 'X':
        score += 3
    elif state.board[4] == 'O':
        score -= 3
    
    # === Heuristic 2: Corner control ===
    # Corners (0, 2, 6, 8) are part of 3 winning lines each
    corners = [0, 2, 6, 8]
    for corner in corners:
        if state.board[corner] == 'X':
            score += 2
        elif state.board[corner] == 'O':
            score -= 2
    
    # === Heuristic 3: Threat counting ===
    # "Two-in-a-row with an empty third" = a threat
    from game.moves import WIN_COMBINATIONS
    for combo in WIN_COMBINATIONS:
        cells = [state.board[i] for i in combo]
        x_count = cells.count('X')
        o_count = cells.count('O')
        empty_count = cells.count(None)
        
        # X has a threat (2 X's + 1 empty)
        if x_count == 2 and empty_count == 1:
            score += 1
        # O has a threat (2 O's + 1 empty)
        if o_count == 2 and empty_count == 1:
            score -= 1
    
    return score
