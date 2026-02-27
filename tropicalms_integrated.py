#!/usr/bin/env python3
"""
TropicRealms — A Civilization Founding Game (Integrated Version)
Combines all game systems: Districts, Tech/Magic, Combat, Races, AI, Victory

Install : pip install pygame
Run     : python tropicalms_integrated.py
"""
import pygame
import sys
import math
import random
from typing import Dict, List, Tuple, Optional

# Import all game systems
from game_config import GameSettings, MAP_SIZES
from menu import main_menu, game_setup_screen
from races import Race, RACES
from districts import DistrictManager, DISTRICTS
from tech_tree import ResearchSystem
from magic_system import UnifiedMagicSystem
from combat import Unit, BarbarianManager, UNITS
from victory import VictoryManager, create_victory_manager
from city_services import RCIDemandSystem, ServiceManager, draw_demand_bars, draw_service_coverage
from ai_opponents import AIManager

pygame.init()

# ---------------------------------------------------------------------------
# Window / display constants
# ---------------------------------------------------------------------------
WIN_W, WIN_H   = 1200, 800
TILE           = 24
OCT_CUT        = 5
HUD_W          = 280  # Wider HUD for more info
VIEW_PX_W      = WIN_W - HUD_W
VIEW_PX_H      = WIN_H
MAP_OX         = 0
MAP_OY         = 0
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
RED_MSG   = (230, 100,  80)
CYAN      = (80,  200, 220)


