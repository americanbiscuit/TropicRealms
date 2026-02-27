"""
TropicRealms - Fantasy Race System
Inspired by Skyrim, D&D, and The Hobbit

Provides 5 unique playable races with distinct bonuses, units, buildings, and playstyles.
Each race offers a different strategic advantage and aesthetic theme.
"""

from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, field
from enum import Enum


class TerrainType(Enum):
    """Terrain types that races may have preferences or bonuses for"""
    PLAINS = "Plains"
    GRASSLAND = "Grassland"
    FOREST = "Forest"
    HILLS = "Hills"
    MOUNTAINS = "Mountains"
    DESERT = "Desert"
    TUNDRA = "Tundra"
    COAST = "Coast"
    OCEAN = "Ocean"


class UnitType(Enum):
    """Base unit types that can be replaced by unique units"""
    WARRIOR = "Warrior"
    ARCHER = "Archer"
    SWORDSMAN = "Swordsman"
    CROSSBOWMAN = "Crossbowman"
    SCOUT = "Scout"
    SPEARMAN = "Spearman"
    CAVALRY = "Cavalry"


@dataclass
class UniqueUnit:
    """Defines a race's unique military unit"""
    name: str
    replaces: Optional[UnitType]  # None if it's a completely unique unit
    description: str
    base_strength: int
    base_cost: int
    movement: int
    special_abilities: List[str]
    bonuses: Dict[str, Any]
    unlock_tech: Optional[str] = None
    sprite_color: Tuple[int, int, int] = (255, 255, 255)

    def get_combat_strength(self, context: Dict[str, Any] = None) -> int:
        """Calculate combat strength based on context (terrain, defending, etc.)"""
        strength = self.base_strength

        if context:
            # Apply conditional bonuses
            if "attacking" in self.bonuses and context.get("attacking", False):
                strength += self.bonuses["attacking"]
            if "defending" in self.bonuses and context.get("defending", False):
                strength += self.bonuses["defending"]
            if "terrain" in context:
                terrain_bonus = self.bonuses.get(f"terrain_{context['terrain']}", 0)
                strength += terrain_bonus

        return strength


@dataclass
class UniqueBuilding:
    """Defines a race's unique building"""
    name: str
    replaces: Optional[str]  # Building it replaces, or None if unique
    description: str
    cost: int
    maintenance: int
    yields: Dict[str, float]  # food, production, gold, science, culture, faith
    special_effects: List[str]
    unlock_tech: Optional[str] = None
    requires_terrain: Optional[List[TerrainType]] = None

    def get_yields(self, city_context: Dict[str, Any] = None) -> Dict[str, float]:
        """Calculate yields based on city context"""
        base_yields = self.yields.copy()

        if city_context and "terrain_bonuses" in self.yields:
            # Apply terrain-based bonuses
            for terrain, bonus in self.yields.get("terrain_bonuses", {}).items():
                if city_context.get(f"has_{terrain}", False):
                    for yield_type, value in bonus.items():
                        base_yields[yield_type] = base_yields.get(yield_type, 0) + value

        return base_yields


@dataclass
class RaceBonuses:
    """Civilization-wide bonuses for a race"""
    # Economic bonuses
    gold_per_turn: float = 0
    gold_percentage: float = 0  # Multiplicative bonus
    production_percentage: float = 0
    food_percentage: float = 0

    # Scientific bonuses
    science_per_turn: float = 0
    science_percentage: float = 0

    # Cultural bonuses
    culture_per_turn: float = 0
    culture_percentage: float = 0

    # Military bonuses
    combat_strength_all_units: int = 0
    experience_gain: float = 0
    unit_production_discount: float = 0  # Percentage

    # Diplomatic bonuses
    diplomatic_favor: int = 0
    trade_route_capacity: int = 0
    trade_route_gold: float = 0

    # City bonuses
    city_growth_rate: float = 0
    city_happiness: int = 0
    city_defense: int = 0
    building_production_discount: float = 0

    # Terrain bonuses
    terrain_bonuses: Dict[str, Dict[str, float]] = field(default_factory=dict)

    # Special abilities
    special_abilities: List[str] = field(default_factory=list)


