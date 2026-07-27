import copy
import json
import os
import random

from flask import Flask, jsonify, request, send_file
from flask_socketio import SocketIO, emit, join_room, leave_room

from src.custom_dice import CustomFaceDie, WeightedDie
from src.die import Die

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret!'
socketio = SocketIO(app, cors_allowed_origins='*')

# -------------------------------------------------------------------
# Game state (exactly 2 players)
# -------------------------------------------------------------------
COLORS = ['red', 'blue']
FINISH_POS = 24
TOKENS_PER_PLAYER = 4

MAIN_PATH_GRID = [
    (4, 1), (4, 2), (4, 3), (4, 4), (4, 5), (4, 6), (4, 7), (4, 8), (4, 9), (4, 10),
    (3, 10), (2, 10), (1, 10), (1, 9), (1, 8), (1, 7), (1, 6), (1, 5), (1, 4), (1, 3),
    (1, 2), (1, 1), (2, 1), (3, 1), (4, 1),
]
START_OFFSET = {'red': 0, 'blue': 7}

HOME_STRETCH = {
    'red': [(2, 2), (2, 3), (2, 4), (2, 5)],
    'blue': [(4, 2), (4, 3), (4, 4), (4, 5)],
}
YARD_POS = {
    'red': [(0, 0), (0, 1), (1, 0), (1, 1)],
    'blue': [(5, 5), (5, 6), (6, 5), (6, 6)],
}

GAME_STATE_PATH = os.path.join(os.path.dirname(__file__), 'game_state.json')


class GameState:
    def __init__(self):
        self.players = {
            'red': {'tokens': [0] * 4, 'home_count': 0, 'score': 0},
            'blue': {'tokens': [0] * 4, 'home_count': 0, 'score': 0},
        }
        self.turn_order = ['red', 'blue']
        self.current = 'red'
        self.phase = 'await_roll'
        self.dice = [1, 1]
        self.pending_dice = []
        self.winner = None
        self.log = ['🦆 Welcome to DiceDuckLuck!']
        self.consecutive_doubles = 0
        self.last_moved_token = None
        self.duckluck_active = False
        self.ready = False
        self.room_code = 'DUCK-001'

    def reset(self):
        self.__init__()


game = GameState()
connections = {}
profile_state = {
    'name': 'Duck Explorer',
    'duck': 'yellow',
    'difficulty': 'medium',
    'player_count': 2,
    'mode': 'multiplayer',
}


def get_cell_for_rel(color, rel):
    if rel == 0 or rel > FINISH_POS:
        return None
    idx = (START_OFFSET[color] + rel - 1) % len(MAIN_PATH_GRID)
    r, c = MAIN_PATH_GRID[idx]
    return (r - 1, c - 1)


def get_home_stretch_cell(color, step):
    if step < 1 or step > 4:
        return None
    return HOME_STRETCH[color][step - 1]


def get_yard_cell(color, idx):
    if idx < 0 or idx >= 4:
        return None
    return YARD_POS[color][idx]


def roll_dice():
    die = Die()
    d1 = die.roll()
    d2 = die.roll()
    return [d1, d2]


def compute_legal_moves(state, color):
    if state.phase != 'await_move':
        return []
    player = state.players[color]
    tokens = player['tokens']
    pending = state.pending_dice
    moves = []

    def try_move(rel, value, die_id):
        if rel == 0:
            if value == 6 or die_id == 'exit7':
                return 1
            return None
        new_rel = rel + value
        if new_rel > FINISH_POS:
            return None
        return new_rel

    for die in pending:
        if die['used']:
            continue
        for idx, rel in enumerate(tokens):
            nr = try_move(rel, die['value'], die['id'])
            if nr is not None:
                moves.append({'token': idx, 'die_id': die['id'], 'new_rel': nr, 'value': die['value']})

    unused = [d for d in pending if not d['used']]
    if len(unused) == 2:
        total = unused[0]['value'] + unused[1]['value']
        for idx, rel in enumerate(tokens):
            nr = try_move(rel, total, 'sum')
            if nr is not None:
                moves.append({'token': idx, 'die_id': 'sum', 'new_rel': nr, 'value': total})
    return moves


