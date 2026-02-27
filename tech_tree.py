"""
TropicRealms Technology and Civics Tree System

This module handles the research progression for both technologies and civics,
including eureka/inspiration boost mechanics and unlock tracking.
"""

from typing import Dict, List, Set, Optional, Any
from dataclasses import dataclass, field
from enum import Enum


class Era(Enum):
    """Game eras for organizing techs and civics."""
    ANCIENT = "Ancient"
    CLASSICAL = "Classical"
    MEDIEVAL = "Medieval"


@dataclass
class Technology:
    """Represents a single technology in the tech tree."""
    name: str
    cost: int
    era: Era
    prerequisites: List[str]
    unlocks: Dict[str, List[str]]  # {"buildings": [...], "units": [...], etc.}
    eureka_condition: str
    eureka_description: str
    description: str

    def __post_init__(self):
        """Ensure prerequisites and unlocks are lists."""
        if not isinstance(self.prerequisites, list):
            self.prerequisites = []
        if not isinstance(self.unlocks, dict):
            self.unlocks = {}


@dataclass
class Civic:
    """Represents a single civic in the civics tree."""
    name: str
    cost: int
    era: Era
    prerequisites: List[str]
    unlocks: Dict[str, List[str]]  # {"policies": [...], "governments": [...], etc.}
    inspiration_condition: str
    inspiration_description: str
    description: str

    def __post_init__(self):
        """Ensure prerequisites and unlocks are lists."""
        if not isinstance(self.prerequisites, list):
            self.prerequisites = []
        if not isinstance(self.unlocks, dict):
            self.unlocks = {}


# ==================== TECHNOLOGY TREE ====================

