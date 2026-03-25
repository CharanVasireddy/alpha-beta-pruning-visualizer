"""
services/comparison.py — Performance Comparison: Minimax vs Alpha-Beta
=====================================================================

This service runs BOTH algorithms on the same position and compares:
  1. How many nodes each one explored
  2. How long each one took
  3. The efficiency gain from pruning

This is the KEY educational demonstration:
Students can SEE the dramatic difference in work done.

EXPECTED RESULTS (empty board, full depth):
  - Pure Minimax: ~550,000 nodes explored  
  - Alpha-Beta:   ~30,000 nodes explored
  - That's a ~95% reduction! 🎉

ANALOGY: Imagine searching for a book in a library:
  - Minimax: Check EVERY SINGLE book on EVERY shelf
  - Alpha-Beta: Be smart — skip sections that can't have it
  Both find the same book, but one is WAY faster.
"""

import time
from game.state import GameState
from game.moves import get_available_moves, is_terminal
from agent.ai_agent import AIAgent


def compare_performance(state, depth_limit=9):
    """
    Run both Minimax and Alpha-Beta on the same position.
    
    Args:
        state: Current GameState to analyze
        depth_limit: How deep to search
        
    Returns:
        Dictionary with comparison results:
        {
            'minimax': {nodes, time, ...},
            'alphabeta': {nodes, time, ...},
            'efficiency': {reduction%, speedup, ...}
        }
    """
    if is_terminal(state):
        return {
            'minimax': {'nodes_explored': 0, 'time_ms': 0},
            'alphabeta': {'nodes_explored': 0, 'time_ms': 0, 'nodes_pruned': 0},
            'efficiency': {
                'node_reduction_percent': 0,
                'speedup_factor': 1,
                'nodes_saved': 0
            },
            'message': 'Game is already over — nothing to compare.'
        }
    
    agent = AIAgent(difficulty='hard')
    agent.max_depth = depth_limit
    
    # ── Run Pure Minimax (no pruning) ──
    start_time = time.perf_counter()
    minimax_result = agent.get_best_move(state, use_pruning=False)
    minimax_time = (time.perf_counter() - start_time) * 1000  # ms
    
    # ── Run Alpha-Beta Pruning ──
    start_time = time.perf_counter()
    alphabeta_result = agent.get_best_move(state, use_pruning=True)
    alphabeta_time = (time.perf_counter() - start_time) * 1000  # ms
    
    # ── Calculate Efficiency ──
    minimax_nodes = minimax_result.nodes_explored
    ab_nodes = alphabeta_result.nodes_explored
    nodes_saved = minimax_nodes - ab_nodes
    
    if minimax_nodes > 0:
        reduction = (nodes_saved / minimax_nodes) * 100
    else:
        reduction = 0
    
    if alphabeta_time > 0:
        speedup = minimax_time / alphabeta_time
    else:
        speedup = float('inf') if minimax_time > 0 else 1
    
    # ── Build Result ──
    return {
        'minimax': {
            'nodes_explored': minimax_nodes,
            'time_ms': round(minimax_time, 2),
            'best_move': minimax_result.best_move,
            'best_score': minimax_result.best_score,
            'log': [e['message'] for e in minimax_result.search_log],
            'tree_data': minimax_result.tree_data
        },
        'alphabeta': {
            'nodes_explored': ab_nodes,
            'nodes_pruned': alphabeta_result.nodes_pruned,
            'time_ms': round(alphabeta_time, 2),
            'best_move': alphabeta_result.best_move,
            'best_score': alphabeta_result.best_score,
            'log': [e['message'] for e in alphabeta_result.search_log],
            'tree_data': alphabeta_result.tree_data
        },
        'efficiency': {
            'node_reduction_percent': round(reduction, 1),
            'speedup_factor': round(speedup, 2),
            'nodes_saved': nodes_saved,
            'same_result': minimax_result.best_move == alphabeta_result.best_move
        },
        'message': (
            f"📊 Performance Comparison:\n"
            f"   Minimax:    {minimax_nodes:,} nodes in {minimax_time:.1f}ms\n"
            f"   Alpha-Beta: {ab_nodes:,} nodes in {alphabeta_time:.1f}ms\n"
            f"   Saved:      {nodes_saved:,} nodes ({reduction:.1f}% reduction)\n"
            f"   Speedup:    {speedup:.1f}x faster\n"
            f"   Same move:  {'✅ Yes' if minimax_result.best_move == alphabeta_result.best_move else '❌ No'}"
        )
    }
