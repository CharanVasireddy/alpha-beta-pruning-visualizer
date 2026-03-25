/**
 * app.js — Client-Side Logic for Alpha-Beta Pruning Visualizer
 * ==============================================================
 * 
 * This file handles:
 *   1. Game board interaction (clicking cells, turns)
 *   2. API calls to Flask backend (AI moves, explanations, comparisons)
 *   3. Search tree visualization on HTML5 Canvas
 *   4. Algorithm step log display
 *   5. Performance stats display
 */

// ═══════════════════════════════════════════════════════
//                    GAME STATE
// ═══════════════════════════════════════════════════════

const GameApp = {
    // Board: 9 cells, each '' (empty), 'X', or 'O'
    board: ['', '', '', '', '', '', '', '', ''],
    currentPlayer: 'X',       // Human plays X, AI plays O
    gameOver: false,
    isThinking: false,        // True while AI is computing

    // Settings
    usePruning: true,
    difficulty: 'hard',

    // Last AI result (for tree viz)
    lastTreeData: null,
    lastLog: [],

    // Canvas zoom/pan
    treeZoom: 1.0,
    treePanX: 0,
    treePanY: 0,
    isDragging: false,
    dragStartX: 0,
    dragStartY: 0,
};


// ═══════════════════════════════════════════════════════
//                   INITIALIZATION
// ═══════════════════════════════════════════════════════

document.addEventListener('DOMContentLoaded', () => {
    // Board cells
    document.querySelectorAll('.cell').forEach(cell => {
        cell.addEventListener('click', () => handleCellClick(cell));
    });

    // Controls
    document.getElementById('new-game-btn').addEventListener('click', newGame);
    document.getElementById('pruning-toggle').addEventListener('change', (e) => {
        GameApp.usePruning = e.target.checked;
    });
    document.getElementById('difficulty-select').addEventListener('change', (e) => {
        GameApp.difficulty = e.target.value;
    });

    // Explain button
    document.getElementById('explain-btn').addEventListener('click', requestExplanation);

    // Compare button
    document.getElementById('compare-btn').addEventListener('click', requestComparison);
    document.getElementById('close-modal-btn').addEventListener('click', closeModal);
    document.querySelector('.modal-overlay').addEventListener('click', closeModal);
    document.getElementById('clear-log-btn').addEventListener('click', clearLog);

    // Tree zoom controls
    document.getElementById('zoom-in-btn').addEventListener('click', () => zoomTree(1.2));
    document.getElementById('zoom-out-btn').addEventListener('click', () => zoomTree(0.8));
    document.getElementById('zoom-reset-btn').addEventListener('click', resetTreeView);

    // Canvas pan/drag
    const canvas = document.getElementById('tree-canvas');
    canvas.addEventListener('mousedown', startDrag);
    canvas.addEventListener('mousemove', doDrag);
    canvas.addEventListener('mouseup', endDrag);
    canvas.addEventListener('mouseleave', endDrag);
    canvas.addEventListener('wheel', handleWheel);

    // Resize handler
    window.addEventListener('resize', () => {
        if (GameApp.lastTreeData) drawTree(GameApp.lastTreeData);
    });

    // Initial render
    renderBoard();
});


// ═══════════════════════════════════════════════════════
//                   BOARD INTERACTION
// ═══════════════════════════════════════════════════════

function handleCellClick(cell) {
    const index = parseInt(cell.dataset.index);

    // Ignore if game over, cell taken, or AI is thinking
    if (GameApp.gameOver || GameApp.board[index] !== '' || GameApp.isThinking) {
        return;
    }

    // Human places X
    GameApp.board[index] = 'X';
    GameApp.currentPlayer = 'O';
    renderBoard();

    // Animate the placed cell
    cell.classList.add('cell-animate');
    setTimeout(() => cell.classList.remove('cell-animate'), 400);

    // Check if game over after human move
    const result = checkLocalWinner();
    if (result) {
        handleGameEnd(result);
        return;
    }

    // AI's turn!
    requestAIMove();
}


function renderBoard() {
    const cells = document.querySelectorAll('.cell');
    cells.forEach((cell, i) => {
        const value = GameApp.board[i];
        cell.textContent = value;
        cell.className = 'cell';

        if (value === 'X') {
            cell.classList.add('taken', 'x-mark');
        } else if (value === 'O') {
            cell.classList.add('taken', 'o-mark');
        }

        if (GameApp.gameOver) {
            cell.classList.add('game-over');
        }
    });

    // Update status
    updateStatus();
}