TECH_TREE: Dict[str, Technology] = {
    # ANCIENT ERA TECHNOLOGIES
    "Agriculture": Technology(
        name="Agriculture",
        cost=25,
        era=Era.ANCIENT,
        prerequisites=[],
        unlocks={
            "improvements": ["Farm"],
            "buildings": ["Granary"]
        },
        eureka_condition="found_city_next_to_river",
        eureka_description="Found a city next to a river",
        description="The domestication of plants allows for permanent settlements."
    ),

    "Animal Husbandry": Technology(
        name="Animal Husbandry",
        cost=30,
        era=Era.ANCIENT,
        prerequisites=[],
        unlocks={
            "improvements": ["Pasture"],
            "units": ["Horseman"],
            "resources": ["Horses", "Cattle", "Sheep"]
        },
        eureka_condition="find_animal_resource",
        eureka_description="Find an animal resource (horses, cattle, or sheep)",
        description="Domesticating animals provides food, labor, and military power."
    ),

    "Mining": Technology(
        name="Mining",
        cost=25,
        era=Era.ANCIENT,
        prerequisites=[],
        unlocks={
            "improvements": ["Mine"],
            "resources": ["Iron", "Copper", "Stone"]
        },
        eureka_condition="clear_forest_or_jungle",
        eureka_description="Clear a forest or jungle tile",
        description="Extracting minerals from the earth fuels construction and trade."
    ),

    "Pottery": Technology(
        name="Pottery",
        cost=25,
        era=Era.ANCIENT,
        prerequisites=[],
        unlocks={
            "buildings": ["Shrine"],
            "resources": ["Clay"]
        },
        eureka_condition="build_city_with_3_population",
        eureka_description="Grow a city to 3 population",
        description="Ceramic vessels allow for storage and trade of goods."
    ),

    "Sailing": Technology(
        name="Sailing",
        cost=50,
        era=Era.ANCIENT,
        prerequisites=["Pottery"],
        unlocks={
            "improvements": ["Fishing Boats"],
            "units": ["Galley"],
            "buildings": ["Lighthouse"],
            "resources": ["Fish", "Crabs", "Pearls"]
        },
        eureka_condition="found_city_on_coast",
        eureka_description="Found a city on the coast",
        description="Navigating the seas opens new horizons for exploration and trade."
    ),

    "Bronze Working": Technology(
        name="Bronze Working",
        cost=55,
        era=Era.ANCIENT,
        prerequisites=["Mining"],
        unlocks={
            "units": ["Spearman"],
            "improvements": ["Quarry"],
            "resources": ["Bronze"]
        },
        eureka_condition="kill_barbarian_unit",
        eureka_description="Kill a barbarian unit",
        description="Alloying copper and tin creates durable tools and weapons."
    ),

    "Writing": Technology(
        name="Writing",
        cost=50,
        era=Era.ANCIENT,
        prerequisites=["Pottery"],
        unlocks={
            "buildings": ["Library"],
            "districts": ["Campus"]
        },
        eureka_condition="meet_another_civilization",
        eureka_description="Meet another civilization",
        description="Recording knowledge allows cultures to preserve and share ideas."
    ),

    # CLASSICAL ERA TECHNOLOGIES
    "Archery": Technology(
        name="Archery",
        cost=50,
        era=Era.CLASSICAL,
        prerequisites=["Animal Husbandry"],
        unlocks={
            "units": ["Archer"],
            "buildings": ["Archery Range"]
        },
        eureka_condition="build_5_military_units",
        eureka_description="Build 5 military units",
        description="Ranged weaponry provides tactical advantage in warfare."
    ),

    "Mathematics": Technology(
        name="Mathematics",
        cost=80,
        era=Era.CLASSICAL,
        prerequisites=["Writing"],
        unlocks={
            "buildings": ["University"],
            "wonders": ["Hanging Gardens"]
        },
        eureka_condition="build_3_districts",
        eureka_description="Build 3 different districts",
        description="Mathematical principles enable advanced engineering and astronomy."
    ),

    "Construction": Technology(
        name="Construction",
        cost=70,
        era=Era.CLASSICAL,
        prerequisites=["Bronze Working"],
        unlocks={
            "improvements": ["Aqueduct"],
            "buildings": ["Walls", "Water Mill"],
            "wonders": ["Colosseum"]
        },
        eureka_condition="build_3_buildings",
        eureka_description="Build 3 buildings in a single city",
        description="Advanced building techniques enable grand architectural projects."
    ),

    "Horseback Riding": Technology(
        name="Horseback Riding",
        cost=85,
        era=Era.CLASSICAL,
        prerequisites=["Animal Husbandry", "Archery"],
        unlocks={
            "units": ["Cavalry"],
            "buildings": ["Stable"]
        },
        eureka_condition="build_pasture",
        eureka_description="Build a pasture improvement",
        description="Mounted warriors bring speed and power to the battlefield."
    ),

    "Iron Working": Technology(
        name="Iron Working",
        cost=90,
        era=Era.CLASSICAL,
        prerequisites=["Bronze Working"],
        unlocks={
            "units": ["Swordsman"],
            "resources": ["Iron"],
            "improvements": ["Iron Mine"]
        },
        eureka_condition="build_3_mines",
        eureka_description="Build 3 mine improvements",
        description="Superior metal working creates stronger weapons and tools."
    ),

    "Shipbuilding": Technology(
        name="Shipbuilding",
        cost=100,
        era=Era.CLASSICAL,
        prerequisites=["Sailing"],
        unlocks={
            "units": ["Trireme"],
            "buildings": ["Harbor"],
            "districts": ["Harbor District"]
        },
        eureka_condition="build_2_galleys",
        eureka_description="Build 2 galley units",
        description="Advanced naval engineering dominates the seas."
    ),

    "Engineering": Technology(
        name="Engineering",
        cost=110,
        era=Era.CLASSICAL,
        prerequisites=["Construction", "Mathematics"],
        unlocks={
            "improvements": ["Road", "Bridge"],
            "buildings": ["Workshop"],
            "wonders": ["Aqueduct of the Ancients"]
        },
        eureka_condition="build_aqueduct",
        eureka_description="Build an aqueduct improvement",
        description="Engineering marvels connect cities and improve infrastructure."
    ),

    # MEDIEVAL ERA TECHNOLOGIES
    "Apprenticeship": Technology(
        name="Apprenticeship",
        cost=150,
        era=Era.MEDIEVAL,
        prerequisites=["Iron Working", "Engineering"],
        unlocks={
            "buildings": ["Guild Hall", "Blacksmith"],
            "districts": ["Industrial Zone"]
        },
        eureka_condition="build_3_workshops",
        eureka_description="Build 3 workshop buildings",
        description="Organized craft training advances industrial production."
    ),

    "Stirrups": Technology(
        name="Stirrups",
        cost=140,
        era=Era.MEDIEVAL,
        prerequisites=["Horseback Riding"],
        unlocks={
            "units": ["Knight"],
            "buildings": ["Tournament Grounds"]
        },
        eureka_condition="train_5_cavalry",
        eureka_description="Train 5 cavalry units",
        description="Improved riding technology creates elite mounted warriors."
    ),

    "Machinery": Technology(
        name="Machinery",
        cost=160,
        era=Era.MEDIEVAL,
        prerequisites=["Engineering"],
        unlocks={
            "units": ["Crossbowman"],
            "buildings": ["Siege Workshop"],
            "improvements": ["Windmill"]
        },
        eureka_condition="build_university",
        eureka_description="Build a university",
        description="Mechanical devices multiply human labor and military effectiveness."
    ),

    "Education": Technology(
        name="Education",
        cost=180,
        era=Era.MEDIEVAL,
        prerequisites=["Mathematics"],
        unlocks={
            "buildings": ["Academy", "Observatory"],
            "wonders": ["Great Library"]
        },
        eureka_condition="earn_100_science",
        eureka_description="Earn 100 total science points",
        description="Formal learning institutions accelerate knowledge growth."
    ),

    "Military Tactics": Technology(
        name="Military Tactics",
        cost=170,
        era=Era.MEDIEVAL,
        prerequisites=["Archery", "Iron Working"],
        unlocks={
            "units": ["Pikeman", "Man-at-Arms"],
            "buildings": ["Barracks"]
        },
        eureka_condition="win_3_battles",
        eureka_description="Win 3 battles",
        description="Organized warfare tactics create disciplined fighting forces."
    ),

    "Cartography": Technology(
        name="Cartography",
        cost=190,
        era=Era.MEDIEVAL,
        prerequisites=["Shipbuilding"],
        unlocks={
            "units": ["Caravel"],
            "buildings": ["Navigation School"],
            "abilities": ["Ocean Navigation"]
        },
        eureka_condition="explore_20_tiles",
        eureka_description="Explore 20 ocean tiles",
        description="Accurate maps enable long-distance sea voyages."
    ),

    "Gunpowder": Technology(
        name="Gunpowder",
        cost=200,
        era=Era.MEDIEVAL,
        prerequisites=["Machinery", "Military Tactics"],
        unlocks={
            "units": ["Musketman", "Bombard"],
            "buildings": ["Arsenal"]
        },
        eureka_condition="build_3_siege_units",
        eureka_description="Build 3 siege units",
        description="Explosive weapons revolutionize warfare forever."
    ),
}


