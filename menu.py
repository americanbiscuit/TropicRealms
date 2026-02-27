"""
Menu System for TropicRealms
Main menu, game setup, and configuration screens
"""
import pygame
import sys
from game_config import GameSettings, MAP_SIZES, MAP_TYPES, DIFFICULTY_PRESETS, GAME_SPEEDS

# UI Colors
GOLD = (255, 210, 50)
WHITE = (255, 255, 255)
LBLUE = (160, 180, 220)
GRAY = (100, 100, 120)
BG = (12, 16, 30)
BTN_BASE = (45, 90, 60)
BTN_HOV = (60, 120, 80)
BTN_DIS = (44, 48, 62)


class Button:
    """Simple button class"""
    def __init__(self, rect, text, font, enabled=True):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.font = font
        self.enabled = enabled
        self.hovered = False

    def draw(self, surface, mouse_pos):
        self.hovered = self.rect.collidepoint(mouse_pos) and self.enabled

        # Button background
        if not self.enabled:
            color = BTN_DIS
        elif self.hovered:
            color = BTN_HOV
        else:
            color = BTN_BASE

        pygame.draw.rect(surface, color, self.rect, border_radius=6)
        pygame.draw.rect(surface, GOLD if self.enabled else GRAY,
                        self.rect, 2, border_radius=6)

        # Button text
        text_color = WHITE if self.enabled else GRAY
        text_surf = self.font.render(self.text, True, text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)

    def is_clicked(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.enabled and self.hovered:
                return True
        return False


class Dropdown:
    """Dropdown selection widget"""
    def __init__(self, rect, options, font, selected_index=0):
        self.rect = pygame.Rect(rect)
        self.options = options
        self.font = font
        self.selected_index = selected_index
        self.expanded = False

    def get_selected(self):
        return self.options[self.selected_index]

    def draw(self, surface, mouse_pos):
        # Main box
        hovered = self.rect.collidepoint(mouse_pos)
        color = BTN_HOV if hovered else BTN_BASE
        pygame.draw.rect(surface, color, self.rect, border_radius=4)
        pygame.draw.rect(surface, GOLD, self.rect, 2, border_radius=4)

        # Selected text
        text = self.font.render(self.get_selected(), True, WHITE)
        text_rect = text.get_rect(midleft=(self.rect.x + 10, self.rect.centery))
        surface.blit(text, text_rect)

        # Arrow
        arrow = "▼" if not self.expanded else "▲"
        arrow_surf = self.font.render(arrow, True, GOLD)
        arrow_rect = arrow_surf.get_rect(midright=(self.rect.right - 10, self.rect.centery))
        surface.blit(arrow_surf, arrow_rect)

        # Dropdown menu
        if self.expanded:
            for i, option in enumerate(self.options):
                opt_rect = pygame.Rect(self.rect.x, self.rect.bottom + i * 30,
                                      self.rect.width, 30)
                opt_hovered = opt_rect.collidepoint(mouse_pos)
                opt_color = BTN_HOV if opt_hovered else (30, 35, 50)

                pygame.draw.rect(surface, opt_color, opt_rect)
                pygame.draw.rect(surface, GOLD, opt_rect, 1)

                opt_text = self.font.render(option, True, WHITE)
                opt_text_rect = opt_text.get_rect(midleft=(opt_rect.x + 10, opt_rect.centery))
                surface.blit(opt_text, opt_text_rect)

    def handle_click(self, mouse_pos):
        if self.rect.collidepoint(mouse_pos):
            self.expanded = not self.expanded
            return True

        if self.expanded:
            for i, option in enumerate(self.options):
                opt_rect = pygame.Rect(self.rect.x, self.rect.bottom + i * 30,
                                      self.rect.width, 30)
                if opt_rect.collidepoint(mouse_pos):
                    self.selected_index = i
                    self.expanded = False
                    return True

        self.expanded = False
        return False


def main_menu(screen, clock):
    """Main menu screen - returns action or None"""
    f_title = pygame.font.SysFont("Verdana", 50, bold=True)
    f_button = pygame.font.SysFont("Verdana", 20)
    f_small = pygame.font.SysFont("Verdana", 14)

    WIN_W, WIN_H = screen.get_size()

    # Create buttons
    buttons = {
        "new_game": Button((WIN_W//2 - 150, 280, 300, 50), "New Game", f_button),
        "load_game": Button((WIN_W//2 - 150, 350, 300, 50), "Load Game", f_button, enabled=False),
        "settings": Button((WIN_W//2 - 150, 420, 300, 50), "Settings", f_button, enabled=False),
        "credits": Button((WIN_W//2 - 150, 490, 300, 50), "Credits", f_button, enabled=False),
        "exit": Button((WIN_W//2 - 150, 560, 300, 50), "Exit", f_button)
    }

    while True:
        clock.tick(60)
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            # Check button clicks
            if buttons["new_game"].is_clicked(event):
                return "new_game"
            if buttons["exit"].is_clicked(event):
                pygame.quit()
                sys.exit()

        # Draw
        screen.fill(BG)

        # Title
        title = f_title.render("TropicRealms", True, GOLD)
        screen.blit(title, (WIN_W//2 - title.get_width()//2, 90))

        subtitle = f_small.render("A Civilization Founding Adventure", True, LBLUE)
        screen.blit(subtitle, (WIN_W//2 - subtitle.get_width()//2, 160))

        pygame.draw.line(screen, GOLD, (250, 205), (WIN_W - 250, 205), 1)

        # Draw buttons
        for button in buttons.values():
            button.draw(screen, mouse_pos)

        # Version
        version = f_small.render("v0.2.0 - Comprehensive Edition", True, GRAY)
        screen.blit(version, (10, WIN_H - 25))

        pygame.display.flip()


def game_setup_screen(screen, clock):
    """Game setup screen - returns GameSettings object or None"""
    settings = GameSettings()
    f_title = pygame.font.SysFont("Verdana", 28, bold=True)
    f_label = pygame.font.SysFont("Verdana", 16)
    f_small = pygame.font.SysFont("Verdana", 14)
    f_button = pygame.font.SysFont("Verdana", 18)

    WIN_W, WIN_H = screen.get_size()

    # Setup stage
    stage = 0  # 0 = player info, 1 = map settings, 2 = difficulty, 3 = final
    stages = ["Player Info", "Map Settings", "Difficulty & Game Pace", "Review & Start"]

    # Input fields for player names
    leader_input = ""
    civ_input = ""
    active_field = "leader"  # or "civ"

    # Dropdowns
    dropdowns = {}

    # Buttons
    next_btn = Button((WIN_W - 220, WIN_H - 80, 200, 50), "Next →", f_button)
    back_btn = Button((20, WIN_H - 80, 200, 50), "← Back", f_button)
    start_btn = Button((WIN_W//2 - 150, WIN_H - 80, 300, 60), "Start Game!", f_title)

    while True:
        clock.tick(60)
        mouse_pos = pygame.mouse.get_pos()

        # Create dropdowns for current stage
        if stage == 1 and not dropdowns:
            dropdowns = {
                "map_size": Dropdown((WIN_W//2 - 150, 220, 300, 35),
                                   list(MAP_SIZES.keys()), f_small, 2),  # Default: Medium
                "map_type": Dropdown((WIN_W//2 - 150, 290, 300, 35),
                                   list(MAP_TYPES.keys()), f_small, 0),  # Default: Archipelago
                "game_speed": Dropdown((WIN_W//2 - 150, 360, 300, 35),
                                     list(GAME_SPEEDS.keys()), f_small, 1)  # Default: Standard
            }
        elif stage == 2 and len(dropdowns) < 4:
            dropdowns["difficulty"] = Dropdown((WIN_W//2 - 150, 220, 300, 35),
                                             list(DIFFICULTY_PRESETS.keys()), f_small, 4)  # Default: Normal
            dropdowns["num_opponents"] = Dropdown((WIN_W//2 - 150, 340, 300, 35),
                                                ["0", "1", "2", "3", "4", "5"], f_small, 3)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None

            # Handle text input (stage 0)
            if stage == 0 and event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    if active_field == "leader" and leader_input:
                        active_field = "civ"
                    elif active_field == "civ" and civ_input:
                        stage = 1
                        dropdowns = {}
                elif event.key == pygame.K_BACKSPACE:
                    if active_field == "leader":
                        leader_input = leader_input[:-1]
                    else:
                        civ_input = civ_input[:-1]
                elif event.key == pygame.K_TAB:
                    active_field = "civ" if active_field == "leader" else "leader"
                elif event.unicode and len(leader_input if active_field == "leader" else civ_input) < 28:
                    if active_field == "leader":
                        leader_input += event.unicode
                    else:
                        civ_input += event.unicode

            # Handle dropdown clicks
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for dropdown in dropdowns.values():
                    dropdown.handle_click(mouse_pos)

                # Click input fields (stage 0)
                if stage == 0:
                    leader_rect = pygame.Rect(WIN_W//2 - 220, 240, 440, 48)
                    civ_rect = pygame.Rect(WIN_W//2 - 220, 330, 440, 48)
                    if leader_rect.collidepoint(mouse_pos):
                        active_field = "leader"
                    elif civ_rect.collidepoint(mouse_pos):
                        active_field = "civ"

            # Handle button clicks
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if back_btn.is_clicked(event) and stage > 0:
                    stage -= 1
                    if stage == 0:
                        dropdowns = {}

                if stage < 3:
                    # Validate before going next
                    can_advance = False
                    if stage == 0:
                        can_advance = bool(leader_input and civ_input)
                    elif stage == 1:
                        can_advance = True
                    elif stage == 2:
                        can_advance = True

                    next_btn.enabled = can_advance
                    if next_btn.is_clicked(event):
                        # Save settings before advancing
                        if stage == 0:
                            settings.leader_name = leader_input
                            settings.civ_name = civ_input
                        elif stage == 1:
                            settings.map_size = dropdowns["map_size"].get_selected()
                            settings.map_type = dropdowns["map_type"].get_selected()
                            settings.game_speed = dropdowns["game_speed"].get_selected()
                        elif stage == 2:
                            settings.difficulty = dropdowns["difficulty"].get_selected()
                            settings.num_opponents = int(dropdowns["num_opponents"].get_selected())

                        stage += 1
                        if stage == 2:
                            dropdowns = {}

                if stage == 3 and start_btn.is_clicked(event):
                    return settings

        # Draw
        screen.fill(BG)

        # Title
        title = f_title.render(f"Game Setup - {stages[stage]}", True, GOLD)
        screen.blit(title, (WIN_W//2 - title.get_width()//2, 40))

        # Progress indicator
        for i, stage_name in enumerate(stages):
            x = 100 + i * 250
            y = 100
            color = GOLD if i == stage else GRAY if i < stage else LBLUE
            text = f_small.render(f"{i+1}. {stage_name}", True, color)
            screen.blit(text, (x, y))

        pygame.draw.line(screen, GOLD, (100, 140), (WIN_W - 100, 140), 1)

        # Stage-specific content
        y = 180

        if stage == 0:
            # Player info
            label = f_label.render("Enter your Leader Name:", True, LBLUE)
            screen.blit(label, (WIN_W//2 - label.get_width()//2, y))

            # Leader name box
            leader_rect = pygame.Rect(WIN_W//2 - 220, 240, 440, 48)
            pygame.draw.rect(screen, (28, 34, 58) if active_field == "leader" else (20, 24, 40),
                           leader_rect, border_radius=6)
            pygame.draw.rect(screen, GOLD if active_field == "leader" else GRAY,
                           leader_rect, 2, border_radius=6)

            blink = "|" if active_field == "leader" and pygame.time.get_ticks() % 900 < 450 else ""
            leader_text = f_label.render(leader_input + blink, True, WHITE)
            screen.blit(leader_text, (leader_rect.x + 12, leader_rect.y + 12))

            # Civ name
            label2 = f_label.render("Enter your Civilization Name:", True, LBLUE)
            screen.blit(label2, (WIN_W//2 - label2.get_width()//2, 300))

            civ_rect = pygame.Rect(WIN_W//2 - 220, 330, 440, 48)
            pygame.draw.rect(screen, (28, 34, 58) if active_field == "civ" else (20, 24, 40),
                           civ_rect, border_radius=6)
            pygame.draw.rect(screen, GOLD if active_field == "civ" else GRAY,
                           civ_rect, 2, border_radius=6)

            blink2 = "|" if active_field == "civ" and pygame.time.get_ticks() % 900 < 450 else ""
            civ_text = f_label.render(civ_input + blink2, True, WHITE)
            screen.blit(civ_text, (civ_rect.x + 12, civ_rect.y + 12))

            hint = f_small.render("Press Enter to confirm, Tab to switch fields", True, GRAY)
            screen.blit(hint, (WIN_W//2 - hint.get_width()//2, 420))

        elif stage == 1:
            # Map settings
            labels = [
                ("Map Size:", 190),
                ("Map Type:", 260),
                ("Game Speed:", 330)
            ]

            for label_text, label_y in labels:
                label = f_label.render(label_text, True, LBLUE)
                screen.blit(label, (WIN_W//2 - 150, label_y))

            # Draw dropdowns
            for dropdown in dropdowns.values():
                dropdown.draw(screen, mouse_pos)

            # Show descriptions
            if "map_size" in dropdowns:
                size_desc = MAP_SIZES[dropdowns["map_size"].get_selected()]["description"]
                desc = f_small.render(size_desc, True, GRAY)
                screen.blit(desc, (WIN_W//2 - desc.get_width()//2, 430))

        elif stage == 2:
            # Difficulty settings
            labels = [
                ("Difficulty:", 190),
                ("Number of AI Opponents:", 310)
            ]

            for label_text, label_y in labels:
                label = f_label.render(label_text, True, LBLUE)
                screen.blit(label, (WIN_W//2 - 150, label_y))

            # Draw dropdowns
            for dropdown in dropdowns.values():
                dropdown.draw(screen, mouse_pos)

            # Show difficulty description
            if "difficulty" in dropdowns:
                diff_desc = DIFFICULTY_PRESETS[dropdowns["difficulty"].get_selected()]["description"]
                desc = f_small.render(diff_desc, True, GRAY)
                screen.blit(desc, (WIN_W//2 - desc.get_width()//2, 420))

        elif stage == 3:
            # Review settings
            review_lines = [
                f"Leader: {settings.leader_name}",
                f"Civilization: {settings.civ_name}",
                "",
                f"Map: {settings.map_size} {settings.map_type}",
                f"Speed: {settings.game_speed}",
                "",
                f"Difficulty: {settings.difficulty}",
                f"Opponents: {settings.num_opponents}",
                "",
                "Victory Conditions: Knowledge, Cultural, Domination, Wonder",
                "",
                "Ready to found your civilization!"
            ]

            for i, line in enumerate(review_lines):
                color = LBLUE if line and not line.startswith("Ready") else GOLD if line.startswith("Ready") else GRAY
                text = f_small.render(line, True, color)
                screen.blit(text, (WIN_W//2 - 200, 180 + i * 25))

        # Draw navigation buttons
        if stage > 0:
            back_btn.draw(screen, mouse_pos)

        if stage < 3:
            next_btn.enabled = (stage == 0 and leader_input and civ_input) or stage > 0
            next_btn.draw(screen, mouse_pos)
        else:
            start_btn.draw(screen, mouse_pos)

        pygame.display.flip()