def apply_move(state, color, token_idx, die_id):
    player = state.players[color]
    rel = player['tokens'][token_idx]
    dice_val = 0
    used_ids = []

    if die_id == 'sum':
        unused = [d for d in state.pending_dice if not d['used']]
        if len(unused) == 2:
            dice_val = unused[0]['value'] + unused[1]['value']
            used_ids = [unused[0]['id'], unused[1]['id']]
        else:
            return False
    else:
        die = next((d for d in state.pending_dice if d['id'] == die_id and not d['used']), None)
        if not die:
            return False
        dice_val = die['value']
        used_ids = [die_id]

    if dice_val == 0:
        return False

    new_rel = rel + dice_val
    if rel == 0:
        if dice_val != 6 and die_id != 'exit7':
            return False
        new_rel = 1
    if new_rel > FINISH_POS:
        return False

    captured = None
    if new_rel < FINISH_POS:
        for c in COLORS:
            if c == color:
                continue
            opp = state.players[c]
            for i, r in enumerate(opp['tokens']):
                if r == new_rel and r != 0:
                    captured = (c, i)
                    opp['tokens'][i] = 0
                    opp['home_count'] = sum(1 for t in opp['tokens'] if t == FINISH_POS)
                    state.log.append(f"🦆 {color.capitalize()} captured {c.capitalize()}'s pawn! +5 pts")
                    player['score'] += 5
                    break
            if captured:
                break

    player['tokens'][token_idx] = new_rel
    if new_rel == FINISH_POS:
        player['home_count'] = sum(1 for t in player['tokens'] if t == FINISH_POS)
        player['score'] += 10
        state.log.append(f"🏆 {color.capitalize()} got a pawn home! +10 pts")

    for d in state.pending_dice:
        if d['id'] in used_ids:
            d['used'] = True

    state.last_moved_token = (color, token_idx)
    return True


def advance_turn(state):
    idx = state.turn_order.index(state.current)
    next_color = state.turn_order[(idx + 1) % len(state.turn_order)]
    state.current = next_color
    state.phase = 'await_roll'
    state.pending_dice = []
    state.dice = [1, 1]
    state.duckluck_active = False
    state.consecutive_doubles = 0
    state.log.append(f"🎯 {next_color.capitalize()}'s turn")


def check_win(state):
    for c in COLORS:
        if state.players[c]['home_count'] == TOKENS_PER_PLAYER:
            state.phase = 'game_over'
            state.winner = c
            state.log.append(f"🎉 {c.capitalize()} WINS THE GAME! 🎉")
            return True
    return False


def build_state_payload(state=None):
    source = game if state is None else state
    return {
        'players': copy.deepcopy(source.players),
        'current': source.current,
        'phase': source.phase,
        'dice': list(source.dice),
        'pending_dice': copy.deepcopy(source.pending_dice),
        'winner': source.winner,
        'log': list(source.log[-20:]),
        'duckluck_active': source.duckluck_active,
        'ready': source.ready,
        'room_code': source.room_code,
        'profile': copy.deepcopy(profile_state),
    }


def save_game_state(path=GAME_STATE_PATH, state=None):
    payload = build_state_payload(state)
    with open(path, 'w', encoding='utf-8') as handle:
        json.dump(payload, handle, indent=2)
    return payload


def load_game_state(path=GAME_STATE_PATH):
    if not os.path.exists(path):
        return game
    with open(path, 'r', encoding='utf-8') as handle:
        payload = json.load(handle)

    restored = GameState()
    restored.players = payload.get('players', restored.players)
    restored.turn_order = payload.get('turn_order', restored.turn_order)
    restored.current = payload.get('current', restored.current)
    restored.phase = payload.get('phase', restored.phase)
    restored.dice = payload.get('dice', restored.dice)
    restored.pending_dice = payload.get('pending_dice', restored.pending_dice)
    restored.winner = payload.get('winner', restored.winner)
    restored.log = payload.get('log', restored.log)
    restored.consecutive_doubles = payload.get('consecutive_doubles', restored.consecutive_doubles)
    restored.last_moved_token = payload.get('last_moved_token', restored.last_moved_token)
    restored.duckluck_active = payload.get('duckluck_active', restored.duckluck_active)
    restored.ready = payload.get('ready', restored.ready)
    restored.room_code = payload.get('room_code', restored.room_code)
    return restored


