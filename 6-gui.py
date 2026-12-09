"""Pygame interface."""
import math
import sys

import pygame

from compare import ROOT, measure, plot
from grid import GOAL, START, WALL, find, generate_map, load_map
from search import ALGORITHMS

W, H = 1536, 978          # the layout is drawn at this size, then scaled to the window
ROWS = COLS = 8           # size of generated maps
STEPS_PER_SECOND = 14     # animation speed
BOARD = pygame.Rect(556, 51, 724, 740)
DEFAULT_MAP = ROOT / "maps" / "0_design.txt"

BG, PANEL, DARK, EDGE = (14, 21, 39), (21, 29, 51), (12, 18, 34), (50, 62, 94)
EMPTY_C, WALL_C, VISITED = (229, 210, 193), (67, 69, 86), (155, 227, 253)
START_C, GOAL_C, PATH_C = (40, 165, 75), (252, 205, 50), (18, 104, 240)
WHITE, SOFT, GOLD = (255, 255, 255), (200, 212, 245), (255, 190, 50)
BLUE, GREEN, PURPLE = (24, 88, 220), (34, 170, 68), (112, 58, 190)
ORANGE, GREY, RED = (232, 122, 28), (44, 49, 72), (190, 60, 60)

ALGO_CARDS = {"BFS": ("(Breadth-First Search)", pygame.Rect(50, 262, 429, 80)),
              "DFS": ("(Depth-First Search)", pygame.Rect(50, 358, 429, 80))}
BUTTONS = {  # id: (label, rect, color, icon)
    "run": ("Run Search", pygame.Rect(64, 471, 400, 65), GREEN, "play"),
    "generate": ("Generate Map", pygame.Rect(64, 548, 400, 61), PURPLE, "refresh"),
    "reset": ("Reset", pygame.Rect(64, 620, 400, 54), ORANGE, "undo"),
    "compare": ("Compare", pygame.Rect(1326, 378, 186, 54), BLUE, "chart"),
    "pause": ("Pause", pygame.Rect(1253, 868, 122, 49), PURPLE, "pause"),
    "stop": ("Stop", pygame.Rect(1393, 868, 104, 49), GREY, "stop"),
}


def lighter(color, amount=25):
    return tuple(min(255, v + amount) for v in color)