# ==================== CIVICS TREE ====================

CIVICS_TREE: Dict[str, Civic] = {
    # ANCIENT ERA CIVICS
    "Code of Laws": Civic(
        name="Code of Laws",
        cost=20,
        era=Era.ANCIENT,
        prerequisites=[],
        unlocks={
            "policies": ["Discipline", "Urban Planning"],
            "governments": ["Chiefdom"]
        },
        inspiration_condition="found_city",
        inspiration_description="Found your first city",
        description="Basic laws establish order in early societies."
    ),

    "Early Empire": Civic(
        name="Early Empire",
        cost=50,
        era=Era.ANCIENT,
        prerequisites=["Code of Laws"],
        unlocks={
            "policies": ["Colonization", "Ilkum"],
            "buildings": ["Monument"]
        },
        inspiration_condition="grow_city_to_6_population",
        inspiration_description="Grow a city to 6 population",
        description="Expanding territories requires organized governance."
    ),

    "Foreign Trade": Civic(
        name="Foreign Trade",
        cost=40,
        era=Era.ANCIENT,
        prerequisites=["Code of Laws"],
        unlocks={
            "policies": ["Caravansaries", "Trade Routes"],
            "buildings": ["Market"],
            "districts": ["Commercial Hub"]
        },
        inspiration_condition="establish_trade_route",
        inspiration_description="Establish a trade route with another city",
        description="Commerce between civilizations brings wealth and ideas."
    ),

    "Craftsmanship": Civic(
        name="Craftsmanship",
        cost=45,
        era=Era.ANCIENT,
        prerequisites=["Code of Laws"],
        unlocks={
            "policies": ["Agoge", "Corvee"],
            "buildings": ["Workshop"]
        },
        inspiration_condition="improve_3_tiles",
        inspiration_description="Build 3 tile improvements",
        description="Skilled artisans create the foundation of civilization."
    ),

    "State Workforce": Civic(
        name="State Workforce",
        cost=70,
        era=Era.ANCIENT,
        prerequisites=["Craftsmanship"],
        unlocks={
            "policies": ["Serfdom", "Feudal Contract"],
            "buildings": ["Granary"]
        },
        inspiration_condition="build_5_improvements",
        inspiration_description="Build 5 total improvements",
        description="Organized labor enables grand projects."
    ),

    # CLASSICAL ERA CIVICS
    "Political Philosophy": Civic(
        name="Political Philosophy",
        cost=90,
        era=Era.CLASSICAL,
        prerequisites=["Early Empire", "Foreign Trade", "State Workforce"],
        unlocks={
            "policies": ["Oligarchy", "Classical Republic"],
            "governments": ["Oligarchy", "Classical Republic"]
        },
        inspiration_condition="meet_3_civilizations",
        inspiration_description="Meet 3 other civilizations",
        description="Philosophical inquiry shapes systems of governance."
    ),

    "Drama and Poetry": Civic(
        name="Drama and Poetry",
        cost=100,
        era=Era.CLASSICAL,
        prerequisites=["Early Empire"],
        unlocks={
            "policies": ["Revelation", "Literary Tradition"],
            "buildings": ["Amphitheater"],
            "districts": ["Theater District"]
        },
        inspiration_condition="build_2_monuments",
        inspiration_description="Build 2 monuments",
        description="Cultural expression binds societies together."
    ),

    "Military Training": Civic(
        name="Military Training",
        cost=85,
        era=Era.CLASSICAL,
        prerequisites=["Craftsmanship"],
        unlocks={
            "policies": ["Conscription", "Professional Army"],
            "buildings": ["Barracks"]
        },
        inspiration_condition="train_5_units",
        inspiration_description="Train 5 military units",
        description="Professional soldiers form the backbone of defense."
    ),

    "Defensive Tactics": Civic(
        name="Defensive Tactics",
        cost=110,
        era=Era.CLASSICAL,
        prerequisites=["Military Training"],
        unlocks={
            "policies": ["Limes", "Bastions"],
            "buildings": ["Walls"]
        },
        inspiration_condition="be_attacked",
        inspiration_description="Have your city attacked by an enemy",
        description="Fortifications protect cities from invaders."
    ),

    "Theology": Civic(
        name="Theology",
        cost=120,
        era=Era.CLASSICAL,
        prerequisites=["Drama and Poetry"],
        unlocks={
            "policies": ["Religious Orders", "Scripture"],
            "buildings": ["Temple"],
            "governments": ["Theocracy"]
        },
        inspiration_condition="build_3_shrines",
        inspiration_description="Build 3 shrines",
        description="Organized religion shapes culture and morality."
    ),

    "Recorded History": Civic(
        name="Recorded History",
        cost=105,
        era=Era.CLASSICAL,
        prerequisites=["Political Philosophy"],
        unlocks={
            "policies": ["Natural Philosophy", "Free Inquiry"],
            "buildings": ["Library"],
            "wonders": ["Great Library"]
        },
        inspiration_condition="research_5_technologies",
        inspiration_description="Research 5 technologies",
        description="Written records preserve knowledge across generations."
    ),

    # MEDIEVAL ERA CIVICS
    "Medieval Faires": Civic(
        name="Medieval Faires",
        cost=150,
        era=Era.MEDIEVAL,
        prerequisites=["Political Philosophy"],
        unlocks={
            "policies": ["Free Market", "Merchant Confederacy"],
            "buildings": ["Market Hall"],
            "districts": ["Trade District"]
        },
        inspiration_condition="earn_100_gold",
        inspiration_description="Earn 100 total gold",
        description="Trade fairs become centers of commerce and culture."
    ),

    "Guilds": Civic(
        name="Guilds",
        cost=160,
        era=Era.MEDIEVAL,
        prerequisites=["Medieval Faires"],
        unlocks={
            "policies": ["Craftsmen", "Town Charters"],
            "buildings": ["Guild Hall"]
        },
        inspiration_condition="build_2_markets",
        inspiration_description="Build 2 market buildings",
        description="Craft guilds regulate quality and protect artisans."
    ),

    "Divine Right": Civic(
        name="Divine Right",
        cost=170,
        era=Era.MEDIEVAL,
        prerequisites=["Theology"],
        unlocks={
            "policies": ["Religious Colonization", "Exodus"],
            "governments": ["Monarchy"]
        },
        inspiration_condition="found_religion",
        inspiration_description="Found or adopt a religion",
        description="Rulers claim authority from divine mandate."
    ),

    "Feudalism": Civic(
        name="Feudalism",
        cost=180,
        era=Era.MEDIEVAL,
        prerequisites=["Defensive Tactics"],
        unlocks={
            "policies": ["Serfdom", "Chivalry"],
            "buildings": ["Castle"],
            "governments": ["Feudal Monarchy"]
        },
        inspiration_condition="build_3_farms",
        inspiration_description="Build 3 farm improvements",
        description="Land-based hierarchy structures medieval society."
    ),

    "Civil Service": Civic(
        name="Civil Service",
        cost=190,
        era=Era.MEDIEVAL,
        prerequisites=["Recorded History", "Defensive Tactics"],
        unlocks={
            "policies": ["Meritocracy", "Rationalism"],
            "buildings": ["Government Plaza"]
        },
        inspiration_condition="establish_5_cities",
        inspiration_description="Establish 5 cities",
        description="Professional bureaucracy manages complex empires."
    ),

    "Mercenaries": Civic(
        name="Mercenaries",
        cost=200,
        era=Era.MEDIEVAL,
        prerequisites=["Feudalism", "Medieval Faires"],
        unlocks={
            "policies": ["Professional Army", "Retinues"],
            "units": ["Mercenary Company"]
        },
        inspiration_condition="accumulate_500_gold",
        inspiration_description="Accumulate 500 gold in treasury",
        description="Paid soldiers fight for the highest bidder."
    ),
}


