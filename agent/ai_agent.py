"""
agent/ai_agent.py — AI Agent with Decision Making & Explanation
===============================================================

This module wraps the Alpha-Beta algorithm into a friendly "Agent"
that can:
  1. Pick the best move for any board position
  2. EXPLAIN its reasoning in plain English

ANALOGY: Think of this agent like a chess coach:
  - It knows the best moves (via Alpha-Beta search)
  - It can explain WHY a move is good (via natural language)
  - It can adjust its skill level (via depth control)

DIFFICULTY LEVELS:
  Easy   (depth=2): Only looks 2 moves ahead → makes mistakes
  Medium (depth=4): Looks 4 moves ahead → decent play
  Hard   (depth=9): Looks at EVERYTHING → perfect play (unbeatable)
"""

from game.state import GameState
from game.moves import get_available_moves, is_terminal, check_winner, get_game_result
from game.evaluation import evaluate
from agent.alphabeta import alphabeta, minimax, SearchResult


# Map difficulty names to search depths
DIFFICULTY_LEVELS = {
    'easy': 2,
    'medium': 4,
    'hard': 9  # Full search for Tic-Tac-Toe (max 9 moves)
}


class AIAgent:
    """
    An AI agent that plays Tic-Tac-Toe using Alpha-Beta Pruning.
    
    This agent is SESSION-SAFE: it doesn't store any game state
    internally. All state is passed in via function arguments.
    This means multiple games can use the same agent safely.
    """
    
    def __init__(self, name="Alpha-Beta AI", difficulty='hard'):
        """
        Create a new AI Agent.
        
        Args:
            name: Friendly name for the agent.
            difficulty: 'easy', 'medium', or 'hard'
        """
        self.name = name
        self.difficulty = difficulty
        self.max_depth = DIFFICULTY_LEVELS.get(difficulty, 9)
    
    def set_difficulty(self, difficulty):
        """Change the AI's difficulty level."""
        self.difficulty = difficulty
        self.max_depth = DIFFICULTY_LEVELS.get(difficulty, 9)
    
    def get_best_move(self, state, use_pruning=True, use_transposition=False):
        """
        Find the best move for the current player.
        
        This is the main function! It runs Alpha-Beta (or pure Minimax)
        on every possible move and returns the best one.
        
        Args:
            state: Current GameState
            use_pruning: If True, use Alpha-Beta. If False, pure Minimax.
            use_transposition: If True, use transposition table caching.
            
        Returns:
            SearchResult with:
              - best_move: The cell index to play (0-8)
              - best_score: The score of the best outcome
              - nodes_explored: How many positions were examined
              - nodes_pruned: How many were skipped (0 if no pruning)
              - search_log: Step-by-step text log
              - tree_data: Tree structure for visualization
        """
        result = SearchResult()
        
        if is_terminal(state):
            return result  # Game already over
        
        moves = get_available_moves(state)
        is_maximizing = (state.current_player == 'X')
        
        best_score = float('-inf') if is_maximizing else float('inf')
        best_move = moves[0]  # Default to first available
        
        log = []
        all_children = []
        total_nodes = 0
        total_pruned = 0
        transposition_table = {}
        
        log.append({
            'depth': 0,
            'type': 'start',
            'message': (
                f"🎯 {self.name} ({state.current_player}) is thinking...\n"
                f"   Mode: {'Alpha-Beta Pruning' if use_pruning else 'Pure Minimax'}\n"
                f"   Depth Limit: {self.max_depth}\n"
                f"   Available moves: {moves}"
            )
        })
        
        for move in moves:
            new_state = state.make_move(move)
            node_id = f"root-m{move}"
            
            if use_pruning:
                # ── Use Alpha-Beta Pruning ──
                score, nodes, pruned, tree = alphabeta(
                    new_state, 1,
                    float('-inf'), float('inf'),
                    not is_maximizing,
                    self.max_depth, log, node_id,
                    use_transposition, transposition_table
                )
                total_pruned += pruned
            else:
                # ── Use Pure Minimax (no pruning) ──
                score, nodes, tree = minimax(
                    new_state, 1, not is_maximizing,
                    self.max_depth, log, node_id
                )
            
            total_nodes += nodes
            all_children.append({
                **tree,
                'move': move,
                'root_score': score
            })
            
            # Track the best move
            if is_maximizing:
                if score > best_score:
                    best_score = score
                    best_move = move
            else:
                if score < best_score:
                    best_score = score
                    best_move = move
            
            log.append({
                'depth': 0,
                'type': 'root_eval',
                'move': move,
                'score': score,
                'message': f"📊 Move {move} → score = {score} (explored {nodes} nodes)"
            })
        
        log.append({
            'depth': 0,
            'type': 'decision',
            'message': (
                f"\n✅ DECISION: Play position {best_move} (score: {best_score})\n"
                f"   Total nodes explored: {total_nodes}\n"
                f"   Nodes pruned: {total_pruned}\n"
                f"   Efficiency: {total_pruned} branches skipped!"
            )
        })
        
        # Mark the best child
        for child in all_children:
            child['is_best'] = (child['move'] == best_move)
        
        result.best_move = best_move
        result.best_score = best_score
        result.nodes_explored = total_nodes
        result.nodes_pruned = total_pruned
        result.search_log = log
        result.tree_data = {
            'id': 'root',
            'type': 'maximizer' if is_maximizing else 'minimizer',
            'depth': 0,
            'children': all_children,
            'score': best_score,
            'pruned': False
        }
        
        return result
    
    def explain_decision(self, state, use_pruning=True):
        """
        Generate a NATURAL LANGUAGE explanation of the AI's decision.
        
        This helps students understand WHY the AI chose a particular move.
        The explanation covers:
          1. What the AI considered
          2. Which move it chose and why
          3. How pruning helped (if enabled)
        
        Args:
            state: Current GameState
            use_pruning: Whether pruning was used.
            
        Returns:
            Dictionary with 'move', 'explanation' (text), and 'details'.
        """
        result = self.get_best_move(state, use_pruning)
        
        if result.best_move is None:
            return {
                'move': None,
                'explanation': "The game is already over! No moves to make.",
                'details': {}
            }
        
        # Build the explanation
        player = state.current_player
        move = result.best_move
        row = move // 3 + 1
        col = move % 3 + 1
        position_name = _position_name(move)
        
        moves = get_available_moves(state)
        
        explanation_parts = []
        
        # Part 1: Context
        explanation_parts.append(
            f"🤖 As {player}, I analyzed {len(moves)} possible moves "
            f"using {'Alpha-Beta Pruning' if use_pruning else 'full Minimax search'}."
        )
        
        # Part 2: The decision
        explanation_parts.append(
            f"\n📍 I chose position {move} ({position_name}) "
            f"with a score of {result.best_score}."
        )
        
        # Part 3: Why this is good
        if result.best_score > 0:
            explanation_parts.append(
                f"\n💡 This is a WINNING move! With perfect play from here, "
                f"I can guarantee victory. The positive score ({result.best_score}) "
                f"means this leads to a win for X."
            )
        elif result.best_score < 0:
            explanation_parts.append(
                f"\n💡 This is a DEFENSIVE move. The negative score ({result.best_score}) "
                f"means the opponent has an advantage, but this move minimizes the damage."
            )
        else:
            explanation_parts.append(
                f"\n💡 This leads to a DRAW with perfect play from both sides. "
                f"Neither player can force a win from this position."
            )
        
        # Part 4: Pruning stats
        if use_pruning and result.nodes_pruned > 0:
            total_with_pruning = result.nodes_explored
            # Estimate without pruning
            result_no_prune = self.get_best_move(state, use_pruning=False)
            total_without = result_no_prune.nodes_explored
            
            if total_without > 0:
                savings = ((total_without - total_with_pruning) / total_without) * 100
            else:
                savings = 0
            
            explanation_parts.append(
                f"\n✂️ Alpha-Beta Pruning saved me from exploring "
                f"{result.nodes_pruned} branches!"
                f"\n   • With pruning: {total_with_pruning} nodes explored"
                f"\n   • Without pruning: {total_without} nodes explored"
                f"\n   • Efficiency gain: {savings:.1f}%"
            )
        
        return {
            'move': move,
            'explanation': '\n'.join(explanation_parts),
            'details': {
                'score': result.best_score,
                'nodes_explored': result.nodes_explored,
                'nodes_pruned': result.nodes_pruned,
                'position_name': position_name
            }
        }


def _position_name(pos):
    """Convert a board position (0-8) to a human-readable name."""
    names = {
        0: "top-left",     1: "top-center",    2: "top-right",
        3: "middle-left",  4: "center",         5: "middle-right",
        6: "bottom-left",  7: "bottom-center",  8: "bottom-right"
    }
    return names.get(pos, f"position {pos}")
