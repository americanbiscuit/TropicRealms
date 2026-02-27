"""
Districts Module for TropicRealms
Based on Civilization 6 district mechanics

Implements a comprehensive district system with:
- 6 unique district types with specialized yields
- Adjacency bonus calculations
- Building progression within districts
- Placement validation and territory management
- Tech requirements and prerequisites
"""

import math
from typing import Dict, List, Tuple, Set, Optional

# ---------------------------------------------------------------------------
# District Type Constants
# ---------------------------------------------------------------------------
DISTRICT_RESEARCH = "RESEARCH"
DISTRICT_ECONOMIC = "ECONOMIC"
DISTRICT_MILITARY = "MILITARY"
DISTRICT_HOUSING = "HOUSING"
DISTRICT_INDUSTRIAL = "INDUSTRIAL"
DISTRICT_CULTURAL = "CULTURAL"

# Terrain constants (imported from island_game.py for compatibility)
OCEAN, BEACH, FOREST, JUNGLE, MOUNTAIN = range(5)

# ---------------------------------------------------------------------------
# District Definitions
# ---------------------------------------------------------------------------
DISTRICTS = {
    DISTRICT_RESEARCH: {
        "name": "Research Campus",
        "cost": {
            "production": 100,
            "gold": 50,
        },
        "base_yields": {
            "science": 2,
        },
        "adjacency": {
            "mountain": 1.0,      # +1 science per adjacent mountain
            "jungle": 0.5,        # +0.5 science per adjacent jungle
            "district": {
                DISTRICT_INDUSTRIAL: 0.5,  # Synergy with industrial districts
            }
        },
        "buildings": [
            {
                "name": "Library",
                "cost": {"production": 60, "gold": 30},
                "yields": {"science": 2},
                "unlocked_by": "Writing",
                "description": "Foundational research building"
            },
            {
                "name": "University",
                "cost": {"production": 120, "gold": 60},
                "yields": {"science": 4},
                "unlocked_by": "Education",
                "requires_building": "Library",
                "description": "Advanced research facility"
            },
            {
                "name": "Research Lab",
                "cost": {"production": 200, "gold": 100},
                "yields": {"science": 7},
                "unlocked_by": "Scientific Theory",
                "requires_building": "University",
                "description": "Cutting-edge research center"
            }
        ],
        "unlocked_by": "Writing",
        "color": (80, 140, 220),  # Blue
        "description": "Generates science from research and study",
        "placement_rules": {
            "coastal_only": False,
            "avoid_terrain": [OCEAN],
            "prefer_terrain": [MOUNTAIN, JUNGLE],
        }
    },

    DISTRICT_ECONOMIC: {
        "name": "Commercial Hub",
        "cost": {
            "production": 90,
            "gold": 40,
        },
        "base_yields": {
            "gold": 3,
        },
        "adjacency": {
            "river": 2.0,         # +2 gold per adjacent river tile
            "beach": 1.0,         # +1 gold per adjacent coast
            "district": {
                DISTRICT_HOUSING: 0.5,  # More people = more commerce
            }
        },
        "buildings": [
            {
                "name": "Market",
                "cost": {"production": 50, "gold": 25},
                "yields": {"gold": 3},
                "unlocked_by": "Currency",
                "description": "Basic trade center"
            },
            {
                "name": "Bank",
                "cost": {"production": 100, "gold": 50},
                "yields": {"gold": 5},
                "unlocked_by": "Banking",
                "requires_building": "Market",
                "description": "Advanced financial institution"
            },
            {
                "name": "Stock Exchange",
                "cost": {"production": 180, "gold": 90},
                "yields": {"gold": 8},
                "unlocked_by": "Economics",
                "requires_building": "Bank",
                "description": "Modern trading floor"
            }
        ],
        "unlocked_by": "Currency",
        "color": (220, 190, 60),  # Gold
        "description": "Generates gold through trade and commerce",
        "placement_rules": {
            "coastal_only": False,
            "avoid_terrain": [OCEAN, MOUNTAIN],
            "prefer_terrain": [BEACH],
        }
    },

    DISTRICT_MILITARY: {
        "name": "Encampment",
        "cost": {
            "production": 80,
            "gold": 40,
        },
        "base_yields": {
            "production": 1,
            "defense": 5,  # Special: adds defensive strength to city
        },
        "adjacency": {
            "mountain": 0.5,      # Defensive terrain advantage
            "forest": 0.5,        # Cover and resources
        },
        "buildings": [
            {
                "name": "Barracks",
                "cost": {"production": 70, "gold": 35},
                "yields": {"defense": 3, "production": 1},
                "unlocked_by": "Bronze Working",
                "description": "Basic military training facility"
            },
            {
                "name": "Armory",
                "cost": {"production": 130, "gold": 65},
                "yields": {"defense": 5, "production": 2},
                "unlocked_by": "Military Engineering",
                "requires_building": "Barracks",
                "description": "Advanced weapons storage and training"
            },
            {
                "name": "Military Academy",
                "cost": {"production": 220, "gold": 110},
                "yields": {"defense": 8, "production": 3},
                "unlocked_by": "Military Science",
                "requires_building": "Armory",
                "description": "Elite officer training school"
            }
        ],
        "unlocked_by": "Bronze Working",
        "color": (200, 70, 70),  # Red
        "description": "Trains military units and provides defense",
        "placement_rules": {
            "coastal_only": False,
            "avoid_terrain": [OCEAN],
            "prefer_terrain": [MOUNTAIN, FOREST],
        }
    },

    DISTRICT_HOUSING: {
        "name": "Neighborhood",
        "cost": {
            "production": 70,
            "gold": 35,
        },
        "base_yields": {
            "housing": 3,  # Increases population capacity
        },
        "adjacency": {
            "beach": 1.0,         # Pleasant coastal living
            "forest": 0.5,        # Natural surroundings
            "district": {
                DISTRICT_ECONOMIC: 1.0,  # Near commerce for convenience
            }
        },
        "buildings": [
            {
                "name": "Granary",
                "cost": {"production": 40, "gold": 20},
                "yields": {"housing": 2, "food": 1},
                "unlocked_by": "Pottery",
                "description": "Food storage for population growth"
            },
            {
                "name": "Aqueduct",
                "cost": {"production": 90, "gold": 45},
                "yields": {"housing": 3, "food": 2},
                "unlocked_by": "Engineering",
                "requires_building": "Granary",
                "description": "Water supply system"
            },
            {
                "name": "Sewer System",
                "cost": {"production": 160, "gold": 80},
                "yields": {"housing": 5, "food": 3},
                "unlocked_by": "Sanitation",
                "requires_building": "Aqueduct",
                "description": "Modern waste management"
            }
        ],
        "unlocked_by": "Pottery",
        "color": (70, 200, 100),  # Green
        "description": "Houses citizens and increases population capacity",
        "placement_rules": {
            "coastal_only": False,
            "avoid_terrain": [OCEAN, MOUNTAIN],
            "prefer_terrain": [BEACH, FOREST],
        }
    },

    DISTRICT_INDUSTRIAL: {
        "name": "Industrial Zone",
        "cost": {
            "production": 110,
            "gold": 55,
        },
        "base_yields": {
            "production": 2,
        },
        "adjacency": {
            "mountain": 1.0,      # Mining and quarrying
            "forest": 0.5,        # Lumber resources
            "district": {
                DISTRICT_RESEARCH: 0.5,  # Technology improves production
            }
        },
        "buildings": [
            {
                "name": "Workshop",
                "cost": {"production": 80, "gold": 40},
                "yields": {"production": 2},
                "unlocked_by": "Apprenticeship",
                "description": "Basic crafting facility"
            },
            {
                "name": "Factory",
                "cost": {"production": 150, "gold": 75},
                "yields": {"production": 4},
                "unlocked_by": "Industrialization",
                "requires_building": "Workshop",
                "description": "Mechanized production facility"
            },
            {
                "name": "Power Plant",
                "cost": {"production": 250, "gold": 125},
                "yields": {"production": 7},
                "unlocked_by": "Electricity",
                "requires_building": "Factory",
                "description": "Modern power generation"
            }
        ],
        "unlocked_by": "Apprenticeship",
        "color": (180, 80, 200),  # Purple
        "description": "Increases production and manufacturing output",
        "placement_rules": {
            "coastal_only": False,
            "avoid_terrain": [OCEAN],
            "prefer_terrain": [MOUNTAIN, FOREST],
        }
    },

    DISTRICT_CULTURAL: {
        "name": "Theater Square",
        "cost": {
            "production": 95,
            "gold": 45,
        },
        "base_yields": {
            "culture": 2,
        },
        "adjacency": {
            "beach": 1.0,         # Scenic inspiration
            "mountain": 0.5,      # Natural wonder inspiration
            "district": {
                DISTRICT_HOUSING: 1.0,  # Cultural amenities for citizens
            }
        },
        "buildings": [
            {
                "name": "Amphitheater",
                "cost": {"production": 60, "gold": 30},
                "yields": {"culture": 2},
                "unlocked_by": "Drama and Poetry",
                "description": "Venue for performances and arts"
            },
            {
                "name": "Museum",
                "cost": {"production": 120, "gold": 60},
                "yields": {"culture": 4},
                "unlocked_by": "Humanism",
                "requires_building": "Amphitheater",
                "description": "Repository of cultural artifacts"
            },
            {
                "name": "Broadcast Center",
                "cost": {"production": 200, "gold": 100},
                "yields": {"culture": 7},
                "unlocked_by": "Radio",
                "requires_building": "Museum",
                "description": "Mass media cultural distribution"
            }
        ],
        "unlocked_by": "Drama and Poetry",
        "color": (200, 130, 80),  # Orange
        "description": "Generates culture and enhances civilization identity",
        "placement_rules": {
            "coastal_only": False,
            "avoid_terrain": [OCEAN],
            "prefer_terrain": [BEACH, MOUNTAIN],
        }
    }
}