function updateStatus() {
    const badge = document.getElementById('game-status');

    if (GameApp.gameOver) {
        return; // Status already set by handleGameEnd
    }

    if (GameApp.isThinking) {
        badge.textContent = 'AI is thinking...';
        badge.className = 'status-badge thinking';
    } else {
        badge.textContent = `Your turn (${GameApp.currentPlayer})`;
        badge.className = 'status-badge';
    }
}


function newGame() {
    GameApp.board = ['', '', '', '', '', '', '', '', ''];
    GameApp.currentPlayer = 'X';
    GameApp.gameOver = false;
    GameApp.isThinking = false;
    GameApp.lastTreeData = null;
    GameApp.lastLog = [];
    GameApp.treeZoom = 1.0;
    GameApp.treePanX = 0;
    GameApp.treePanY = 0;

    renderBoard();
    clearStats();
    clearTreeViz();

    document.getElementById('explain-btn').disabled = true;
    document.getElementById('explanation-content').innerHTML =
        '<p>Make your move! The AI will explain its reasoning after each turn.</p>';

    const logContent = document.getElementById('log-content');
    logContent.innerHTML = '<div class="log-entry info">New game started! You play as X. Click any cell to begin.</div>';

    const badge = document.getElementById('game-status');
    badge.textContent = 'Your turn (X)';
    badge.className = 'status-badge';
}


// ═══════════════════════════════════════════════════════
//                    LOCAL WIN CHECK
// ═══════════════════════════════════════════════════════

const WIN_LINES = [
    [0, 1, 2], [3, 4, 5], [6, 7, 8], // rows
    [0, 3, 6], [1, 4, 7], [2, 5, 8], // cols
    [0, 4, 8], [2, 4, 6]             // diags
];

function checkLocalWinner() {
    for (const [a, b, c] of WIN_LINES) {
        if (GameApp.board[a] && GameApp.board[a] === GameApp.board[b] && GameApp.board[b] === GameApp.board[c]) {
            return { winner: GameApp.board[a], line: [a, b, c] };
        }
    }
    if (GameApp.board.every(c => c !== '')) {
        return { winner: null, is_draw: true };
    }
    return null;
}

function handleGameEnd(result) {
    GameApp.gameOver = true;
    const badge = document.getElementById('game-status');

    if (result.winner) {
        if (result.line) {
            result.line.forEach(i => {
                document.querySelectorAll('.cell')[i].classList.add('winning');
            });
        }
        if (result.winner === 'X') {
            badge.textContent = '🎉 You win!';
            badge.className = 'status-badge win';
        } else {
            badge.textContent = '🤖 AI wins!';
            badge.className = 'status-badge lose';
        }
    } else {
        badge.textContent = "🤝 It's a draw!";
        badge.className = 'status-badge draw';
    }
    renderBoard();
}


// ═══════════════════════════════════════════════════════
//                    API CALLS
// ═══════════════════════════════════════════════════════

async function requestAIMove() {
    GameApp.isThinking = true;
    updateStatus();

    try {
        const response = await fetch('/api/move', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                board: GameApp.board,
                current_player: 'O',
                use_pruning: GameApp.usePruning,
                difficulty: GameApp.difficulty
            })
        });

        const data = await response.json();

        if (data.error) {
            addLogEntry(data.error, 'info');
            if (data.game_result) {
                handleGameEnd(data.game_result);
            }
            GameApp.isThinking = false;
            updateStatus();
            return;
        }

        // Apply AI move
        GameApp.board[data.move] = 'O';
        GameApp.currentPlayer = 'X';
        GameApp.isThinking = false;

        // Animate AI cell
        const aiCell = document.querySelectorAll('.cell')[data.move];
        aiCell.classList.add('cell-animate', 'last-move');
        setTimeout(() => aiCell.classList.remove('cell-animate'), 400);

        // Clear last-move from previous cells
        document.querySelectorAll('.cell.last-move').forEach(c => {
            if (c !== aiCell) c.classList.remove('last-move');
        });

        renderBoard();

        // Update stats
        updateStats(data);

        // Update log
        displayLog(data.log);

        // Draw tree
        if (data.tree_data) {
            GameApp.lastTreeData = data.tree_data;
            drawTree(data.tree_data);
        }

        // Enable explain button
        document.getElementById('explain-btn').disabled = false;

        // Check game end
        if (data.game_result) {
            handleGameEnd(data.game_result);
        }

    } catch (err) {
        console.error('AI move error:', err);
        addLogEntry('❌ Error communicating with AI server. Is Flask running?', 'info');
        GameApp.isThinking = false;
        updateStatus();
    }
}