# ==================== RESEARCH MANAGER CLASSES ====================

@dataclass
class ResearchProgress:
    """Tracks progress toward a specific tech or civic."""
    name: str
    current_progress: float = 0.0
    eureka_triggered: bool = False
    completed: bool = False


class TechnologyManager:
    """Manages technology research and eureka boosts."""

    def __init__(self):
        self.researched_techs: Set[str] = set()
        self.current_research: Optional[ResearchProgress] = None
        self.eureka_progress: Dict[str, bool] = {}
        self.science_per_turn: float = 0.0

    def can_research(self, tech_name: str) -> bool:
        """Check if a technology can be researched."""
        if tech_name not in TECH_TREE:
            return False
        if tech_name in self.researched_techs:
            return False

        tech = TECH_TREE[tech_name]
        for prereq in tech.prerequisites:
            if prereq not in self.researched_techs:
                return False
        return True

    def start_research(self, tech_name: str) -> bool:
        """Begin researching a technology."""
        if not self.can_research(tech_name):
            return False

        self.current_research = ResearchProgress(name=tech_name)
        return True

    def add_science_points(self, amount: float) -> Optional[str]:
        """Add science points to current research. Returns tech name if completed."""
        if not self.current_research:
            return None

        tech = TECH_TREE[self.current_research.name]
        boost_multiplier = 1.0

        # Apply eureka boost (30% instant progress)
        if (not self.current_research.eureka_triggered and
            self.current_research.name in self.eureka_progress and
            self.eureka_progress[self.current_research.name]):
            self.current_research.current_progress += tech.cost * 0.3
            self.current_research.eureka_triggered = True

        self.current_research.current_progress += amount

        # Check if research is complete
        if self.current_research.current_progress >= tech.cost:
            completed_tech = self.current_research.name
            self.unlock_tech(completed_tech)
            self.current_research = None
            return completed_tech

        return None

    def trigger_eureka(self, tech_name: str):
        """Manually trigger a eureka boost for a technology."""
        if tech_name in TECH_TREE:
            self.eureka_progress[tech_name] = True

    def check_eureka_condition(self, tech_name: str, game_state: Dict[str, Any]) -> bool:
        """Check if eureka condition is met based on game state."""
        if tech_name not in TECH_TREE:
            return False

        tech = TECH_TREE[tech_name]
        condition = tech.eureka_condition

        # Example condition checks (extend based on actual game state structure)
        if condition == "found_city_next_to_river":
            return game_state.get("cities_near_river", 0) > 0
        elif condition == "find_animal_resource":
            return game_state.get("animal_resources_found", 0) > 0
        elif condition == "clear_forest_or_jungle":
            return game_state.get("forests_cleared", 0) > 0
        elif condition == "build_city_with_3_population":
            return game_state.get("max_city_population", 0) >= 3
        elif condition == "found_city_on_coast":
            return game_state.get("coastal_cities", 0) > 0
        elif condition == "kill_barbarian_unit":
            return game_state.get("barbarians_killed", 0) > 0
        elif condition == "meet_another_civilization":
            return game_state.get("civilizations_met", 0) > 0
        elif condition == "build_5_military_units":
            return game_state.get("military_units_built", 0) >= 5
        elif condition == "build_3_districts":
            return game_state.get("districts_built", 0) >= 3
        elif condition == "build_3_buildings":
            return game_state.get("buildings_in_city", 0) >= 3
        elif condition == "build_pasture":
            return game_state.get("pastures_built", 0) > 0
        elif condition == "build_3_mines":
            return game_state.get("mines_built", 0) >= 3
        elif condition == "build_2_galleys":
            return game_state.get("galleys_built", 0) >= 2
        elif condition == "build_aqueduct":
            return game_state.get("aqueducts_built", 0) > 0
        elif condition == "build_3_workshops":
            return game_state.get("workshops_built", 0) >= 3
        elif condition == "train_5_cavalry":
            return game_state.get("cavalry_trained", 0) >= 5
        elif condition == "build_university":
            return game_state.get("universities_built", 0) > 0
        elif condition == "earn_100_science":
            return game_state.get("total_science_earned", 0) >= 100
        elif condition == "win_3_battles":
            return game_state.get("battles_won", 0) >= 3
        elif condition == "explore_20_tiles":
            return game_state.get("ocean_tiles_explored", 0) >= 20
        elif condition == "build_3_siege_units":
            return game_state.get("siege_units_built", 0) >= 3

        return False

    def unlock_tech(self, tech_name: str):
        """Unlock a technology and its benefits."""
        if tech_name in TECH_TREE:
            self.researched_techs.add(tech_name)

    def get_available_techs(self) -> List[str]:
        """Get list of technologies available for research."""
        available = []
        for tech_name in TECH_TREE:
            if self.can_research(tech_name):
                available.append(tech_name)
        return available

    def get_unlocked_items(self, tech_name: str) -> Dict[str, List[str]]:
        """Get all items unlocked by a technology."""
        if tech_name in TECH_TREE:
            return TECH_TREE[tech_name].unlocks
        return {}

    def get_progress_percentage(self) -> float:
        """Get current research progress as percentage."""
        if not self.current_research:
            return 0.0
        tech = TECH_TREE[self.current_research.name]
        return (self.current_research.current_progress / tech.cost) * 100

    def get_tech_info(self, tech_name: str) -> Optional[Technology]:
        """Get detailed information about a technology."""
        return TECH_TREE.get(tech_name)