# ---------------------------------------------------------------------------
# Harbor District (Special - Coastal Only)
# ---------------------------------------------------------------------------
DISTRICT_HARBOR = "HARBOR"
DISTRICTS[DISTRICT_HARBOR] = {
    "name": "Harbor",
    "cost": {
        "production": 85,
        "gold": 40,
    },
    "base_yields": {
        "gold": 2,
        "food": 1,
    },
    "adjacency": {
        "ocean": 1.0,         # More ocean = better harbor
        "beach": 0.5,         # Coastal access
    },
    "buildings": [
        {
            "name": "Lighthouse",
            "cost": {"production": 50, "gold": 25},
            "yields": {"gold": 1, "food": 2},
            "unlocked_by": "Celestial Navigation",
            "description": "Guides ships safely to port"
        },
        {
            "name": "Shipyard",
            "cost": {"production": 100, "gold": 50},
            "yields": {"gold": 2, "production": 2},
            "unlocked_by": "Shipbuilding",
            "requires_building": "Lighthouse",
            "description": "Naval construction facility"
        },
        {
            "name": "Seaport",
            "cost": {"production": 180, "gold": 90},
            "yields": {"gold": 5, "food": 3},
            "unlocked_by": "Steam Power",
            "requires_building": "Shipyard",
            "description": "Major maritime trade hub"
        }
    ],
    "unlocked_by": "Celestial Navigation",
    "color": (60, 160, 200),  # Cyan
    "description": "Coastal trade and naval production center",
    "placement_rules": {
        "coastal_only": True,  # Must be adjacent to ocean
        "avoid_terrain": [],
        "prefer_terrain": [BEACH],
    }
}

