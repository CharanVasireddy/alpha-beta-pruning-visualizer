"""
agent/alphabeta.py — Minimax & Alpha-Beta Pruning Algorithm
============================================================

This is the HEART of the project. Here we implement two algorithms:

1. MINIMAX (without pruning) — Explores EVERY possible game outcome
2. ALPHA-BETA PRUNING — Skips branches that CAN'T affect the final decision

═══════════════════════════════════════════════════════════════
                    HOW MINIMAX WORKS
═══════════════════════════════════════════════════════════════

Imagine two players:
  🔼 MAXIMIZER (X) — wants the HIGHEST score
  🔽 MINIMIZER (O) — wants the LOWEST score

The algorithm builds a TREE of all possible games:
  
  Level 0 (X's turn):     Choose the MAX of children
                          /        |        \\
  Level 1 (O's turn):   Choose the MIN    MIN    MIN
                        / \\      / \\    / \\
  Level 2 (X's turn):  MAX MAX  MAX MAX MAX MAX
                        ...and so on...

Each LEAF (game over) gets a score from evaluate().
Scores "bubble up" the tree: MAX picks highest, MIN picks lowest.

═══════════════════════════════════════════════════════════════
                HOW ALPHA-BETA PRUNING WORKS
═══════════════════════════════════════════════════════════════

KEY INSIGHT: We don't need to explore EVERYTHING!

Alpha (α) = Best score the MAXIMIZER can guarantee so far
Beta  (β) = Best score the MINIMIZER can guarantee so far

PRUNING RULE:
  If α >= β, we can STOP exploring this branch!
  
  Why? Because the Maximizer already has a move that scores α,
  and the Minimizer already has a move that scores β.
  If α >= β, the current branch can't possibly be chosen by 
  the rational player above us.

REAL-WORLD ANALOGY:
  Imagine you're shopping on two streets:
  - Street A: You found a shirt for $20 (your best so far = $20)
  - Street B: You walk into the first store and see $30
  
  You know Street B's MINIMUM is at least $30 (already worse).
  No need to check more stores on Street B — you'll buy on Street A!
  That's PRUNING: skipping Street B's other stores.

═══════════════════════════════════════════════════════════════
"""

from game.moves import get_available_moves, is_terminal
from game.evaluation import evaluate, evaluate_heuristic


class SearchResult:
    """Container for search results with logging information."""
    
    def __init__(self):
        self.best_score = 0           # The numerical score of the best outcome
        self.best_move = None         # Which cell to play (0-8)
        self.nodes_explored = 0       # How many positions we examined
        self.nodes_pruned = 0         # How many positions we SKIPPED
        self.search_log = []          # Step-by-step log for visualization
        self.tree_data = None         # Tree structure for web UI