class App:
    def __init__(self, map_file=None):
        if sys.platform == "win32":  # keep the window sharp with Windows display scaling
            import ctypes
            ctypes.windll.user32.SetProcessDPIAware()
        pygame.init()
        pygame.display.set_caption("Treasure Hunt - AI Project")
        desktop = pygame.display.Info()
        scale = min(1.0, desktop.current_w * 0.95 / W, desktop.current_h * 0.87 / H)
        self.window = pygame.display.set_mode((int(W * scale), int(H * scale)), pygame.RESIZABLE)
        self.canvas = pygame.Surface((W, H))
        self.clock = pygame.time.Clock()
        self.fonts, self.scaled = {}, {}
        self.images = {name: pygame.image.load(str(ROOT / "assets" / f"{name}.png"))
                       for name in ("logo", "player", "treasure")}
        self.algorithm = "BFS"
        self.set_map(load_map(map_file or DEFAULT_MAP))

    # ---------- actions ----------
    def set_map(self, grid):
        self.grid = grid
        self.start, self.goal = find(grid, START), find(grid, GOAL)
        rows, cols = len(grid), len(grid[0])
        self.cell = min((BOARD.w - 4) // cols, (BOARD.h - 4) // rows)
        self.origin = (BOARD.centerx - cols * self.cell // 2,
                       BOARD.centery - rows * self.cell // 2)
        self.reset()

    def reset(self):
        self.result, self.chart, self.stats = None, None, None
        self.progress, self.state = 0.0, "ready"  # ready/running/paused/stopped/done

    def run(self):
        self.reset()
        self.stats = next(r for r in measure(self.grid) if r["algorithm"] == self.algorithm)
        self.result = ALGORITHMS[self.algorithm](self.grid, self.start, self.goal)
        self.state = "running"

    def compare(self):
        self.reset()
        output = ROOT / "results" / "current_map.png"
        plot({"current map": measure(self.grid)}, output)
        image = pygame.image.load(str(output))
        k = min((BOARD.w - 20) / image.get_width(), (BOARD.h - 20) / image.get_height())
        self.chart = pygame.transform.smoothscale(
            image, (int(image.get_width() * k), int(image.get_height() * k)))

    def total_steps(self):
        return len(self.result.explored) + len(self.result.path) if self.result else 0

    def click(self, pos):
        """pos is in layout (canvas) coordinates."""
        for name, (_, rect) in ALGO_CARDS.items():
            if rect.collidepoint(pos):
                self.algorithm = name
                self.reset()
                return
        for key, (_, rect, _, _) in BUTTONS.items():
            if not rect.collidepoint(pos):
                continue
            if key == "run":
                self.run()
            elif key == "generate":
                self.set_map(generate_map(ROWS, COLS, wall_ratio=0.3))
            elif key == "reset":
                self.reset()
            elif key == "compare":
                self.compare()
            elif key == "pause" and self.state in ("running", "paused"):
                self.state = "paused" if self.state == "running" else "running"
            elif key == "stop" and self.state in ("running", "paused"):
                self.state = "stopped"
            return
        if self.chart and BOARD.collidepoint(pos):
            self.chart = None

    def update(self, seconds):
        if self.state != "running":
            return
        total = self.total_steps()
        # large maps are animated faster so that no search takes much longer than 8 s
        self.progress = min(total, self.progress + seconds * max(STEPS_PER_SECOND, total / 8))
        if self.progress >= total:
            self.state = "done"

    # ---------- drawing helpers ----------
    def text(self, value, pos, size=21, color=WHITE, bold=False, center=False):
        key = (size, bold)
        if key not in self.fonts:
            self.fonts[key] = pygame.font.SysFont("segoeui,arial,liberationsans", size, bold=bold)
        image = self.fonts[key].render(value, True, color)
        rect = image.get_rect()
        if center:
            rect.center = pos
        else:
            rect.midleft = pos
        self.canvas.blit(image, rect)

    def box(self, rect, color, border=None, radius=12, width=2):
        pygame.draw.rect(self.canvas, color, rect, border_radius=radius)
        if border:
            pygame.draw.rect(self.canvas, border, rect, width, border_radius=radius)

    def picture(self, name, rect):
        key = (name, rect.w, rect.h)
        if key not in self.scaled:
            self.scaled[key] = pygame.transform.smoothscale(self.images[name], (rect.w, rect.h))
        self.canvas.blit(self.scaled[key], rect)

    def icon(self, kind, x, y, color=WHITE):
        c = self.canvas
        if kind == "play":
            pygame.draw.polygon(c, color, [(x - 8, y - 12), (x + 13, y), (x - 8, y + 12)])
        elif kind in ("refresh", "undo"):
            box = pygame.Rect(x - 13, y - 13, 26, 26)
            gaps = [(0.6, 2.9), (3.75, 6.05)] if kind == "refresh" else [(-2.4, 2.4)]
            for a, b in gaps:
                pygame.draw.arc(c, color, box, a, b, 4)
            if kind == "refresh":
                pygame.draw.polygon(c, color, [(x + 5, y - 7), (x + 15, y - 4), (x + 14, y - 15)])
                pygame.draw.polygon(c, color, [(x - 5, y + 7), (x - 15, y + 4), (x - 14, y + 15)])
            else:
                pygame.draw.polygon(c, color, [(x - 15, y - 13), (x - 14, y - 1), (x - 3, y - 7)])
        elif kind == "pause":
            pygame.draw.rect(c, color, (x - 8, y - 10, 6, 20), border_radius=2)
            pygame.draw.rect(c, color, (x + 3, y - 10, 6, 20), border_radius=2)
        elif kind == "stop":
            pygame.draw.rect(c, color, (x - 8, y - 8, 17, 17), border_radius=3)
        elif kind == "chart":
            for i, h in enumerate((14, 24, 19)):
                pygame.draw.rect(c, color, (x - 13 + i * 10, y + 12 - h, 7, h), border_radius=2)
        elif kind == "tree":
            for a, b in [((x, y - 14), (x, y)), ((x - 18, y), (x + 18, y)),
                         ((x - 18, y), (x - 18, y + 12)), ((x, y), (x, y + 12)),
                         ((x + 18, y), (x + 18, y + 12))]:
                pygame.draw.line(c, color, a, b, 4)
            for point in [(x, y - 18), (x - 18, y + 16), (x, y + 16), (x + 18, y + 16)]:
                pygame.draw.circle(c, color, point, 8, 3)
        elif kind == "layers":
            for dy in (14, 3, -9):
                pygame.draw.polygon(c, color, [(x - 23, y + dy), (x, y + dy - 11),
                                               (x + 23, y + dy), (x, y + dy + 11)])
                pygame.draw.lines(c, GREY, False, [(x - 23, y + dy + 1), (x, y + dy + 12),
                                                   (x + 23, y + dy + 1)], 3)

    def button(self, key, mouse, enabled=True):
        label, rect, color, icon = BUTTONS[key]
        if key == "pause" and self.state == "paused":
            label, icon = "Resume", "play"
        if not enabled:
            color = GREY
        elif rect.collidepoint(mouse):
            color = lighter(color)
        self.box(rect, color, lighter(color, 40))
        size = 23 if rect.w > 300 else 19
        gap = 62 if rect.w > 300 else 42
        left = rect.centerx - (gap + len(label) * size // 2) // 2
        ink = WHITE if enabled else (130, 138, 165)
        self.icon(icon, left + 10, rect.centery, ink)
        self.text(label, (left + gap - 10, rect.centery), size, ink, bold=True)

    def dashed_line(self, a, b, width):
        length = math.dist(a, b)
        dash, gap = self.cell * 0.22, self.cell * 0.13
        at = 0.0
        while at < length:
            end = min(at + dash, length)
            p, q = [(a[0] + (b[0] - a[0]) * t / length, a[1] + (b[1] - a[1]) * t / length)
                    for t in (at, end)]
            pygame.draw.line(self.canvas, PATH_C, p, q, width)
            at += dash + gap

    def cell_rect(self, r, c):
        return pygame.Rect(self.origin[0] + c * self.cell, self.origin[1] + r * self.cell,
                           self.cell, self.cell)

    # ---------- screen sections ----------
    def draw_sidebar(self, mouse):
        self.picture("logo", pygame.Rect(30, 28, 168, 148))
        self.text("Treasure Hunt", (221, 72), 44, GOLD, bold=True)
        self.text("Find the Treasure with AI !", (224, 125), 23, SOFT, bold=True)

        self.box(pygame.Rect(29, 195, 471, 260), PANEL, EDGE)
        self.text("Algorithm Selection", (55, 229), 23, bold=True)
        for name, (subtitle, rect) in ALGO_CARDS.items():
            chosen = name == self.algorithm
            color = BLUE if chosen else GREY
            if rect.collidepoint(mouse):
                color = lighter(color, 15)
            self.box(rect, color, (55, 150, 255) if chosen else EDGE)
            self.icon("tree" if name == "BFS" else "layers", 134, rect.centery)
            self.text(name, (225, rect.y + 28), 23, bold=True)
            self.text(subtitle, (225, rect.y + 55), 19)

        for key in ("run", "generate", "reset"):
            self.button(key, mouse)

        self.box(pygame.Rect(29, 696, 471, 250), PANEL, EDGE)
        self.icon("chart", 66, 722, GOLD)
        self.text("Results", (97, 722), 23, bold=True)
        pygame.draw.line(self.canvas, EDGE, (50, 743), (480, 743), 2)
        done, searching = self.state == "done", self.result is not None
        values = [("Path Length:", self.result.path_length if done and self.result.found else "-"),
                  ("Expanded Nodes:", min(int(self.progress), len(self.result.explored))
                   if searching else "-"),
                  ("Execution Time:", f"{self.stats['time_ms']:.3f} ms" if done else "-"),
                  ("Max Frontier Size:", self.result.max_frontier if done else "-")]
        for i, (label, value) in enumerate(values):
            y = 763 + i * 28
            self.text(label, (52, y), 19, SOFT)
            self.text(str(value), (321, y), 19)

        if done and self.result.found:
            message, fill, edge = "Treasure Found!", (18, 62, 50), GREEN
        elif done:
            message, fill, edge = "No Path Found", (70, 28, 36), RED
        else:
            message, fill, edge = "Waiting for result", DARK, EDGE
        self.box(pygame.Rect(51, 874, 429, 56), fill, edge)
        self.text(message, (278, 902), 21, bold=True, center=True)
        if done and self.result.found:
            pygame.draw.circle(self.canvas, GREEN, (162, 902), 16)
            pygame.draw.lines(self.canvas, WHITE, False, [(154, 902), (160, 908), (171, 896)], 4)

    def draw_board(self):
        self.box(pygame.Rect(531, 29, 775, 784), DARK, EDGE, 16, 3)
        shown = int(self.progress)
        explored, path = set(), []
        if self.result:
            explored = set(self.result.explored[:shown])
            path = self.result.path[:max(0, shown - len(self.result.explored))]
        for r, row in enumerate(self.grid):
            for c, value in enumerate(row):
                rect = self.cell_rect(r, c)
                if (r, c) == self.start:
                    color = START_C
                elif (r, c) == self.goal:
                    color = GOAL_C
                elif value == WALL:
                    color = WALL_C
                else:
                    color = VISITED if (r, c) in explored else EMPTY_C
                tile = rect.inflate(-3, -3)
                self.box(tile, color, lighter(color, 18), max(3, self.cell // 14))

        points = [self.cell_rect(*p).center for p in path]
        for a, b in zip(points, points[1:]):
            self.dashed_line(a, b, max(3, self.cell // 11))

        for name, spot in (("player", self.start), ("treasure", self.goal)):
            self.picture(name, self.cell_rect(*spot).inflate(-6, -6))
        if self.chart:
            self.canvas.blit(self.chart, self.chart.get_rect(center=BOARD.center))
            self.text("Click the chart to close", (BOARD.centerx, 778), 19, center=True)

    def draw_legend(self, mouse):
        self.box(pygame.Rect(1326, 32, 186, 327), DARK, EDGE, 16)
        items = [("Start", START_C), ("Treasure", GOAL_C), ("Wall", WALL_C),
                 ("Empty", EMPTY_C), ("Visited", VISITED)]
        for i, (label, color) in enumerate(items):
            y = 76 + i * 48
            self.box(pygame.Rect(1346, y - 18, 36, 36), color, lighter(color), 5)
            self.text(label, (1404, y), 20)
        for x in (1346, 1368):
            pygame.draw.line(self.canvas, PATH_C, (x, 318), (x + 15, 318), 5)
        self.text("Path", (1404, 318), 20)
        self.button("compare", mouse)

    def draw_status(self, mouse):
        self.box(pygame.Rect(527, 845, 991, 98), PANEL, EDGE, 16)
        total = self.total_steps()
        fraction = self.progress / total if total else 0
        # spinner
        pygame.draw.circle(self.canvas, EDGE, (573, 893), 23, 6)
        angle = -self.progress * 0.6
        if self.result:
            sweep = 6.28 if self.state == "done" else 4.2
            pygame.draw.arc(self.canvas, (50, 140, 255), pygame.Rect(550, 870, 46, 46),
                            angle, angle + sweep, 6)
        label = {"ready": "Ready", "running": "Searching...", "paused": "Paused",
                 "stopped": "Stopped", "done": "Search complete"}[self.state]
        self.text(f"{label} ({self.algorithm})", (618, 877), 21)
        self.box(pygame.Rect(618, 900, 588, 18), EDGE, radius=9)
        if fraction:
            self.box(pygame.Rect(618, 900, max(18, int(588 * fraction)), 18),
                     (28, 122, 255), radius=9)
        active = self.state in ("running", "paused")
        self.button("pause", mouse, active)
        self.button("stop", mouse, active)

    def draw(self, mouse=(-1, -1)):
        self.canvas.fill(BG)
        self.draw_sidebar(mouse)
        self.draw_board()
        self.draw_legend(mouse)
        self.draw_status(mouse)

    # ---------- window ----------
    def viewport(self):
        """Scale and offset of the layout inside the (resizable) window."""
        width, height = self.window.get_size()
        k = min(width / W, height / H)
        return k, (width - W * k) / 2, (height - H * k) / 2

    def to_canvas(self, pos):
        k, x, y = self.viewport()
        return int((pos[0] - x) / k), int((pos[1] - y) / k)

    def loop(self):
        running = True
        while running:
            seconds = self.clock.tick(60) / 1000
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.click(self.to_canvas(event.pos))
            self.update(seconds)
            self.draw(self.to_canvas(pygame.mouse.get_pos()))
            k, x, y = self.viewport()
            self.window = pygame.display.get_surface()
            self.window.fill(BG)
            self.window.blit(pygame.transform.smoothscale(self.canvas, (int(W * k), int(H * k))),
                             (int(x), int(y)))
            pygame.display.flip()
        pygame.quit()
