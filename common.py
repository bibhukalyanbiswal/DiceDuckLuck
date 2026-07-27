import math

WINDOW_W = 1280
WINDOW_H = 760
BOARD_PX = 0
SIDE_PANEL_W = 360
CELL = 54
TRACK_ORIGIN = 120
CENTER_PX = (520, 360)
COLORS = ["red", "blue", "green", "yellow"]
COLOR_RGB = {
    "red": (220, 60, 60),
    "blue": (70, 120, 220),
    "green": (70, 180, 90),
    "yellow": (220, 200, 60),
}

MAIN_PATH_GRID = [
    (4, 1), (4, 2), (4, 3), (4, 4), (4, 5), (4, 6), (4, 7), (4, 8), (4, 9), (4, 10),
    (3, 10), (2, 10), (1, 10), (1, 9), (1, 8), (1, 7), (1, 6), (1, 5), (1, 4), (1, 3),
    (1, 2), (1, 1), (2, 1), (3, 1), (4, 1),
]

SAFE_INDICES = {0, 3, 7, 10, 14, 17, 21, 24}
START_OFFSET = {"red": 0, "blue": 7, "green": 14, "yellow": 21}
HOME_STRETCH_PX = {
    "red": [(600, 320), (640, 320), (680, 320), (720, 320)],
    "blue": [(520, 240), (520, 200), (520, 160), (520, 120)],
    "green": [(440, 320), (400, 320), (360, 320), (320, 320)],
    "yellow": [(520, 400), (520, 440), (520, 480), (520, 520)],
}
YARD_RECTS = {
    "red": (40, 80, 120, 120),
    "blue": (40, 560, 120, 120),
    "green": (1040, 80, 120, 120),
    "yellow": (1040, 560, 120, 120),
}
YARD_SLOT_OFFSETS = [(20, 20), (60, 20), (20, 60), (60, 60)]

FINISH_POS = 24


def pixel_for_rel(color, rel):
    if rel <= 0:
        return None
    row, col = MAIN_PATH_GRID[rel - 1]
    x = TRACK_ORIGIN + (col - 1) * CELL
    y = TRACK_ORIGIN + (row - 1) * CELL
    return (x + CELL // 2, y + CELL // 2)