class CivicsManager:
    """Manages civic research and inspiration boosts."""

    def __init__(self):
        self.researched_civics: Set[str] = set()
        self.current_research: Optional[ResearchProgress] = None
        self.inspiration_progress: Dict[str, bool] = {}
        self.culture_per_turn: float = 0.0

    def can_research(self, civic_name: str) -> bool:
        """Check if a civic can be researched."""
        if civic_name not in CIVICS_TREE:
            return False
        if civic_name in self.researched_civics:
            return False

        civic = CIVICS_TREE[civic_name]
        for prereq in civic.prerequisites:
            if prereq not in self.researched_civics:
                return False
        return True

    def start_research(self, civic_name: str) -> bool:
        """Begin researching a civic."""
        if not self.can_research(civic_name):
            return False

        self.current_research = ResearchProgress(name=civic_name)
        return True

    def add_culture_points(self, amount: float) -> Optional[str]:
        """Add culture points to current research. Returns civic name if completed."""
        if not self.current_research:
            return None

        civic = CIVICS_TREE[self.current_research.name]

        # Apply inspiration boost (30% instant progress)
        if (not self.current_research.eureka_triggered and
            self.current_research.name in self.inspiration_progress and
            self.inspiration_progress[self.current_research.name]):
            self.current_research.current_progress += civic.cost * 0.3
            self.current_research.eureka_triggered = True

        self.current_research.current_progress += amount

        # Check if research is complete
        if self.current_research.current_progress >= civic.cost:
            completed_civic = self.current_research.name
            self.unlock_civic(completed_civic)
            self.current_research = None
            return completed_civic

        return None

    def trigger_inspiration(self, civic_name: str):
        """Manually trigger an inspiration boost for a civic."""
        if civic_name in CIVICS_TREE:
            self.inspiration_progress[civic_name] = True

    def check_inspiration_condition(self, civic_name: str, game_state: Dict[str, Any]) -> bool:
        """Check if inspiration condition is met based on game state."""
        if civic_name not in CIVICS_TREE:
            return False

        civic = CIVICS_TREE[civic_name]
        condition = civic.inspiration_condition

        # Example condition checks (extend based on actual game state structure)
        if condition == "found_city":
            return game_state.get("cities_founded", 0) > 0
        elif condition == "grow_city_to_6_population":
            return game_state.get("max_city_population", 0) >= 6
        elif condition == "establish_trade_route":
            return game_state.get("trade_routes_established", 0) > 0
        elif condition == "improve_3_tiles":
            return game_state.get("improvements_built", 0) >= 3
        elif condition == "build_5_improvements":
            return game_state.get("improvements_built", 0) >= 5
        elif condition == "meet_3_civilizations":
            return game_state.get("civilizations_met", 0) >= 3
        elif condition == "build_2_monuments":
            return game_state.get("monuments_built", 0) >= 2
        elif condition == "train_5_units":
            return game_state.get("units_trained", 0) >= 5
        elif condition == "be_attacked":
            return game_state.get("times_attacked", 0) > 0
        elif condition == "build_3_shrines":
            return game_state.get("shrines_built", 0) >= 3
        elif condition == "research_5_technologies":
            return game_state.get("technologies_researched", 0) >= 5
        elif condition == "earn_100_gold":
            return game_state.get("total_gold_earned", 0) >= 100
        elif condition == "build_2_markets":
            return game_state.get("markets_built", 0) >= 2
        elif condition == "found_religion":
            return game_state.get("has_religion", False)
        elif condition == "build_3_farms":
            return game_state.get("farms_built", 0) >= 3
        elif condition == "establish_5_cities":
            return game_state.get("cities_founded", 0) >= 5
        elif condition == "accumulate_500_gold":
            return game_state.get("gold_in_treasury", 0) >= 500

        return False

    def unlock_civic(self, civic_name: str):
        """Unlock a civic and its benefits."""
        if civic_name in CIVICS_TREE:
            self.researched_civics.add(civic_name)

    def get_available_civics(self) -> List[str]:
        """Get list of civics available for research."""
        available = []
        for civic_name in CIVICS_TREE:
            if self.can_research(civic_name):
                available.append(civic_name)
        return available

    def get_unlocked_items(self, civic_name: str) -> Dict[str, List[str]]:
        """Get all items unlocked by a civic."""
        if civic_name in CIVICS_TREE:
            return CIVICS_TREE[civic_name].unlocks
        return {}

    def get_progress_percentage(self) -> float:
        """Get current research progress as percentage."""
        if not self.current_research:
            return 0.0
        civic = CIVICS_TREE[self.current_research.name]
        return (self.current_research.current_progress / civic.cost) * 100

    def get_civic_info(self, civic_name: str) -> Optional[Civic]:
        """Get detailed information about a civic."""
        return CIVICS_TREE.get(civic_name)


