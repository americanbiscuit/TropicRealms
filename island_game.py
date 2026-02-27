#!/usr/bin/env python3
"""
TropicRealms — A Civilization Founding Game
Install : pip install pygame
Run     : python island_game.py
"""
import pygame
import sys
import math
import random

pygame.init()

# ---------------------------------------------------------------------------
# Window / map constants
# ---------------------------------------------------------------------------
WIN_W, WIN_H   = 1200, 800
TILE           = 24
OCT_CUT        = 5
COLS, ROWS     = 80, 60
HUD_W          = 240
VIEW_COLS      = (WIN_W - HUD_W) // TILE    # 40 tiles
VIEW_ROWS      = WIN_H // TILE              # 33 tiles
VIEW_PX_W      = VIEW_COLS * TILE           # 960 px
VIEW_PX_H      = VIEW_ROWS * TILE           # 792 px
MAP_OX         = 0
MAP_OY         = (WIN_H - VIEW_PX_H) // 2  # 4 px margin
FPS            = 60

# ---------------------------------------------------------------------------
# Tile IDs
# ---------------------------------------------------------------------------
OCEAN, BEACH, FOREST, JUNGLE, MOUNTAIN = range(5)

TILE_CLR = {
    OCEAN:    (30,  80, 150),
    BEACH:    (210, 190, 130),
    JUNGLE:   (30,  110,  50),
    FOREST:   (50,  140,  70),
    MOUNTAIN: (140, 120, 100),
}
TILE_BDR = {k: tuple(max(0, c - 28) for c in v) for k, v in TILE_CLR.items()}
TERRAIN_NAME = {BEACH: 'Beach', FOREST: 'Forest',
                JUNGLE: 'Jungle', MOUNTAIN: 'Mountain', OCEAN: 'Ocean'}

# ---------------------------------------------------------------------------
# Village / citizen constants
# ---------------------------------------------------------------------------
TERRITORY_RADIUS  = 3
BASE_TILE_CAP     = 100     # citizens per plain tile
HOUSING_TILE_CAP  = 400     # citizens per housing-improved tile
STARTING_POP      = 10      # population when a village is founded
VILLAGE_INC_REQ   = 10      # food/turn needed to unlock new village

# Population dynamics (applied each End Turn)
CONSUMPTION_RATE  = 5       # 1 food consumed per N citizens
GROWTH_BASE_PCT   = 5       # % of pop grown when surplus (min 1 citizen)
MAX_GROWTH_TURN   = 30      # hard cap on citizens gained per village per turn
FAMINE_PCT        = 3       # % of pop lost per turn when food deficit (min 1)

# ---------------------------------------------------------------------------
# Tile improvements
# ---------------------------------------------------------------------------
IMP_FARM, IMP_ORCHARD, IMP_HOUSING = 'farm', 'orchard', 'housing'

IMP_NAMES = {IMP_FARM: 'Farm', IMP_ORCHARD: 'Orchard', IMP_HOUSING: 'Housing'}
IMP_COSTS = {IMP_FARM: 3,       IMP_ORCHARD: 2,         IMP_HOUSING: 5}
IMP_FOOD  = {IMP_FARM: 2,       IMP_ORCHARD: 1,         IMP_HOUSING: 0}
IMP_VALID = {
    IMP_FARM:    {JUNGLE, FOREST, BEACH},
    IMP_ORCHARD: {FOREST, JUNGLE},
    IMP_HOUSING: {BEACH, FOREST, JUNGLE, MOUNTAIN},
}
IMP_DESC  = {
    IMP_FARM:    '+2 food/turn',
    IMP_ORCHARD: '+1 food/turn (Forest/Jungle)',
    IMP_HOUSING: f'+{HOUSING_TILE_CAP - BASE_TILE_CAP} pop cap/tile',
}

VILLAGE_COLORS = [
    (220, 180,  55),   # amber
    ( 80, 140, 220),   # blue
    (200,  70,  70),   # red
    ( 70, 200, 100),   # green
    (180,  80, 200),   # purple
    (200, 130,  80),   # orange
]

# ---------------------------------------------------------------------------
# UI palette
# ---------------------------------------------------------------------------
GOLD      = (255, 210,  50)
WHITE     = (255, 255, 255)
LBLUE     = (160, 180, 220)
HUD_BG    = (22,  26,  45)
GAP_CLR   = (8,   8,  15)
FOG_FILL  = (22,  22,  30)
FOG_BDR   = (14,  14,  22)
BTN_BASE  = (45,  90,  60)
BTN_HOV   = (60,  120,  80)
BTN_TXT   = (210, 235, 210)
BTN_DIS   = (44,  48,  62)
BTN_DIS_T = (80,  85, 100)
RED_MSG   = (230, 100,  80)
CYAN      = (80,  200, 220)


