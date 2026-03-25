"""
agent/adk_agent.py — Google ADK-Style Agent Architecture
=========================================================

This module simulates the Google Agent Development Kit (ADK) pattern.

In ADK, agents are built as:
  1. An AGENT with a name, description, and set of TOOLS
  2. TOOLS are functions the agent can call to perform actions
  3. The agent DECIDES which tool to use based on the situation

This is a simplified version that follows the ADK architecture
without requiring the actual ADK library.

ADK Pattern Overview:
┌─────────────────────────────────────────────┐
│                  ADK AGENT                   │
│  Name: "TicTacToe AI"                       │
│  Description: "Alpha-Beta game player"       │
│                                              │
│  Tools:                                      │
│   ├── get_best_move(state) → move            │
│   ├── explain_decision(state) → text         │
│   ├── compare_algorithms(state) → stats      │
│   └── analyze_position(state) → analysis     │
│                                              │
│  Execution: Agent receives request → picks   │
│  the right tool → executes → returns result  │
└─────────────────────────────────────────────┘
"""

from agent.ai_agent import AIAgent
from services.comparison import compare_performance
from game.moves import check_winner, is_terminal, get_available_moves


class Tool:
    """
    Represents a callable tool in the ADK pattern.
    
    Each tool has a name, description (so the agent knows when 
    to use it), and a function to execute.
    """
    
    def __init__(self, name, description, function):
        self.name = name
        self.description = description
        self.function = function
    
    def execute(self, **kwargs):
        """Run the tool with the given arguments."""
        return self.function(**kwargs)
    
    def to_dict(self):
        """Serialize tool info (for API responses)."""
        return {
            'name': self.name,
            'description': self.description
        }


class ADKAgent:
    """
    A Google ADK-style agent for playing Tic-Tac-Toe.
    
    This agent follows the ADK architecture:
    1. It has a set of registered TOOLS
    2. It can process natural language-style REQUESTS
    3. It selects and executes the appropriate tool
    4. It returns structured results
    
    Usage:
        agent = ADKAgent()
        result = agent.process_request("make_move", state=game_state)
    """
    
    def __init__(self, name="TicTacToe Alpha-Beta Agent", 
                 difficulty='hard'):
        """
        Initialize the ADK agent with its tools.
        
        Args:
            name: Agent's display name
            difficulty: AI difficulty ('easy', 'medium', 'hard')
        """
        self.name = name
        self.description = (
            "An AI agent that plays Tic-Tac-Toe using the Alpha-Beta "
            "Pruning algorithm. It can make optimal moves, explain its "
            "reasoning, and compare search algorithms."
        )
        
        # The underlying AI brain
        self.ai = AIAgent(name=name, difficulty=difficulty)
        
        # Register tools (following ADK pattern)
        self.tools = {}
        self._register_tools()
    
    def _register_tools(self):
        """
        Register all available tools.
        
        In real ADK, tools are registered with decorators.
        Here we register them manually for clarity.
        """
        
        # Tool 1: Make a move
        self.tools['get_best_move'] = Tool(
            name="get_best_move",
            description=(
                "Analyze the current board position and return the best "
                "move using Alpha-Beta Pruning. Returns the move, score, "
                "and detailed search logs."
            ),
            function=self._tool_get_best_move
        )
        
        # Tool 2: Explain a decision
        self.tools['explain_decision'] = Tool(
            name="explain_decision",
            description=(
                "Provide a natural language explanation of why a "
                "particular move is the best choice. Includes analysis "
                "of alternatives and pruning statistics."
            ),
            function=self._tool_explain_decision
        )
        
        # Tool 3: Compare algorithms
        self.tools['compare_algorithms'] = Tool(
            name="compare_algorithms",
            description=(
                "Compare Minimax vs Alpha-Beta Pruning performance "
                "on the current position. Shows nodes explored, time "
                "taken, and efficiency gains."
            ),
            function=self._tool_compare_algorithms
        )
        
        # Tool 4: Analyze position
        self.tools['analyze_position'] = Tool(
            name="analyze_position",
            description=(
                "Analyze the current board position and provide insights "
                "about threats, opportunities, and game status."
            ),
            function=self._tool_analyze_position
        )
    
    # ─── Tool Implementations ────────────────────────────────
    
    def _tool_get_best_move(self, state, use_pruning=True, **kwargs):
        """Tool: Find and return the best move."""
        result = self.ai.get_best_move(state, use_pruning)
        return {
            'action': 'move',
            'move': result.best_move,
            'score': result.best_score,
            'nodes_explored': result.nodes_explored,
            'nodes_pruned': result.nodes_pruned,
            'log': [entry['message'] for entry in result.search_log],
            'tree_data': result.tree_data
        }
    
    def _tool_explain_decision(self, state, use_pruning=True, **kwargs):
        """Tool: Explain the AI's decision in natural language."""
        return self.ai.explain_decision(state, use_pruning)
    
    def _tool_compare_algorithms(self, state, depth_limit=None, **kwargs):
        """Tool: Compare Minimax vs Alpha-Beta performance."""
        if depth_limit is None:
            depth_limit = self.ai.max_depth
        return compare_performance(state, depth_limit)
    
    def _tool_analyze_position(self, state, **kwargs):
        """Tool: Analyze the current board position."""
        winner = check_winner(state)
        moves = get_available_moves(state)
        terminal = is_terminal(state)
        
        analysis = {
            'current_player': state.current_player,
            'moves_available': len(moves),
            'is_terminal': terminal,
            'winner': winner,
            'board_state': state.to_dict(),
        }
        
        if not terminal:
            # Get the best move to include in analysis
            result = self.ai.get_best_move(state, use_pruning=True)
            analysis['recommended_move'] = result.best_move
            analysis['position_score'] = result.best_score
            
            if result.best_score > 0:
                analysis['assessment'] = 'X has a winning advantage'
            elif result.best_score < 0:
                analysis['assessment'] = 'O has a winning advantage'
            else:
                analysis['assessment'] = 'Position is drawn with best play'
        else:
            if winner:
                analysis['assessment'] = f'{winner} has won the game!'
            else:
                analysis['assessment'] = 'The game is drawn.'
        
        return analysis
    
    # ─── Agent Execution ─────────────────────────────────────
    
    def process_request(self, tool_name, **kwargs):
        """
        Process a request by executing the appropriate tool.
        
        This is the ADK-style execution loop:
        1. Receive a tool name and arguments
        2. Look up the tool
        3. Execute it
        4. Return results
        
        Args:
            tool_name: Name of the tool to execute
            **kwargs: Arguments for the tool
            
        Returns:
            Tool execution result
        """
        if tool_name not in self.tools:
            return {
                'error': f"Unknown tool: {tool_name}",
                'available_tools': list(self.tools.keys())
            }
        
        tool = self.tools[tool_name]
        return tool.execute(**kwargs)
    
    def get_agent_info(self):
        """Return agent metadata (for API)."""
        return {
            'name': self.name,
            'description': self.description,
            'difficulty': self.ai.difficulty,
            'tools': [tool.to_dict() for tool in self.tools.values()]
        }
    
    def set_difficulty(self, difficulty):
        """Update the agent's difficulty level."""
        self.ai.set_difficulty(difficulty)