# ---------------------------------------------------------------------------
# Island generation
# ---------------------------------------------------------------------------
def generate_island(cols, rows, map_type="Archipelago", seed=None):
    """Generate island based on map type"""
    if seed:
        random.seed(seed)
    else:
        random.seed()

    grid = [[OCEAN] * cols for _ in range(rows)]

    if map_type == "Archipelago":
        # Many small islands
        num_islands = random.randint(5, 10)
        for _ in range(num_islands):
            cx = random.randint(cols // 4, 3 * cols // 4)
            cy = random.randint(rows // 4, 3 * rows // 4)
            rx = cols * random.uniform(0.08, 0.15)
            ry = rows * random.uniform(0.08, 0.15)
            _generate_island_shape(grid, cols, rows, cx, cy, rx, ry)

    elif map_type == "Pangaea":
        # One massive continent
        cx, cy = cols / 2.0, rows / 2.0
        rx, ry = cols * 0.42, rows * 0.45
        _generate_island_shape(grid, cols, rows, cx, cy, rx, ry)

    elif map_type == "Continents":
        # 2-3 large continents
        num_continents = random.randint(2, 3)
        positions = [
            (cols * 0.25, rows * 0.5),
            (cols * 0.75, rows * 0.5),
            (cols * 0.5, rows * 0.25)
        ]
        for i in range(num_continents):
            cx, cy = positions[i]
            rx = cols * random.uniform(0.18, 0.25)
            ry = rows * random.uniform(0.18, 0.25)
            _generate_island_shape(grid, cols, rows, cx, cy, rx, ry)

    else:  # Islands & Lakes
        # Medium islands with inland water
        num_islands = random.randint(3, 5)
        for _ in range(num_islands):
            cx = random.randint(cols // 4, 3 * cols // 4)
            cy = random.randint(rows // 4, 3 * rows // 4)
            rx = cols * random.uniform(0.12, 0.18)
            ry = rows * random.uniform(0.12, 0.18)
            _generate_island_shape(grid, cols, rows, cx, cy, rx, ry)

    return grid


def _generate_island_shape(grid, cols, rows, cx, cy, rx, ry):
    """Generate a single island shape"""
    rng = [[random.uniform(-0.18, 0.18) for _ in range(cols)]
           for _ in range(rows)]

    for r in range(rows):
        for c in range(cols):
            dx   = (c - cx) / rx
            dy   = (r - cy) / ry
            dist = math.sqrt(dx * dx + dy * dy) + rng[r][c]

            if dist < 0.28:
                grid[r][c] = MOUNTAIN
            elif dist < 0.52:
                grid[r][c] = JUNGLE if random.random() < 0.65 else FOREST
            elif dist < 0.72:
                grid[r][c] = FOREST if random.random() < 0.60 else JUNGLE
            elif dist < 0.88:
                grid[r][c] = BEACH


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


def reveal_radius(fog, c, r, radius, cols, rows):
    for dr in range(-radius, radius + 1):
        for dc in range(-radius, radius + 1):
            if dc * dc + dr * dr <= radius * radius:
                nc, nr = c + dc, r + dr
                if 0 <= nc < cols and 0 <= nr < rows:
                    fog[nr][nc] = False


# ---------------------------------------------------------------------------
# Camera helpers
# ---------------------------------------------------------------------------
def camera_for(col, row, view_cols, view_rows, cols, rows):
    cx = max(0, min(cols - view_cols, col - view_cols // 2))
    cy = max(0, min(rows - view_rows, row - view_rows // 2))
    return cx, cy


# ---------------------------------------------------------------------------
# Main game class
# ---------------------------------------------------------------------------
class TropicRealmsGame:
    def __init__(self, screen, clock, settings: GameSettings):
        self.screen = screen
        self.clock = clock
        self.settings = settings

        # Map configuration
        map_config = settings.get_map_config()
        self.cols = map_config['cols']
        self.rows = map_config['rows']
        self.view_cols = VIEW_PX_W // TILE
        self.view_rows = VIEW_PX_H // TILE

        # Generate map
        self.grid = generate_island(self.cols, self.rows, settings.map_type, settings.custom_seed)
        self.fog = [[True] * self.cols for _ in range(self.rows)]

        # Player setup
        self.player_race = Race(settings.player_color)  # Will be set from race selection
        self.leader_name = settings.leader_name
        self.civ_name = settings.civ_name

        # Game state
        self.turn = 1
        self.game_speed = settings.get_speed_config()
        self.max_turns = self.game_speed['max_turns']

        # Resources
        self.food = 0
        self.production = 0
        self.gold = 100
        self.science = 0
        self.culture = 0
        self.mana = 0

        # Game systems
        self.district_manager = DistrictManager()
        self.research_system = ResearchSystem()
        self.magic_system = UnifiedMagicSystem()
        self.victory_manager = create_victory_manager(settings)
        self.rci_demand = RCIDemandSystem()
        self.service_manager = ServiceManager()

        # Villages & units
        self.villages = []
        self.units = []

        # Combat system
        difficulty_config = settings.get_difficulty_config()
        self.combat_enabled = difficulty_config['combat_enabled']
        if difficulty_config.get('barbarians', False):
            spawn_rate = difficulty_config.get('barbarian_spawn_rate', 1.0)
            self.barbarian_manager = BarbarianManager(spawn_rate)
        else:
            self.barbarian_manager = None

        # AI opponents
        if settings.num_opponents > 0:
            self.ai_manager = AIManager(settings.num_opponents, settings.difficulty, settings.player_color)
        else:
            self.ai_manager = None

        # Camera
        self.cam_x = 0
        self.cam_y = 0

        # UI state
        self.msg = "Welcome to TropicRealms! Found your first city to begin."
        self.msg_timer = 5000
        self.msg_col = GOLD

        # Fonts
        self.fn_sm  = pygame.font.SysFont("Verdana", 11)
        self.fn_med = pygame.font.SysFont("Verdana", 14, bold=True)
        self.fn_lg  = pygame.font.SysFont("Verdana", 16, bold=True)
        self.fn_msg = pygame.font.SysFont("Verdana", 16, bold=True)

        # HUD elements
        self.hud_rect = pygame.Rect(VIEW_PX_W, 0, HUD_W, WIN_H)
        self.btn_end_turn = pygame.Rect(VIEW_PX_W + 14, WIN_H - 60, HUD_W - 28, 45)

    def post_msg(self, text, col=GOLD, duration=3000):
        """Display a message to the player"""
        self.msg = text
        self.msg_col = col
        self.msg_timer = duration

    def process_turn_end(self):
        """Process end of turn for all systems"""
        self.turn += 1

        # Update resources from districts
        for village in self.villages:
            yields = self.district_manager.calculate_total_yields(village)
            self.science += yields.get('science', 0)
            self.culture += yields.get('culture', 0)
            self.gold += yields.get('gold', 0)
            self.production += yields.get('production', 0)
            self.food += yields.get('food', 0)

        # Service bonuses
        for village in self.villages:
            base_sci = self.district_manager.calculate_total_yields(village).get('science', 0)
            sci_bonus = self.service_manager.calculate_science_bonus(village, base_sci)
            self.science += sci_bonus

        # Progress research
        tech_results = self.research_system.process_turn(self.science, self.culture)
        if tech_results['tech_completed']:
            self.post_msg(f"Technology completed: {tech_results['tech_completed']}", GOLD)
        if tech_results['civic_completed']:
            self.post_msg(f"Civic completed: {tech_results['civic_completed']}", CYAN)

        # Progress magic research
        self.magic_system.magic_manager.add_mana_points(self.mana)

        # Update RCI demand
        self.rci_demand.update_demands(self.villages)

        # Barbarian spawning
        if self.barbarian_manager:
            game_state = self._get_game_state()
            self.barbarian_manager.update_barbarians(game_state, self.turn)

        # AI turns
        if self.ai_manager:
            game_state = self._get_game_state()
            ai_actions = self.ai_manager.process_all_ai_turns(game_state)
            # Process AI actions...

        # Check victory conditions
        game_state = self._get_game_state()
        winner = self.victory_manager.check_all_victories(game_state)
        if winner:
            victory_type, winner_name = winner
            self.show_victory_screen(winner_name, victory_type)
            return True  # Game over

        # Service upkeep
        upkeep = self.service_manager.get_total_upkeep()
        self.gold -= upkeep

        self.post_msg(f"Turn {self.turn} - Science: +{self.science} Culture: +{self.culture}", LBLUE)
        return False  # Continue game

    def _get_game_state(self):
        """Build game state dict for systems that need it"""
        return {
            'turn': self.turn,
            'villages': self.villages,
            'units': self.units,
            'grid': self.grid,
            'fog': self.fog,
            'player': {
                'name': self.civ_name,
                'science': self.science,
                'culture': self.culture,
                'gold': self.gold,
                'mana': self.mana
            }
        }

    def show_victory_screen(self, winner_name, victory_type):
        """Display victory screen"""
        # Simple victory screen for now
        self.post_msg(f"{winner_name} wins via {victory_type} Victory!", GOLD, 10000)

    def run(self):
        """Main game loop"""
        running = True

        while running:
            dt = self.clock.tick(FPS)
            mx, my = pygame.mouse.get_pos()

            # Handle events
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    running = False

                elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                    # End turn button
                    if self.btn_end_turn.collidepoint(mx, my):
                        game_over = self.process_turn_end()
                        if game_over:
                            running = False

            # Update message timer
            if self.msg_timer > 0:
                self.msg_timer = max(0, self.msg_timer - dt)
                if self.msg_timer == 0:
                    self.msg = ""

            # Draw everything
            self.draw()

        return "exit"

    def draw(self):
        """Render the game"""
        self.screen.fill(GAP_CLR)

        # Draw map
        for vr in range(min(self.view_rows + 1, self.rows)):
            for vc in range(min(self.view_cols + 1, self.cols)):
                wc, wr = self.cam_x + vc, self.cam_y + vr
                if not (0 <= wc < self.cols and 0 <= wr < self.rows):
                    continue

                sx = MAP_OX + vc * TILE
                sy = MAP_OY + vr * TILE

                if self.fog[wr][wc]:
                    draw_tile(self.screen, sx, sy, FOG_FILL, FOG_BDR)
                else:
                    t = self.grid[wr][wc]
                    draw_tile(self.screen, sx, sy, TILE_CLR[t], TILE_BDR[t])

        # Draw HUD
        pygame.draw.rect(self.screen, HUD_BG, self.hud_rect)
        pygame.draw.line(self.screen, GOLD, (VIEW_PX_W, 0), (VIEW_PX_W, WIN_H), 2)

        y = 12
        hud_x = VIEW_PX_W + 12

        # Title
        title = self.fn_lg.render("TropicRealms", True, GOLD)
        self.screen.blit(title, (VIEW_PX_W + HUD_W // 2 - title.get_width() // 2, y))
        y += 24

        # Turn & Civ
        turn_text = self.fn_med.render(f"Turn {self.turn}/{self.max_turns}", True, LBLUE)
        self.screen.blit(turn_text, (hud_x, y))
        y += 18

        civ_text = self.fn_sm.render(self.civ_name, True, WHITE)
        self.screen.blit(civ_text, (hud_x, y))
        y += 20

        # Resources
        pygame.draw.line(self.screen, (70, 70, 100), (hud_x, y), (VIEW_PX_W + HUD_W - 12, y))
        y += 8

        resources = [
            (f"Gold: {self.gold}", (220, 180, 80)),
            (f"Food: {self.food}", (100, 200, 100)),
            (f"Production: {self.production}", (200, 150, 100)),
            (f"Science: {self.science}", (100, 150, 220)),
            (f"Culture: {self.culture}", (220, 120, 220)),
            (f"Mana: {self.mana}", (150, 100, 255)),
        ]

        for text, color in resources:
            res_text = self.fn_sm.render(text, True, color)
            self.screen.blit(res_text, (hud_x, y))
            y += 14

        y += 6
        pygame.draw.line(self.screen, (70, 70, 100), (hud_x, y), (VIEW_PX_W + HUD_W - 12, y))
        y += 10

        # RCI Demand bars
        draw_demand_bars(self.screen, self.fn_sm, self.rci_demand, hud_x, y, width=140)
        y += 80

        # Victory progress (simple version)
        pygame.draw.line(self.screen, (70, 70, 100), (hud_x, y), (VIEW_PX_W + HUD_W - 12, y))
        y += 8
        vic_title = self.fn_sm.render("VICTORY PROGRESS", True, LBLUE)
        self.screen.blit(vic_title, (hud_x, y))
        y += 16

        # End Turn button
        mx, my = pygame.mouse.get_pos()
        btn_hover = self.btn_end_turn.collidepoint(mx, my)
        btn_color = BTN_HOV if btn_hover else BTN_BASE

        pygame.draw.rect(self.screen, btn_color, self.btn_end_turn, border_radius=6)
        pygame.draw.rect(self.screen, GOLD, self.btn_end_turn, 2, border_radius=6)

        btn_text = self.fn_lg.render("End Turn", True, BTN_TXT)
        btn_rect = btn_text.get_rect(center=self.btn_end_turn.center)
        self.screen.blit(btn_text, btn_rect)

        # Message banner
        if self.msg:
            msg_surf = self.fn_msg.render(self.msg, True, self.msg_col)
            self.screen.blit(msg_surf, (VIEW_PX_W // 2 - msg_surf.get_width() // 2, 10))

        pygame.display.flip()


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------
def main():
    screen = pygame.display.set_mode((WIN_W, WIN_H))
    pygame.display.set_caption("TropicRealms")
    clock = pygame.time.Clock()

    while True:
        # Main menu
        action = main_menu(screen, clock)

        if action == "new_game":
            # Game setup
            settings = game_setup_screen(screen, clock)

            if settings:
                # Start game
                game = TropicRealmsGame(screen, clock, settings)
                result = game.run()

                if result == "exit":
                    continue  # Back to main menu
        else:
            break

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