# ---------------------------------------------------------------------------
# Island generation
# ---------------------------------------------------------------------------
def generate_island():
    random.seed()
    grid = [[OCEAN] * COLS for _ in range(ROWS)]
    cx, cy = COLS / 2.0, ROWS / 2.0
    rx, ry = COLS * 0.37, ROWS * 0.41
    rng = [[random.uniform(-0.18, 0.18) for _ in range(COLS)]
           for _ in range(ROWS)]
    for r in range(ROWS):
        for c in range(COLS):
            dx   = (c - cx) / rx
            dy   = (r - cy) / ry
            dist = math.sqrt(dx * dx + dy * dy) + rng[r][c]
            if   dist < 0.28:  grid[r][c] = MOUNTAIN
            elif dist < 0.52:  grid[r][c] = JUNGLE if random.random() < 0.65 else FOREST
            elif dist < 0.72:  grid[r][c] = FOREST if random.random() < 0.60 else JUNGLE
            elif dist < 0.88:  grid[r][c] = BEACH
    return grid


# ---------------------------------------------------------------------------
# Village / territory helpers
# ---------------------------------------------------------------------------
def compute_territories(villages, grid):
    """Assign each non-ocean tile within range to its nearest village."""
    for v in villages:
        v['territory'] = set()
    r2 = TERRITORY_RADIUS * TERRITORY_RADIUS
    for v in villages:
        vc, vr = v['pos']
        for dr in range(-TERRITORY_RADIUS, TERRITORY_RADIUS + 1):
            for dc in range(-TERRITORY_RADIUS, TERRITORY_RADIUS + 1):
                if dc * dc + dr * dr > r2:
                    continue
                nc, nr = vc + dc, vr + dr
                if not (0 <= nc < COLS and 0 <= nr < ROWS):
                    continue
                if grid[nr][nc] == OCEAN:
                    continue
                my_d2 = dc * dc + dr * dr
                # Assign to this village only if no other village is closer
                if all(my_d2 <= (nc - ov['pos'][0]) ** 2 + (nr - ov['pos'][1]) ** 2
                       for ov in villages):
                    v['territory'].add((nc, nr))


def village_capacity(v, improvements):
    """Total citizen capacity of a village's territory."""
    cap = 0
    for tile in v['territory']:
        cap += HOUSING_TILE_CAP if improvements.get(tile) == IMP_HOUSING else BASE_TILE_CAP
    return cap


def village_at_tile(villages, c, r):
    """Return the village that owns tile (c, r), or None."""
    for v in villages:
        if (c, r) in v['territory']:
            return v
    return None


# ---------------------------------------------------------------------------
# Utility helpers
# ---------------------------------------------------------------------------
def reveal_radius(fog, c, r, radius=3):
    for dr in range(-radius, radius + 1):
        for dc in range(-radius, radius + 1):
            if dc * dc + dr * dr <= radius * radius:
                nc, nr = c + dc, r + dr
                if 0 <= nc < COLS and 0 <= nr < ROWS:
                    fog[nr][nc] = False


def calc_income(grid, fog, improvements):
    """Per-turn income from revealed tiles + improvements.
    Base rates halved (jungle=0.5/tile, mountain=0.5/tile) for difficulty."""
    jc = mc = imp_food = 0
    for r in range(ROWS):
        for c in range(COLS):
            if not fog[r][c]:
                t = grid[r][c]
                if   t == JUNGLE:   jc += 1
                elif t == MOUNTAIN: mc += 1
                imp = improvements.get((c, r))
                if imp and imp != IMP_HOUSING:
                    imp_food += IMP_FOOD[imp]
    return jc // 2 + imp_food, mc // 2