# ---------------------------------------------------------------------------
# District Class
# ---------------------------------------------------------------------------
class District:
    """
    Represents a single district placed in a village's territory.

    Attributes:
        district_type: Type of district (e.g., DISTRICT_RESEARCH)
        position: (col, row) tuple of district location
        village: Reference to owning village dict
        buildings: List of building dicts constructed in this district
        adjacency_bonus: Calculated adjacency bonuses
    """

    def __init__(self, district_type: str, position: Tuple[int, int], village: dict):
        """
        Initialize a new district.

        Args:
            district_type: One of the DISTRICT_* constants
            position: (col, row) tuple
            village: Village dict that owns this district
        """
        if district_type not in DISTRICTS:
            raise ValueError(f"Invalid district type: {district_type}")

        self.district_type = district_type
        self.position = position
        self.village = village
        self.buildings = []
        self.adjacency_bonus = {}
        self.construction_progress = 0  # For multi-turn construction
        self.completed = False

    @property
    def config(self) -> dict:
        """Get the configuration dict for this district type."""
        return DISTRICTS[self.district_type]

    @property
    def name(self) -> str:
        """Get the display name of this district."""
        return self.config["name"]

    @property
    def color(self) -> Tuple[int, int, int]:
        """Get the color for rendering this district."""
        return self.config["color"]

    def calculate_adjacency_bonus(self, grid: List[List[int]],
                                  districts: List['District']) -> Dict[str, float]:
        """
        Calculate adjacency bonuses based on surrounding tiles and districts.

        Args:
            grid: 2D list of terrain tiles
            districts: List of all districts (to find adjacent districts)

        Returns:
            Dict of yield_type -> bonus_amount
        """
        col, row = self.position
        adjacency_config = self.config.get("adjacency", {})
        bonuses = {}

        # Check all 8 adjacent tiles
        for dc in [-1, 0, 1]:
            for dr in [-1, 0, 1]:
                if dc == 0 and dr == 0:
                    continue

                nc, nr = col + dc, row + dr
                if not (0 <= nc < len(grid[0]) and 0 <= nr < len(grid)):
                    continue

                terrain = grid[nr][nc]

                # Terrain adjacency bonuses
                if terrain == MOUNTAIN and "mountain" in adjacency_config:
                    bonus = adjacency_config["mountain"]
                    self._add_bonus(bonuses, bonus)

                elif terrain == JUNGLE and "jungle" in adjacency_config:
                    bonus = adjacency_config["jungle"]
                    self._add_bonus(bonuses, bonus)

                elif terrain == FOREST and "forest" in adjacency_config:
                    bonus = adjacency_config["forest"]
                    self._add_bonus(bonuses, bonus)

                elif terrain == BEACH and "beach" in adjacency_config:
                    bonus = adjacency_config["beach"]
                    self._add_bonus(bonuses, bonus)

                elif terrain == OCEAN and "ocean" in adjacency_config:
                    bonus = adjacency_config["ocean"]
                    self._add_bonus(bonuses, bonus)

                # Check for adjacent districts
                for other_district in districts:
                    if other_district.position == (nc, nr) and other_district.completed:
                        district_bonuses = adjacency_config.get("district", {})
                        if other_district.district_type in district_bonuses:
                            bonus = district_bonuses[other_district.district_type]
                            self._add_bonus(bonuses, bonus)

        self.adjacency_bonus = bonuses
        return bonuses

    def _add_bonus(self, bonuses: dict, amount: float):
        """Helper to add bonus to the primary yield type of this district."""
        # Determine primary yield from base_yields
        base_yields = self.config.get("base_yields", {})
        if base_yields:
            primary_yield = list(base_yields.keys())[0]
            bonuses[primary_yield] = bonuses.get(primary_yield, 0) + amount

    def can_add_building(self, building_name: str, unlocked_techs: Set[str],
                        resources: dict) -> Tuple[bool, str]:
        """
        Check if a building can be added to this district.

        Args:
            building_name: Name of the building to add
            unlocked_techs: Set of technology names the player has unlocked
            resources: Dict of available resources (production, gold, etc.)

        Returns:
            (can_build, reason) tuple
        """
        if not self.completed:
            return False, "District not yet completed"

        # Find building in district's building list
        building_def = None
        for bldg in self.config["buildings"]:
            if bldg["name"] == building_name:
                building_def = bldg
                break

        if not building_def:
            return False, f"{building_name} cannot be built in {self.name}"

        # Check if already built
        if any(b["name"] == building_name for b in self.buildings):
            return False, f"{building_name} already built"

        # Check tech requirement
        required_tech = building_def.get("unlocked_by")
        if required_tech and required_tech not in unlocked_techs:
            return False, f"Requires technology: {required_tech}"

        # Check prerequisite building
        required_building = building_def.get("requires_building")
        if required_building:
            if not any(b["name"] == required_building for b in self.buildings):
                return False, f"Requires building: {required_building}"

        # Check resource costs
        costs = building_def.get("cost", {})
        for resource, amount in costs.items():
            if resources.get(resource, 0) < amount:
                return False, f"Insufficient {resource}: need {amount}, have {resources.get(resource, 0)}"

        return True, "Can build"

    def add_building(self, building_name: str) -> bool:
        """
        Add a building to this district.

        Args:
            building_name: Name of building to add

        Returns:
            True if successful, False otherwise
        """
        # Find building definition
        building_def = None
        for bldg in self.config["buildings"]:
            if bldg["name"] == building_name:
                building_def = bldg
                break

        if not building_def:
            return False

        if any(b["name"] == building_name for b in self.buildings):
            return False

        self.buildings.append(building_def.copy())
        return True

    def get_total_yields(self) -> Dict[str, float]:
        """
        Calculate total yields from district + adjacency + buildings.

        Returns:
            Dict of yield_type -> total_amount
        """
        yields = {}

        # Base district yields
        for yield_type, amount in self.config.get("base_yields", {}).items():
            yields[yield_type] = yields.get(yield_type, 0) + amount

        # Adjacency bonuses
        for yield_type, amount in self.adjacency_bonus.items():
            yields[yield_type] = yields.get(yield_type, 0) + amount

        # Building yields
        for building in self.buildings:
            for yield_type, amount in building.get("yields", {}).items():
                yields[yield_type] = yields.get(yield_type, 0) + amount

        return yields

    def get_display_info(self) -> str:
        """Get formatted string for displaying district info."""
        info = [f"{self.name}"]

        if not self.completed:
            info.append(f"  [Under Construction: {self.construction_progress}%]")

        yields = self.get_total_yields()
        if yields:
            yield_strs = []
            for yield_type, amount in sorted(yields.items()):
                yield_strs.append(f"+{amount:.1f} {yield_type}")
            info.append(f"  Yields: {', '.join(yield_strs)}")

        if self.adjacency_bonus:
            bonus_strs = []
            for yield_type, amount in sorted(self.adjacency_bonus.items()):
                bonus_strs.append(f"+{amount:.1f} {yield_type} (adjacency)")
            info.append(f"  Bonuses: {', '.join(bonus_strs)}")

        if self.buildings:
            info.append(f"  Buildings ({len(self.buildings)}):")
            for bldg in self.buildings:
                info.append(f"    - {bldg['name']}")

        return "\n".join(info)