async function requestExplanation() {
    document.getElementById('explanation-content').innerHTML =
        '<div class="loading-spinner"></div> Analyzing...';

    try {
        const response = await fetch('/api/explain', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                board: GameApp.board,
                current_player: GameApp.currentPlayer,
                use_pruning: GameApp.usePruning,
                difficulty: GameApp.difficulty
            })
        });

        const data = await response.json();

        document.getElementById('explanation-content').innerHTML =
            `<pre style="white-space:pre-wrap;font-family:inherit;margin:0">${escapeHtml(data.explanation || 'No explanation available.')}</pre>`;

    } catch (err) {
        document.getElementById('explanation-content').innerHTML =
            '<p style="color:var(--color-danger)">❌ Error getting explanation</p>';
    }
}


async function requestComparison() {
    const modal = document.getElementById('compare-modal');
    modal.classList.remove('hidden');

    // Show loading
    document.getElementById('cmp-minimax-nodes').textContent = '...';
    document.getElementById('cmp-minimax-time').textContent = '...';
    document.getElementById('cmp-ab-nodes').textContent = '...';
    document.getElementById('cmp-ab-time').textContent = '...';
    document.getElementById('cmp-ab-pruned').textContent = '...';
    document.getElementById('efficiency-fill').style.width = '0%';
    document.getElementById('efficiency-fill').textContent = '...';

    try {
        const response = await fetch('/api/compare', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                board: GameApp.board,
                current_player: GameApp.currentPlayer
            })
        });

        const data = await response.json();

        // Populate modal
        document.getElementById('cmp-minimax-nodes').textContent =
            data.minimax.nodes_explored.toLocaleString();
        document.getElementById('cmp-minimax-time').textContent =
            data.minimax.time_ms + ' ms';
        document.getElementById('cmp-ab-nodes').textContent =
            data.alphabeta.nodes_explored.toLocaleString();
        document.getElementById('cmp-ab-time').textContent =
            data.alphabeta.time_ms + ' ms';
        document.getElementById('cmp-ab-pruned').textContent =
            data.alphabeta.nodes_pruned.toLocaleString();

        // Animate efficiency bar
        const pct = data.efficiency.node_reduction_percent;
        setTimeout(() => {
            document.getElementById('efficiency-fill').style.width = pct + '%';
            document.getElementById('efficiency-fill').textContent = pct.toFixed(1) + '%';
        }, 200);

        document.getElementById('efficiency-message').textContent =
            `Alpha-Beta explored ${data.efficiency.nodes_saved.toLocaleString()} fewer nodes ` +
            `(${data.efficiency.speedup_factor}x faster). Both algorithms chose the same move: ` +
            (data.efficiency.same_result ? '✅ Yes' : '❌ No');

    } catch (err) {
        document.getElementById('efficiency-message').textContent =
            '❌ Error running comparison. Is the server running?';
    }
}


function closeModal() {
    document.getElementById('compare-modal').classList.add('hidden');
}


// ═══════════════════════════════════════════════════════
//                    STATS & LOG
// ═══════════════════════════════════════════════════════

function updateStats(data) {
    const animateNumber = (el, target) => {
        const start = parseInt(el.textContent) || 0;
        const duration = 500;
        const startTime = performance.now();

        function step(now) {
            const elapsed = now - startTime;
            const progress = Math.min(elapsed / duration, 1);
            const eased = 1 - Math.pow(1 - progress, 3);
            el.textContent = Math.round(start + (target - start) * eased).toLocaleString();
            if (progress < 1) requestAnimationFrame(step);
        }
        requestAnimationFrame(step);
    };

    animateNumber(document.getElementById('stat-nodes'), data.nodes_explored);
    animateNumber(document.getElementById('stat-pruned'), data.nodes_pruned || 0);
    document.getElementById('stat-score').textContent = data.score;

    const posNames = ['TL', 'TC', 'TR', 'ML', 'CTR', 'MR', 'BL', 'BC', 'BR'];
    document.getElementById('stat-move').textContent = posNames[data.move] || data.move;
}

function clearStats() {
    document.getElementById('stat-nodes').textContent = '0';
    document.getElementById('stat-pruned').textContent = '0';
    document.getElementById('stat-score').textContent = '—';
    document.getElementById('stat-move').textContent = '—';
}