@dataclass
class StartingBonuses:
    """What the race starts with at game beginning"""
    gold: int = 0
    science: int = 0
    culture: int = 0
    faith: int = 0
    extra_settler: bool = False
    extra_warrior: bool = False
    extra_worker: bool = False
    extra_scout: bool = False
    free_tech: Optional[str] = None
    free_civic: Optional[str] = None


class Race:
    """Represents a playable civilization race"""

    def __init__(
        self,
        name: str,
        description: str,
        lore: str,
        bonuses: RaceBonuses,
        unique_units: List[UniqueUnit],
        unique_buildings: List[UniqueBuilding],
        starting_bonuses: StartingBonuses,
        colors: Dict[str, Tuple[int, int, int]],
        preferred_terrain: List[TerrainType],
        playstyle_tags: List[str]
    ):
        self.name = name
        self.description = description
        self.lore = lore
        self.bonuses = bonuses
        self.unique_units = {unit.name: unit for unit in unique_units}
        self.unique_buildings = {building.name: building for building in unique_buildings}
        self.starting_bonuses = starting_bonuses
        self.colors = colors
        self.preferred_terrain = preferred_terrain
        self.playstyle_tags = playstyle_tags

    def apply_bonuses_to_yields(self, base_yields: Dict[str, float], context: Dict[str, Any] = None) -> Dict[str, float]:
        """
        Apply racial bonuses to base yields

        Args:
            base_yields: Dictionary of yield types to base values
            context: Optional context (terrain type, city info, etc.)

        Returns:
            Modified yields dictionary
        """
        modified_yields = base_yields.copy()

        # Apply flat bonuses
        modified_yields["gold"] = modified_yields.get("gold", 0) + self.bonuses.gold_per_turn
        modified_yields["science"] = modified_yields.get("science", 0) + self.bonuses.science_per_turn
        modified_yields["culture"] = modified_yields.get("culture", 0) + self.bonuses.culture_per_turn

        # Apply percentage bonuses
        if self.bonuses.gold_percentage:
            modified_yields["gold"] = modified_yields.get("gold", 0) * (1 + self.bonuses.gold_percentage / 100)
        if self.bonuses.production_percentage:
            modified_yields["production"] = modified_yields.get("production", 0) * (1 + self.bonuses.production_percentage / 100)
        if self.bonuses.food_percentage:
            modified_yields["food"] = modified_yields.get("food", 0) * (1 + self.bonuses.food_percentage / 100)
        if self.bonuses.science_percentage:
            modified_yields["science"] = modified_yields.get("science", 0) * (1 + self.bonuses.science_percentage / 100)
        if self.bonuses.culture_percentage:
            modified_yields["culture"] = modified_yields.get("culture", 0) * (1 + self.bonuses.culture_percentage / 100)

        # Apply terrain-specific bonuses
        if context and "terrain" in context:
            terrain = context["terrain"]
            if terrain in self.bonuses.terrain_bonuses:
                for yield_type, bonus in self.bonuses.terrain_bonuses[terrain].items():
                    modified_yields[yield_type] = modified_yields.get(yield_type, 0) + bonus

        return modified_yields

    def get_unique_units(self) -> Dict[str, UniqueUnit]:
        """Get all unique units for this race"""
        return self.unique_units.copy()

    def get_unique_buildings(self) -> Dict[str, UniqueBuilding]:
        """Get all unique buildings for this race"""
        return self.unique_buildings.copy()

    def can_build_unique(self, building_name: str) -> bool:
        """Check if this race can build a specific unique building"""
        return building_name in self.unique_buildings

    def can_train_unique(self, unit_name: str) -> bool:
        """Check if this race can train a specific unique unit"""
        return unit_name in self.unique_units

    def get_unit_cost(self, base_cost: int, unit_name: str = None) -> int:
        """Calculate unit cost with racial bonuses applied"""
        discount = self.bonuses.unit_production_discount
        return int(base_cost * (1 - discount / 100))

    def get_building_cost(self, base_cost: int, building_name: str = None) -> int:
        """Calculate building cost with racial bonuses applied"""
        discount = self.bonuses.building_production_discount
        return int(base_cost * (1 - discount / 100))


# ============================================================================
# RACE DEFINITIONS
# ============================================================================

