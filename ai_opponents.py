"""
TropicRealms AI Opponents System
Comprehensive AI civilizations with distinct personalities, strategic decision-making,
and intelligent gameplay that adapts to difficulty levels.

Features:
- 4 unique AI personality types (Aggressive, Scientific, Economic, Balanced)
- Race-personality matching (Orcs → Aggressive, Elves → Scientific, etc.)
- Intelligent city placement, district building, and tech research
- Dynamic combat decisions with tactical evaluation
- Relationship tracking and diplomatic interactions
- Victory pursuit based on personality
- Difficulty scaling from Beginner to Expert
"""

import random
import math
from typing import Dict, List, Tuple, Optional, Set, Any
from enum import Enum
from dataclasses import dataclass, field

# Import game systems
try:
    from races import RACES, Race
except (ImportError, SyntaxError) as e:
    print(f"Warning: Could not import races module ({e}). Using fallback data.")
    RACES = {}
    Race = None

try:
    from tech_tree import TECH_TREE, Era
except (ImportError, SyntaxError):
    TECH_TREE = {}
    from enum import Enum
    class Era(Enum):
        ANCIENT = "Ancient"
        CLASSICAL = "Classical"
        MEDIEVAL = "Medieval"

try:
    from districts import DISTRICTS
except (ImportError, SyntaxError):
    DISTRICTS = {}

try:
    from combat import UNITS
except (ImportError, SyntaxError):
    UNITS = {}

try:
    from victory import VictoryType
except (ImportError, SyntaxError):
    from enum import Enum
    class VictoryType(Enum):
        DOMINATION = "Domination"
        KNOWLEDGE = "Knowledge"
        CULTURAL = "Cultural"
        WONDER = "Wonder"

try:
    from game_config import DIFFICULTY_PRESETS
except (ImportError, SyntaxError):
    DIFFICULTY_PRESETS = {}


# ============================================================================
# AI PERSONALITY TYPES
# ============================================================================

class AIPersonality(Enum):
    """Defines AI playstyle and strategic priorities"""
    AGGRESSIVE = "aggressive"
    SCIENTIFIC = "scientific"
    ECONOMIC = "economic"
    BALANCED = "balanced"


# Personality characteristics
PERSONALITY_TRAITS = {
    AIPersonality.AGGRESSIVE: {
        "name": "Warmonger",
        "description": "Builds massive armies, attacks early, seeks domination",
        "preferred_victory": VictoryType.DOMINATION,
        "military_priority": 0.7,
        "science_priority": 0.1,
        "economy_priority": 0.1,
        "culture_priority": 0.1,
        "expansion_rate": 0.6,
        "war_likelihood": 0.8,
        "diplomacy_style": "threatening",
        "relationship_decay": -2,  # Loses relationship points faster
        "unit_production_multiplier": 1.5,
        "preferred_districts": ["MILITARY", "INDUSTRIAL"],
        "preferred_techs": ["Bronze Working", "Iron Working", "Military Tactics",
                           "Engineering", "Gunpowder"],
        "aggression_threshold": 1.3,  # Attack if 1.3x stronger
    },

    AIPersonality.SCIENTIFIC: {
        "name": "Scientist",
        "description": "Prioritizes research, builds campuses, pursues knowledge victory",
        "preferred_victory": VictoryType.KNOWLEDGE,
        "military_priority": 0.1,
        "science_priority": 0.6,
        "economy_priority": 0.2,
        "culture_priority": 0.1,
        "expansion_rate": 0.4,
        "war_likelihood": 0.2,
        "diplomacy_style": "cooperative",
        "relationship_decay": 0,
        "unit_production_multiplier": 0.6,
        "preferred_districts": ["RESEARCH", "CULTURAL"],
        "preferred_techs": ["Writing", "Mathematics", "Education", "Scientific Theory",
                           "Philosophy", "Astronomy"],
        "aggression_threshold": 2.0,  # Only attacks if 2x stronger
    },

    AIPersonality.ECONOMIC: {
        "name": "Merchant",
        "description": "Focuses on gold and trade, builds commercial hubs, wonder victory",
        "preferred_victory": VictoryType.WONDER,
        "military_priority": 0.15,
        "science_priority": 0.2,
        "economy_priority": 0.55,
        "culture_priority": 0.1,
        "expansion_rate": 0.5,
        "war_likelihood": 0.3,
        "diplomacy_style": "friendly",
        "relationship_decay": 1,  # Gains relationship points faster
        "unit_production_multiplier": 0.7,
        "preferred_districts": ["ECONOMIC", "INDUSTRIAL", "HOUSING"],
        "preferred_techs": ["Currency", "Banking", "Trade", "Apprenticeship"],
        "aggression_threshold": 1.8,
    },

    AIPersonality.BALANCED: {
        "name": "Strategist",
        "description": "Mix of everything, adapts to situation",
        "preferred_victory": VictoryType.CULTURAL,  # Default, but adapts
        "military_priority": 0.25,
        "science_priority": 0.25,
        "economy_priority": 0.25,
        "culture_priority": 0.25,
        "expansion_rate": 0.5,
        "war_likelihood": 0.4,
        "diplomacy_style": "neutral",
        "relationship_decay": 0,
        "unit_production_multiplier": 1.0,
        "preferred_districts": ["RESEARCH", "ECONOMIC", "MILITARY"],
        "preferred_techs": [],  # Chooses based on situation
        "aggression_threshold": 1.5,
    }
}


# Race-to-Personality default mappings
RACE_PERSONALITY_DEFAULTS = {
    "Orc": AIPersonality.AGGRESSIVE,
    "Elf": AIPersonality.SCIENTIFIC,
    "Dwarf": AIPersonality.ECONOMIC,
    "Human": AIPersonality.BALANCED,
    "Halfling": AIPersonality.ECONOMIC,
}