function displayLog(logEntries) {
    if (!logEntries || logEntries.length === 0) return;

    const container = document.getElementById('log-content');

    logEntries.forEach(msg => {
        const div = document.createElement('div');
        div.className = 'log-entry';

        // Color code by type
        if (msg.includes('✂️') || msg.includes('CUTOFF') || msg.includes('Pruning')) {
            div.className = 'log-entry prune';
        } else if (msg.includes('DECISION') || msg.includes('✅')) {
            div.className = 'log-entry decision';
        } else if (msg.includes('α updated') || msg.includes('⬆️')) {
            div.className = 'log-entry alpha-update';
        } else if (msg.includes('β updated') || msg.includes('⬇️')) {
            div.className = 'log-entry beta-update';
        }

        div.textContent = msg;
        container.appendChild(div);
    });

    // Scroll to bottom
    container.scrollTop = container.scrollHeight;
}

function addLogEntry(msg, type = '') {
    const container = document.getElementById('log-content');
    const div = document.createElement('div');
    div.className = `log-entry ${type}`;
    div.textContent = msg;
    container.appendChild(div);
    container.scrollTop = container.scrollHeight;
}

function clearLog() {
    document.getElementById('log-content').innerHTML = '';
}


// ═══════════════════════════════════════════════════════
//              TREE VISUALIZATION (CANVAS)
// ═══════════════════════════════════════════════════════

function drawTree(treeData) {
    const container = document.getElementById('tree-container');
    const canvas = document.getElementById('tree-canvas');
    const ctx = canvas.getContext('2d');
    const placeholder = document.getElementById('tree-placeholder');

    placeholder.classList.add('hidden');

    // Set canvas size
    const rect = container.getBoundingClientRect();
    canvas.width = rect.width * 2;    // 2x for retina
    canvas.height = rect.height * 2;
    canvas.style.width = rect.width + 'px';
    canvas.style.height = rect.height + 'px';
    ctx.scale(2, 2);

    const W = rect.width;
    const H = rect.height;

    // Clear
    ctx.clearRect(0, 0, W, H);

    // Calculate tree layout
    const layout = layoutTree(treeData, W, H);

    // Apply zoom and pan
    ctx.save();
    ctx.translate(W / 2 + GameApp.treePanX, 20 + GameApp.treePanY);
    ctx.scale(GameApp.treeZoom, GameApp.treeZoom);
    ctx.translate(-W / 2, 0);

    // Draw edges first (behind nodes)
    drawEdges(ctx, layout);

    // Draw nodes on top
    drawNodes(ctx, layout);

    ctx.restore();
}

function layoutTree(node, canvasWidth, canvasHeight) {
    /**
     * Position nodes using a simple recursive layout:
     * - Root at top center
     * - Each level gets a horizontal band
     * - Children spread evenly within parent's allocated width
     */
    const maxDepth = getMaxDepth(node);
    const levelHeight = Math.min(60, (canvasHeight - 60) / (maxDepth + 1));

    function assignPositions(n, x, width, depth) {
        const pos = {
            x: x,
            y: depth * levelHeight + 30,
            node: n,
            children: []
        };

        if (n.children && n.children.length > 0) {
            const childWidth = width / n.children.length;
            const startX = x - width / 2 + childWidth / 2;

            n.children.forEach((child, i) => {
                const childPos = assignPositions(
                    child,
                    startX + i * childWidth,
                    childWidth * 0.9,
                    depth + 1
                );
                pos.children.push(childPos);
            });
        }

        return pos;
    }

    return assignPositions(node, canvasWidth / 2, canvasWidth * 0.9, 0);
}

function getMaxDepth(node) {
    if (!node.children || node.children.length === 0) return 0;
    return 1 + Math.max(...node.children.map(getMaxDepth));
}

function drawEdges(ctx, layout) {
    if (!layout.children) return;

    layout.children.forEach(child => {
        ctx.beginPath();
        ctx.moveTo(layout.x, layout.y);
        ctx.lineTo(child.x, child.y);

        if (child.node.pruned) {
            // Pruned edge: dashed red
            ctx.setLineDash([4, 4]);
            ctx.strokeStyle = 'rgba(255, 71, 87, 0.5)';
            ctx.lineWidth = 1.5;
        } else if (child.node.is_best) {
            // Best path: thick gold
            ctx.setLineDash([]);
            ctx.strokeStyle = '#ffd32a';
            ctx.lineWidth = 2.5;
        } else {
            // Normal edge
            ctx.setLineDash([]);
            ctx.strokeStyle = 'rgba(136, 146, 176, 0.3)';
            ctx.lineWidth = 1;
        }

        ctx.stroke();
        ctx.setLineDash([]);

        // Recurse
        drawEdges(ctx, child);
    });
}