@socketio.on('connect')
def handle_connect():
    if request.sid in connections:
        color = connections[request.sid]
        join_room(color)
        emit('assigned_color', {'color': color}, room=request.sid)
        broadcast_state()
        return

    if len(connections) >= 2:
        emit('error', {'message': 'Game is full.'}, room=request.sid)
        return

    for color in COLORS:
        if color not in connections.values():
            connections[request.sid] = color
            join_room(color)
            emit('assigned_color', {'color': color}, room=request.sid)
            break

    if len(connections) == 2:
        game.ready = True
        game.log.append('🟢 Both players ready! Starting game.')
        broadcast_state()


@socketio.on('disconnect')
def handle_disconnect():
    if request.sid in connections:
        color = connections.pop(request.sid)
        leave_room(color)
        game.ready = False
        game.log.append(f"⚠️ {color.capitalize()} disconnected. Waiting for reconnection...")
        broadcast_state()


@socketio.on('roll')
def handle_roll():
    if not game.ready:
        return
    color = connections.get(request.sid)
    if not color or color != game.current:
        emit('error', {'message': 'Not your turn!'}, room=request.sid)
        return
    if game.phase != 'await_roll':
        emit('error', {'message': 'Cannot roll now.'}, room=request.sid)
        return

    d1, d2 = roll_dice()
    game.dice = [d1, d2]
    game.pending_dice = [
        {'id': 'd1', 'value': d1, 'used': False},
        {'id': 'd2', 'value': d2, 'used': False},
    ]
    game.log.append(f"🎲 {color.capitalize()} rolled {d1} and {d2}")

    if d1 == d2:
        game.consecutive_doubles += 1
        if game.consecutive_doubles >= 3:
            if game.last_moved_token:
                lc, li = game.last_moved_token
                if game.players[lc]['tokens'][li] != 0 and game.players[lc]['tokens'][li] != FINISH_POS:
                    game.players[lc]['tokens'][li] = 0
                    game.log.append(f"💥 Triple doubles! {lc.capitalize()}'s last moved pawn sent back!")
                    game.last_moved_token = None
            game.consecutive_doubles = 0
            advance_turn(game)
            broadcast_state()
            return
    else:
        game.consecutive_doubles = 0

    if d1 == 6 and d2 == 6:
        game.phase = 'await_duckluck'
        game.duckluck_active = True
        game.log.append('🦆 DUCK LUCK STRIKE! Click an opponent\'s pawn to send it home.')
        broadcast_state()
        return

    game.phase = 'await_move'
    moves = compute_legal_moves(game, color)
    if not moves:
        game.log.append('⛔ No legal moves — turn passes.')
        advance_turn(game)
    else:
        game.log.append('🎯 Click a highlighted pawn to move it.')
    broadcast_state()


@socketio.on('move')
def handle_move(data):
    if not game.ready:
        return
    color = connections.get(request.sid)
    if not color or color != game.current:
        emit('error', {'message': 'Not your turn!'}, room=request.sid)
        return
    if game.phase != 'await_move':
        emit('error', {'message': 'Cannot move now.'}, room=request.sid)
        return

    token_idx = data.get('token')
    die_id = data.get('die_id')
    if token_idx is None or die_id is None:
        emit('error', {'message': 'Invalid move data.'}, room=request.sid)
        return

    moves = compute_legal_moves(game, color)
    valid = any(m['token'] == token_idx and m['die_id'] == die_id for m in moves)
    if not valid:
        emit('error', {'message': 'Illegal move.'}, room=request.sid)
        return

    success = apply_move(game, color, token_idx, die_id)
    if not success:
        emit('error', {'message': 'Move failed.'}, room=request.sid)
        return

    if check_win(game):
        broadcast_state()
        return

    all_used = all(d['used'] for d in game.pending_dice)
    if all_used:
        d1, d2 = game.dice
        if d1 == d2:
            game.log.append('🎯 Doubles! Extra turn.')
            game.phase = 'await_roll'
            game.pending_dice = []
            game.dice = [1, 1]
            broadcast_state()
            return
        else:
            advance_turn(game)
    else:
        moves = compute_legal_moves(game, color)
        if not moves:
            game.log.append('⛔ No more moves — turn passes.')
            advance_turn(game)
        else:
            game.phase = 'await_move'
            game.log.append('🎯 Continue moving.')
    broadcast_state()


