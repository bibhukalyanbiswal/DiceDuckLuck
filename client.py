"""
DuckDiceLuck client.

Run this on each player's machine:

    python3 client.py <server_ip> [port] [your_name]

Example:
    python3 client.py 192.168.1.42 5555 Alice

Controls:
  - Click "ROLL" to roll the dice on your turn.
  - When it's time to move, click one of your highlighted tokens; if two
    dice are still available you'll be asked (via on-screen buttons) which
    die/combo to use for that token.
  - On a Duck Luck Strike (double six!) click a highlighted opponent token
    to send it home, or click "SKIP".
"""

import json
import socket
import sys
import threading
import time

import pygame

import common as c

pygame.font.init()
FONT = pygame.font.SysFont("arial", 18)
FONT_BIG = pygame.font.SysFont("arial", 26, bold=True)
FONT_SMALL = pygame.font.SysFont("arial", 14)

BG = (250, 247, 240)
TRACK_COLOR = (255, 255, 255)
TRACK_BORDER = (60, 60, 60)
PANEL_BG = (235, 232, 225)


class NetClient:
    def __init__(self, host, port, name):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.connect((host, port))
        self.name = name
        self.color = None
        self.state = None
        self.errors = []
        self.buf = b""
        self.lock = threading.Lock()
        threading.Thread(target=self._recv_loop, daemon=True).start()
        self.send({"action": "join", "name": name})

    def _recv_loop(self):
        while True:
            try:
                chunk = self.sock.recv(4096)
            except OSError:
                return
            if not chunk:
                return
            self.buf += chunk
            while b"\n" in self.buf:
                line, self.buf = self.buf.split(b"\n", 1)
                if not line.strip():
                    continue
                try:
                    msg = json.loads(line.decode("utf-8"))
                except json.JSONDecodeError:
                    continue
                with self.lock:
                    if msg.get("type") == "welcome":
                        self.color = msg["color"]
                    elif msg.get("type") == "state":
                        self.state = msg["state"]
                    elif msg.get("type") == "error":
                        self.errors.append(msg["message"])

    def send(self, obj):
        try:
            self.sock.sendall((json.dumps(obj) + "\n").encode("utf-8"))
        except OSError:
            pass

    def get_state(self):
        with self.lock:
            return self.state

    def pop_errors(self):
        with self.lock:
            errs, self.errors = self.errors, []
            return errs


def local_legal_moves(state, color):
    """Client-side re-derivation of legal moves purely for UI highlighting.
    (The server re-validates everything; this is just so the player can see
    what's clickable without a round trip.)"""
    if not state or state["phase"] != "await_move" or state["current"] != color:
        return []
    moves = []
    tokens = state["tokens"][color]
    pending = state["pending_dice"]

    def try_move(rel, value, die_id):
        if rel == 0:
            if die_id == "exit7" or value == 6:
                return 1
            return None
        new_rel = rel + value
        if new_rel > c.FINISH_POS:
            return None
        return new_rel

    for die in pending:
        if die["used"]:
            continue
        for idx, rel in enumerate(tokens):
            nr = try_move(rel, die["value"], die["id"])
            if nr is not None:
                moves.append({"token": idx, "die_id": die["id"], "new_rel": nr, "value": die["value"]})

    unused = [d for d in pending if not d["used"]]
    if len(unused) == 2:
        total = unused[0]["value"] + unused[1]["value"]
        for idx, rel in enumerate(tokens):
            nr = try_move(rel, total, "sum")
            if nr is not None:
                moves.append({"token": idx, "die_id": "sum", "new_rel": nr, "value": total})
    return moves