function drawNodes(ctx, layout) {
    const node = layout.node;
    const x = layout.x;
    const y = layout.y;
    const r = 14;

    // Node colors based on type
    let fillColor, strokeColor, textColor;

    if (node.pruned) {
        fillColor = 'rgba(255, 71, 87, 0.2)';
        strokeColor = '#ff4757';
        textColor = '#ff4757';
    } else if (node.is_best) {
        fillColor = 'rgba(255, 211, 42, 0.3)';
        strokeColor = '#ffd32a';
        textColor = '#ffd32a';
    } else if (node.type === 'terminal' || node.type === 'depth_limit') {
        fillColor = 'rgba(255, 107, 129, 0.2)';
        strokeColor = '#ff6b81';
        textColor = '#ff6b81';
    } else if (node.type === 'maximizer') {
        fillColor = 'rgba(108, 92, 231, 0.2)';
        strokeColor = '#6c5ce7';
        textColor = '#6c5ce7';
    } else if (node.type === 'minimizer') {
        fillColor = 'rgba(0, 210, 255, 0.2)';
        strokeColor = '#00d2ff';
        textColor = '#00d2ff';
    } else {
        fillColor = 'rgba(136, 146, 176, 0.1)';
        strokeColor = '#8892b0';
        textColor = '#8892b0';
    }

    // Draw circle
    ctx.beginPath();
    ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fillStyle = fillColor;
    ctx.fill();
    ctx.strokeStyle = strokeColor;
    ctx.lineWidth = node.is_best ? 2.5 : 1.5;
    ctx.stroke();

    // Draw pruned X
    if (node.pruned) {
        ctx.beginPath();
        ctx.moveTo(x - 5, y - 5);
        ctx.lineTo(x + 5, y + 5);
        ctx.moveTo(x + 5, y - 5);
        ctx.lineTo(x - 5, y + 5);
        ctx.strokeStyle = '#ff4757';
        ctx.lineWidth = 2;
        ctx.stroke();
    }

    // Score label
    if (node.score !== undefined && node.score !== null && !node.pruned) {
        ctx.fillStyle = textColor;
        ctx.font = '600 10px "JetBrains Mono", monospace';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(node.score, x, y);
    }

    // Type indicator (▲ or ▼)
    if (!node.pruned) {
        ctx.fillStyle = textColor;
        ctx.font = '8px "Inter", sans-serif';
        ctx.textAlign = 'center';
        if (node.type === 'maximizer') {
            ctx.fillText('▲', x, y - r - 4);
        } else if (node.type === 'minimizer') {
            ctx.fillText('▼', x, y - r - 4);
        }
    }

    // Move label
    if (node.move !== undefined) {
        ctx.fillStyle = 'rgba(136, 146, 176, 0.5)';
        ctx.font = '8px "JetBrains Mono", monospace';
        ctx.textAlign = 'center';
        ctx.fillText(`m${node.move}`, x, y + r + 10);
    }

    // Recurse into children
    if (layout.children) {
        layout.children.forEach(child => drawNodes(ctx, child));
    }
}

function clearTreeViz() {
    const canvas = document.getElementById('tree-canvas');
    const ctx = canvas.getContext('2d');
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    document.getElementById('tree-placeholder').classList.remove('hidden');
}


// ═══════════════════════════════════════════════════════
//                TREE PAN / ZOOM
// ═══════════════════════════════════════════════════════

function zoomTree(factor) {
    GameApp.treeZoom = Math.max(0.2, Math.min(3, GameApp.treeZoom * factor));
    if (GameApp.lastTreeData) drawTree(GameApp.lastTreeData);
}

function resetTreeView() {
    GameApp.treeZoom = 1.0;
    GameApp.treePanX = 0;
    GameApp.treePanY = 0;
    if (GameApp.lastTreeData) drawTree(GameApp.lastTreeData);
}

function startDrag(e) {
    GameApp.isDragging = true;
    GameApp.dragStartX = e.clientX - GameApp.treePanX;
    GameApp.dragStartY = e.clientY - GameApp.treePanY;
}

function doDrag(e) {
    if (!GameApp.isDragging) return;
    GameApp.treePanX = e.clientX - GameApp.dragStartX;
    GameApp.treePanY = e.clientY - GameApp.dragStartY;
    if (GameApp.lastTreeData) drawTree(GameApp.lastTreeData);
}

function endDrag() {
    GameApp.isDragging = false;
}

function handleWheel(e) {
    e.preventDefault();
    const factor = e.deltaY > 0 ? 0.9 : 1.1;
    zoomTree(factor);
}


// ═══════════════════════════════════════════════════════
//                    UTILITIES
// ═══════════════════════════════════════════════════════

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