# ---------------------------------------------------------------------------
# District Placement Validation
# ---------------------------------------------------------------------------
class DistrictPlacementValidator:
    """Validates district placement according to game rules."""

    @staticmethod
    def can_place_district(district_type: str, position: Tuple[int, int],
                          village: dict, grid: List[List[int]],
                          existing_districts: List[District],
                          improvements: dict,
                          unlocked_techs: Set[str]) -> Tuple[bool, str]:
        """
        Check if a district can be placed at the given position.

        Args:
            district_type: Type of district to place
            position: (col, row) position
            village: Village that owns this territory
            grid: 2D terrain grid
            existing_districts: List of already placed districts
            improvements: Dict of tile improvements
            unlocked_techs: Set of unlocked technologies

        Returns:
            (can_place, reason) tuple
        """
        col, row = position

        # Check if district type exists
        if district_type not in DISTRICTS:
            return False, "Invalid district type"

        district_config = DISTRICTS[district_type]

        # Check tech requirement
        required_tech = district_config.get("unlocked_by")
        if required_tech and required_tech not in unlocked_techs:
            return False, f"Requires technology: {required_tech}"

        # Check if in village territory
        if position not in village.get("territory", set()):
            return False, "Must be within village territory"

        # Check population limit (1 district per 5 population)
        village_districts = [d for d in existing_districts if d.village == village]
        max_districts = village.get("pop", 0) // 5
        if len(village_districts) >= max_districts:
            return False, f"Population too low (need {(len(village_districts) + 1) * 5} pop)"

        # Check if tile is already occupied by district
        if any(d.position == position for d in existing_districts):
            return False, "Tile already has a district"

        # Check if tile has an improvement
        if position in improvements:
            return False, "Tile already has an improvement"

        # Check terrain validity
        terrain = grid[row][col]
        placement_rules = district_config.get("placement_rules", {})

        # Check avoid terrain
        if terrain in placement_rules.get("avoid_terrain", []):
            terrain_names = {OCEAN: "ocean", BEACH: "beach", FOREST: "forest",
                           JUNGLE: "jungle", MOUNTAIN: "mountain"}
            return False, f"Cannot build on {terrain_names.get(terrain, 'this terrain')}"

        # Check coastal requirement (for Harbor)
        if placement_rules.get("coastal_only", False):
            is_coastal = DistrictPlacementValidator._is_coastal(position, grid)
            if not is_coastal:
                return False, "Must be adjacent to ocean"

        # Check if village center
        if village.get("pos") == position:
            return False, "Cannot build on village center"

        return True, "Valid placement"

    @staticmethod
    def _is_coastal(position: Tuple[int, int], grid: List[List[int]]) -> bool:
        """Check if a position is adjacent to ocean."""
        col, row = position
        for dc in [-1, 0, 1]:
            for dr in [-1, 0, 1]:
                if dc == 0 and dr == 0:
                    continue
                nc, nr = col + dc, row + dr
                if 0 <= nc < len(grid[0]) and 0 <= nr < len(grid):
                    if grid[nr][nc] == OCEAN:
                        return True
        return False