def create_human_race() -> Race:
    """
    HUMANS - The Adaptable Diplomats

    Versatile and ambitious, humans excel at commerce and diplomacy.
    They form strong trade networks and adapt to any situation.
    """

    unique_units = [
        UniqueUnit(
            name="Crusader",
            replaces=UnitType.SWORDSMAN,
            description="Elite human warriors blessed by divine purpose. Superior to standard swordsmen in combat.",
            base_strength=38,  # Standard swordsman is 36
            base_cost=140,
            movement=2,
            special_abilities=[
                "Convert adjacent enemy units on kill (5% chance)",
                "+5 combat strength when fighting non-Human units"
            ],
            bonuses={"vs_non_human": 5, "attacking": 2},
            unlock_tech="Iron Working",
            sprite_color=(200, 180, 140)
        )
    ]

    unique_buildings = [
        UniqueBuilding(
            name="Trade Guild",
            replaces="Market",
            description="A sophisticated merchant organization that maximizes profits from trade routes.",
            cost=100,  # Market costs 120
            maintenance=2,
            yields={
                "gold": 4,
                "trade_route_gold": 3,  # +3 gold per trade route
            },
            special_effects=[
                "+1 Trade Route capacity",
                "+25% gold from trade routes originating from this city"
            ],
            unlock_tech="Currency"
        )
    ]

    bonuses = RaceBonuses(
        gold_per_turn=2,
        diplomatic_favor=3,
        trade_route_capacity=1,
        trade_route_gold=2.0,
        special_abilities=[
            "Start with additional Trade Route capacity",
            "+1 Economic policy slot in all governments",
            "Can see 1 tile further with all units"
        ]
    )

    starting_bonuses = StartingBonuses(
        gold=50,
        science=10,
        extra_scout=True
    )

    return Race(
        name="Human",
        description="Adaptable diplomats and master traders",
        lore=(
            "The race of men, short-lived but ambitious, have spread across the realms through "
            "their adaptability and cunning. Where elves see centuries, humans see urgency. "
            "Their cities bustle with trade, their councils echo with debate, and their "
            "merchants venture where others fear to tread. Though individually weak, "
            "their cooperation and versatility make them a force to be reckoned with."
        ),
        bonuses=bonuses,
        unique_units=unique_units,
        unique_buildings=unique_buildings,
        starting_bonuses=starting_bonuses,
        colors={
            "primary": (70, 130, 180),    # Steel Blue
            "secondary": (210, 180, 140),  # Tan
            "accent": (184, 134, 11)       # Dark Goldenrod
        },
        preferred_terrain=[TerrainType.PLAINS, TerrainType.GRASSLAND, TerrainType.COAST],
        playstyle_tags=["Diplomatic", "Economic", "Versatile", "Balanced"]
    )


def create_elf_race() -> Race:
    """
    ELVES - The Ancient Scholars

    Immortal and wise, elves pursue knowledge and beauty.
    They thrive in forests and excel at science and culture.
    """

    unique_units = [
        UniqueUnit(
            name="Ranger",
            replaces=UnitType.ARCHER,
            description="Master archers who blend seamlessly with the forest, striking from the shadows.",
            base_strength=30,  # Standard archer is 25
            base_cost=50,
            movement=2,
            special_abilities=[
                "+1 Range (3 total)",
                "+10 combat strength in Forest or Jungle terrain",
                "Can move after attacking",
                "Ignores terrain movement penalties"
            ],
            bonuses={
                "terrain_Forest": 10,
                "terrain_Jungle": 10,
                "range": 1
            },
            unlock_tech="Archery",
            sprite_color=(100, 200, 100)
        )
    ]

    unique_buildings = [
        UniqueBuilding(
            name="Ancient Library",
            replaces="Library",
            description="A repository of millennial elven wisdom, combining scientific knowledge with cultural heritage.",
            cost=80,  # Library costs 90
            maintenance=1,
            yields={
                "science": 3,
                "culture": 2,
                "great_scientist_points": 1,
                "great_writer_points": 1
            },
            special_effects=[
                "+1 Science per 2 citizens in this city",
                "+1 Culture per Forest or Jungle tile worked by this city",
                "Provides +2 Science for each adjacent Wonder"
            ],
            unlock_tech="Writing"
        )
    ]

    bonuses = RaceBonuses(
        science_percentage=10,
        culture_per_turn=2,
        terrain_bonuses={
            "Forest": {"food": 1, "culture": 1},
            "Jungle": {"food": 1, "science": 1}
        },
        special_abilities=[
            "Forest and Jungle tiles provide +1 Food",
            "Can build Quarries on Forest tiles without removing them",
            "+50% Production toward Theater Square and Campus districts"
        ]
    )

    starting_bonuses = StartingBonuses(
        science=20,
        culture=15,
        free_tech="Archery"
    )

    return Race(
        name="Elf",
        description="Ancient scholars who harmonize with nature",
        lore=(
            "The Firstborn, blessed with immortality and grace, remember the world's creation. "
            "Their spires rise elegantly from ancient forests, where song and scholarship intertwine. "
            "Time moves differently for the elves; they perfect arts over centuries that humans "
            "barely glimpse in lifetimes. Their archers never miss, their scholars never forget, "
            "and their beauty never fades. Yet their numbers dwindle, for they tire of the "
            "mortal world's chaos and yearn for distant, peaceful shores."
        ),
        bonuses=bonuses,
        unique_units=unique_units,
        unique_buildings=unique_buildings,
        starting_bonuses=starting_bonuses,
        colors={
            "primary": (34, 139, 34),     # Forest Green
            "secondary": (218, 165, 32),   # Goldenrod
            "accent": (240, 248, 255)      # Alice Blue
        },
        preferred_terrain=[TerrainType.FOREST, TerrainType.GRASSLAND, TerrainType.PLAINS],
        playstyle_tags=["Scientific", "Cultural", "Defensive", "Peaceful"]
    )