def minimax(state, depth, is_maximizing, max_depth=9, log=None, node_id="root"):
    """
    PURE MINIMAX — explores ALL possible outcomes (no pruning).
    
    This is the "brute force" approach. We use it as a BASELINE
    to show how many nodes Alpha-Beta saves.
    
    Args:
        state: Current GameState
        depth: Current depth in search tree (starts at 0)
        is_maximizing: True if it's Maximizer's turn (X)
        max_depth: Maximum depth to search (for depth-limited search)
        log: List to append step-by-step logs to
        node_id: Identifier for this node (for logging)
        
    Returns:
        (score, nodes_explored, tree_node_data)
    """
    if log is None:
        log = []
    
    indent = "  " * depth  # Indentation for readable logging
    nodes_explored = 1     # Count this node
    
    # ── BASE CASE: Game over or depth limit reached ──
    if is_terminal(state):
        score = evaluate(state, depth)
        log.append({
            'depth': depth,
            'node_id': node_id,
            'type': 'terminal',
            'score': score,
            'message': f"{indent}🏁 Terminal node: score = {score}"
        })
        tree_node = {
            'id': node_id,
            'score': score,
            'type': 'terminal',
            'depth': depth,
            'children': [],
            'pruned': False
        }
        return score, nodes_explored, tree_node
    
    if depth >= max_depth:
        score = evaluate_heuristic(state, depth)
        log.append({
            'depth': depth,
            'node_id': node_id,
            'type': 'depth_limit',
            'score': score,
            'message': f"{indent}⏱️ Depth limit reached: heuristic score = {score}"
        })
        tree_node = {
            'id': node_id,
            'score': score,
            'type': 'depth_limit',
            'depth': depth,
            'children': [],
            'pruned': False
        }
        return score, nodes_explored, tree_node
    
    moves = get_available_moves(state)
    children = []
    
    if is_maximizing:
        # ── MAXIMIZER: X wants the HIGHEST score ──
        best_score = float('-inf')
        
        log.append({
            'depth': depth,
            'node_id': node_id,
            'type': 'maximizer',
            'message': f"{indent}🔼 Maximizer (X) exploring {len(moves)} moves..."
        })
        
        for move in moves:
            child_id = f"{node_id}-m{move}"
            new_state = state.make_move(move)
            
            score, child_nodes, child_tree = minimax(
                new_state, depth + 1, False, max_depth, log, child_id
            )
            nodes_explored += child_nodes
            children.append(child_tree)
            
            if score > best_score:
                best_score = score
            
            log.append({
                'depth': depth,
                'node_id': node_id,
                'type': 'update',
                'message': f"{indent}  → Move {move}: score = {score}, best = {best_score}"
            })
        
        tree_node = {
            'id': node_id,
            'score': best_score,
            'type': 'maximizer',
            'depth': depth,
            'children': children,
            'pruned': False
        }
        return best_score, nodes_explored, tree_node
    
    else:
        # ── MINIMIZER: O wants the LOWEST score ──
        best_score = float('inf')
        
        log.append({
            'depth': depth,
            'node_id': node_id,
            'type': 'minimizer',
            'message': f"{indent}🔽 Minimizer (O) exploring {len(moves)} moves..."
        })
        
        for move in moves:
            child_id = f"{node_id}-m{move}"
            new_state = state.make_move(move)
            
            score, child_nodes, child_tree = minimax(
                new_state, depth + 1, True, max_depth, log, child_id
            )
            nodes_explored += child_nodes
            children.append(child_tree)
            
            if score < best_score:
                best_score = score
            
            log.append({
                'depth': depth,
                'node_id': node_id,
                'type': 'update',
                'message': f"{indent}  → Move {move}: score = {score}, best = {best_score}"
            })
        
        tree_node = {
            'id': node_id,
            'score': best_score,
            'type': 'minimizer',
            'depth': depth,
            'children': children,
            'pruned': False
        }
        return best_score, nodes_explored, tree_node