@socketio.on('duckluck_strike')
def handle_duckluck_strike(data):
    if not game.ready:
        return
    color = connections.get(request.sid)
    if not color or color != game.current:
        emit('error', {'message': 'Not your turn!'}, room=request.sid)
        return
    if game.phase != 'await_duckluck' or not game.duckluck_active:
        emit('error', {'message': 'No Duck Luck active.'}, room=request.sid)
        return

    target_color = data.get('target_color')
    target_idx = data.get('target_idx')
    if target_color is None or target_idx is None:
        emit('error', {'message': 'Invalid target.'}, room=request.sid)
        return
    if target_color == color:
        emit('error', {'message': 'Cannot target yourself.'}, room=request.sid)
        return

    opp = game.players.get(target_color)
    if not opp:
        return
    rel = opp['tokens'][target_idx]
    if rel == 0 or rel == FINISH_POS:
        emit('error', {'message': 'Invalid target pawn.'}, room=request.sid)
        return

    opp['tokens'][target_idx] = 0
    opp['home_count'] = sum(1 for t in opp['tokens'] if t == FINISH_POS)
    game.log.append(f"🦆 {color.capitalize()} sent {target_color.capitalize()}'s pawn home!")
    game.duckluck_active = False
    advance_turn(game)
    broadcast_state()


@socketio.on('duckluck_skip')
def handle_duckluck_skip():
    if not game.ready:
        return
    color = connections.get(request.sid)
    if not color or color != game.current:
        emit('error', {'message': 'Not your turn!'}, room=request.sid)
        return
    if game.phase != 'await_duckluck' or not game.duckluck_active:
        emit('error', {'message': 'No Duck Luck active.'}, room=request.sid)
        return

    game.log.append(f"⏭ {color.capitalize()} skipped Duck Luck.")
    game.duckluck_active = False
    advance_turn(game)
    broadcast_state()


@socketio.on('set_profile')
def handle_set_profile(data):
    global profile_state
    if not data:
        return
    profile_state.update({
        'name': data.get('name') or profile_state['name'],
        'duck': data.get('duck') or profile_state['duck'],
        'difficulty': data.get('difficulty') or profile_state['difficulty'],
        'player_count': data.get('player_count') or profile_state['player_count'],
        'mode': data.get('mode') or profile_state['mode'],
    })
    emit('profile_updated', {'profile': copy.deepcopy(profile_state)}, room=request.sid)
    broadcast_state()


def broadcast_state():
    state = build_state_payload()
    socketio.emit('state_update', state)


@app.route('/')
def index():
    return send_file('index.html')


@app.route('/api/health')
def health():
    return jsonify({'status': 'ok', 'room_code': game.room_code})


@app.route('/api/player/profile', methods=['GET', 'POST'])
def player_profile():
    if request.method == 'POST':
        payload = request.get_json(silent=True) or {}
        profile_state.update({
            'name': payload.get('name') or profile_state['name'],
            'duck': payload.get('duck') or profile_state['duck'],
            'difficulty': payload.get('difficulty') or profile_state['difficulty'],
            'player_count': payload.get('player_count') or profile_state['player_count'],
            'mode': payload.get('mode') or profile_state['mode'],
        })
        return jsonify({'profile': copy.deepcopy(profile_state)})
    return jsonify({'profile': copy.deepcopy(profile_state)})


@app.route('/api/game/state')
def game_state():
    return jsonify(build_state_payload())


@app.route('/api/game/save', methods=['POST'])
def save_state_route():
    save_game_state(path=GAME_STATE_PATH)
    return jsonify({'saved': True, 'path': GAME_STATE_PATH})


@app.route('/api/game/load')
def load_state_route():
    restored = load_game_state(path=GAME_STATE_PATH)
    game.players = restored.players
    game.turn_order = restored.turn_order
    game.current = restored.current
    game.phase = restored.phase
    game.dice = restored.dice
    game.pending_dice = restored.pending_dice
    game.winner = restored.winner
    game.log = restored.log
    game.consecutive_doubles = restored.consecutive_doubles
    game.last_moved_token = restored.last_moved_token
    game.duckluck_active = restored.duckluck_active
    game.ready = restored.ready
    game.room_code = restored.room_code
    broadcast_state()
    return jsonify(build_state_payload())


if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5000, debug=False)