# ============================================================================
# RELATIONSHIP & DIPLOMACY SYSTEM
# ============================================================================

class DiplomaticEvent(Enum):
    """Events that affect diplomatic relationships"""
    # Positive events
    TRADE_ESTABLISHED = "trade_established"
    MUTUAL_ENEMY_WAR = "mutual_enemy_war"
    TECH_SHARED = "tech_shared"
    GIFT_RECEIVED = "gift_received"
    ALLIANCE_FORMED = "alliance_formed"

    # Negative events
    DECLARED_WAR = "declared_war"
    CAPTURED_CITY = "captured_city"
    KILLED_UNITS = "killed_units"
    BORDER_VIOLATION = "border_violation"
    DENOUNCED = "denounced"
    BROKEN_PROMISE = "broken_promise"
    COMPETING_WONDER = "competing_wonder"


RELATIONSHIP_CHANGES = {
    # Positive
    DiplomaticEvent.TRADE_ESTABLISHED: +10,
    DiplomaticEvent.MUTUAL_ENEMY_WAR: +20,
    DiplomaticEvent.TECH_SHARED: +15,
    DiplomaticEvent.GIFT_RECEIVED: +8,
    DiplomaticEvent.ALLIANCE_FORMED: +30,

    # Negative
    DiplomaticEvent.DECLARED_WAR: -50,
    DiplomaticEvent.CAPTURED_CITY: -30,
    DiplomaticEvent.KILLED_UNITS: -5,
    DiplomaticEvent.BORDER_VIOLATION: -10,
    DiplomaticEvent.DENOUNCED: -20,
    DiplomaticEvent.BROKEN_PROMISE: -25,
    DiplomaticEvent.COMPETING_WONDER: -8,
}


@dataclass
class DiplomaticRelationship:
    """Tracks relationship between two civilizations"""
    civ_a: str
    civ_b: str
    relationship: int = 0  # -100 to +100
    at_war: bool = False
    war_start_turn: Optional[int] = None
    trade_active: bool = False
    alliance: bool = False
    recent_events: List[Tuple[int, DiplomaticEvent]] = field(default_factory=list)  # (turn, event)

    def get_relationship_status(self) -> str:
        """Get text description of relationship"""
        if self.at_war:
            return "At War"
        elif self.alliance:
            return "Allied"
        elif self.relationship >= 60:
            return "Friendly"
        elif self.relationship >= 20:
            return "Neutral"
        elif self.relationship >= -20:
            return "Cautious"
        elif self.relationship >= -60:
            return "Unfriendly"
        else:
            return "Hostile"

    def modify_relationship(self, change: int, turn: int, event: Optional[DiplomaticEvent] = None):
        """Modify relationship score"""
        self.relationship = max(-100, min(100, self.relationship + change))
        if event:
            self.recent_events.append((turn, event))
            # Keep only last 10 events
            if len(self.recent_events) > 10:
                self.recent_events = self.recent_events[-10:]