# ---------------------------------------------------------------------------
# District Manager
# ---------------------------------------------------------------------------
class DistrictManager:
    """Manages all districts in the game."""

    def __init__(self):
        self.districts = []

    def add_district(self, district_type: str, position: Tuple[int, int],
                    village: dict, grid: List[List[int]],
                    improvements: dict, unlocked_techs: Set[str]) -> Tuple[bool, str, Optional[District]]:
        """
        Add a new district if placement is valid.

        Returns:
            (success, message, district) tuple
        """
        can_place, reason = DistrictPlacementValidator.can_place_district(
            district_type, position, village, grid, self.districts,
            improvements, unlocked_techs
        )

        if not can_place:
            return False, reason, None

        district = District(district_type, position, village)
        district.completed = True  # Instant completion for now
        district.calculate_adjacency_bonus(grid, self.districts)
        self.districts.append(district)

        # Recalculate adjacency for all districts (new district might affect others)
        for d in self.districts:
            d.calculate_adjacency_bonus(grid, self.districts)

        return True, f"{district.name} built successfully!", district

    def get_district_at(self, position: Tuple[int, int]) -> Optional[District]:
        """Get district at specific position, if any."""
        for district in self.districts:
            if district.position == position:
                return district
        return None

    def get_village_districts(self, village: dict) -> List[District]:
        """Get all districts belonging to a village."""
        return [d for d in self.districts if d.village == village]

    def calculate_total_yields(self, village: dict) -> Dict[str, float]:
        """Calculate total yields from all of a village's districts."""
        total_yields = {}
        for district in self.get_village_districts(village):
            if district.completed:
                yields = district.get_total_yields()
                for yield_type, amount in yields.items():
                    total_yields[yield_type] = total_yields.get(yield_type, 0) + amount
        return total_yields