class ResearchSystem:
    """Unified system managing both technology and civics research."""

    def __init__(self):
        self.tech_manager = TechnologyManager()
        self.civics_manager = CivicsManager()
        self.game_state: Dict[str, Any] = {}

    def update_game_state(self, state_updates: Dict[str, Any]):
        """Update the game state used for condition checking."""
        self.game_state.update(state_updates)

    def process_turn(self, science_per_turn: float, culture_per_turn: float) -> Dict[str, Any]:
        """Process one turn of research for both tech and civics."""
        results = {
            "tech_completed": None,
            "civic_completed": None,
            "eurekas_triggered": [],
            "inspirations_triggered": []
        }

        # Check for eureka conditions
        for tech_name in TECH_TREE:
            if tech_name not in self.tech_manager.eureka_progress:
                if self.tech_manager.check_eureka_condition(tech_name, self.game_state):
                    self.tech_manager.trigger_eureka(tech_name)
                    results["eurekas_triggered"].append(tech_name)

        # Check for inspiration conditions
        for civic_name in CIVICS_TREE:
            if civic_name not in self.civics_manager.inspiration_progress:
                if self.civics_manager.check_inspiration_condition(civic_name, self.game_state):
                    self.civics_manager.trigger_inspiration(civic_name)
                    results["inspirations_triggered"].append(civic_name)

        # Process tech research
        tech_completed = self.tech_manager.add_science_points(science_per_turn)
        if tech_completed:
            results["tech_completed"] = tech_completed

        # Process civic research
        civic_completed = self.civics_manager.add_culture_points(culture_per_turn)
        if civic_completed:
            results["civic_completed"] = civic_completed

        return results

    def get_research_status(self) -> Dict[str, Any]:
        """Get complete status of all research."""
        return {
            "current_tech": self.tech_manager.current_research.name if self.tech_manager.current_research else None,
            "tech_progress": self.tech_manager.get_progress_percentage(),
            "current_civic": self.civics_manager.current_research.name if self.civics_manager.current_research else None,
            "civic_progress": self.civics_manager.get_progress_percentage(),
            "researched_techs": list(self.tech_manager.researched_techs),
            "researched_civics": list(self.civics_manager.researched_civics),
            "available_techs": self.tech_manager.get_available_techs(),
            "available_civics": self.civics_manager.get_available_civics()
        }