class AIDiplomat:
    """Handles diplomatic decisions and relationship management"""

    def __init__(self):
        self.relationships: Dict[Tuple[str, str], DiplomaticRelationship] = {}

    def get_relationship(self, civ_a: str, civ_b: str) -> DiplomaticRelationship:
        """Get or create relationship between two civs"""
        # Normalize order (alphabetical)
        key = tuple(sorted([civ_a, civ_b]))
        if key not in self.relationships:
            self.relationships[key] = DiplomaticRelationship(civ_a=key[0], civ_b=key[1])
        return self.relationships[key]

    def calculate_relationship_change(self, event: DiplomaticEvent,
                                     context: Dict[str, Any] = None) -> int:
        """Calculate relationship change from an event"""
        base_change = RELATIONSHIP_CHANGES.get(event, 0)

        # Apply contextual modifiers
        if context:
            if event == DiplomaticEvent.KILLED_UNITS:
                # More units killed = worse relationship
                units_killed = context.get("units_killed", 1)
                base_change *= units_killed
            elif event == DiplomaticEvent.GIFT_RECEIVED:
                # More valuable gift = better relationship
                value = context.get("value", 1)
                base_change = int(base_change * (value / 100))

        return base_change

    def should_declare_war(self, ai_civ: 'AIOpponent', target_civ: str,
                          game_state: Dict[str, Any]) -> bool:
        """Determine if AI should declare war on target"""
        rel = self.get_relationship(ai_civ.civ_name, target_civ)

        # Already at war
        if rel.at_war:
            return False

        # Peaceful personalities less likely to attack
        traits = PERSONALITY_TRAITS[ai_civ.personality]
        war_chance = traits["war_likelihood"]

        # Relationship affects war likelihood
        if rel.relationship > 40:
            return False  # Too friendly
        elif rel.relationship < -40:
            war_chance += 0.2  # More likely if hostile

        # Check military strength
        ai_strength = ai_civ._calculate_military_strength(game_state)
        target_strength = game_state.get("civilizations", {}).get(target_civ, {}).get("military_strength", 1)

        strength_ratio = ai_strength / max(target_strength, 1)
        aggression_threshold = traits["aggression_threshold"]

        # Strong enough to attack?
        if strength_ratio < aggression_threshold:
            return False

        # Random chance based on personality
        return random.random() < war_chance

    def generate_demand(self, ai_civ: 'AIOpponent', player: str,
                       game_state: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Generate diplomatic demand (tribute, territory, etc.)"""
        rel = self.get_relationship(ai_civ.civ_name, player)

        # Only make demands if hostile or aggressive personality
        if rel.relationship > -20 and ai_civ.personality != AIPersonality.AGGRESSIVE:
            return None

        # Check if AI is stronger
        ai_strength = ai_civ._calculate_military_strength(game_state)
        player_strength = game_state.get("player_military_strength", 1)

        if ai_strength < player_strength * 1.5:
            return None  # Not strong enough to demand

        # Generate random demand
        demand_types = ["gold", "territory", "denounce_enemy"]
        demand_type = random.choice(demand_types)

        return {
            "type": demand_type,
            "from": ai_civ.civ_name,
            "to": player,
            "amount": random.randint(50, 200) if demand_type == "gold" else None,
            "turns_to_respond": 5,
            "threat_level": "high" if ai_strength > player_strength * 2 else "medium"
        }

    def update_relationships_end_of_turn(self, current_turn: int):
        """Apply natural relationship decay/growth each turn"""
        for rel in self.relationships.values():
            # Wars increase hostility over time
            if rel.at_war:
                rel.modify_relationship(-1, current_turn)
            # Alliances improve over time
            elif rel.alliance:
                rel.modify_relationship(1, current_turn)
            # Trade improves relations slowly
            elif rel.trade_active:
                rel.modify_relationship(1, current_turn)


# ============================================================================
# AI OPPONENT CLASS
# ============================================================================

@dataclass
class AIMemory:
    """AI's memory of game state and decisions"""
    last_city_founded_turn: int = 0
    last_war_declared_turn: int = 0
    cities_lost: int = 0
    cities_captured: int = 0
    wonders_built: int = 0
    current_focus: str = "expansion"  # expansion, military, science, economy, culture
    failed_attacks: int = 0
    successful_attacks: int = 0
    total_units_lost: int = 0
    total_units_killed: int = 0


class AIOpponent:
    """
    Represents an AI-controlled civilization with decision-making capabilities
    """

    def __init__(self, civ_name: str, race: str, personality: AIPersonality,
                 difficulty: str, color: Tuple[int, int, int] = None):
        self.civ_name = civ_name
        self.race = race
        self.personality = personality
        self.difficulty = difficulty
        self.color = color or (random.randint(50, 200), random.randint(50, 200), random.randint(50, 200))

        # Get difficulty bonuses
        self.difficulty_config = DIFFICULTY_PRESETS.get(difficulty, {})
        self.resource_bonus = self.difficulty_config.get("ai_bonus_resources", 0) / 100
        self.tech_bonus = self.difficulty_config.get("ai_bonus_tech", 0) / 100

        # AI state
        self.memory = AIMemory()
        self.cities: List[str] = []
        self.units: Dict[str, Any] = {}  # unit_id -> unit data
        self.techs_researched: Set[str] = set()
        self.civics_researched: Set[str] = set()
        self.current_research: Optional[str] = None
        self.current_civic: Optional[str] = None
        self.gold: int = 0
        self.science: int = 0
        self.culture: int = 0
        self.production: int = 0

        # Strategic state
        self.target_enemy: Optional[str] = None
        self.expansion_targets: List[Tuple[int, int]] = []
        self.current_strategy: str = self._determine_initial_strategy()

    def _determine_initial_strategy(self) -> str:
        """Determine starting strategy based on personality"""
        traits = PERSONALITY_TRAITS[self.personality]
        strategies = {
            "expansion": traits["expansion_rate"],
            "military": traits["military_priority"],
            "science": traits["science_priority"],
            "economy": traits["economy_priority"]
        }
        return max(strategies, key=strategies.get)

    # ========================================================================
    # MAIN TURN PROCESSING
    # ========================================================================

    def process_turn(self, game_state: Dict[str, Any], current_turn: int) -> List[Dict[str, Any]]:
        """
        Main AI turn processing - makes all decisions for this turn

        Returns list of actions to execute
        """
        actions = []

        # Update memory and assess situation
        self._update_situation_assessment(game_state, current_turn)

        # Priority order of decisions
        # 1. City management and production
        for city in self.cities:
            city_actions = self._process_city_turn(city, game_state, current_turn)
            actions.extend(city_actions)

        # 2. Research decisions
        research_action = self._decide_research(game_state, current_turn)
        if research_action:
            actions.append(research_action)

        # 3. Unit movement and combat
        for unit_id, unit in self.units.items():
            unit_actions = self._process_unit_turn(unit_id, unit, game_state, current_turn)
            actions.extend(unit_actions)

        # 4. Diplomatic decisions
        diplomatic_actions = self._process_diplomacy(game_state, current_turn)
        actions.extend(diplomatic_actions)

        # 5. City expansion
        if self._should_found_city(game_state, current_turn):
            expansion_action = self._decide_city_placement(game_state, current_turn)
            if expansion_action:
                actions.append(expansion_action)

        # 6. Strategic reassessment
        self._update_strategy(game_state, current_turn)

        return actions

    # ========================================================================
    # CITY PLACEMENT & MANAGEMENT
    # ========================================================================

    def _should_found_city(self, game_state: Dict[str, Any], current_turn: int) -> bool:
        """Determine if AI should found a new city"""
        turns_since_last = current_turn - self.memory.last_city_founded_turn

        # Need time between cities
        if turns_since_last < 15:
            return False

        # Check if we have a settler
        has_settler = any(u.get("type") == "settler" for u in self.units.values())
        if not has_settler:
            return False

        # Expansion rate based on personality
        traits = PERSONALITY_TRAITS[self.personality]
        max_cities = int(10 * traits["expansion_rate"])

        return len(self.cities) < max_cities

    def decide_city_placement(self, game_state: Dict[str, Any],
                             current_turn: int) -> Optional[Tuple[int, int]]:
        """
        Find optimal location for new city

        Returns (x, y) coordinates or None
        """
        map_data = game_state.get("map", {})
        existing_cities = game_state.get("all_cities", [])

        best_location = None
        best_score = -1000

        # Get available tiles (not too close to other cities)
        for x in range(map_data.get("width", 0)):
            for y in range(map_data.get("height", 0)):
                tile = map_data.get("tiles", {}).get((x, y), {})

                # Basic requirements
                if tile.get("terrain") in ["ocean", "mountain"]:
                    continue
                if tile.get("owner"):
                    continue

                # Check distance to other cities (min 4 tiles)
                too_close = False
                for city_pos in existing_cities:
                    dist = self._distance(x, y, city_pos[0], city_pos[1])
                    if dist < 4:
                        too_close = True
                        break

                if too_close:
                    continue

                # Score this location
                score = self._evaluate_city_location(x, y, map_data, game_state)

                if score > best_score:
                    best_score = score
                    best_location = (x, y)

        return best_location

    def _evaluate_city_location(self, x: int, y: int, map_data: Dict[str, Any],
                                game_state: Dict[str, Any]) -> float:
        """Evaluate quality of a city location"""
        score = 0.0

        # Get surrounding tiles (3x3 area)
        for dx in range(-1, 2):
            for dy in range(-1, 2):
                tx, ty = x + dx, y + dy
                tile = map_data.get("tiles", {}).get((tx, ty), {})

                terrain = tile.get("terrain", "")

                # Terrain preferences
                if terrain in ["grassland", "plains"]:
                    score += 2
                elif terrain == "forest":
                    score += 1.5
                elif terrain == "hills":
                    score += 1
                elif terrain == "coast":
                    score += 0.5

                # Resources
                if tile.get("resource"):
                    resource_type = tile["resource"]
                    if resource_type in ["wheat", "cattle", "fish"]:
                        score += 3  # Food resources
                    elif resource_type in ["iron", "copper", "horses"]:
                        score += 2.5  # Strategic resources
                    elif resource_type in ["gold", "gems"]:
                        score += 2  # Luxury resources

        # Fresh water bonus
        if self._near_fresh_water(x, y, map_data):
            score += 5

        # Coast access (good for trade)
        if self._near_coast(x, y, map_data):
            score += 2

        # Personality-based preferences
        traits = PERSONALITY_TRAITS[self.personality]

        # Aggressive personalities prefer defensible positions
        if self.personality == AIPersonality.AGGRESSIVE:
            if self._is_defensible(x, y, map_data):
                score += 3

        # Scientific personalities prefer high-science tiles
        elif self.personality == AIPersonality.SCIENTIFIC:
            jungle_count = self._count_adjacent_terrain(x, y, map_data, "jungle")
            mountain_count = self._count_adjacent_terrain(x, y, map_data, "mountain")
            score += (jungle_count + mountain_count) * 2

        return score

    # ========================================================================
    # DISTRICT BUILDING
    # ========================================================================

    def decide_district_build(self, city: str, game_state: Dict[str, Any],
                             current_turn: int) -> Optional[str]:
        """Decide which district to build in a city"""
        city_data = game_state.get("cities", {}).get(city, {})
        existing_districts = city_data.get("districts", [])

        # Get personality preferences
        traits = PERSONALITY_TRAITS[self.personality]
        preferred = traits["preferred_districts"]

        # Score each available district
        district_scores = {}

        for district_type, district_info in DISTRICTS.items():
            # Already have this district?
            if district_type in existing_districts:
                continue

            # Tech requirement met?
            required_tech = district_info.get("unlocked_by")
            if required_tech and required_tech not in self.techs_researched:
                continue

            # Base score
            score = 0

            # Personality preference
            if district_type in preferred:
                score += 30

            # Specific personality bonuses
            if self.personality == AIPersonality.AGGRESSIVE:
                if district_type == "MILITARY":
                    score += 40
                elif district_type == "INDUSTRIAL":
                    score += 20

            elif self.personality == AIPersonality.SCIENTIFIC:
                if district_type == "RESEARCH":
                    score += 40
                elif district_type == "CULTURAL":
                    score += 15

            elif self.personality == AIPersonality.ECONOMIC:
                if district_type == "ECONOMIC":
                    score += 40
                elif district_type == "INDUSTRIAL":
                    score += 20
                elif district_type == "HOUSING":
                    score += 15

            elif self.personality == AIPersonality.BALANCED:
                # Balanced approach - fill gaps
                district_counts = self._count_empire_districts(game_state)
                if district_counts.get(district_type, 0) == 0:
                    score += 25  # Don't have any yet

            # Adjacency bonus potential
            adjacency_score = self._evaluate_district_adjacency(
                city, district_type, city_data, game_state
            )
            score += adjacency_score * 5

            district_scores[district_type] = score

        if not district_scores:
            return None

        # Return highest scoring district
        return max(district_scores, key=district_scores.get)

    def _evaluate_district_adjacency(self, city: str, district_type: str,
                                     city_data: Dict[str, Any],
                                     game_state: Dict[str, Any]) -> float:
        """Evaluate potential adjacency bonuses for a district"""
        # Simplified - would need actual tile positions
        district_info = DISTRICTS.get(district_type, {})
        adjacency_rules = district_info.get("adjacency", {})

        # Return estimated adjacency value
        return random.uniform(0, 3)  # Placeholder

    # ========================================================================
    # TECH & CIVIC RESEARCH
    # ========================================================================

    def _decide_research(self, game_state: Dict[str, Any],
                        current_turn: int) -> Optional[Dict[str, Any]]:
        """Decide which tech to research"""
        # Already researching something?
        if self.current_research:
            return None

        available_techs = self._get_available_techs()
        if not available_techs:
            return None

        # Score each tech
        tech_scores = {}
        traits = PERSONALITY_TRAITS[self.personality]

        for tech_name in available_techs:
            score = 0

            # Personality preferences
            if tech_name in traits["preferred_techs"]:
                score += 50

            # Strategic value
            tech_data = TECH_TREE.get(tech_name, {})
            # Handle both dict and object types
            if hasattr(tech_data, 'unlocks'):
                unlocks = tech_data.unlocks
                cost = tech_data.cost
            else:
                unlocks = tech_data.get("unlocks", {})
                cost = tech_data.get("cost", 100)

            # Military techs for aggressive
            if self.personality == AIPersonality.AGGRESSIVE:
                if "units" in unlocks and any("military" in u.lower() for u in unlocks["units"]):
                    score += 40

            # Science techs for scientific
            elif self.personality == AIPersonality.SCIENTIFIC:
                if "buildings" in unlocks and any("librar" in b.lower() or "universit" in b.lower()
                                                  for b in unlocks.get("buildings", [])):
                    score += 40

            # Economic techs for economic
            elif self.personality == AIPersonality.ECONOMIC:
                if tech_name in ["Currency", "Banking", "Trade", "Guilds"]:
                    score += 40

            # Cheaper techs are more attractive
            score += (200 - cost) / 10

            # Check if eureka is available
            if self._can_trigger_eureka(tech_name, game_state):
                score += 20

            tech_scores[tech_name] = score

        if not tech_scores:
            return None

        chosen_tech = max(tech_scores, key=tech_scores.get)
        self.current_research = chosen_tech

        return {
            "action": "start_research",
            "tech": chosen_tech,
            "civ": self.civ_name
        }

    def _get_available_techs(self) -> List[str]:
        """Get list of techs available to research"""
        available = []

        for tech_name, tech_data in TECH_TREE.items():
            # Already researched?
            if tech_name in self.techs_researched:
                continue

            # Prerequisites met?
            # Handle both dict and object types
            if hasattr(tech_data, 'prerequisites'):
                prereqs = tech_data.prerequisites
            else:
                prereqs = tech_data.get("prerequisites", [])

            if all(p in self.techs_researched for p in prereqs):
                available.append(tech_name)

        return available

    def _can_trigger_eureka(self, tech_name: str, game_state: Dict[str, Any]) -> bool:
        """Check if eureka condition can be triggered"""
        # Simplified - would need actual condition checking
        return random.random() < 0.3

    # ========================================================================
    # UNIT PRODUCTION & COMBAT
    # ========================================================================

    def decide_unit_production(self, city: str, game_state: Dict[str, Any],
                              current_turn: int) -> Optional[str]:
        """Decide which unit to produce in a city"""
        traits = PERSONALITY_TRAITS[self.personality]
        military_priority = traits["military_priority"]

        # Current military situation
        ai_military_strength = self._calculate_military_strength(game_state)
        total_enemy_strength = self._calculate_total_enemy_strength(game_state)

        # Decide between military and civilian units
        military_chance = military_priority

        # Boost military if threatened
        if total_enemy_strength > ai_military_strength * 1.5:
            military_chance += 0.3

        # At war? Build more military
        if self._is_at_war(game_state):
            military_chance += 0.4

        # Aggressive personalities always build military
        if self.personality == AIPersonality.AGGRESSIVE:
            military_chance = max(military_chance, 0.7)

        # Decide
        if random.random() < military_chance:
            return self._choose_military_unit(game_state)
        else:
            return self._choose_civilian_unit(game_state, current_turn)

    def _choose_military_unit(self, game_state: Dict[str, Any]) -> Optional[str]:
        """Choose which military unit to build"""
        available_units = []

        for unit_name, unit_data in UNITS.items():
            # Check tech requirements
            required_tech = unit_data.get("required_tech")
            if required_tech and required_tech not in self.techs_researched:
                continue

            # Check building requirements
            required_building = unit_data.get("required_building")
            if required_building:
                # Would need to check if city has building
                pass

            available_units.append(unit_name)

        if not available_units:
            return "Warrior"  # Default

        # Personality preferences
        if self.personality == AIPersonality.AGGRESSIVE:
            # Prefer strong melee units
            preferences = ["Swordsman", "Knight", "Berserker", "Warrior"]
        else:
            # Prefer defensive/ranged
            preferences = ["Archer", "Crossbowman", "Spearman"]

        # Choose from preferences that are available
        for pref in preferences:
            if pref in available_units:
                return pref

        return random.choice(available_units)

    def _choose_civilian_unit(self, game_state: Dict[str, Any],
                             current_turn: int) -> Optional[str]:
        """Choose which civilian unit to build"""
        # Need more cities?
        if len(self.cities) < 4 and current_turn > 20:
            return "Settler"

        # Need workers for improvements
        worker_count = sum(1 for u in self.units.values() if u.get("type") == "worker")
        if worker_count < len(self.cities):
            return "Worker"

        # Default to scout for exploration
        return "Scout"

    def decide_combat_action(self, unit_id: str, unit: Dict[str, Any],
                            game_state: Dict[str, Any],
                            current_turn: int) -> Optional[Dict[str, Any]]:
        """Decide combat action for a military unit"""
        unit_pos = unit.get("position", (0, 0))
        unit_type = unit.get("type", "")
        unit_strength = unit.get("strength", 20)
        unit_health = unit.get("health", 100)

        # Find visible enemy units
        visible_enemies = self._find_visible_enemies(unit_pos, game_state)

        if not visible_enemies:
            # No enemies - patrol or move to front
            return self._decide_movement(unit_id, unit, game_state)

        # Evaluate each enemy
        best_target = None
        best_score = -1000

        for enemy_id, enemy_data in visible_enemies.items():
            score = self._evaluate_combat_target(
                unit, enemy_data, game_state
            )

            if score > best_score:
                best_score = score
                best_target = enemy_id

        if not best_target:
            return None

        enemy = visible_enemies[best_target]
        enemy_strength = enemy.get("strength", 20)

        # Should we attack?
        traits = PERSONALITY_TRAITS[self.personality]
        strength_ratio = unit_strength / max(enemy_strength, 1)

        # Low health? Retreat
        if unit_health < 30:
            return {
                "action": "retreat",
                "unit_id": unit_id,
                "direction": self._find_retreat_direction(unit_pos, visible_enemies, game_state)
            }

        # Strong enough to attack?
        if strength_ratio >= traits["aggression_threshold"] or self.personality == AIPersonality.AGGRESSIVE:
            return {
                "action": "attack",
                "unit_id": unit_id,
                "target": best_target,
                "target_pos": enemy.get("position")
            }

        # Otherwise, defensive position
        return {
            "action": "defend",
            "unit_id": unit_id,
            "position": unit_pos
        }

    def _evaluate_combat_target(self, unit: Dict[str, Any],
                                enemy: Dict[str, Any],
                                game_state: Dict[str, Any]) -> float:
        """Evaluate priority of attacking an enemy unit"""
        score = 0.0

        # Weaker enemies are better targets
        unit_strength = unit.get("strength", 20)
        enemy_strength = enemy.get("strength", 20)
        strength_diff = unit_strength - enemy_strength
        score += strength_diff * 2

        # Low health enemies
        enemy_health = enemy.get("health", 100)
        if enemy_health < 50:
            score += 20
        if enemy_health < 30:
            score += 30

        # Distance penalty
        unit_pos = unit.get("position", (0, 0))
        enemy_pos = enemy.get("position", (0, 0))
        distance = self._distance(unit_pos[0], unit_pos[1], enemy_pos[0], enemy_pos[1])
        score -= distance * 5

        # High-value targets (siege, ranged)
        enemy_type = enemy.get("type", "")
        if enemy_type in ["catapult", "battering_ram"]:
            score += 40
        elif enemy_type in ["archer", "crossbowman"]:
            score += 20

        return score

    # ========================================================================
    # DIPLOMACY
    # ========================================================================

    def evaluate_war_declaration(self, target_civ: str,
                                 game_state: Dict[str, Any],
                                 diplomat: AIDiplomat,
                                 current_turn: int) -> bool:
        """Evaluate whether to declare war"""
        return diplomat.should_declare_war(self, target_civ, game_state)

    def _process_diplomacy(self, game_state: Dict[str, Any],
                          current_turn: int) -> List[Dict[str, Any]]:
        """Process diplomatic actions"""
        actions = []

        # Check for war declarations (every 10 turns)
        if current_turn % 10 == 0 and not self._is_at_war(game_state):
            # Consider war
            pass

        return actions

    # ========================================================================
    # HELPER METHODS
    # ========================================================================

    def _process_city_turn(self, city: str, game_state: Dict[str, Any],
                          current_turn: int) -> List[Dict[str, Any]]:
        """Process all decisions for a city"""
        actions = []

        city_data = game_state.get("cities", {}).get(city, {})

        # What should city produce?
        if not city_data.get("current_production"):
            # Decide between district, building, unit
            choice = random.choices(
                ["district", "building", "unit"],
                weights=[0.3, 0.3, 0.4]
            )[0]

            if choice == "district":
                district = self.decide_district_build(city, game_state, current_turn)
                if district:
                    actions.append({
                        "action": "build_district",
                        "city": city,
                        "district": district
                    })

            elif choice == "unit":
                unit = self.decide_unit_production(city, game_state, current_turn)
                if unit:
                    actions.append({
                        "action": "produce_unit",
                        "city": city,
                        "unit": unit
                    })

        return actions

    def _process_unit_turn(self, unit_id: str, unit: Dict[str, Any],
                          game_state: Dict[str, Any],
                          current_turn: int) -> List[Dict[str, Any]]:
        """Process all decisions for a unit"""
        actions = []

        unit_type = unit.get("type", "")

        if unit_type in ["warrior", "archer", "swordsman", "horseman", "knight"]:
            # Military unit
            combat_action = self.decide_combat_action(unit_id, unit, game_state, current_turn)
            if combat_action:
                actions.append(combat_action)

        elif unit_type == "settler":
            # Find place to settle
            location = self.decide_city_placement(game_state, current_turn)
            if location:
                actions.append({
                    "action": "found_city",
                    "unit_id": unit_id,
                    "position": location
                })

        return actions

    def _update_situation_assessment(self, game_state: Dict[str, Any], current_turn: int):
        """Update AI's understanding of the game situation"""
        # Update city count
        self.cities = game_state.get(f"{self.civ_name}_cities", [])

        # Update resources
        civ_data = game_state.get("civilizations", {}).get(self.civ_name, {})
        self.gold = civ_data.get("gold", 0)
        self.science = civ_data.get("science", 0)
        self.culture = civ_data.get("culture", 0)

    def _update_strategy(self, game_state: Dict[str, Any], current_turn: int):
        """Reassess and update current strategy"""
        # Check if current strategy is working
        if current_turn % 25 == 0:
            # Periodically reassess
            self.current_strategy = self._determine_best_strategy(game_state)

    def _determine_best_strategy(self, game_state: Dict[str, Any]) -> str:
        """Determine best strategy based on current game state"""
        # Simplified - would analyze victory progress, threats, etc.
        return self.current_strategy

    def _calculate_military_strength(self, game_state: Dict[str, Any]) -> int:
        """Calculate total military strength"""
        total = 0
        for unit in self.units.values():
            total += unit.get("strength", 0)
        return total

    def _calculate_total_enemy_strength(self, game_state: Dict[str, Any]) -> int:
        """Calculate combined enemy military strength"""
        total = 0
        all_civs = game_state.get("civilizations", {})
        for civ_name, civ_data in all_civs.items():
            if civ_name != self.civ_name:
                total += civ_data.get("military_strength", 0)
        return total

    def _is_at_war(self, game_state: Dict[str, Any]) -> bool:
        """Check if AI is currently at war"""
        wars = game_state.get("wars", [])
        return self.civ_name in wars

    def _find_visible_enemies(self, pos: Tuple[int, int],
                             game_state: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
        """Find enemy units visible from position"""
        # Simplified - would need actual vision calculations
        return {}

    def _decide_movement(self, unit_id: str, unit: Dict[str, Any],
                        game_state: Dict[str, Any]) -> Dict[str, Any]:
        """Decide where to move a unit"""
        # Simplified movement logic
        return {
            "action": "move",
            "unit_id": unit_id,
            "direction": random.choice(["north", "south", "east", "west"])
        }

    def _find_retreat_direction(self, pos: Tuple[int, int],
                               enemies: Dict[str, Dict[str, Any]],
                               game_state: Dict[str, Any]) -> str:
        """Find best direction to retreat"""
        # Move away from enemies
        return "south"  # Placeholder

    def _count_empire_districts(self, game_state: Dict[str, Any]) -> Dict[str, int]:
        """Count how many of each district type AI has"""
        counts = {}
        for city in self.cities:
            city_data = game_state.get("cities", {}).get(city, {})
            for district in city_data.get("districts", []):
                counts[district] = counts.get(district, 0) + 1
        return counts

    def get_preferred_victory(self) -> VictoryType:
        """Get AI's preferred victory type"""
        traits = PERSONALITY_TRAITS[self.personality]
        return traits["preferred_victory"]

    # ========================================================================
    # UTILITY FUNCTIONS
    # ========================================================================

    @staticmethod
    def _distance(x1: int, y1: int, x2: int, y2: int) -> float:
        """Calculate distance between two points"""
        return math.sqrt((x2 - x1)**2 + (y2 - y1)**2)

    @staticmethod
    def _near_fresh_water(x: int, y: int, map_data: Dict[str, Any]) -> bool:
        """Check if tile is near fresh water"""
        # Check adjacent tiles for river or lake
        for dx, dy in [(-1,0), (1,0), (0,-1), (0,1)]:
            tile = map_data.get("tiles", {}).get((x+dx, y+dy), {})
            if tile.get("has_river") or tile.get("terrain") == "lake":
                return True
        return False

    @staticmethod
    def _near_coast(x: int, y: int, map_data: Dict[str, Any]) -> bool:
        """Check if tile is near coast"""
        for dx, dy in [(-1,0), (1,0), (0,-1), (0,1)]:
            tile = map_data.get("tiles", {}).get((x+dx, y+dy), {})
            if tile.get("terrain") == "coast":
                return True
        return False

    @staticmethod
    def _is_defensible(x: int, y: int, map_data: Dict[str, Any]) -> bool:
        """Check if position is defensible (hills, forests nearby)"""
        tile = map_data.get("tiles", {}).get((x, y), {})
        terrain = tile.get("terrain", "")
        return terrain in ["hills", "forest", "jungle"]

    @staticmethod
    def _count_adjacent_terrain(x: int, y: int, map_data: Dict[str, Any],
                               terrain_type: str) -> int:
        """Count adjacent tiles of specific terrain"""
        count = 0
        for dx in range(-1, 2):
            for dy in range(-1, 2):
                if dx == 0 and dy == 0:
                    continue
                tile = map_data.get("tiles", {}).get((x+dx, y+dy), {})
                if tile.get("terrain") == terrain_type:
                    count += 1
        return count


# ============================================================================
# AI MANAGER
# ============================================================================

class AIManager:
    """
    Manages all AI opponents and coordinates their turns
    """

    def __init__(self, num_opponents: int, difficulty: str,
                 player_race: str = "Human"):
        self.difficulty = difficulty
        self.ai_civs: List[AIOpponent] = []
        self.diplomat = AIDiplomat()
        self.current_turn = 0

        # Generate AI opponents
        self._generate_opponents(num_opponents, player_race)

    def _generate_opponents(self, num_opponents: int, player_race: str):
        """Generate AI opponents with appropriate personalities"""
        available_races = list(RACES.keys()) if RACES else ["Human", "Elf", "Orc", "Dwarf", "Halfling"]

        # Remove player race from options (to avoid duplicates)
        if player_race in available_races:
            available_races.remove(player_race)

        for i in range(num_opponents):
            # Select race
            race = random.choice(available_races)

            # Get default personality for race, with some randomization
            default_personality = RACE_PERSONALITY_DEFAULTS.get(
                race, AIPersonality.BALANCED
            )

            # 70% chance of default personality, 30% random
            if random.random() < 0.7:
                personality = default_personality
            else:
                personality = random.choice(list(AIPersonality))

            # Create AI
            ai_name = f"{race} Empire {i+1}"
            ai = AIOpponent(
                civ_name=ai_name,
                race=race,
                personality=personality,
                difficulty=self.difficulty
            )

            self.ai_civs.append(ai)

            print(f"Generated AI: {ai_name} ({race}) - {personality.value} playstyle")

    def process_all_ai_turns(self, game_state: Dict[str, Any]) -> Dict[str, List[Dict[str, Any]]]:
        """
        Process turns for all AI civilizations

        Returns dict mapping civ_name to list of actions
        """
        self.current_turn = game_state.get("current_turn", 0)
        all_actions = {}

        # Process each AI
        for ai in self.ai_civs:
            actions = ai.process_turn(game_state, self.current_turn)
            all_actions[ai.civ_name] = actions

        # Update diplomacy
        self.diplomat.update_relationships_end_of_turn(self.current_turn)

        return all_actions

    def get_ai_by_name(self, civ_name: str) -> Optional[AIOpponent]:
        """Get AI opponent by civilization name"""
        for ai in self.ai_civs:
            if ai.civ_name == civ_name:
                return ai
        return None

    def get_all_ais(self) -> List[AIOpponent]:
        """Get all AI opponents"""
        return self.ai_civs.copy()

    def handle_diplomatic_event(self, event: DiplomaticEvent,
                               civ_a: str, civ_b: str,
                               context: Dict[str, Any] = None):
        """Handle a diplomatic event between two civilizations"""
        rel = self.diplomat.get_relationship(civ_a, civ_b)
        change = self.diplomat.calculate_relationship_change(event, context)
        rel.modify_relationship(change, self.current_turn, event)

        print(f"Diplomatic event: {event.value} between {civ_a} and {civ_b}")
        print(f"Relationship change: {change:+d} (now {rel.relationship})")

    def declare_war(self, aggressor: str, defender: str):
        """Declare war between two civilizations"""
        rel = self.diplomat.get_relationship(aggressor, defender)
        rel.at_war = True
        rel.war_start_turn = self.current_turn

        self.handle_diplomatic_event(
            DiplomaticEvent.DECLARED_WAR,
            aggressor, defender
        )

    def make_peace(self, civ_a: str, civ_b: str):
        """End war between two civilizations"""
        rel = self.diplomat.get_relationship(civ_a, civ_b)
        rel.at_war = False
        rel.war_start_turn = None

    def get_relationship_status(self, civ_a: str, civ_b: str) -> str:
        """Get relationship status between two civs"""
        rel = self.diplomat.get_relationship(civ_a, civ_b)
        return rel.get_relationship_status()

    def get_ai_status_report(self, civ_name: str) -> Dict[str, Any]:
        """Get detailed status report for an AI"""
        ai = self.get_ai_by_name(civ_name)
        if not ai:
            return {}

        traits = PERSONALITY_TRAITS[ai.personality]

        return {
            "civ_name": ai.civ_name,
            "race": ai.race,
            "personality": ai.personality.value,
            "personality_description": traits["description"],
            "difficulty": ai.difficulty,
            "num_cities": len(ai.cities),
            "num_units": len(ai.units),
            "gold": ai.gold,
            "science": ai.science,
            "culture": ai.culture,
            "current_strategy": ai.current_strategy,
            "preferred_victory": ai.get_preferred_victory().value,
            "techs_researched": len(ai.techs_researched),
            "current_research": ai.current_research,
            "military_strength": ai._calculate_military_strength({}),
            "memory": {
                "cities_founded": len(ai.cities),
                "cities_lost": ai.memory.cities_lost,
                "cities_captured": ai.memory.cities_captured,
                "wonders_built": ai.memory.wonders_built,
                "current_focus": ai.memory.current_focus
            }
        }


# ============================================================================
# EXAMPLE USAGE & TESTING
# ============================================================================

if __name__ == "__main__":
    print("=" * 70)
    print("TROPICROEALMS AI OPPONENTS SYSTEM")
    print("=" * 70)

    # Create AI manager
    print("\nInitializing AI Manager with 3 opponents on Hard difficulty...")
    manager = AIManager(num_opponents=3, difficulty="Hard", player_race="Human")

    print(f"\nCreated {len(manager.ai_civs)} AI opponents:")
    for ai in manager.ai_civs:
        traits = PERSONALITY_TRAITS[ai.personality]
        print(f"\n  {ai.civ_name}")
        print(f"    Race: {ai.race}")
        print(f"    Personality: {ai.personality.value} - {traits['name']}")
        print(f"    Strategy: {traits['description']}")
        print(f"    Preferred Victory: {traits['preferred_victory'].value}")
        print(f"    War Likelihood: {traits['war_likelihood']*100:.0f}%")
        print(f"    Difficulty Bonuses: +{ai.resource_bonus*100:.0f}% resources, +{ai.tech_bonus*100:.0f}% tech")

    # Test diplomatic relationships
    print("\n" + "=" * 70)
    print("TESTING DIPLOMATIC RELATIONSHIPS")
    print("=" * 70)

    ai1 = manager.ai_civs[0].civ_name
    ai2 = manager.ai_civs[1].civ_name

    print(f"\nInitial relationship between {ai1} and {ai2}:")
    rel = manager.diplomat.get_relationship(ai1, ai2)
    print(f"  Status: {rel.get_relationship_status()}")
    print(f"  Score: {rel.relationship}")

    # Simulate trade
    print(f"\n{ai1} establishes trade with {ai2}...")
    manager.handle_diplomatic_event(DiplomaticEvent.TRADE_ESTABLISHED, ai1, ai2)

    print(f"New relationship: {rel.get_relationship_status()} ({rel.relationship})")

    # Simulate war declaration
    print(f"\n{ai1} declares war on {ai2}!")
    manager.declare_war(ai1, ai2)

    print(f"War status: {rel.get_relationship_status()} ({rel.relationship})")

    # Test AI turn processing
    print("\n" + "=" * 70)
    print("TESTING AI TURN PROCESSING")
    print("=" * 70)

    # Create simple game state
    game_state = {
        "current_turn": 10,
        "map": {
            "width": 50,
            "height": 50,
            "tiles": {}
        },
        "civilizations": {},
        "all_cities": [],
        "wars": [ai1, ai2]
    }

    print("\nProcessing AI turns for turn 10...")
    all_actions = manager.process_all_ai_turns(game_state)

    for civ_name, actions in all_actions.items():
        print(f"\n{civ_name} actions:")
        if actions:
            for action in actions[:3]:  # Show first 3 actions
                print(f"  - {action.get('action', 'unknown')}")
        else:
            print("  - No actions this turn")

    # Test AI status reports
    print("\n" + "=" * 70)
    print("AI STATUS REPORTS")
    print("=" * 70)

    for ai in manager.ai_civs:
        report = manager.get_ai_status_report(ai.civ_name)
        print(f"\n{report['civ_name']} ({report['race']})")
        print(f"  Personality: {report['personality']} - {report['personality_description']}")
        print(f"  Current Strategy: {report['current_strategy']}")
        print(f"  Preferred Victory: {report['preferred_victory']}")
        print(f"  Cities: {report['num_cities']} | Units: {report['num_units']}")
        print(f"  Research: {report['current_research'] or 'None'} ({report['techs_researched']} completed)")

    print("\n" + "=" * 70)
    print("AI SYSTEM READY!")
    print("=" * 70)
    print("\nThe AI opponents are intelligent, personality-driven, and difficulty-scaled.")
    print("They will challenge players with strategic decisions, military tactics,")
    print("and dynamic diplomacy. Good luck conquering TropicRealms!")