def create_orc_race() -> Race:
    """
    ORCS - The Warborn Conquerors

    Bred for battle, orcs dominate through might and numbers.
    Their war machine is unmatched in raw power and aggression.
    """

    unique_units = [
        UniqueUnit(
            name="Berserker",
            replaces=UnitType.WARRIOR,
            description="Fearsome orc warriors who grow stronger as they attack, crushing enemies with brutal force.",
            base_strength=25,  # Standard warrior is 20
            base_cost=35,
            movement=2,
            special_abilities=[
                "+7 combat strength when attacking (total 32)",
                "Heals 5 HP after destroying an enemy unit",
                "Ignores enemy zone of control",
                "-2 combat strength when defending"
            ],
            bonuses={
                "attacking": 7,
                "defending": -2,
                "heal_on_kill": 5
            },
            unlock_tech=None,  # Available from start
            sprite_color=(139, 0, 0)
        )
    ]

    unique_buildings = [
        UniqueBuilding(
            name="War Forge",
            replaces="Barracks",
            description="A massive forge where weapons of war are crafted day and night, churning out warriors at frightening speed.",
            cost=70,  # Barracks costs 90
            maintenance=1,
            yields={
                "production": 2,
                "experience_for_units": 25
            },
            special_effects=[
                "+50% Production toward military units in this city",
                "Newly trained melee units gain +5 combat strength for 10 turns",
                "-25% maintenance cost for units produced in this city"
            ],
            unlock_tech="Bronze Working"
        )
    ]

    bonuses = RaceBonuses(
        production_percentage=10,
        combat_strength_all_units=2,
        unit_production_discount=20,
        experience_gain=25,
        special_abilities=[
            "+2 Combat Strength for all units",
            "+20% Production toward all military units",
            "Units gain experience 25% faster",
            "Can enter enemy territory without Open Borders"
        ]
    )

    starting_bonuses = StartingBonuses(
        extra_warrior=True,
        extra_warrior=True,  # Gets 2 extra warriors
        gold=20
    )

    return Race(
        name="Orc",
        description="Warborn conquerors who dominate through might",
        lore=(
            "Born in darkness and bred for war, the orcish hordes sweep across the land like "
            "a green tide. Their fortresses belch smoke as forges work ceaselessly, churning "
            "out weapons and armor. Orc warriors know no fear, only the thrill of battle and "
            "the glory of conquest. Their shamans chant war-songs that echo across valleys, "
            "and their warlords lead from the front, axes raised high. Weakness is death, "
            "strength is life, and only the strong deserve to rule."
        ),
        bonuses=bonuses,
        unique_units=unique_units,
        unique_buildings=unique_buildings,
        starting_bonuses=starting_bonuses,
        colors={
            "primary": (60, 80, 40),      # Dark Olive
            "secondary": (139, 0, 0),      # Dark Red
            "accent": (105, 105, 105)      # Dim Gray
        },
        preferred_terrain=[TerrainType.HILLS, TerrainType.PLAINS, TerrainType.MOUNTAINS],
        playstyle_tags=["Military", "Aggressive", "Production", "Domination"]
    )


