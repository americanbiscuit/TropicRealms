"""
Game Configuration and Settings
Defines all game parameters, difficulty presets, and customization options
"""

# Map Size Configurations
MAP_SIZES = {
    "Tiny": {
        "cols": 40,
        "rows": 30,
        "max_civs": 2,
        "ideal_cities": 3,
        "turn_multiplier": 0.6,
        "description": "Quick games, tight quarters, 1v1 duels"
    },
    "Small": {
        "cols": 60,
        "rows": 45,
        "max_civs": 3,
        "ideal_cities": 4,
        "turn_multiplier": 0.8,
        "description": "Fast games with room to expand"
    },
    "Medium": {
        "cols": 80,
        "rows": 60,
        "max_civs": 4,
        "ideal_cities": 6,
        "turn_multiplier": 1.0,
        "description": "Standard balanced experience"
    },
    "Large": {
        "cols": 100,
        "rows": 75,
        "max_civs": 5,
        "ideal_cities": 8,
        "turn_multiplier": 1.2,
        "description": "Epic campaigns with room for everyone"
    },
    "Huge": {
        "cols": 120,
        "rows": 90,
        "max_civs": 6,
        "ideal_cities": 10,
        "turn_multiplier": 1.5,
        "description": "Massive worlds for long sessions"
    }
}

# Map Generation Types
MAP_TYPES = {
    "Archipelago": {
        "num_islands": "many",
        "island_size": "small_medium",
        "ocean_ratio": 0.65,
        "description": "Many small islands - naval focus"
    },
    "Pangaea": {
        "num_islands": 1,
        "island_size": "huge",
        "ocean_ratio": 0.30,
        "description": "Single supercontinent - land warfare"
    },
    "Continents": {
        "num_islands": "2-3",
        "island_size": "large",
        "ocean_ratio": 0.50,
        "description": "Multiple continents - balanced gameplay"
    },
    "Islands & Lakes": {
        "num_islands": "medium",
        "island_size": "medium",
        "ocean_ratio": 0.45,
        "description": "Mix of land and water"
    }
}

# Difficulty Presets
DIFFICULTY_PRESETS = {
    "Safe Mode": {
        "combat_enabled": False,
        "ai_wars": False,
        "barbarians": False,
        "disasters": False,
        "ai_bonus_resources": 0,
        "ai_bonus_tech": 0,
        "description": "Pure building - no threats"
    },
    "Passive": {
        "combat_enabled": False,
        "ai_wars": False,
        "barbarians": False,
        "disasters": "player_triggered",
        "ai_bonus_resources": 0,
        "ai_bonus_tech": 0,
        "description": "Peaceful coexistence"
    },
    "Beginner": {
        "combat_enabled": True,
        "ai_wars": "only_if_provoked",
        "ai_attack_threshold": -30,
        "barbarians": False,
        "disasters": "rare",
        "ai_bonus_resources": -10,
        "ai_bonus_tech": 0,
        "description": "Combat rare - AI attacks if deeply offended"
    },
    "Easy": {
        "combat_enabled": True,
        "ai_wars": "defensive",
        "ai_attack_threshold": -15,
        "barbarians": True,
        "barbarian_spawn_rate": 0.3,
        "disasters": "occasional",
        "ai_bonus_resources": 0,
        "ai_bonus_tech": 0,
        "description": "Light challenge - AI prefers peace"
    },
    "Normal": {
        "combat_enabled": True,
        "ai_wars": "balanced",
        "ai_attack_threshold": -5,
        "barbarians": True,
        "barbarian_spawn_rate": 1.0,
        "disasters": "normal",
        "ai_bonus_resources": 0,
        "ai_bonus_tech": 0,
        "description": "Standard balanced experience"
    },
    "Hard": {
        "combat_enabled": True,
        "ai_wars": "aggressive",
        "ai_attack_threshold": 0,
        "barbarians": True,
        "barbarian_spawn_rate": 1.5,
        "disasters": "frequent",
        "ai_bonus_resources": 20,
        "ai_bonus_tech": 10,
        "description": "Serious challenge - aggressive AI"
    },
    "Expert": {
        "combat_enabled": True,
        "ai_wars": "very_aggressive",
        "ai_attack_threshold": 5,
        "barbarians": True,
        "barbarian_spawn_rate": 2.0,
        "disasters": "frequent",
        "ai_bonus_resources": 40,
        "ai_bonus_tech": 20,
        "description": "Brutal - constant threats"
    }
}

# Game Speed Settings
GAME_SPEEDS = {
    "Quick": {
        "max_turns": 150,
        "tech_cost_multiplier": 0.67,
        "civic_cost_multiplier": 0.67,
        "description": "Fast-paced games"
    },
    "Standard": {
        "max_turns": 250,
        "tech_cost_multiplier": 1.0,
        "civic_cost_multiplier": 1.0,
        "description": "Balanced experience"
    },
    "Epic": {
        "max_turns": 400,
        "tech_cost_multiplier": 1.5,
        "civic_cost_multiplier": 1.5,
        "description": "Long strategic campaigns"
    }
}

# Default Game Settings
class GameSettings:
    def __init__(self):
        # Player settings
        self.leader_name = ""
        self.civ_name = ""
        self.player_color = (220, 180, 55)  # Amber

        # Map settings
        self.map_size = "Medium"
        self.map_type = "Archipelago"
        self.resource_density = 1.0  # 0.5 = scarce, 1.0 = standard, 1.5 = abundant
        self.custom_seed = None

        # Difficulty settings
        self.difficulty = "Normal"
        self.combat_enabled = True
        self.barbarians_enabled = True

        # Game pace
        self.game_speed = "Standard"
        self.turn_limit = True

        # Victory conditions (all enabled by default)
        self.victory_knowledge = True
        self.victory_cultural = True
        self.victory_domination = True
        self.victory_wonder = True

        # Opponents
        self.num_opponents = 3
        self.ai_personalities = "Balanced Mix"  # or "Random", "All Aggressive", "All Peaceful"

    def get_map_config(self):
        """Get the map size configuration"""
        return MAP_SIZES[self.map_size]

    def get_difficulty_config(self):
        """Get the difficulty configuration"""
        return DIFFICULTY_PRESETS[self.difficulty]

    def get_speed_config(self):
        """Get the game speed configuration"""
        return GAME_SPEEDS[self.game_speed]

    def get_cols_rows(self):
        """Get map dimensions"""
        config = self.get_map_config()
        return config["cols"], config["rows"]