# ---------------------------------------------------------------------------
# Rendering Helpers
# ---------------------------------------------------------------------------
def get_district_sprite_char(district_type: str) -> str:
    """
    Get a single character representation for a district type.
    Useful for text-based or minimal rendering.
    """
    sprites = {
        DISTRICT_RESEARCH: "R",
        DISTRICT_ECONOMIC: "$",
        DISTRICT_MILITARY: "M",
        DISTRICT_HOUSING: "H",
        DISTRICT_INDUSTRIAL: "I",
        DISTRICT_CULTURAL: "C",
        DISTRICT_HARBOR: "~",
    }
    return sprites.get(district_type, "D")


def draw_district_tile(surf, x: int, y: int, district: District, tile_size: int = 24):
    """
    Draw a district on a pygame surface.

    Args:
        surf: Pygame surface to draw on
        x: X pixel position
        y: Y pixel position
        district: District instance to draw
        tile_size: Size of the tile in pixels
    """
    import pygame

    color = district.color

    # Draw filled square with district color
    rect = pygame.Rect(x + 2, y + 2, tile_size - 4, tile_size - 4)
    pygame.draw.rect(surf, color, rect)
    pygame.draw.rect(surf, tuple(max(0, c - 40) for c in color), rect, 2)

    # Draw icon/symbol based on district type
    center_x = x + tile_size // 2
    center_y = y + tile_size // 2

    if district.district_type == DISTRICT_RESEARCH:
        # Draw beaker/flask
        pygame.draw.circle(surf, (240, 240, 255), (center_x, center_y - 2), 4)
        pygame.draw.line(surf, (240, 240, 255), (center_x, center_y + 2),
                        (center_x, center_y + 6), 2)

    elif district.district_type == DISTRICT_ECONOMIC:
        # Draw coin/dollar sign
        pygame.draw.circle(surf, (255, 240, 100), (center_x, center_y), 5, 2)
        pygame.draw.line(surf, (255, 240, 100), (center_x, center_y - 4),
                        (center_x, center_y + 4), 2)

    elif district.district_type == DISTRICT_MILITARY:
        # Draw shield
        points = [
            (center_x, center_y - 5),
            (center_x - 4, center_y - 2),
            (center_x - 4, center_y + 2),
            (center_x, center_y + 5),
            (center_x + 4, center_y + 2),
            (center_x + 4, center_y - 2),
        ]
        pygame.draw.polygon(surf, (255, 200, 200), points, 2)

    elif district.district_type == DISTRICT_HOUSING:
        # Draw house
        house_w = 8
        house_x = center_x - house_w // 2
        house_y = center_y - 2
        pygame.draw.rect(surf, (200, 255, 200),
                        pygame.Rect(house_x, house_y, house_w, 6))
        pygame.draw.polygon(surf, (200, 255, 200),
                          [(house_x + house_w//2, house_y - 3),
                           (house_x, house_y),
                           (house_x + house_w, house_y)])

    elif district.district_type == DISTRICT_INDUSTRIAL:
        # Draw factory/gear
        pygame.draw.circle(surf, (220, 200, 255), (center_x, center_y), 4, 2)
        for angle in [0, 90, 180, 270]:
            rad = math.radians(angle)
            dx = int(math.cos(rad) * 5)
            dy = int(math.sin(rad) * 5)
            pygame.draw.circle(surf, (220, 200, 255),
                             (center_x + dx, center_y + dy), 2)

    elif district.district_type == DISTRICT_CULTURAL:
        # Draw theater masks
        pygame.draw.circle(surf, (255, 220, 180), (center_x - 2, center_y), 3, 2)
        pygame.draw.circle(surf, (255, 220, 180), (center_x + 2, center_y), 3, 2)

    elif district.district_type == DISTRICT_HARBOR:
        # Draw anchor
        pygame.draw.circle(surf, (180, 220, 255), (center_x, center_y - 2), 2, 1)
        pygame.draw.line(surf, (180, 220, 255), (center_x, center_y),
                        (center_x, center_y + 5), 2)
        pygame.draw.line(surf, (180, 220, 255), (center_x - 3, center_y + 3),
                        (center_x + 3, center_y + 3), 2)


# ---------------------------------------------------------------------------
# Helper Functions
# ---------------------------------------------------------------------------
def get_available_districts(unlocked_techs: Set[str]) -> List[str]:
    """
    Get list of district types available based on unlocked technologies.

    Args:
        unlocked_techs: Set of technology names

    Returns:
        List of available district type constants
    """
    available = []
    for district_type, config in DISTRICTS.items():
        required_tech = config.get("unlocked_by")
        if not required_tech or required_tech in unlocked_techs:
            available.append(district_type)
    return available


def calculate_district_cost(district_type: str, num_existing_districts: int,
                           game_speed_multiplier: float = 1.0) -> Dict[str, int]:
    """
    Calculate the cost of a district, scaling with number already built.

    Args:
        district_type: Type of district
        num_existing_districts: Number of this district type already built
        game_speed_multiplier: Multiplier based on game speed

    Returns:
        Dict of resource -> cost
    """
    base_cost = DISTRICTS[district_type]["cost"].copy()

    # Scale cost based on number built (like Civ 6)
    scale = 1.0 + (num_existing_districts * 0.15)  # +15% per existing district

    scaled_cost = {}
    for resource, amount in base_cost.items():
        scaled_cost[resource] = int(amount * scale * game_speed_multiplier)

    return scaled_cost


def get_district_summary(district_type: str) -> str:
    """Get a formatted summary of a district type."""
    config = DISTRICTS[district_type]

    lines = [
        f"=== {config['name']} ===",
        f"Description: {config['description']}",
        f"Unlocked by: {config['unlocked_by']}",
        "",
        "Base Cost:",
    ]

    for resource, amount in config['cost'].items():
        lines.append(f"  {resource.capitalize()}: {amount}")

    lines.append("")
    lines.append("Base Yields:")
    for yield_type, amount in config['base_yields'].items():
        lines.append(f"  +{amount} {yield_type.capitalize()}")

    if config.get('adjacency'):
        lines.append("")
        lines.append("Adjacency Bonuses:")
        for terrain, bonus in config['adjacency'].items():
            if terrain != 'district':
                lines.append(f"  +{bonus} per adjacent {terrain}")

    lines.append("")
    lines.append(f"Buildings: {len(config['buildings'])}")
    for bldg in config['buildings']:
        lines.append(f"  - {bldg['name']} (unlocked by {bldg['unlocked_by']})")

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Example Usage
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    # Example: Creating and using districts
    print("TropicRealms District System")
    print("=" * 60)

    # Mock data for testing
    test_village = {
        "pos": (10, 10),
        "pop": 25,
        "territory": {(10, 10), (11, 10), (10, 11), (9, 10), (10, 9), (11, 11)}
    }

    test_grid = [[BEACH] * 20 for _ in range(20)]
    test_grid[10][10] = FOREST
    test_grid[11][11] = MOUNTAIN
    test_grid[9][10] = JUNGLE

    unlocked_techs = {"Writing", "Currency", "Bronze Working", "Pottery"}
    improvements = {}

    # Create district manager
    manager = DistrictManager()

    # Try to place a Research Campus
    success, msg, district = manager.add_district(
        DISTRICT_RESEARCH, (11, 10), test_village, test_grid, improvements, unlocked_techs
    )
    print(f"\nPlacing Research Campus: {msg}")
    if success:
        print(district.get_display_info())

    # Try to add a building
    if district:
        can_build, reason = district.can_add_building("Library", unlocked_techs,
                                                      {"production": 100, "gold": 50})
        print(f"\nCan build Library: {reason}")
        if can_build:
            district.add_building("Library")
            print("Library built!")
            print(district.get_display_info())

    # Print available districts
    print("\n" + "=" * 60)
    print("Available Districts:")
    for dtype in get_available_districts(unlocked_techs):
        print(f"  - {DISTRICTS[dtype]['name']}")

    # Print district summary
    print("\n" + "=" * 60)
    print(get_district_summary(DISTRICT_RESEARCH))