# ==================== UTILITY FUNCTIONS ====================

def get_tech_tree_by_era(era: Era) -> Dict[str, Technology]:
    """Get all technologies in a specific era."""
    return {name: tech for name, tech in TECH_TREE.items() if tech.era == era}


def get_civics_tree_by_era(era: Era) -> Dict[str, Civic]:
    """Get all civics in a specific era."""
    return {name: civic for name, civic in CIVICS_TREE.items() if civic.era == era}


def get_all_unlockables(tech_manager: TechnologyManager, civics_manager: CivicsManager) -> Dict[str, List[str]]:
    """Get all currently unlocked items from both tech and civics."""
    unlocks = {
        "buildings": [],
        "units": [],
        "improvements": [],
        "districts": [],
        "policies": [],
        "governments": [],
        "wonders": [],
        "resources": [],
        "abilities": []
    }

    # Add tech unlocks
    for tech_name in tech_manager.researched_techs:
        tech_unlocks = tech_manager.get_unlocked_items(tech_name)
        for category, items in tech_unlocks.items():
            if category in unlocks:
                unlocks[category].extend(items)

    # Add civic unlocks
    for civic_name in civics_manager.researched_civics:
        civic_unlocks = civics_manager.get_unlocked_items(civic_name)
        for category, items in civic_unlocks.items():
            if category in unlocks:
                unlocks[category].extend(items)

    # Remove duplicates
    for category in unlocks:
        unlocks[category] = list(set(unlocks[category]))

    return unlocks