def alphabeta(state, depth, alpha, beta, is_maximizing, max_depth=9, 
              log=None, node_id="root", use_transposition=False, 
              transposition_table=None):
    """
    MINIMAX WITH ALPHA-BETA PRUNING — the smart version!
    
    Same as minimax(), but with two extra parameters:
      α (alpha) = "I can already guarantee at least this score" (Maximizer)
      β (beta)  = "I can already guarantee at most this score" (Minimizer)
    
    When α >= β, we PRUNE (skip) the remaining children because
    they can't possibly affect the final decision.
    
    ═══════════════════════════════════════════════════════
    STEP-BY-STEP EXAMPLE:
    
    Maximizer sees child scores: [3, 5, ?, ?]  (α = 5)
    Minimizer above has β = 4
    
    Since α(5) >= β(4), PRUNE! ✂️
    The Minimizer will never choose this branch because
    it already has a path scoring 4, and this one is 5+.
    ═══════════════════════════════════════════════════════
    
    Args:
        state: Current GameState
        depth: Current depth in search tree
        alpha: Best score Maximizer can guarantee (starts at -∞)
        beta: Best score Minimizer can guarantee (starts at +∞)
        is_maximizing: True if Maximizer's turn
        max_depth: Depth limit
        log: Step-by-step log list
        node_id: Node identifier
        use_transposition: Enable transposition table caching
        transposition_table: Dict for caching evaluated positions
        
    Returns:
        (score, nodes_explored, nodes_pruned, tree_node_data)
    """
    if log is None:
        log = []
    if transposition_table is None:
        transposition_table = {}
    
    indent = "  " * depth
    nodes_explored = 1
    nodes_pruned = 0
    
    # ── TRANSPOSITION TABLE: Check if we've seen this position ──
    if use_transposition:
        board_key = state.board_hash()
        if board_key in transposition_table:
            cached = transposition_table[board_key]
            if cached['depth'] <= depth:
                log.append({
                    'depth': depth,
                    'node_id': node_id,
                    'type': 'cache_hit',
                    'score': cached['score'],
                    'alpha': alpha,
                    'beta': beta,
                    'message': f"{indent}📦 Cache hit! score = {cached['score']}"
                })
                tree_node = {
                    'id': node_id,
                    'score': cached['score'],
                    'type': 'cache_hit',
                    'depth': depth,
                    'children': [],
                    'pruned': False,
                    'alpha': alpha,
                    'beta': beta
                }
                return cached['score'], 1, 0, tree_node
    
    # ── BASE CASE: Game over ──
    if is_terminal(state):
        score = evaluate(state, depth)
        log.append({
            'depth': depth,
            'node_id': node_id,
            'type': 'terminal',
            'score': score,
            'alpha': alpha,
            'beta': beta,
            'message': f"{indent}🏁 Terminal: score={score}, α={alpha}, β={beta}"
        })
        tree_node = {
            'id': node_id,
            'score': score,
            'type': 'terminal',
            'depth': depth,
            'children': [],
            'pruned': False,
            'alpha': alpha,
            'beta': beta
        }
        return score, nodes_explored, 0, tree_node
    
    # ── BASE CASE: Depth limit ──
    if depth >= max_depth:
        score = evaluate_heuristic(state, depth)
        log.append({
            'depth': depth,
            'node_id': node_id,
            'type': 'depth_limit',
            'score': score,
            'alpha': alpha,
            'beta': beta,
            'message': f"{indent}⏱️ Depth limit: heuristic={score}, α={alpha}, β={beta}"
        })
        tree_node = {
            'id': node_id,
            'score': score,
            'type': 'depth_limit',
            'depth': depth,
            'children': [],
            'pruned': False,
            'alpha': alpha,
            'beta': beta
        }
        return score, nodes_explored, 0, tree_node
    
    moves = get_available_moves(state)
    children = []
    
    if is_maximizing:
        # ══════════════════════════════════════════════
        # MAXIMIZER'S TURN (Player X)
        # Goal: Find the HIGHEST score possible
        # α tracks: "best score I can guarantee so far"
        # ══════════════════════════════════════════════
        best_score = float('-inf')
        
        log.append({
            'depth': depth,
            'node_id': node_id,
            'type': 'maximizer',
            'alpha': alpha,
            'beta': beta,
            'message': f"{indent}🔼 MAX exploring {len(moves)} moves | α={alpha}, β={beta}"
        })
        
        for i, move in enumerate(moves):
            child_id = f"{node_id}-m{move}"
            new_state = state.make_move(move)
            
            # Recursively evaluate this child
            score, child_nodes, child_pruned, child_tree = alphabeta(
                new_state, depth + 1, alpha, beta, False,
                max_depth, log, child_id, use_transposition, transposition_table
            )
            nodes_explored += child_nodes
            nodes_pruned += child_pruned
            children.append(child_tree)
            
            # Update best score
            if score > best_score:
                best_score = score
            
            # ── KEY STEP: Update Alpha ──
            # "I now know I can guarantee at least this score"
            if score > alpha:
                alpha = score
                log.append({
                    'depth': depth,
                    'node_id': node_id,
                    'type': 'alpha_update',
                    'alpha': alpha,
                    'beta': beta,
                    'score': score,
                    'move': move,
                    'message': f"{indent}  ⬆️ Move {move}: score={score} → α updated to {alpha}"
                })
            else:
                log.append({
                    'depth': depth,
                    'node_id': node_id,
                    'type': 'update',
                    'alpha': alpha,
                    'beta': beta,
                    'score': score,
                    'move': move,
                    'message': f"{indent}  → Move {move}: score={score}, α={alpha}, β={beta}"
                })
            
            # ══════════════════════════════════════════
            # ✂️ ALPHA-BETA PRUNING CHECK ✂️
            # If α >= β, STOP! The Minimizer above will
            # NEVER choose this path — it already has 
            # something better (β).
            # ══════════════════════════════════════════
            if alpha >= beta:
                remaining = len(moves) - i - 1
                nodes_pruned += remaining
                
                log.append({
                    'depth': depth,
                    'node_id': node_id,
                    'type': 'prune',
                    'alpha': alpha,
                    'beta': beta,
                    'pruned_count': remaining,
                    'message': (
                        f"{indent}  ✂️ BETA CUTOFF! α({alpha}) >= β({beta})"
                        f" → Pruning {remaining} remaining branches!"
                        f"\n{indent}     Reason: Minimizer above already has"
                        f" score {beta}; this branch gives ≥{alpha}."
                        f"\n{indent}     Minimizer will never pick this. SKIP! 🚫"
                    )
                })
                
                # Mark pruned children
                for j in range(i + 1, len(moves)):
                    children.append({
                        'id': f"{node_id}-m{moves[j]}",
                        'type': 'pruned',
                        'depth': depth + 1,
                        'children': [],
                        'pruned': True,
                        'move': moves[j]
                    })
                break  # ← This is the actual pruning!
        
        # Cache result
        if use_transposition:
            transposition_table[state.board_hash()] = {
                'score': best_score, 'depth': depth
            }
        
        tree_node = {
            'id': node_id,
            'score': best_score,
            'type': 'maximizer',
            'depth': depth,
            'children': children,
            'pruned': False,
            'alpha': alpha,
            'beta': beta
        }
        return best_score, nodes_explored, nodes_pruned, tree_node
    
    else:
        # ══════════════════════════════════════════════
        # MINIMIZER'S TURN (Player O)
        # Goal: Find the LOWEST score possible
        # β tracks: "best (lowest) score I can guarantee"
        # ══════════════════════════════════════════════
        best_score = float('inf')
        
        log.append({
            'depth': depth,
            'node_id': node_id,
            'type': 'minimizer',
            'alpha': alpha,
            'beta': beta,
            'message': f"{indent}🔽 MIN exploring {len(moves)} moves | α={alpha}, β={beta}"
        })
        
        for i, move in enumerate(moves):
            child_id = f"{node_id}-m{move}"
            new_state = state.make_move(move)
            
            score, child_nodes, child_pruned, child_tree = alphabeta(
                new_state, depth + 1, alpha, beta, True,
                max_depth, log, child_id, use_transposition, transposition_table
            )
            nodes_explored += child_nodes
            nodes_pruned += child_pruned
            children.append(child_tree)
            
            if score < best_score:
                best_score = score
            
            # ── KEY STEP: Update Beta ──
            if score < beta:
                beta = score
                log.append({
                    'depth': depth,
                    'node_id': node_id,
                    'type': 'beta_update',
                    'alpha': alpha,
                    'beta': beta,
                    'score': score,
                    'move': move,
                    'message': f"{indent}  ⬇️ Move {move}: score={score} → β updated to {beta}"
                })
            else:
                log.append({
                    'depth': depth,
                    'node_id': node_id,
                    'type': 'update',
                    'alpha': alpha,
                    'beta': beta,
                    'score': score,
                    'move': move,
                    'message': f"{indent}  → Move {move}: score={score}, α={alpha}, β={beta}"
                })
            
            # ══════════════════════════════════════════
            # ✂️ ALPHA-BETA PRUNING CHECK ✂️
            # If α >= β, STOP! The Maximizer above will
            # NEVER choose this path — it already has
            # something better (α).
            # ══════════════════════════════════════════
            if alpha >= beta:
                remaining = len(moves) - i - 1
                nodes_pruned += remaining
                
                log.append({
                    'depth': depth,
                    'node_id': node_id,
                    'type': 'prune',
                    'alpha': alpha,
                    'beta': beta,
                    'pruned_count': remaining,
                    'message': (
                        f"{indent}  ✂️ ALPHA CUTOFF! α({alpha}) >= β({beta})"
                        f" → Pruning {remaining} remaining branches!"
                        f"\n{indent}     Reason: Maximizer above already has"
                        f" score {alpha}; this branch gives ≤{beta}."
                        f"\n{indent}     Maximizer will never pick this. SKIP! 🚫"
                    )
                })
                
                for j in range(i + 1, len(moves)):
                    children.append({
                        'id': f"{node_id}-m{moves[j]}",
                        'type': 'pruned',
                        'depth': depth + 1,
                        'children': [],
                        'pruned': True,
                        'move': moves[j]
                    })
                break
        
        if use_transposition:
            transposition_table[state.board_hash()] = {
                'score': best_score, 'depth': depth
            }
        
        tree_node = {
            'id': node_id,
            'score': best_score,
            'type': 'minimizer',
            'depth': depth,
            'children': children,
            'pruned': False,
            'alpha': alpha,
            'beta': beta
        }
        return best_score, nodes_explored, nodes_pruned, tree_node