def create_dwarf_race() -> Race:
    """
    DWARVES - The Mountain Lords

    Master craftsmen dwelling in mountain halls, dwarves are unmatched
    in production and defense. Their underground cities are impregnable fortresses.
    """

    unique_units = [
        UniqueUnit(
            name="Axe Thrower",
            replaces=UnitType.CROSSBOWMAN,
            description="Dwarven warriors wielding heavy throwing axes that shatter armor and formations.",
            base_strength=32,  # Standard crossbowman is 30
            base_cost=140,
            movement=2,
            special_abilities=[
                "+10 combat strength vs armored units",
                "+5 combat strength when defending",
                "Attacks ignore 50% of enemy armor",
                "Double production speed in cities with Hills"
            ],
            bonuses={
                "vs_armored": 10,
                "defending": 5,
                "terrain_Hills": 3,
                "armor_penetration": 50
            },
            unlock_tech="Machinery",
            sprite_color=(139, 69, 19)
        )
    ]

    unique_buildings = [
        UniqueBuilding(
            name="Mine Network",
            replaces="Workshop",
            description="An extensive network of mines and tunnels that extract every resource from the mountain's depths.",
            cost=140,  # Workshop costs 195
            maintenance=2,
            yields={
                "production": 3,
                "gold": 2
            },
            special_effects=[
                "+1 Production for each Hill tile worked by this city",
                "+2 Production for each Mine in this city",
                "+1 Production for each strategic resource improved in this city",
                "Mountain tiles provide +1 Production and +1 Gold"
            ],
            unlock_tech="Apprenticeship",
            requires_terrain=[TerrainType.HILLS]
        )
    ]

    bonuses = RaceBonuses(
        production_percentage=15,
        city_defense=5,
        terrain_bonuses={
            "Hills": {"production": 1, "gold": 1},
            "Mountains": {"production": 2, "science": 1}
        },
        special_abilities=[
            "+15% Production in all cities",
            "+5 Combat Strength when defending in Hills or Mountains",
            "Mountains provide +2 Production, +1 Science",
            "Can build districts and improvements on Mountain tiles adjacent to Hills",
            "Mines provide +1 Production"
        ]
    )

    starting_bonuses = StartingBonuses(
        production=20,
        extra_worker=True,
        gold=30
    )

    return Race(
        name="Dwarf",
        description="Mountain lords, master craftsmen and miners",
        lore=(
            "Deep beneath the mountains, where stone meets sky no more, the dwarven kingdoms "
            "carve their legacy into living rock. Their halls echo with the ring of hammer "
            "on anvil, their vaults overflow with treasures of the deep earth. Dwarven smiths "
            "forge weapons of legendary quality, their miners extract riches where others see "
            "only stone, and their warriors stand as unyielding as the mountains themselves. "
            "They are slow to trust and quick to grudge, but their word is as solid as bedrock "
            "and their loyalty unbreakable."
        ),
        bonuses=bonuses,
        unique_units=unique_units,
        unique_buildings=unique_buildings,
        starting_bonuses=starting_bonuses,
        colors={
            "primary": (139, 69, 19),      # Saddle Brown
            "secondary": (192, 192, 192),  # Silver
            "accent": (255, 140, 0)        # Dark Orange
        },
        preferred_terrain=[TerrainType.HILLS, TerrainType.MOUNTAINS, TerrainType.PLAINS],
        playstyle_tags=["Production", "Defensive", "Economic", "Turtle"]
    )