def camera_for(col, row):
    cx = max(0, min(COLS - VIEW_COLS, col - VIEW_COLS // 2))
    cy = max(0, min(ROWS - VIEW_ROWS, row - VIEW_ROWS // 2))
    return cx, cy


# ---------------------------------------------------------------------------
# Octagon tile rendering
# ---------------------------------------------------------------------------
def oct_pts(sx, sy):
    c, t = OCT_CUT, TILE
    return [
        (sx + c,     sy),        (sx + t - c, sy),
        (sx + t,     sy + c),    (sx + t,     sy + t - c),
        (sx + t - c, sy + t),    (sx + c,     sy + t),
        (sx,         sy + t - c),(sx,         sy + c),
    ]


def draw_tile(surf, sx, sy, fill, border):
    pts = oct_pts(sx, sy)
    pygame.draw.polygon(surf, fill,   pts)
    pygame.draw.polygon(surf, border, pts, 1)


# ---------------------------------------------------------------------------
# Sprite / improvement drawing
# ---------------------------------------------------------------------------
def draw_improvement(surf, x, y, imp_type):
    """Small overlay drawn on top of a revealed tile."""
    if imp_type == IMP_FARM:
        # Crop rows
        for yi in range(y + 5, y + TILE - 3, 5):
            pygame.draw.line(surf, (110, 170, 55), (x + 3, yi), (x + TILE - 3, yi), 1)
        pygame.draw.line(surf, (150, 100, 40), (x + TILE//2, y+3), (x + TILE//2, y+TILE-3), 1)
    elif imp_type == IMP_ORCHARD:
        # Four small tree dots
        for tx, ty in [(5, 5), (15, 5), (5, 14), (15, 14)]:
            pygame.draw.circle(surf, (35, 130, 55), (x + tx, y + ty), 3)
            pygame.draw.circle(surf, (60, 85, 28),  (x + tx, y + ty + 3), 2)
    elif imp_type == IMP_HOUSING:
        # Tiny house symbol
        hw, hx, hy = 10, x + 7, y + 7
        pygame.draw.rect(surf, (185, 185, 200), pygame.Rect(hx, hy + 5, hw, 9))
        pygame.draw.polygon(surf, (165, 62, 62),
                            [(hx + hw//2, hy), (hx, hy + 5), (hx + hw, hy + 5)])
        pygame.draw.rect(surf, (90, 50, 20), pygame.Rect(hx + 3, hy + 9, 4, 5))


def draw_dock(surf, x, y):
    plank_y = y + TILE // 2 - 2
    pygame.draw.rect(surf, (110, 72, 38), pygame.Rect(x + 2, plank_y, TILE - 4, 9))
    for xi in range(x + 3, x + TILE - 2, 4):
        pygame.draw.line(surf, (82, 54, 26), (xi, plank_y), (xi, plank_y + 9), 1)
    for xi in [x + 5, x + TILE // 2, x + TILE - 5]:
        pygame.draw.line(surf, (88, 58, 28), (xi, plank_y + 9), (xi, y + TILE - 2), 2)
    pygame.draw.line(surf, (190, 155, 100), (x + 2, plank_y), (x + TILE - 2, plank_y), 1)


def draw_village(surf, x, y):
    s = TILE
    pygame.draw.rect(surf, (200, 200, 210),
                     pygame.Rect(x + 4, y + s // 2 + 2, s - 8, s // 2 - 3))
    pygame.draw.polygon(surf, (180, 70, 70),
                        [(x + s // 2, y + 3),
                         (x + 2,      y + s // 2 + 3),
                         (x + s - 2,  y + s // 2 + 3)])
    pygame.draw.rect(surf, (90, 50, 20),
                     pygame.Rect(x + s // 2 - 3, y + s - 9, 6, 7))


def draw_explorer(surf, x, y):
    TEAL, INK = (60, 230, 210), (10, 40, 40)
    cx = x + 12
    pygame.draw.circle(surf, INK,  (cx, y + 7), 5)
    pygame.draw.circle(surf, TEAL, (cx, y + 7), 4)
    pygame.draw.line(surf, INK,  (cx, y + 11), (cx, y + 17), 4)
    pygame.draw.line(surf, TEAL, (cx, y + 11), (cx, y + 17), 2)
    pygame.draw.line(surf, INK,  (cx - 5, y + 13), (cx + 5, y + 13), 4)
    pygame.draw.line(surf, TEAL, (cx - 5, y + 13), (cx + 5, y + 13), 2)
    pygame.draw.line(surf, INK,  (cx, y + 17), (cx - 4, y + 22), 4)
    pygame.draw.line(surf, INK,  (cx, y + 17), (cx + 4, y + 22), 4)
    pygame.draw.line(surf, TEAL, (cx, y + 17), (cx - 4, y + 22), 2)
    pygame.draw.line(surf, TEAL, (cx, y + 17), (cx + 4, y + 22), 2)


def draw_boat(surf, x, y):
    s, cx = TILE, x + TILE // 2
    pygame.draw.polygon(surf, (165, 105, 52),
                        [(x + 2,     y + 15), (x + s - 2, y + 15),
                         (x + s - 5, y + 21), (x + 5,     y + 21)])
    pygame.draw.polygon(surf, (120, 78, 32),
                        [(x + 2,     y + 15), (x + s - 2, y + 15),
                         (x + s - 5, y + 21), (x + 5,     y + 21)], 1)
    pygame.draw.line(surf, (115, 76, 38), (cx, y + 4), (cx, y + 16), 2)
    pygame.draw.polygon(surf, (235, 235, 225),
                        [(cx, y + 4), (cx + 8, y + 13), (cx, y + 13)])
    pygame.draw.polygon(surf, (210, 210, 200),
                        [(cx, y + 4), (cx, y + 13), (cx - 5, y + 13)])


def hline(surf, y, col=(70, 70, 100)):
    pygame.draw.line(surf, col, (VIEW_PX_W + 10, y), (VIEW_PX_W + HUD_W - 10, y))


def draw_text(surf, font, text, x, y, col=LBLUE):
    surf.blit(font.render(text, True, col), (x, y))


# ---------------------------------------------------------------------------
# Startup screen
# ---------------------------------------------------------------------------
def startup_screen(screen, clock):
    f_title = pygame.font.SysFont("Verdana", 50, bold=True)
    f_sub   = pygame.font.SysFont("Verdana", 22)
    f_med   = pygame.font.SysFont("Verdana", 21)
    f_sm    = pygame.font.SysFont("Verdana", 16)
    fields  = ["", ""]
    prompts = ["Enter your Leader Name:", "Enter your Civilization Name:"]
    idx     = 0

    while idx < 2:
        clock.tick(FPS)
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_RETURN:
                    if fields[idx].strip(): idx += 1
                elif ev.key == pygame.K_BACKSPACE:
                    fields[idx] = fields[idx][:-1]
                elif ev.unicode and len(fields[idx]) < 28:
                    fields[idx] += ev.unicode
        if idx >= 2:
            break

        screen.fill((12, 16, 30))
        ts = f_title.render("TropicRealms", True, GOLD)
        screen.blit(ts, (WIN_W // 2 - ts.get_width() // 2, 90))
        ss = f_sub.render("A Civilization Founding Adventure", True, (160, 170, 210))
        screen.blit(ss, (WIN_W // 2 - ss.get_width() // 2, 160))
        pygame.draw.line(screen, GOLD, (250, 205), (950, 205), 1)
        for i, p in enumerate(prompts):
            if   i < idx:  col, mark = (100, 210, 130), "[done]"
            elif i == idx: col, mark = WHITE,           "  >"
            else:          col, mark = (70, 80, 105),   "   -"
            screen.blit(f_sm.render(f"{mark}  Step {i+1}: {p}", True, col),
                        (WIN_W // 2 - 210, 248 + i * 34))
        ps = f_med.render(prompts[idx], True, WHITE)
        screen.blit(ps, (WIN_W // 2 - ps.get_width() // 2, 358))
        box = pygame.Rect(WIN_W // 2 - 220, 394, 440, 48)
        pygame.draw.rect(screen, (28, 34, 58), box, border_radius=6)
        pygame.draw.rect(screen, GOLD,         box, 2, border_radius=6)
        blink = "|" if pygame.time.get_ticks() % 900 < 450 else ""
        screen.blit(f_med.render(fields[min(idx, 1)] + blink, True, WHITE),
                    (box.x + 12, box.y + 10))
        if idx == 1 and fields[0]:
            prev = f_sm.render(f'Leader confirmed: {fields[0]}', True, (120, 210, 140))
            screen.blit(prev, (WIN_W // 2 - prev.get_width() // 2, 456))
        screen.blit(f_sm.render("Press Enter to confirm", True, (100, 110, 140)),
                    (WIN_W // 2 - 90, 498))
        pygame.display.flip()

    return fields[0].strip(), fields[1].strip()


# ---------------------------------------------------------------------------
# Main game loop
# ---------------------------------------------------------------------------
def main():
    screen = pygame.display.set_mode((WIN_W, WIN_H))
    pygame.display.set_caption("TropicRealms")
    clock  = pygame.time.Clock()

    leader, civ = startup_screen(screen, clock)

    grid = generate_island()
    fog  = [[True] * COLS for _ in range(ROWS)]

    # Core state
    villages     = []          # list of dicts: pos, pop, territory, color
    improvements = {}          # (col,row) -> IMP_FARM / IMP_ORCHARD / IMP_HOUSING
    docks        = set()       # (col,row) of built dock tiles
    founded      = False
    explorer     = None        # (col, row)
    in_boat      = False
    turn         = 1
    food         = 0
    prod         = 0
    food_rate    = 0
    prod_rate    = 0
    msg          = ""
    msg_timer    = 0
    msg_col      = GOLD
    cam_x, cam_y = camera_for(COLS // 2, ROWS // 2)

    # Fonts
    fn_sm  = pygame.font.SysFont("Verdana", 13)
    fn_med = pygame.font.SysFont("Verdana", 16, bold=True)
    fn_lg  = pygame.font.SysFont("Verdana", 20, bold=True)
    fn_msg = pygame.font.SysFont("Verdana", 18, bold=True)

    hud_rect  = pygame.Rect(VIEW_PX_W, 0, HUD_W, WIN_H)
    btn_end   = pygame.Rect(VIEW_PX_W + 14, WIN_H - 110, HUD_W - 28, 40)
    btn_found = pygame.Rect(VIEW_PX_W + 14, WIN_H -  58, HUD_W - 28, 40)
    hud_x     = VIEW_PX_W + 12
    hud_xr    = VIEW_PX_W + HUD_W - 12

    # 8-directional movement map
    DIR_KEYS = {
        pygame.K_w:    ( 0, -1), pygame.K_UP:    ( 0, -1),
        pygame.K_s:    ( 0,  1), pygame.K_DOWN:  ( 0,  1),
        pygame.K_a:    (-1,  0), pygame.K_LEFT:  (-1,  0),
        pygame.K_d:    ( 1,  0), pygame.K_RIGHT: ( 1,  0),
        pygame.K_q:    (-1, -1),  # NW
        pygame.K_e:    ( 1, -1),  # NE
        pygame.K_z:    (-1,  1),  # SW
        pygame.K_c:    ( 1,  1),  # SE
        pygame.K_KP7:  (-1, -1), pygame.K_KP9:  ( 1, -1),
        pygame.K_KP1:  (-1,  1), pygame.K_KP3:  ( 1,  1),
        pygame.K_KP8:  ( 0, -1), pygame.K_KP2:  ( 0,  1),
        pygame.K_KP4:  (-1,  0), pygame.K_KP6:  ( 1,  0),
    }
    BUILD_KEYS = {
        pygame.K_1: IMP_FARM,
        pygame.K_2: IMP_ORCHARD,
        pygame.K_3: IMP_HOUSING,
    }

    # ── Closures ──────────────────────────────────────────────────────────
    def post_msg(text, col=GOLD, duration=3000):
        nonlocal msg, msg_col, msg_timer
        msg, msg_col, msg_timer = text, col, duration

    def refresh_income():
        nonlocal food_rate, prod_rate
        food_rate, prod_rate = calc_income(grid, fog, improvements)

    def can_move_to(nc, nr):
        t       = grid[nr][nc]
        is_dock = (nc, nr) in docks
        return (t == OCEAN or is_dock) if in_boat else (t != OCEAN or is_dock)

    def move_explorer(nc, nr):
        nonlocal explorer, in_boat, cam_x, cam_y
        explorer = (nc, nr)
        reveal_radius(fog, nc, nr, 1 if in_boat else 2)
        refresh_income()
        cam_x, cam_y = camera_for(nc, nr)
        if (nc, nr) in docks and not in_boat:
            in_boat = True
        elif grid[nr][nc] != OCEAN and (nc, nr) not in docks and in_boat:
            in_boat = False

    def build_dock_at(dc_col, dc_row):
        if (dc_col, dc_row) in docks:
            post_msg("A dock is already there!", RED_MSG)
        elif grid[dc_row][dc_col] != OCEAN:
            post_msg("Docks can only be built on ocean!", RED_MSG)
        else:
            docks.add((dc_col, dc_row))
            reveal_radius(fog, dc_col, dc_row, 1)
            refresh_income()
            post_msg("Dock built! Step onto it to board your boat.")

    def try_found_village(ec, er):
        nonlocal villages, food_rate, prod_rate
        if grid[er][ec] == OCEAN:
            post_msg("Can't found a village on ocean!", RED_MSG)
        elif any(v['pos'] == (ec, er) for v in villages):
            post_msg("A village already stands here!", RED_MSG)
        elif food_rate < VILLAGE_INC_REQ:
            post_msg(f"Need {VILLAGE_INC_REQ - food_rate} more food/turn!", RED_MSG)
        else:
            color = VILLAGE_COLORS[len(villages) % len(VILLAGE_COLORS)]
            villages.append({'pos': (ec, er), 'pop': STARTING_POP,
                             'territory': set(), 'color': color})
            compute_territories(villages, grid)
            reveal_radius(fog, ec, er, 3)
            refresh_income()
            post_msg("New village founded!", GOLD, 3500)

    def try_build_improvement(ec, er, imp_type):
        nonlocal prod
        v = village_at_tile(villages, ec, er)
        if v is None:
            post_msg("Must be on village territory to build!", RED_MSG)
        elif grid[er][ec] == OCEAN:
            post_msg("Can't build on ocean!", RED_MSG)
        elif grid[er][ec] not in IMP_VALID[imp_type]:
            post_msg(f"{IMP_NAMES[imp_type]}: wrong terrain type!", RED_MSG)
        elif (ec, er) in improvements:
            post_msg(f"Already improved: {IMP_NAMES[improvements[(ec, er)]]}", RED_MSG)
        elif prod < IMP_COSTS[imp_type]:
            post_msg(f"Need {IMP_COSTS[imp_type]} production (have {prod})!", RED_MSG)
        else:
            improvements[(ec, er)] = imp_type
            prod -= IMP_COSTS[imp_type]
            refresh_income()
            post_msg(f"{IMP_NAMES[imp_type]} built! (-{IMP_COSTS[imp_type]} prod)")

    def do_end_turn():
        nonlocal turn, food, prod
        turn += 1
        food += food_rate
        prod += prod_rate

        # Population dynamics
        total_pop   = sum(v['pop'] for v in villages)
        consumption = total_pop // CONSUMPTION_RATE
        food        = max(0, food - consumption)
        net         = food_rate - consumption

        for v in villages:
            cap = village_capacity(v, improvements)
            if net > 0 and v['pop'] < cap:
                growth = min(
                    max(1, int(v['pop'] * GROWTH_BASE_PCT / 100)) + net,
                    MAX_GROWTH_TURN,
                    cap - v['pop']
                )
                v['pop'] += growth
            elif net < 0 and v['pop'] > 0:
                shrink = max(1, int(v['pop'] * FAMINE_PCT / 100))
                v['pop'] = max(0, v['pop'] - shrink)
                if not msg:
                    post_msg("FAMINE! Population declining!", RED_MSG, 3500)

    # ── Game loop ─────────────────────────────────────────────────────────
    running = True
    while running:
        dt = clock.tick(FPS)
        mx, my = pygame.mouse.get_pos()
        tc      = cam_x + (mx - MAP_OX) // TILE
        tr      = cam_y + (my - MAP_OY) // TILE
        on_map  = (0 <= tc < COLS and 0 <= tr < ROWS
                   and mx < VIEW_PX_W and MAP_OY <= my < MAP_OY + VIEW_PX_H)

        can_found = (
            founded and explorer is not None and not in_boat
            and grid[explorer[1]][explorer[0]] != OCEAN
            and not any(v['pos'] == explorer for v in villages)
            and food_rate >= VILLAGE_INC_REQ
        )

        # Who does the founder stand on?
        founder_village = None
        if explorer and not in_boat and founded:
            founder_village = village_at_tile(villages, *explorer)

        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                running = False

            elif ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_f and can_found:
                    try_found_village(*explorer)

                elif ev.key == pygame.K_b and founded and explorer and not in_boat:
                    ec, er = explorer
                    built  = False
                    for ddc, ddr in [(0,-1),(0,1),(-1,0),(1,0),
                                     (-1,-1),(1,-1),(-1,1),(1,1)]:
                        nc2, nr2 = ec + ddc, er + ddr
                        if (0 <= nc2 < COLS and 0 <= nr2 < ROWS
                                and grid[nr2][nc2] == OCEAN
                                and (nc2, nr2) not in docks):
                            build_dock_at(nc2, nr2)
                            built = True
                            break
                    if not built:
                        post_msg("No adjacent ocean tile for a dock!", RED_MSG)

                elif ev.key in BUILD_KEYS and founded and explorer and not in_boat:
                    try_build_improvement(*explorer, BUILD_KEYS[ev.key])

                elif ev.key in DIR_KEYS and founded and explorer:
                    dc, dr = DIR_KEYS[ev.key]
                    nc = max(0, min(COLS - 1, explorer[0] + dc))
                    nr = max(0, min(ROWS - 1, explorer[1] + dr))
                    if can_move_to(nc, nr):
                        move_explorer(nc, nr)

            elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                if btn_end.collidepoint(mx, my) and founded:
                    do_end_turn()
                elif btn_found.collidepoint(mx, my) and can_found:
                    try_found_village(*explorer)
                elif on_map and not founded:
                    if grid[tr][tc] != OCEAN:
                        color = VILLAGE_COLORS[0]
                        villages.append({'pos': (tc, tr), 'pop': STARTING_POP,
                                         'territory': set(), 'color': color})
                        compute_territories(villages, grid)
                        founded = True
                        reveal_radius(fog, tc, tr, 3)
                        refresh_income()
                        post_msg(f"Village of {civ} founded!", GOLD, 3500)
                        move_explorer(tc, tr)
                elif on_map and founded and explorer:
                    ec, er = explorer
                    t_ocean   = grid[tr][tc] == OCEAN
                    t_dock    = (tc, tr) in docks
                    adjacent  = (abs(tc - ec) <= 1 and abs(tr - er) <= 1
                                 and (tc, tr) != (ec, er))
                    if not in_boat and t_ocean and not t_dock and adjacent:
                        build_dock_at(tc, tr)
                    elif can_move_to(tc, tr):
                        move_explorer(tc, tr)

        if msg_timer > 0:
            msg_timer = max(0, msg_timer - dt)
            if msg_timer == 0:
                msg = ""

        # ── Drawing ───────────────────────────────────────────────────────
        screen.fill(GAP_CLR)

        # 1. Tile grid
        for vr in range(VIEW_ROWS + 1):
            for vc in range(VIEW_COLS + 1):
                wc, wr = cam_x + vc, cam_y + vr
                if not (0 <= wc < COLS and 0 <= wr < ROWS):
                    continue
                sx = MAP_OX + vc * TILE
                sy = MAP_OY + vr * TILE
                if fog[wr][wc]:
                    draw_tile(screen, sx, sy, FOG_FILL, FOG_BDR)
                else:
                    t = grid[wr][wc]
                    draw_tile(screen, sx, sy, TILE_CLR[t], TILE_BDR[t])

        # 2. Territory borders + improvements
        for vi, v in enumerate(villages):
            tcol = v['color']
            for tc2, tr2 in v['territory']:
                if not (cam_x <= tc2 <= cam_x + VIEW_COLS
                        and cam_y <= tr2 <= cam_y + VIEW_ROWS):
                    continue
                if fog[tr2][tc2]:
                    continue
                sx = MAP_OX + (tc2 - cam_x) * TILE
                sy = MAP_OY + (tr2 - cam_y) * TILE
                # Subtle 2px territory border
                pygame.draw.polygon(screen, tcol, oct_pts(sx, sy), 2)
                # Draw improvement on top of tile
                imp = improvements.get((tc2, tr2))
                if imp:
                    draw_improvement(screen, sx, sy, imp)

        # 3. Docks
        for dc2, dr2 in docks:
            if (cam_x <= dc2 <= cam_x + VIEW_COLS
                    and cam_y <= dr2 <= cam_y + VIEW_ROWS
                    and not fog[dr2][dc2]):
                draw_dock(screen,
                          MAP_OX + (dc2 - cam_x) * TILE,
                          MAP_OY + (dr2 - cam_y) * TILE)

        # 4. Village icons
        for v in villages:
            vc2, vr2 = v['pos']
            if (cam_x <= vc2 <= cam_x + VIEW_COLS
                    and cam_y <= vr2 <= cam_y + VIEW_ROWS):
                draw_village(screen,
                             MAP_OX + (vc2 - cam_x) * TILE,
                             MAP_OY + (vr2 - cam_y) * TILE)

        # 5. Hover highlight
        if founded and on_map and explorer:
            ec, er   = explorer
            sx       = MAP_OX + (tc - cam_x) * TILE
            sy       = MAP_OY + (tr - cam_y) * TILE
            adjacent = (abs(tc - ec) <= 1 and abs(tr - er) <= 1
                        and (tc, tr) != (ec, er))
            t_dock   = (tc, tr) in docks
            if not in_boat and grid[tr][tc] == OCEAN and not t_dock and adjacent:
                pygame.draw.polygon(screen, (140, 190, 255), oct_pts(sx, sy), 2)
            elif can_move_to(tc, tr):
                pygame.draw.polygon(screen, (255, 255, 180), oct_pts(sx, sy), 2)

        # 6. Explorer / Boat
        if explorer:
            ec, er = explorer
            if (cam_x <= ec <= cam_x + VIEW_COLS
                    and cam_y <= er <= cam_y + VIEW_ROWS):
                sx = MAP_OX + (ec - cam_x) * TILE
                sy = MAP_OY + (er - cam_y) * TILE
                (draw_boat if in_boat else draw_explorer)(screen, sx, sy)

        # Top banner
        if not founded:
            hs = fn_msg.render("Click any land tile to found your village!",
                               True, (240, 220, 80))
            screen.blit(hs, (VIEW_PX_W // 2 - hs.get_width() // 2, MAP_OY + 8))
        elif msg:
            ms = fn_msg.render(msg, True, msg_col)
            screen.blit(ms, (VIEW_PX_W // 2 - ms.get_width() // 2, MAP_OY + 8))

        # ── HUD ───────────────────────────────────────────────────────────
        pygame.draw.rect(screen, HUD_BG, hud_rect)
        pygame.draw.line(screen, GOLD, (VIEW_PX_W, 0), (VIEW_PX_W, WIN_H), 2)

        y = 12
        ts = fn_lg.render("TropicRealms", True, GOLD)
        screen.blit(ts, (VIEW_PX_W + HUD_W // 2 - ts.get_width() // 2, y)); y += 26

        hline(screen, y); y += 8
        # Leader + Civ compact
        draw_text(screen, fn_sm, leader, hud_x, y, WHITE)
        civ_s = fn_sm.render(civ, True, (180, 160, 220))
        screen.blit(civ_s, (hud_xr - civ_s.get_width(), y)); y += 18

        hline(screen, y); y += 8
        # Turn + Mode
        draw_text(screen, fn_sm, f"TURN {turn}", hud_x, y, GOLD)
        if founded:
            mc2    = CYAN if in_boat else (140, 215, 140)
            mode_s = fn_sm.render("AT SEA" if in_boat else "LAND", True, mc2)
            screen.blit(mode_s, (hud_xr - mode_s.get_width(), y))
        y += 18

        hline(screen, y); y += 8
        draw_text(screen, fn_sm, "RESOURCES", hud_x, y); y += 14

        # Food row
        fc = (90, 200, 110)
        draw_text(screen, fn_sm, f"Food  {food}", hud_x, y, fc)
        fi_s = fn_sm.render(f"+{food_rate}/turn", True, (60, 150, 80))
        screen.blit(fi_s, (hud_xr - fi_s.get_width(), y)); y += 15

        # Production row
        pc = (210, 170, 90)
        draw_text(screen, fn_sm, f"Prod  {prod}", hud_x, y, pc)
        pi_s = fn_sm.render(f"+{prod_rate}/turn", True, (155, 120, 55))
        screen.blit(pi_s, (hud_xr - pi_s.get_width(), y)); y += 15

        # Consumption row
        total_pop   = sum(v['pop'] for v in villages)
        consumption = total_pop // CONSUMPTION_RATE if villages else 0
        c_col = (220, 90, 80) if consumption > food_rate else (140, 145, 160)
        draw_text(screen, fn_sm, f"Consume  -{consumption}/turn", hud_x, y, c_col); y += 18

        hline(screen, y); y += 8
        # Population overview
        draw_text(screen, fn_sm, "PEOPLE", hud_x, y); y += 14
        total_cap = sum(village_capacity(v, improvements) for v in villages)
        draw_text(screen, fn_sm, f"Total: {total_pop}", hud_x, y, WHITE)
        cap_s = fn_sm.render(f"Cap: {total_cap}", True, (160, 160, 180))
        screen.blit(cap_s, (hud_xr - cap_s.get_width(), y)); y += 15

        # Per-village rows (up to 4)
        for vi, v in enumerate(villages[:4]):
            vcap  = village_capacity(v, improvements)
            pct   = int(v['pop'] / vcap * 100) if vcap > 0 else 0
            vcol  = v['color']
            pop_s = fn_sm.render(f"V{vi+1}: {v['pop']}/{vcap}  {pct}%", True, vcol)
            screen.blit(pop_s, (hud_x, y)); y += 13
        if len(villages) > 4:
            draw_text(screen, fn_sm, f"+ {len(villages)-4} more…", hud_x, y, (90,95,115))
            y += 13

        hline(screen, y); y += 8
        # Villages + Docks count
        draw_text(screen, fn_sm, f"Villages: {len(villages)}", hud_x, y, (180, 160, 230))
        dk_s = fn_sm.render(f"Docks: {len(docks)}", True, (100, 160, 200))
        screen.blit(dk_s, (hud_xr - dk_s.get_width(), y)); y += 18

        # ── Build panel (when founder is on territory) ─────────────────────
        if founder_village and not in_boat:
            hline(screen, y); y += 8
            draw_text(screen, fn_sm, "BUILD MODE", hud_x, y, GOLD); y += 14
            ec, er    = explorer
            t_type    = grid[er][ec]
            curr_imp  = improvements.get((ec, er))
            t_name    = TERRAIN_NAME.get(t_type, '?')
            draw_text(screen, fn_sm, f"Tile: {t_name}", hud_x, y, (180, 180, 160)); y += 13
            if curr_imp:
                draw_text(screen, fn_sm, f"Has: {IMP_NAMES[curr_imp]}", hud_x, y,
                          (130, 210, 130)); y += 13
            else:
                for key_n, (imp, lbl) in enumerate(
                        [(IMP_FARM,'Farm'), (IMP_ORCHARD,'Orchard'), (IMP_HOUSING,'Housing')], 1):
                    valid   = t_type in IMP_VALID[imp]
                    afford  = prod >= IMP_COSTS[imp]
                    c2      = (210, 210, 110) if (valid and afford) else (75, 78, 95)
                    bonus   = f"+{IMP_FOOD[imp]}F" if IMP_FOOD[imp] else "+cap"
                    draw_text(screen, fn_sm,
                              f"{key_n}-{lbl}  {IMP_COSTS[imp]}P  {bonus}",
                              hud_x, y, c2); y += 13

        # ── Controls ──────────────────────────────────────────────────────
        hline(screen, y); y += 8
        ctrl = [
            ("Move: click / WASD",        (110, 115, 140)),
            ("Q/E/Z/C or numpad diagonals",(110, 115, 140)),
            ("B: build dock next to you", (110, 115, 140)),
            ("Step on dock → board boat", (110, 115, 140)),
            ("F: found village (10+ F/t)",(110, 115, 140)),
            ("1/2/3: build improvement",  (110, 115, 140)),
        ]
        for text, col in ctrl:
            if y + 13 < btn_end.top - 8:
                draw_text(screen, fn_sm, text, hud_x, y, col)
                y += 13

        # ── Buttons ───────────────────────────────────────────────────────
        if founded:
            # Found Village
            bh_f  = btn_found.collidepoint(mx, my) and can_found
            fb_bg = (BTN_HOV if bh_f else BTN_BASE) if can_found else BTN_DIS
            pygame.draw.rect(screen, fb_bg,
                             btn_found, border_radius=6)
            pygame.draw.rect(screen, GOLD if can_found else (60, 65, 80),
                             btn_found, 2, border_radius=6)
            ft = fn_sm.render(f"Found Village ({VILLAGE_INC_REQ}+ food/turn)",
                              True, BTN_TXT if can_found else BTN_DIS_T)
            screen.blit(ft, (btn_found.centerx - ft.get_width() // 2,
                             btn_found.centery - ft.get_height() // 2))

            # End Turn
            bh_e = btn_end.collidepoint(mx, my)
            pygame.draw.rect(screen, BTN_HOV if bh_e else BTN_BASE, btn_end, border_radius=6)
            pygame.draw.rect(screen, GOLD, btn_end, 2, border_radius=6)
            et = fn_med.render("End Turn", True, BTN_TXT)
            screen.blit(et, (btn_end.centerx - et.get_width() // 2,
                             btn_end.centery - et.get_height() // 2))

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