def print_tech_tree_summary():
    """Print a formatted summary of the entire tech tree."""
    print("=" * 80)
    print("TECHNOLOGY TREE SUMMARY")
    print("=" * 80)

    for era in Era:
        techs = get_tech_tree_by_era(era)
        print(f"\n{era.value} Era ({len(techs)} technologies)")
        print("-" * 80)
        for name, tech in techs.items():
            prereqs = ", ".join(tech.prerequisites) if tech.prerequisites else "None"
            print(f"  {name} (Cost: {tech.cost})")
            print(f"    Prerequisites: {prereqs}")
            print(f"    Eureka: {tech.eureka_description}")


def print_civics_tree_summary():
    """Print a formatted summary of the entire civics tree."""
    print("=" * 80)
    print("CIVICS TREE SUMMARY")
    print("=" * 80)

    for era in Era:
        civics = get_civics_tree_by_era(era)
        print(f"\n{era.value} Era ({len(civics)} civics)")
        print("-" * 80)
        for name, civic in civics.items():
            prereqs = ", ".join(civic.prerequisites) if civic.prerequisites else "None"
            print(f"  {name} (Cost: {civic.cost})")
            print(f"    Prerequisites: {prereqs}")
            print(f"    Inspiration: {civic.inspiration_description}")


if __name__ == "__main__":
    # Demo usage
    print("TropicRealms Technology and Civics System")
    print_tech_tree_summary()
    print("\n\n")
    print_civics_tree_summary()

    # Example research simulation
    print("\n\n" + "=" * 80)
    print("RESEARCH SIMULATION")
    print("=" * 80)

    research_system = ResearchSystem()

    # Start researching
    research_system.tech_manager.start_research("Agriculture")
    research_system.civics_manager.start_research("Code of Laws")

    # Update game state to trigger eurekas
    research_system.update_game_state({
        "cities_near_river": 1,
        "cities_founded": 1
    })

    # Simulate 5 turns
    for turn in range(1, 6):
        print(f"\nTurn {turn}:")
        results = research_system.process_turn(science_per_turn=10, culture_per_turn=8)

        if results["eurekas_triggered"]:
            print(f"  Eureka triggered: {', '.join(results['eurekas_triggered'])}")
        if results["inspirations_triggered"]:
            print(f"  Inspiration triggered: {', '.join(results['inspirations_triggered'])}")
        if results["tech_completed"]:
            print(f"  Technology completed: {results['tech_completed']}")
        if results["civic_completed"]:
            print(f"  Civic completed: {results['civic_completed']}")

        status = research_system.get_research_status()
        print(f"  Tech progress: {status['tech_progress']:.1f}%")
        print(f"  Civic progress: {status['civic_progress']:.1f}%")