def create_halfling_race() -> Race:
    """
    HALFLINGS - The Peaceful Gardeners

    Small in stature but great in spirit, halflings focus on growth,
    happiness, and prosperity. Their peaceful nature masks surprising resilience.
    """

    unique_units = [
        UniqueUnit(
            name="Shireling Scout",
            replaces=None,  # Completely unique unit
            description="Swift and stealthy halfling explorers who excel at reconnaissance and evasion.",
            base_strength=10,  # Weak in combat
            base_cost=25,
            movement=4,  # Very fast!
            special_abilities=[
                "+2 Movement (4 total)",
                "Invisible to enemies unless adjacent",
                "Ignores terrain movement costs",
                "Can enter neutral and enemy territory without declaring war",
                "+5 Gold when discovering Natural Wonders or City-States"
            ],
            bonuses={
                "movement": 4,
                "stealth": True,
                "exploration_bonus": 5
            },
            unlock_tech="Animal Husbandry",
            sprite_color=(139, 195, 74)
        )
    ]

    unique_buildings = [
        UniqueBuilding(
            name="Great Feast Hall",
            replaces="Granary",
            description="A joyous gathering place where halflings celebrate life with food, drink, and merriment.",
            cost=50,  # Granary costs 65
            maintenance=1,
            yields={
                "food": 3,
                "happiness": 2,
                "housing": 2
            },
            special_effects=[
                "+1 Food for each Farm worked by this city",
                "+2 Happiness (Amenities) in this city",
                "+15% Food growth rate in this city",
                "Increases population growth by 10%",
                "+1 Housing for every 4 citizens"
            ],
            unlock_tech="Pottery"
        )
    ]

    bonuses = RaceBonuses(
        food_percentage=20,
        city_growth_rate=15,
        city_happiness=3,
        gold_per_turn=1,
        terrain_bonuses={
            "Grassland": {"food": 1},
            "Plains": {"food": 1, "gold": 1}
        },
        special_abilities=[
            "+20% Food in all cities",
            "+3 Happiness (Amenities) in all cities",
            "Farms provide +1 Food",
            "Can build Farms on Grassland and Plains without fresh water",
            "+50% faster population growth",
            "Cannot declare Surprise Wars (always Formal War)"
        ]
    )

    starting_bonuses = StartingBonuses(
        gold=40,
        food=15,
        extra_settler=True
    )

    return Race(
        name="Halfling",
        description="Peaceful gardeners who value home and hearth",
        lore=(
            "In the green valleys and gentle hills, the halfling folk tend their gardens and "
            "live lives of simple pleasure. Though small in size, they possess great courage "
            "when their homes are threatened. Their tables groan with food, their cellars "
            "overflow with the finest ales, and their songs speak of comfortable hearths and "
            "full bellies. Halflings care little for the wars of larger folk, preferring to "
            "cultivate their lands, raise their families, and enjoy six meals a day. Yet when "
            "roused, they prove surprisingly stubborn and resourceful, defending their shires "
            "with unexpected ferocity."
        ),
        bonuses=bonuses,
        unique_units=unique_units,
        unique_buildings=unique_buildings,
        starting_bonuses=starting_bonuses,
        colors={
            "primary": (139, 195, 74),     # Light Green
            "secondary": (255, 235, 59),   # Yellow
            "accent": (121, 85, 72)        # Brown
        },
        preferred_terrain=[TerrainType.GRASSLAND, TerrainType.PLAINS, TerrainType.FOREST],
        playstyle_tags=["Peaceful", "Growth", "Economic", "Expansion"]
    )


# ============================================================================
# RACE REGISTRY
# ============================================================================

RACES: Dict[str, Race] = {
    "Human": create_human_race(),
    "Elf": create_elf_race(),
    "Orc": create_orc_race(),
    "Dwarf": create_dwarf_race(),
    "Halfling": create_halfling_race()
}


def get_race(race_name: str) -> Optional[Race]:
    """Get a race by name"""
    return RACES.get(race_name)


def get_all_races() -> Dict[str, Race]:
    """Get all available races"""
    return RACES.copy()


def get_race_names() -> List[str]:
    """Get list of all race names"""
    return list(RACES.keys())


# ============================================================================
# RACE SELECTION & GAME INTEGRATION
# ============================================================================