def draw_button(screen, rect, label, enabled=True, color=(70, 130, 180)):
    x, y, w, h = rect
    col = color if enabled else (170, 170, 170)
    pygame.draw.rect(screen, col, rect, border_radius=8)
    pygame.draw.rect(screen, (30, 30, 30), rect, width=2, border_radius=8)
    txt = FONT.render(label, True, (255, 255, 255))
    screen.blit(txt, (x + w // 2 - txt.get_width() // 2, y + h // 2 - txt.get_height() // 2))


def point_in_rect(pt, rect):
    x, y = pt
    rx, ry, rw, rh = rect
    return rx <= x <= rx + rw and ry <= y <= ry + rh


def token_screen_pos(color, rel):
    if rel == 0:
        return None  # drawn in yard separately, caller handles slot index
    return c.pixel_for_rel(color, rel)


def draw_board(screen, state, my_color):
    screen.fill(BG)

    # Track background + cells
    for (row, col) in c.MAIN_PATH_GRID:
        x = c.TRACK_ORIGIN + (col - 1) * c.CELL
        y = c.TRACK_ORIGIN + (row - 1) * c.CELL
        pygame.draw.rect(screen, TRACK_COLOR, (x, y, c.CELL, c.CELL))
        pygame.draw.rect(screen, TRACK_BORDER, (x, y, c.CELL, c.CELL), width=1)

    # Tint safe squares
    for idx in c.SAFE_INDICES:
        row, col = c.MAIN_PATH_GRID[idx]
        x = c.TRACK_ORIGIN + (col - 1) * c.CELL
        y = c.TRACK_ORIGIN + (row - 1) * c.CELL
        pygame.draw.rect(screen, (210, 235, 210), (x + 2, y + 2, c.CELL - 4, c.CELL - 4))

    # Tint each color's own start square with its color
    for color, off in c.START_OFFSET.items():
        row, col = c.MAIN_PATH_GRID[off]
        x = c.TRACK_ORIGIN + (col - 1) * c.CELL
        y = c.TRACK_ORIGIN + (row - 1) * c.CELL
        pygame.draw.rect(screen, c.COLOR_RGB[color], (x + 6, y + 6, c.CELL - 12, c.CELL - 12), border_radius=4)

    # Home stretches
    for color, pts in c.HOME_STRETCH_PX.items():
        for i, p in enumerate(pts):
            pygame.draw.circle(screen, c.COLOR_RGB[color], (int(p[0]), int(p[1])), 12)
            pygame.draw.circle(screen, (30, 30, 30), (int(p[0]), int(p[1])), 12, width=1)

    # Center hub
    pygame.draw.circle(screen, (40, 40, 40), c.CENTER_PX, 44, width=2)
    txt = FONT_SMALL.render("HOME", True, (40, 40, 40))
    screen.blit(txt, (c.CENTER_PX[0] - txt.get_width() // 2, c.CENTER_PX[1] - 6))

    # Yards
    for color, rect in c.YARD_RECTS.items():
        x, y, w, h = rect
        pygame.draw.rect(screen, c.COLOR_RGB[color], rect, border_radius=10)
        pygame.draw.rect(screen, (20, 20, 20), rect, width=2, border_radius=10)
        for (ox, oy) in c.YARD_SLOT_OFFSETS:
            pygame.draw.circle(screen, (255, 255, 255), (x + ox, y + oy), 14)


def draw_tokens(screen, state, hover_moves, my_color):
    highlighted_tokens = {(m["token"]) for m in hover_moves} if state["current"] == my_color else set()

    for color in c.COLORS:
        if color not in state["tokens"]:
            continue
        tokens = state["tokens"][color]
        base_slots_used = 0
        for idx, rel in enumerate(tokens):
            if rel == 0:
                x, y, w, h = c.YARD_RECTS[color]
                ox, oy = c.YARD_SLOT_OFFSETS[idx]
                pos = (x + ox, y + oy)
            else:
                pos = c.pixel_for_rel(color, rel)
            pos = (int(pos[0]), int(pos[1]))
            radius = 15
            pygame.draw.circle(screen, c.COLOR_RGB[color], pos, radius)
            border = (255, 215, 0) if (color == my_color and idx in highlighted_tokens) else (20, 20, 20)
            width = 3 if (color == my_color and idx in highlighted_tokens) else 2
            pygame.draw.circle(screen, border, pos, radius, width=width)
            lbl = FONT_SMALL.render(str(idx), True, (255, 255, 255))
            screen.blit(lbl, (pos[0] - lbl.get_width() // 2, pos[1] - lbl.get_height() // 2))


def draw_panel(screen, state, my_color, net, buttons):
    px = c.BOARD_PX
    pygame.draw.rect(screen, PANEL_BG, (px, 0, c.SIDE_PANEL_W, c.WINDOW_H))
    y = 20
    title = FONT_BIG.render("DuckDiceLuck", True, (30, 30, 30))
    screen.blit(title, (px + 20, y))
    y += 40

    if state is None:
        screen.blit(FONT.render("Connecting...", True, (0, 0, 0)), (px + 20, y))
        return

    if state["phase"] == "lobby":
        screen.blit(FONT.render("Lobby - waiting for players", True, (0, 0, 0)), (px + 20, y))
        y += 30
        for color, info in state["players"].items():
            tag = " (you)" if color == my_color else ""
            screen.blit(FONT.render(f"{color}: {info['name']}{tag}", True, c.COLOR_RGB[color]), (px + 20, y))
            y += 24
        y += 10
        if my_color == state["host"]:
            draw_button(screen, buttons["start"], "START GAME")
        else:
            screen.blit(FONT.render("Waiting for host to start...", True, (80, 80, 80)), (px + 20, y))
        return

    cur = state["current"]
    you_txt = "YOUR TURN" if cur == my_color else f"{state['players'].get(cur, {}).get('name', cur)}'s turn"
    col = c.COLOR_RGB.get(cur, (0, 0, 0))
    screen.blit(FONT_BIG.render(you_txt, True, col), (px + 20, y))
    y += 36

    for color in state["turn_order"]:
        info = state["players"].get(color, {})
        marker = " <-" if color == cur else ""
        finished = sum(1 for r in state["tokens"][color] if r == c.FINISH_POS)
        screen.blit(FONT.render(f"{color}: {info.get('name','?')} ({finished}/4 home){marker}", True, c.COLOR_RGB[color]), (px + 20, y))
        y += 22

    y += 10
    if state["dice"]:
        d1, d2 = state["dice"]
        screen.blit(FONT.render(f"Dice: {d1}  {d2}", True, (0, 0, 0)), (px + 20, y))
        y += 26

    if state["phase"] == "await_roll" and cur == my_color:
        draw_button(screen, buttons["roll"], "ROLL DICE")
    elif state["phase"] == "await_move" and cur == my_color:
        screen.blit(FONT.render("Click a highlighted token to move it.", True, (0, 0, 0)), (px + 20, y))
    elif state["phase"] == "await_duckluck" and cur == my_color:
        screen.blit(FONT.render("DUCK LUCK STRIKE! Click an", True, (200, 0, 0)), (px + 20, y))
        y += 20
        screen.blit(FONT.render("opponent token, or:", True, (200, 0, 0)), (px + 20, y))
        y += 24
        draw_button(screen, buttons["skip"], "SKIP")
    elif state["phase"] == "game_over":
        wcol = c.COLOR_RGB.get(state["winner"], (0, 0, 0))
        screen.blit(FONT_BIG.render(f"{state['winner']} WINS!", True, wcol), (px + 20, y))

    y = c.WINDOW_H - 220
    screen.blit(FONT.render("Log:", True, (0, 0, 0)), (px + 20, y))
    y += 20
    for line in state["log"][-8:]:
        screen.blit(FONT_SMALL.render(line[:44], True, (60, 60, 60)), (px + 20, y))
        y += 18


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 client.py <server_ip> [port] [your_name]")
        sys.exit(1)
    host = sys.argv[1]
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 5555
    name = sys.argv[3] if len(sys.argv) > 3 else "Player"

    net = NetClient(host, port, name)

    pygame.init()
    screen = pygame.display.set_mode((c.WINDOW_W, c.WINDOW_H))
    pygame.display.set_caption("DuckDiceLuck")
    clock = pygame.time.Clock()

    buttons = {
        "start": (c.BOARD_PX + 20, 260, 200, 44),
        "roll": (c.BOARD_PX + 20, 140, 200, 44),
        "skip": (c.BOARD_PX + 20, 220, 140, 40),
    }

    pending_token_choice = None  # token idx awaiting die-choice buttons
    running = True
    while running:
        state = net.get_state()
        for err in net.pop_errors():
            print("Server says:", err)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and state is not None:
                mx, my = event.pos
                phase = state["phase"]
                cur = state["current"]
                my_color = net.color

                if phase == "lobby" and my_color == state["host"]:
                    if point_in_rect((mx, my), buttons["start"]):
                        net.send({"action": "start"})

                elif phase == "await_roll" and cur == my_color:
                    if point_in_rect((mx, my), buttons["roll"]):
                        net.send({"action": "roll"})

                elif phase == "await_move" and cur == my_color:
                    moves = local_legal_moves(state, my_color)
                    # find which token was clicked (search own tokens' positions)
                    clicked_token = None
                    for idx, rel in enumerate(state["tokens"][my_color]):
                        if rel == 0:
                            x, y, w, h = c.YARD_RECTS[my_color]
                            ox, oy = c.YARD_SLOT_OFFSETS[idx]
                            pos = (x + ox, y + oy)
                        else:
                            pos = c.pixel_for_rel(my_color, rel)
                        if (pos[0] - mx) ** 2 + (pos[1] - my) ** 2 <= 18 ** 2:
                            clicked_token = idx
                            break
                    if clicked_token is not None:
                        options = [m for m in moves if m["token"] == clicked_token]
                        if len(options) == 1:
                            net.send({"action": "move", "token": clicked_token, "die_id": options[0]["die_id"]})
                        elif len(options) > 1:
                            # multiple die choices for this token: just prefer the larger/sum move
                            best = max(options, key=lambda m: m["value"])
                            net.send({"action": "move", "token": clicked_token, "die_id": best["die_id"]})

                elif phase == "await_duckluck" and cur == my_color:
                    if point_in_rect((mx, my), buttons["skip"]):
                        net.send({"action": "duckluck_skip"})
                    else:
                        for color in c.COLORS:
                            if color == my_color or color not in state["tokens"]:
                                continue
                            for idx, rel in enumerate(state["tokens"][color]):
                                if rel == 0:
                                    continue
                                pos = c.pixel_for_rel(color, rel)
                                if (pos[0] - mx) ** 2 + (pos[1] - my) ** 2 <= 18 ** 2:
                                    net.send({"action": "duckluck", "target_color": color, "target_token": idx})

        moves = local_legal_moves(state, net.color) if state else []
        draw_board(screen, state, net.color)
        if state:
            draw_tokens(screen, state, moves, net.color)
        draw_panel(screen, state, net.color, net, buttons)

        pygame.display.flip()
        clock.tick(30)

    pygame.quit()


if __name__ == "__main__":
    main()
