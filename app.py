"""
app.py — Flask Backend Server
==============================

This is the entry point for the web application.
It serves the UI and provides API endpoints for:
  - Making AI moves
  - Getting explanations  
  - Comparing algorithms
  - Step-through mode

Run with: python app.py
Then open: http://127.0.0.1:5000
"""

import json
import math
from flask import Flask, request, jsonify, send_from_directory
from game.state import GameState
from game.moves import is_terminal, get_game_result, get_available_moves
from agent.adk_agent import ADKAgent


def sanitize_for_json(obj):
    """
    Recursively replace float('inf') and float('-inf') with finite values.
    JSON spec doesn't support Infinity, so we convert them to large integers.
    """
    if isinstance(obj, dict):
        return {k: sanitize_for_json(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [sanitize_for_json(item) for item in obj]
    elif isinstance(obj, float):
        if math.isinf(obj):
            return 9999 if obj > 0 else -9999
        if math.isnan(obj):
            return 0
        return obj
    return obj


# ── Create Flask App ──
app = Flask(__name__, static_folder='ui', static_url_path='')

# ── Create the AI Agent (ADK-style) ──
# Each request creates game state from the client, so this is safe
agent = ADKAgent(name="Alpha-Beta AI", difficulty='hard')


# ═══════════════════════════════════════════════════════
#                    SERVE THE WEB UI
# ═══════════════════════════════════════════════════════

@app.route('/')
def index():
    """Serve the main HTML page."""
    return send_from_directory('ui', 'index.html')


@app.route('/<path:filename>')
def serve_static(filename):
    """Serve static files (CSS, JS)."""
    return send_from_directory('ui', filename)


# ═══════════════════════════════════════════════════════
#                     API ENDPOINTS
# ═══════════════════════════════════════════════════════

@app.route('/api/agent-info', methods=['GET'])
def get_agent_info():
    """Return information about the AI agent and its tools."""
    return jsonify(agent.get_agent_info())


@app.route('/api/move', methods=['POST'])
def make_move():
    """
    AI makes its best move.
    
    Request body:
        {
            "board": ["X", "", "O", "", "X", "", "", "", ""],
            "current_player": "O",
            "use_pruning": true,
            "difficulty": "hard"
        }
    
    Response:
        {
            "move": 3,
            "score": 0,
            "new_board": [...],
            "nodes_explored": 1234,
            "nodes_pruned": 567,
            "log": [...],
            "tree_data": {...},
            "game_result": null
        }
    """
    data = request.get_json()
    
    # Reconstruct game state from client data
    board = [cell if cell != '' else None for cell in data['board']]
    state = GameState(board=board, current_player=data.get('current_player', 'O'))
    
    # Set difficulty
    difficulty = data.get('difficulty', 'hard')
    agent.set_difficulty(difficulty)
    
    use_pruning = data.get('use_pruning', True)
    
    # Check if game is already over
    if is_terminal(state):
        return jsonify({
            'error': 'Game is already over',
            'game_result': get_game_result(state)
        })
    
    # Use the ADK agent to get the best move
    result = agent.process_request(
        'get_best_move',
        state=state,
        use_pruning=use_pruning
    )
    
    # Apply the move
    new_state = state.make_move(result['move'])
    game_result = get_game_result(new_state) if is_terminal(new_state) else None
    
    return jsonify(sanitize_for_json({
        'move': result['move'],
        'score': result['score'],
        'new_board': new_state.to_dict()['board'],
        'current_player': new_state.current_player,
        'nodes_explored': result['nodes_explored'],
        'nodes_pruned': result['nodes_pruned'],
        'log': result['log'],
        'tree_data': result['tree_data'],
        'game_result': game_result
    }))


@app.route('/api/explain', methods=['POST'])
def explain():
    """
    Get a natural language explanation of the AI's decision.
    
    Request: Same as /api/move
    Response: { "move": 4, "explanation": "...", "details": {...} }
    """
    data = request.get_json()
    
    board = [cell if cell != '' else None for cell in data['board']]
    state = GameState(board=board, current_player=data.get('current_player', 'O'))
    
    difficulty = data.get('difficulty', 'hard')
    agent.set_difficulty(difficulty)
    
    use_pruning = data.get('use_pruning', True)
    
    result = agent.process_request(
        'explain_decision',
        state=state,
        use_pruning=use_pruning
    )
    
    return jsonify(sanitize_for_json(result))


@app.route('/api/compare', methods=['POST'])
def compare():
    """
    Compare Minimax vs Alpha-Beta performance.
    
    Request: { "board": [...], "current_player": "X" }
    Response: { "minimax": {...}, "alphabeta": {...}, "efficiency": {...} }
    """
    data = request.get_json()
    
    board = [cell if cell != '' else None for cell in data['board']]
    state = GameState(board=board, current_player=data.get('current_player', 'O'))
    
    depth_limit = data.get('depth_limit', 9)
    
    result = agent.process_request(
        'compare_algorithms',
        state=state,
        depth_limit=depth_limit
    )
    
    return jsonify(sanitize_for_json(result))


@app.route('/api/analyze', methods=['POST'])
def analyze():
    """
    Analyze the current board position.
    
    Request: { "board": [...], "current_player": "X" }
    Response: { "assessment": "...", "recommended_move": 4, ... }
    """
    data = request.get_json()
    
    board = [cell if cell != '' else None for cell in data['board']]
    state = GameState(board=board, current_player=data.get('current_player', 'O'))
    
    difficulty = data.get('difficulty', 'hard')
    agent.set_difficulty(difficulty)
    
    result = agent.process_request('analyze_position', state=state)
    
    return jsonify(sanitize_for_json(result))


# ═══════════════════════════════════════════════════════
#                    RUN THE SERVER
# ═══════════════════════════════════════════════════════

if __name__ == '__main__':
    print("=" * 60)
    print("  Alpha-Beta Pruning -- Tic-Tac-Toe AI")
    print("  Educational Interactive Visualizer")
    print("=" * 60)
    print()
    print("  Open in browser: http://127.0.0.1:5000")
    print()
    print("  API Endpoints:")
    print("    POST /api/move      -- AI makes a move")
    print("    POST /api/explain   -- Explain AI decision")
    print("    POST /api/compare   -- Compare Minimax vs Alpha-Beta")
    print("    POST /api/analyze   -- Analyze board position")
    print("    GET  /api/agent-info -- Agent metadata")
    print()
    print("=" * 60)
    
    app.run(debug=True, port=5000)