class RaceSelectionManager:
    """Manages race selection during game setup"""

    def __init__(self):
        self.selected_race: Optional[Race] = None
        self.ai_races: List[Race] = []

    def select_race(self, race_name: str) -> bool:
        """
        Select a race for the player

        Returns:
            True if selection successful, False otherwise
        """
        race = get_race(race_name)
        if race:
            self.selected_race = race
            return True
        return False

    def get_race_info(self, race_name: str) -> Dict[str, Any]:
        """
        Get formatted information about a race for display in selection menu

        Returns:
            Dictionary containing race description, bonuses, units, buildings, etc.
        """
        race = get_race(race_name)
        if not race:
            return {}

        return {
            "name": race.name,
            "description": race.description,
            "lore": race.lore,
            "playstyle": ", ".join(race.playstyle_tags),
            "colors": race.colors,
            "bonuses": self._format_bonuses(race.bonuses),
            "unique_units": [
                {
                    "name": unit.name,
                    "replaces": unit.replaces.value if unit.replaces else "Unique",
                    "description": unit.description,
                    "strength": unit.base_strength,
                    "abilities": unit.special_abilities
                }
                for unit in race.unique_units.values()
            ],
            "unique_buildings": [
                {
                    "name": building.name,
                    "replaces": building.replaces or "Unique",
                    "description": building.description,
                    "effects": building.special_effects
                }
                for building in race.unique_buildings.values()
            ],
            "starting_bonuses": self._format_starting_bonuses(race.starting_bonuses)
        }

    def _format_bonuses(self, bonuses: RaceBonuses) -> List[str]:
        """Format bonuses into readable strings"""
        formatted = []

        if bonuses.gold_per_turn:
            formatted.append(f"+{bonuses.gold_per_turn} Gold per turn")
        if bonuses.gold_percentage:
            formatted.append(f"+{bonuses.gold_percentage}% Gold")
        if bonuses.production_percentage:
            formatted.append(f"+{bonuses.production_percentage}% Production")
        if bonuses.food_percentage:
            formatted.append(f"+{bonuses.food_percentage}% Food")
        if bonuses.science_per_turn:
            formatted.append(f"+{bonuses.science_per_turn} Science per turn")
        if bonuses.science_percentage:
            formatted.append(f"+{bonuses.science_percentage}% Science")
        if bonuses.culture_per_turn:
            formatted.append(f"+{bonuses.culture_per_turn} Culture per turn")
        if bonuses.culture_percentage:
            formatted.append(f"+{bonuses.culture_percentage}% Culture")
        if bonuses.combat_strength_all_units:
            formatted.append(f"+{bonuses.combat_strength_all_units} Combat Strength for all units")
        if bonuses.diplomatic_favor:
            formatted.append(f"+{bonuses.diplomatic_favor} Diplomatic Favor")
        if bonuses.trade_route_capacity:
            formatted.append(f"+{bonuses.trade_route_capacity} Trade Route capacity")
        if bonuses.city_happiness:
            formatted.append(f"+{bonuses.city_happiness} Happiness in all cities")
        if bonuses.city_defense:
            formatted.append(f"+{bonuses.city_defense} City Defense")

        formatted.extend(bonuses.special_abilities)

        return formatted

    def _format_starting_bonuses(self, starting: StartingBonuses) -> List[str]:
        """Format starting bonuses into readable strings"""
        formatted = []

        if starting.gold:
            formatted.append(f"+{starting.gold} starting Gold")
        if starting.science:
            formatted.append(f"+{starting.science} starting Science")
        if starting.culture:
            formatted.append(f"+{starting.culture} starting Culture")
        if starting.faith:
            formatted.append(f"+{starting.faith} starting Faith")
        if starting.extra_settler:
            formatted.append("Start with extra Settler")
        if starting.extra_warrior:
            formatted.append("Start with extra Warrior")
        if starting.extra_worker:
            formatted.append("Start with extra Worker")
        if starting.extra_scout:
            formatted.append("Start with extra Scout")
        if starting.free_tech:
            formatted.append(f"Free technology: {starting.free_tech}")
        if starting.free_civic:
            formatted.append(f"Free civic: {starting.free_civic}")

        return formatted

    def apply_starting_bonuses(self, game_state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Apply racial starting bonuses to the initial game state

        Args:
            game_state: Current game state dictionary

        Returns:
            Modified game state with bonuses applied
        """
        if not self.selected_race:
            return game_state

        bonuses = self.selected_race.starting_bonuses

        # Apply resource bonuses
        game_state["gold"] = game_state.get("gold", 0) + bonuses.gold
        game_state["science"] = game_state.get("science", 0) + bonuses.science
        game_state["culture"] = game_state.get("culture", 0) + bonuses.culture
        game_state["faith"] = game_state.get("faith", 0) + bonuses.faith

        # Apply unit bonuses (would be handled by unit spawning system)
        starting_units = game_state.get("starting_units", [])
        if bonuses.extra_settler:
            starting_units.append("Settler")
        if bonuses.extra_warrior:
            starting_units.append("Warrior")
        if bonuses.extra_worker:
            starting_units.append("Worker")
        if bonuses.extra_scout:
            starting_units.append("Scout")
        game_state["starting_units"] = starting_units

        # Apply free tech/civic
        if bonuses.free_tech:
            game_state.setdefault("unlocked_techs", []).append(bonuses.free_tech)
        if bonuses.free_civic:
            game_state.setdefault("unlocked_civics", []).append(bonuses.free_civic)

        return game_state


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def compare_races(race1_name: str, race2_name: str) -> Dict[str, Any]:
    """
    Compare two races side by side

    Returns:
        Dictionary with comparison data
    """
    race1 = get_race(race1_name)
    race2 = get_race(race2_name)

    if not race1 or not race2:
        return {}

    return {
        "race1": {
            "name": race1.name,
            "playstyle": race1.playstyle_tags,
            "bonuses": race1.bonuses,
            "units": list(race1.unique_units.keys()),
            "buildings": list(race1.unique_buildings.keys())
        },
        "race2": {
            "name": race2.name,
            "playstyle": race2.playstyle_tags,
            "bonuses": race2.bonuses,
            "units": list(race2.unique_units.keys()),
            "buildings": list(race2.unique_buildings.keys())
        }
    }


def get_recommended_race(playstyle: str) -> Optional[str]:
    """
    Recommend a race based on desired playstyle

    Args:
        playstyle: One of "Military", "Economic", "Scientific", "Cultural", "Balanced"

    Returns:
        Recommended race name
    """
    recommendations = {
        "Military": "Orc",
        "Aggressive": "Orc",
        "Domination": "Orc",
        "Economic": "Human",
        "Diplomatic": "Human",
        "Scientific": "Elf",
        "Cultural": "Elf",
        "Peaceful": "Halfling",
        "Growth": "Halfling",
        "Production": "Dwarf",
        "Defensive": "Dwarf",
        "Balanced": "Human",
        "Versatile": "Human"
    }

    return recommendations.get(playstyle)


# ============================================================================
# EXAMPLE USAGE
# ============================================================================

if __name__ == "__main__":
    # Example: Display all races
    print("=== TROPICROEALMS RACES ===\n")

    manager = RaceSelectionManager()

    for race_name in get_race_names():
        info = manager.get_race_info(race_name)
        print(f"\n{'='*60}")
        print(f"{info['name'].upper()} - {info['description']}")
        print(f"{'='*60}")
        print(f"\nPlaystyle: {info['playstyle']}")
        print(f"\nLore:\n{info['lore']}\n")

        print("CIVILIZATION BONUSES:")
        for bonus in info['bonuses']:
            print(f"  • {bonus}")

        print("\nUNIQUE UNITS:")
        for unit in info['unique_units']:
            print(f"  • {unit['name']} (replaces {unit['replaces']})")
            print(f"    {unit['description']}")
            print(f"    Strength: {unit['strength']}")
            for ability in unit['abilities']:
                print(f"    - {ability}")

        print("\nUNIQUE BUILDINGS:")
        for building in info['unique_buildings']:
            print(f"  • {building['name']} (replaces {building['replaces']})")
            print(f"    {building['description']}")
            for effect in building['effects']:
                print(f"    - {effect}")

        print("\nSTARTING BONUSES:")
        for bonus in info['starting_bonuses']:
            print(f"  • {bonus}")

    # Example: Select and apply race bonuses
    print("\n\n=== RACE SELECTION EXAMPLE ===\n")
    manager.select_race("Dwarf")
    print(f"Selected Race: {manager.selected_race.name}")

    # Simulate yield calculation
    base_yields = {"food": 2, "production": 3, "gold": 2, "science": 1}
    context = {"terrain": "Hills"}
    modified_yields = manager.selected_race.apply_bonuses_to_yields(base_yields, context)

    print(f"\nBase Yields: {base_yields}")
    print(f"Modified Yields (on Hills): {modified_yields}")
