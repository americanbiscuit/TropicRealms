"""
TropicRealms Magic System
Dual Science/Magic progression that converges into Magitech

This module implements:
- Parallel Magic tech tree alongside Science tech tree
- Mana resource system (parallel to Science points)
- Magic buildings and units
- Magitech convergence system (requires both Science + Magic progress)
- Active spell casting system
- Ley Line special tiles
"""

from typing import Dict, List, Set, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
import random


class MagicEra(Enum):
    """Magic progression eras."""
    MYSTICAL = "Mystical"      # Early magic - basic spells
    ARCANE = "Arcane"          # Advanced magic - powerful spells
    CONVERGENCE = "Convergence"  # Science + Magic fusion


@dataclass
class MagicTechnology:
    """Represents a magic technology in the magic tech tree."""
    name: str
    cost_mana: int
    era: MagicEra
    prerequisites: List[str]
    unlocks: Dict[str, List[str]]  # {"buildings": [...], "units": [...], "spells": [...]}
    inspiration_condition: str
    inspiration_description: str
    description: str

    def __post_init__(self):
        """Ensure prerequisites and unlocks are lists."""
        if not isinstance(self.prerequisites, list):
            self.prerequisites = []
        if not isinstance(self.unlocks, dict):
            self.unlocks = {}


@dataclass
class MagitechTechnology:
    """Represents a convergence technology requiring both Science and Magic."""
    name: str
    cost_science: int
    cost_mana: int
    requires_science: List[str]  # Science techs required
    requires_magic: List[str]    # Magic techs required
    unlocks: Dict[str, List[str]]
    description: str

    def __post_init__(self):
        if not isinstance(self.requires_science, list):
            self.requires_science = []
        if not isinstance(self.requires_magic, list):
            self.requires_magic = []
        if not isinstance(self.unlocks, dict):
            self.unlocks = {}


# ==================== MAGIC TECH TREE ====================

MAGIC_TREE: Dict[str, MagicTechnology] = {
    # MYSTICAL ERA - Early Magic
    "Basic Wizardry": MagicTechnology(
        name="Basic Wizardry",
        cost_mana=30,
        era=MagicEra.MYSTICAL,
        prerequisites=[],
        unlocks={
            "buildings": ["Wizard Tower"],
            "units": ["Apprentice Mage"],
            "spells": ["Magic Missile", "Light"]
        },
        inspiration_condition="build_first_city",
        inspiration_description="Found your first city",
        description="The fundamental principles of channeling mystical energy."
    ),

    "Elemental Magic": MagicTechnology(
        name="Elemental Magic",
        cost_mana=50,
        era=MagicEra.MYSTICAL,
        prerequisites=["Basic Wizardry"],
        unlocks={
            "units": ["Fire Mage", "Frost Mage"],
            "spells": ["Fireball", "Frost Nova", "Lightning Bolt"],
            "improvements": ["Elemental Shrine"]
        },
        inspiration_condition="train_3_mages",
        inspiration_description="Train 3 magic units",
        description="Harnessing the raw forces of fire, ice, and lightning."
    ),

    "Enchanting": MagicTechnology(
        name="Enchanting",
        cost_mana=55,
        era=MagicEra.MYSTICAL,
        prerequisites=["Basic Wizardry"],
        unlocks={
            "buildings": ["Enchanter's Workshop"],
            "abilities": ["Enchant Weapon", "Enchant Armor"],
            "improvements": ["Runic Monument"]
        },
        inspiration_condition="win_battle",
        inspiration_description="Win a battle",
        description="Imbuing physical objects with magical properties."
    ),

    "Alchemy": MagicTechnology(
        name="Alchemy",
        cost_mana=60,
        era=MagicEra.MYSTICAL,
        prerequisites=["Basic Wizardry"],
        unlocks={
            "buildings": ["Alchemist's Lab"],
            "abilities": ["Brew Potion", "Transmute Resource"],
            "resources": ["Philosopher's Stone"]
        },
        inspiration_condition="discover_ley_line",
        inspiration_description="Discover a Ley Line tile",
        description="Mystical chemistry and transformation of matter."
    ),

    # ARCANE ERA - Advanced Magic
    "Advanced Spells": MagicTechnology(
        name="Advanced Spells",
        cost_mana=100,
        era=MagicEra.ARCANE,
        prerequisites=["Elemental Magic", "Enchanting"],
        unlocks={
            "buildings": ["Arcane Library"],
            "spells": ["Teleportation", "Mass Fireball", "Chain Lightning"],
            "units": ["Battle Mage"]
        },
        inspiration_condition="cast_50_spells",
        inspiration_description="Cast 50 spells total",
        description="Mastery of complex and powerful magical formulae."
    ),

    "Summoning": MagicTechnology(
        name="Summoning",
        cost_mana=120,
        era=MagicEra.ARCANE,
        prerequisites=["Elemental Magic"],
        unlocks={
            "buildings": ["Summoning Circle"],
            "units": ["Fire Elemental", "Water Elemental", "Earth Elemental"],
            "spells": ["Summon Creature", "Banish"]
        },
        inspiration_condition="build_3_wizard_towers",
        inspiration_description="Build 3 Wizard Towers",
        description="Calling forth creatures from other planes of existence."
    ),

    "Divination": MagicTechnology(
        name="Divination",
        cost_mana=110,
        era=MagicEra.ARCANE,
        prerequisites=["Advanced Spells"],
        unlocks={
            "buildings": ["Oracle's Sanctum"],
            "spells": ["Reveal Map", "Scrying", "Future Sight"],
            "abilities": ["See Enemy Movements"]
        },
        inspiration_condition="explore_100_tiles",
        inspiration_description="Explore 100 tiles",
        description="Perceiving the hidden and seeing beyond mortal sight."
    ),

    "Necromancy": MagicTechnology(
        name="Necromancy",
        cost_mana=130,
        era=MagicEra.ARCANE,
        prerequisites=["Summoning", "Alchemy"],
        unlocks={
            "buildings": ["Necropolis"],
            "units": ["Skeleton Warrior", "Zombie", "Lich"],
            "spells": ["Raise Dead", "Death Coil", "Animate Army"]
        },
        inspiration_condition="lose_10_units_in_battle",
        inspiration_description="Lose 10 units in battle",
        description="The dark art of commanding the undead."
    ),

    "Arcane Mastery": MagicTechnology(
        name="Arcane Mastery",
        cost_mana=150,
        era=MagicEra.ARCANE,
        prerequisites=["Divination", "Summoning"],
        unlocks={
            "buildings": ["Arcane Nexus Tower"],
            "units": ["Archmage"],
            "spells": ["Meteor Swarm", "Time Stop", "Dimension Door"]
        },
        inspiration_condition="earn_500_mana",
        inspiration_description="Earn 500 total mana",
        description="Ultimate mastery of pure magical forces."
    ),
}


# ==================== MAGITECH CONVERGENCE TREE ====================

MAGITECH_TREE: Dict[str, MagitechTechnology] = {
    "Magitech Fusion": MagitechTechnology(
        name="Magitech Fusion",
        cost_science=100,
        cost_mana=100,
        requires_science=["Education", "Engineering"],
        requires_magic=["Advanced Spells", "Enchanting"],
        unlocks={
            "buildings": ["Magitech Workshop", "Crystal Forge"],
            "abilities": ["Combine Science and Magic"]
        },
        description="The revolutionary fusion of scientific method and arcane power."
    ),

    "Magical Engineering": MagitechTechnology(
        name="Magical Engineering",
        cost_science=150,
        cost_mana=150,
        requires_science=["Engineering", "Machinery"],
        requires_magic=["Enchanting", "Advanced Spells"],
        unlocks={
            "buildings": ["Flying Machine Hangar"],
            "units": ["Golem", "Sky Ship", "Automaton"],
            "improvements": ["Mana-Powered Factory"]
        },
        description="Mechanical wonders powered by arcane energies."
    ),

    "Enchanted Industry": MagitechTechnology(
        name="Enchanted Industry",
        cost_science=180,
        cost_mana=180,
        requires_science=["Apprenticeship"],
        requires_magic=["Enchanting", "Alchemy"],
        unlocks={
            "buildings": ["Enchanted Factory", "Transmutation Plant"],
            "improvements": ["Crystal Mine"],
            "abilities": ["Mass Enchantment", "Industrial Transmutation"]
        },
        description="Magically enhanced mass production and resource creation."
    ),

    "Reality Manipulation": MagitechTechnology(
        name="Reality Manipulation",
        cost_science=250,
        cost_mana=250,
        requires_science=["Education", "Engineering"],
        requires_magic=["Arcane Mastery", "Divination"],
        unlocks={
            "spells": ["Terraform", "Create Resource", "Reshape Land"],
            "buildings": ["Reality Engine"],
            "wonders": ["Arcane Nexus"]
        },
        description="Bending the very fabric of reality through combined knowledge."
    ),

    "Planar Technology": MagitechTechnology(
        name="Planar Technology",
        cost_science=300,
        cost_mana=300,
        requires_science=["Education"],
        requires_magic=["Summoning", "Arcane Mastery"],
        unlocks={
            "buildings": ["Planar Gateway", "Dimensional Stabilizer"],
            "units": ["Planar Titan", "Void Walker"],
            "spells": ["Open Portal", "Plane Shift"]
        },
        description="Accessing and harnessing the power of other dimensions."
    ),
}


# ==================== MAGIC BUILDINGS ====================

MAGIC_BUILDINGS = {
    "Wizard Tower": {
        "cost": {"production": 80, "gold": 40},
        "yields": {"mana": 3, "science": 1},
        "unlocked_by": "Basic Wizardry",
        "district": "Magic District",
        "description": "Generates mana and trains apprentice mages",
        "special": "Can train magic units"
    },

    "Mana Well": {
        "cost": {"production": 100, "gold": 50},
        "yields": {"mana": 5},
        "unlocked_by": "Basic Wizardry",
        "requires_tile": "Ley Line",
        "description": "Extracts pure mana from ley line convergences",
        "special": "Must be built on Ley Line tile"
    },

    "Arcane Library": {
        "cost": {"production": 120, "gold": 60},
        "yields": {"mana": 2, "science": 3},
        "unlocked_by": "Advanced Spells",
        "district": "Research District or Magic District",
        "description": "Hybrid research facility combining magic and science",
        "special": "Provides bonus when both Wizard Tower and University exist in city"
    },

    "Enchanter's Workshop": {
        "cost": {"production": 90, "gold": 45},
        "yields": {"mana": 2, "production": 1},
        "unlocked_by": "Enchanting",
        "district": "Magic District",
        "description": "Allows enchantment of weapons and armor",
        "special": "+10% combat strength to all units trained in this city"
    },

    "Alchemist's Lab": {
        "cost": {"production": 85, "gold": 40},
        "yields": {"mana": 2, "gold": 2},
        "unlocked_by": "Alchemy",
        "district": "Magic District",
        "description": "Brews potions and transmutes resources",
        "special": "Can convert gold to mana or mana to gold"
    },

    "Summoning Circle": {
        "cost": {"production": 150, "gold": 75},
        "yields": {"mana": 4},
        "unlocked_by": "Summoning",
        "district": "Magic District",
        "description": "Portal for summoning powerful creatures",
        "special": "Can summon elemental units"
    },

    "Oracle's Sanctum": {
        "cost": {"production": 130, "gold": 65},
        "yields": {"mana": 3, "culture": 2},
        "unlocked_by": "Divination",
        "district": "Magic District",
        "description": "Provides vision of distant lands and future events",
        "special": "Reveals fog of war in 5-tile radius around city"
    },

    "Necropolis": {
        "cost": {"production": 140, "gold": 70},
        "yields": {"mana": 3, "production": 2},
        "unlocked_by": "Necromancy",
        "district": "Magic District",
        "description": "Dark temple for raising and commanding undead",
        "special": "Killed enemy units have 30% chance to rise as undead"
    },

    # MAGITECH BUILDINGS
    "Magitech Workshop": {
        "cost": {"production": 200, "gold": 100, "mana": 50},
        "yields": {"mana": 3, "science": 3, "production": 3},
        "unlocked_by": "Magitech Fusion",
        "district": "Magic District or Industrial District",
        "description": "Fusion laboratory combining science and magic",
        "special": "Unlocks magitech units and buildings"
    },

    "Crystal Forge": {
        "cost": {"production": 180, "gold": 90, "mana": 60},
        "yields": {"mana": 2, "production": 5},
        "unlocked_by": "Magitech Fusion",
        "district": "Industrial District",
        "description": "Forges items from crystallized mana",
        "special": "+20% production for units and buildings"
    },

    "Flying Machine Hangar": {
        "cost": {"production": 250, "gold": 125, "mana": 80},
        "yields": {"mana": 2, "production": 3},
        "unlocked_by": "Magical Engineering",
        "district": "Magic District or Military District",
        "description": "Constructs and maintains flying vessels",
        "special": "Can train flying units"
    },

    "Enchanted Factory": {
        "cost": {"production": 220, "gold": 110, "mana": 70},
        "yields": {"mana": 3, "production": 6},
        "unlocked_by": "Enchanted Industry",
        "district": "Industrial District",
        "description": "Magically enhanced mass production facility",
        "special": "+30% production, -20% production cost for buildings"
    },

    "Reality Engine": {
        "cost": {"production": 400, "gold": 200, "mana": 150},
        "yields": {"mana": 5, "science": 5},
        "unlocked_by": "Reality Manipulation",
        "district": "Magic District",
        "description": "Manipulates fundamental forces of reality",
        "special": "Can terraform adjacent tiles"
    },

    "Planar Gateway": {
        "cost": {"production": 350, "gold": 175, "mana": 120},
        "yields": {"mana": 4, "science": 3},
        "unlocked_by": "Planar Technology",
        "district": "Magic District",
        "description": "Stable portal to other dimensions",
        "special": "Instant unit teleportation between gateways"
    },
}


# ==================== MAGIC UNITS ====================

MAGIC_UNITS = {
    "Apprentice Mage": {
        "cost": {"production": 50, "mana": 20},
        "combat": {"ranged_strength": 15, "range": 2, "movement": 2},
        "unlocked_by": "Basic Wizardry",
        "maintenance": {"gold": 2, "mana": 1},
        "description": "Novice spellcaster with basic magic missile",
        "abilities": ["Magic Missile"]
    },

    "Fire Mage": {
        "cost": {"production": 80, "mana": 40},
        "combat": {"ranged_strength": 25, "range": 2, "movement": 2},
        "unlocked_by": "Elemental Magic",
        "maintenance": {"gold": 3, "mana": 2},
        "description": "Mage specialized in destructive fire magic",
        "abilities": ["Fireball", "Flame Strike"],
        "special": "Area damage - hits adjacent enemies"
    },

    "Frost Mage": {
        "cost": {"production": 80, "mana": 40},
        "combat": {"ranged_strength": 20, "range": 2, "movement": 2},
        "unlocked_by": "Elemental Magic",
        "maintenance": {"gold": 3, "mana": 2},
        "description": "Mage specialized in ice magic and crowd control",
        "abilities": ["Frost Nova", "Ice Armor"],
        "special": "Slows enemy units by 50% for 1 turn"
    },

    "Battle Mage": {
        "cost": {"production": 120, "mana": 60},
        "combat": {"melee_strength": 30, "ranged_strength": 35, "range": 2, "movement": 2},
        "unlocked_by": "Advanced Spells",
        "maintenance": {"gold": 4, "mana": 3},
        "description": "Combat-trained mage with versatile spell arsenal",
        "abilities": ["Chain Lightning", "Magic Shield", "Teleport"]
    },

    "Fire Elemental": {
        "cost": {"production": 100, "mana": 80},
        "combat": {"melee_strength": 40, "movement": 3},
        "unlocked_by": "Summoning",
        "maintenance": {"mana": 5},
        "description": "Summoned being of pure flame",
        "abilities": ["Immolate", "Fire Immunity"],
        "special": "Temporary unit - lasts 10 turns"
    },

    "Water Elemental": {
        "cost": {"production": 100, "mana": 80},
        "combat": {"melee_strength": 35, "movement": 3},
        "unlocked_by": "Summoning",
        "maintenance": {"mana": 5},
        "description": "Summoned being of living water",
        "abilities": ["Tidal Wave", "Healing Mist"],
        "special": "Temporary unit - lasts 10 turns, +10 strength on water"
    },

    "Earth Elemental": {
        "cost": {"production": 100, "mana": 80},
        "combat": {"melee_strength": 50, "movement": 2},
        "unlocked_by": "Summoning",
        "maintenance": {"mana": 5},
        "description": "Summoned being of stone and earth",
        "abilities": ["Stone Skin", "Earthquake"],
        "special": "Temporary unit - lasts 10 turns, +10 strength on mountains"
    },

    "Skeleton Warrior": {
        "cost": {"production": 40, "mana": 30},
        "combat": {"melee_strength": 20, "movement": 2},
        "unlocked_by": "Necromancy",
        "maintenance": {"mana": 2},
        "description": "Reanimated bones given unholy life",
        "abilities": ["Undead", "Reforming"],
        "special": "No gold maintenance, only mana"
    },

    "Lich": {
        "cost": {"production": 150, "mana": 100},
        "combat": {"ranged_strength": 40, "range": 2, "movement": 2},
        "unlocked_by": "Necromancy",
        "maintenance": {"gold": 5, "mana": 5},
        "description": "Undead sorcerer of immense power",
        "abilities": ["Raise Dead", "Death Coil", "Life Drain"],
        "special": "Can raise killed enemies as skeleton warriors"
    },

    "Archmage": {
        "cost": {"production": 200, "mana": 120},
        "combat": {"ranged_strength": 50, "range": 3, "movement": 2},
        "unlocked_by": "Arcane Mastery",
        "maintenance": {"gold": 6, "mana": 6},
        "description": "Master of all schools of magic",
        "abilities": ["Meteor Swarm", "Time Stop", "Dimension Door", "Dispel Magic"],
        "special": "Can cast any unlocked spell"
    },

    # MAGITECH UNITS
    "Golem": {
        "cost": {"production": 180, "mana": 80},
        "combat": {"melee_strength": 55, "movement": 2},
        "unlocked_by": "Magical Engineering",
        "maintenance": {"gold": 5, "mana": 3},
        "description": "Magically animated construct of incredible strength",
        "abilities": ["Magic Immunity", "Unstoppable"],
        "special": "+50% defense, immune to magic damage"
    },

    "Sky Ship": {
        "cost": {"production": 220, "mana": 100},
        "combat": {"ranged_strength": 45, "range": 2, "movement": 4},
        "unlocked_by": "Magical Engineering",
        "maintenance": {"gold": 6, "mana": 4},
        "description": "Flying vessel powered by arcane energies",
        "abilities": ["Flying", "Bombardment"],
        "special": "Ignores terrain movement costs, can fly over mountains"
    },

    "Automaton": {
        "cost": {"production": 150, "mana": 60},
        "combat": {"melee_strength": 45, "ranged_strength": 40, "range": 1, "movement": 3},
        "unlocked_by": "Magical Engineering",
        "maintenance": {"gold": 4, "mana": 3},
        "description": "Self-operating mechanical warrior",
        "abilities": ["Self-Repair", "Rapid Fire"],
        "special": "Repairs 10 HP per turn"
    },

    "Planar Titan": {
        "cost": {"production": 300, "mana": 150},
        "combat": {"melee_strength": 70, "movement": 3},
        "unlocked_by": "Planar Technology",
        "maintenance": {"gold": 8, "mana": 8},
        "description": "Godlike being from another dimension",
        "abilities": ["Reality Warp", "Planar Strike", "Dimension Shift"],
        "special": "Can teleport anywhere on map once per 5 turns"
    },

    "Void Walker": {
        "cost": {"production": 250, "mana": 130},
        "combat": {"ranged_strength": 60, "range": 3, "movement": 4},
        "unlocked_by": "Planar Technology",
        "maintenance": {"gold": 7, "mana": 7},
        "description": "Being that exists between dimensions",
        "abilities": ["Phase Shift", "Void Blast"],
        "special": "Can move through enemy units and terrain"
    },
}


# ==================== SPELLS ====================

SPELLS = {
    # Basic Spells
    "Magic Missile": {
        "mana_cost": 5,
        "target": "unit",
        "range": 3,
        "effect": {"damage": 10},
        "unlocked_by": "Basic Wizardry",
        "description": "Basic magic attack"
    },

    "Light": {
        "mana_cost": 3,
        "target": "tile",
        "range": 5,
        "effect": {"reveal": 3},
        "unlocked_by": "Basic Wizardry",
        "description": "Illuminates area, revealing fog of war"
    },

    # Elemental Spells
    "Fireball": {
        "mana_cost": 15,
        "target": "tile",
        "range": 3,
        "effect": {"damage": 25, "area": 1},
        "unlocked_by": "Elemental Magic",
        "description": "Explosive fire damage in area"
    },

    "Frost Nova": {
        "mana_cost": 12,
        "target": "tile",
        "range": 2,
        "effect": {"damage": 15, "slow": 0.5, "area": 1},
        "unlocked_by": "Elemental Magic",
        "description": "Freezing blast that slows enemies"
    },

    "Lightning Bolt": {
        "mana_cost": 10,
        "target": "unit",
        "range": 4,
        "effect": {"damage": 30},
        "unlocked_by": "Elemental Magic",
        "description": "Instant lightning strike"
    },

    # Advanced Spells
    "Teleportation": {
        "mana_cost": 25,
        "target": "unit",
        "range": 10,
        "effect": {"teleport": True},
        "unlocked_by": "Advanced Spells",
        "description": "Instantly move a unit to target location"
    },

    "Mass Fireball": {
        "mana_cost": 40,
        "target": "tile",
        "range": 4,
        "effect": {"damage": 35, "area": 2},
        "unlocked_by": "Advanced Spells",
        "description": "Devastating area fire damage"
    },

    "Chain Lightning": {
        "mana_cost": 30,
        "target": "unit",
        "range": 3,
        "effect": {"damage": 25, "chain": 3},
        "unlocked_by": "Advanced Spells",
        "description": "Lightning jumps between enemies"
    },

    # Divination Spells
    "Reveal Map": {
        "mana_cost": 50,
        "target": "global",
        "range": 0,
        "effect": {"reveal_all": True, "duration": 3},
        "unlocked_by": "Divination",
        "description": "Temporarily reveals entire map"
    },

    "Scrying": {
        "mana_cost": 20,
        "target": "tile",
        "range": 999,
        "effect": {"reveal": 5, "duration": 5},
        "unlocked_by": "Divination",
        "description": "Observe distant location"
    },

    "Future Sight": {
        "mana_cost": 35,
        "target": "global",
        "range": 0,
        "effect": {"predict_attacks": True, "duration": 5},
        "unlocked_by": "Divination",
        "description": "See incoming enemy attacks"
    },

    # Necromancy Spells
    "Raise Dead": {
        "mana_cost": 20,
        "target": "tile",
        "range": 2,
        "effect": {"summon": "Skeleton Warrior"},
        "unlocked_by": "Necromancy",
        "description": "Raise skeleton from the dead"
    },

    "Death Coil": {
        "mana_cost": 25,
        "target": "unit",
        "range": 3,
        "effect": {"damage": 40, "heal_caster": 20},
        "unlocked_by": "Necromancy",
        "description": "Drain life from enemy"
    },

    "Animate Army": {
        "mana_cost": 60,
        "target": "tile",
        "range": 3,
        "effect": {"summon_multiple": "Skeleton Warrior", "count": 3},
        "unlocked_by": "Necromancy",
        "description": "Raise multiple undead warriors"
    },

    # Arcane Mastery Spells
    "Meteor Swarm": {
        "mana_cost": 80,
        "target": "tile",
        "range": 5,
        "effect": {"damage": 60, "area": 3},
        "unlocked_by": "Arcane Mastery",
        "description": "Rain fiery meteors on area"
    },

    "Time Stop": {
        "mana_cost": 100,
        "target": "global",
        "range": 0,
        "effect": {"extra_turn": True},
        "unlocked_by": "Arcane Mastery",
        "description": "Take an extra turn immediately"
    },

    "Dimension Door": {
        "mana_cost": 40,
        "target": "tile",
        "range": 15,
        "effect": {"create_portal": True, "duration": 10},
        "unlocked_by": "Arcane Mastery",
        "description": "Create portal for instant travel"
    },

    # Reality Manipulation Spells
    "Terraform": {
        "mana_cost": 75,
        "target": "tile",
        "range": 3,
        "effect": {"change_terrain": True},
        "unlocked_by": "Reality Manipulation",
        "description": "Transform terrain type"
    },

    "Create Resource": {
        "mana_cost": 100,
        "target": "tile",
        "range": 2,
        "effect": {"add_resource": True},
        "unlocked_by": "Reality Manipulation",
        "description": "Conjure valuable resources"
    },

    # City Spells
    "Growth Boost": {
        "mana_cost": 30,
        "target": "city",
        "range": 5,
        "effect": {"food_boost": 50, "duration": 5},
        "unlocked_by": "Advanced Spells",
        "description": "+50% food in city for 5 turns"
    },

    "Production Boost": {
        "mana_cost": 35,
        "target": "city",
        "range": 5,
        "effect": {"production_boost": 50, "duration": 5},
        "unlocked_by": "Advanced Spells",
        "description": "+50% production in city for 5 turns"
    },

    "Mana Surge": {
        "mana_cost": 40,
        "target": "city",
        "range": 5,
        "effect": {"mana_boost": 100, "duration": 5},
        "unlocked_by": "Arcane Mastery",
        "description": "+100% mana generation for 5 turns"
    },
}


# ==================== LEY LINE TILES ====================

class LeyLineManager:
    """Manages Ley Line special tiles that generate extra mana."""

    def __init__(self):
        self.ley_lines: Set[Tuple[int, int]] = set()

    def generate_ley_lines(self, grid: List[List[int]], num_ley_lines: int = 5) -> Set[Tuple[int, int]]:
        """
        Generate Ley Line tiles on the map.

        Args:
            grid: 2D terrain grid
            num_ley_lines: Number of ley line tiles to create

        Returns:
            Set of (col, row) positions with ley lines
        """
        rows = len(grid)
        cols = len(grid[0]) if rows > 0 else 0

        # Ley lines appear on specific terrain types (not ocean)
        valid_positions = []
        OCEAN = 0  # Assuming 0 is ocean terrain

        for r in range(rows):
            for c in range(cols):
                if grid[r][c] != OCEAN:
                    valid_positions.append((c, r))

        # Randomly select ley line positions
        if len(valid_positions) >= num_ley_lines:
            ley_line_positions = random.sample(valid_positions, num_ley_lines)
            self.ley_lines = set(ley_line_positions)
        else:
            self.ley_lines = set(valid_positions)

        return self.ley_lines

    def is_ley_line(self, position: Tuple[int, int]) -> bool:
        """Check if a position has a ley line."""
        return position in self.ley_lines

    def get_ley_line_bonus(self, position: Tuple[int, int]) -> int:
        """Get mana bonus from ley line (if improved)."""
        return 5 if self.is_ley_line(position) else 0


# ==================== MAGIC MANAGER ====================

@dataclass
class MagicResearchProgress:
    """Tracks progress toward a magic technology."""
    name: str
    current_progress: float = 0.0
    inspiration_triggered: bool = False
    completed: bool = False


class MagicManager:
    """Manages magic research, mana generation, and spell casting."""

    def __init__(self):
        self.researched_magic: Set[str] = set()
        self.current_research: Optional[MagicResearchProgress] = None
        self.inspiration_progress: Dict[str, bool] = {}
        self.mana_per_turn: float = 0.0
        self.total_mana: float = 0.0
        self.total_mana_earned: float = 0.0  # For tracking inspiration conditions
        self.spells_cast: int = 0
        self.active_spell_effects: List[Dict[str, Any]] = []
        self.ley_line_manager = LeyLineManager()

    def can_research(self, magic_tech_name: str) -> bool:
        """Check if a magic technology can be researched."""
        if magic_tech_name not in MAGIC_TREE:
            return False
        if magic_tech_name in self.researched_magic:
            return False

        magic_tech = MAGIC_TREE[magic_tech_name]
        for prereq in magic_tech.prerequisites:
            if prereq not in self.researched_magic:
                return False
        return True

    def start_research(self, magic_tech_name: str) -> bool:
        """Begin researching a magic technology."""
        if not self.can_research(magic_tech_name):
            return False

        self.current_research = MagicResearchProgress(name=magic_tech_name)
        return True

    def add_mana_points(self, amount: float) -> Optional[str]:
        """
        Add mana points to current research. Returns tech name if completed.

        Args:
            amount: Mana points to add

        Returns:
            Completed magic tech name, or None
        """
        self.total_mana += amount
        self.total_mana_earned += amount

        if not self.current_research:
            return None

        magic_tech = MAGIC_TREE[self.current_research.name]

        # Apply inspiration boost (30% instant progress)
        if (not self.current_research.inspiration_triggered and
            self.current_research.name in self.inspiration_progress and
            self.inspiration_progress[self.current_research.name]):
            self.current_research.current_progress += magic_tech.cost_mana * 0.3
            self.current_research.inspiration_triggered = True

        self.current_research.current_progress += amount

        # Check if research is complete
        if self.current_research.current_progress >= magic_tech.cost_mana:
            completed_tech = self.current_research.name
            self.unlock_magic_tech(completed_tech)
            self.current_research = None
            return completed_tech

        return None

    def spend_mana(self, amount: float) -> bool:
        """
        Spend mana for spell casting or other purposes.

        Args:
            amount: Mana to spend

        Returns:
            True if successful, False if insufficient mana
        """
        if self.total_mana >= amount:
            self.total_mana -= amount
            return True
        return False

    def trigger_inspiration(self, magic_tech_name: str):
        """Manually trigger an inspiration boost for a magic technology."""
        if magic_tech_name in MAGIC_TREE:
            self.inspiration_progress[magic_tech_name] = True

    def check_inspiration_condition(self, magic_tech_name: str, game_state: Dict[str, Any]) -> bool:
        """Check if inspiration condition is met based on game state."""
        if magic_tech_name not in MAGIC_TREE:
            return False

        magic_tech = MAGIC_TREE[magic_tech_name]
        condition = magic_tech.inspiration_condition

        # Condition checks
        if condition == "build_first_city":
            return game_state.get("cities_founded", 0) > 0
        elif condition == "train_3_mages":
            return game_state.get("mages_trained", 0) >= 3
        elif condition == "win_battle":
            return game_state.get("battles_won", 0) > 0
        elif condition == "discover_ley_line":
            return game_state.get("ley_lines_discovered", 0) > 0
        elif condition == "cast_50_spells":
            return self.spells_cast >= 50
        elif condition == "build_3_wizard_towers":
            return game_state.get("wizard_towers_built", 0) >= 3
        elif condition == "explore_100_tiles":
            return game_state.get("tiles_explored", 0) >= 100
        elif condition == "lose_10_units_in_battle":
            return game_state.get("units_lost", 0) >= 10
        elif condition == "earn_500_mana":
            return self.total_mana_earned >= 500

        return False

    def unlock_magic_tech(self, magic_tech_name: str):
        """Unlock a magic technology and its benefits."""
        if magic_tech_name in MAGIC_TREE:
            self.researched_magic.add(magic_tech_name)

    def get_available_magic_techs(self) -> List[str]:
        """Get list of magic technologies available for research."""
        available = []
        for tech_name in MAGIC_TREE:
            if self.can_research(tech_name):
                available.append(tech_name)
        return available

    def get_unlocked_spells(self) -> List[str]:
        """Get all spells unlocked by researched magic."""
        spells = []
        for tech_name in self.researched_magic:
            tech = MAGIC_TREE[tech_name]
            spells.extend(tech.unlocks.get("spells", []))
        return spells

    def can_cast_spell(self, spell_name: str) -> Tuple[bool, str]:
        """
        Check if a spell can be cast.

        Returns:
            (can_cast, reason) tuple
        """
        if spell_name not in SPELLS:
            return False, "Unknown spell"

        spell = SPELLS[spell_name]

        # Check if spell is unlocked
        if spell_name not in self.get_unlocked_spells():
            return False, f"Spell not unlocked (requires {spell['unlocked_by']})"

        # Check mana cost
        if self.total_mana < spell["mana_cost"]:
            return False, f"Insufficient mana (need {spell['mana_cost']}, have {self.total_mana:.0f})"

        return True, "Can cast"

    def cast_spell(self, spell_name: str, target: Any = None) -> Tuple[bool, str, Optional[Dict]]:
        """
        Cast a spell.

        Args:
            spell_name: Name of spell to cast
            target: Target of spell (depends on spell type)

        Returns:
            (success, message, effect_data) tuple
        """
        can_cast, reason = self.can_cast_spell(spell_name)
        if not can_cast:
            return False, reason, None

        spell = SPELLS[spell_name]

        # Spend mana
        if not self.spend_mana(spell["mana_cost"]):
            return False, "Failed to spend mana", None

        # Track spell cast
        self.spells_cast += 1

        # Apply spell effect
        effect_data = {
            "spell": spell_name,
            "target": target,
            "effect": spell["effect"].copy()
        }

        # Add to active effects if it has duration
        if "duration" in spell["effect"]:
            effect_data["turns_remaining"] = spell["effect"]["duration"]
            self.active_spell_effects.append(effect_data)

        return True, f"Cast {spell_name}!", effect_data

    def update_spell_effects(self):
        """Update active spell effects, removing expired ones."""
        self.active_spell_effects = [
            effect for effect in self.active_spell_effects
            if effect.get("turns_remaining", 0) > 0
        ]

        # Decrement duration
        for effect in self.active_spell_effects:
            if "turns_remaining" in effect:
                effect["turns_remaining"] -= 1

    def get_progress_percentage(self) -> float:
        """Get current magic research progress as percentage."""
        if not self.current_research:
            return 0.0
        tech = MAGIC_TREE[self.current_research.name]
        return (self.current_research.current_progress / tech.cost_mana) * 100


# ==================== MAGITECH MANAGER ====================

class MagitechManager:
    """Manages Magitech convergence technologies."""

    def __init__(self):
        self.researched_magitech: Set[str] = set()
        self.current_research: Optional[str] = None
        self.science_progress: float = 0.0
        self.mana_progress: float = 0.0

    def can_research(self, magitech_name: str, tech_manager, magic_manager) -> Tuple[bool, str]:
        """
        Check if a magitech technology can be researched.

        Args:
            magitech_name: Name of magitech tech
            tech_manager: TechnologyManager instance
            magic_manager: MagicManager instance

        Returns:
            (can_research, reason) tuple
        """
        if magitech_name not in MAGITECH_TREE:
            return False, "Unknown magitech technology"

        if magitech_name in self.researched_magitech:
            return False, "Already researched"

        magitech = MAGITECH_TREE[magitech_name]

        # Check science prerequisites
        for science_tech in magitech.requires_science:
            if science_tech not in tech_manager.researched_techs:
                return False, f"Requires science tech: {science_tech}"

        # Check magic prerequisites
        for magic_tech in magitech.requires_magic:
            if magic_tech not in magic_manager.researched_magic:
                return False, f"Requires magic tech: {magic_tech}"

        return True, "Can research"

    def start_research(self, magitech_name: str, tech_manager, magic_manager) -> Tuple[bool, str]:
        """Begin researching a magitech technology."""
        can_research, reason = self.can_research(magitech_name, tech_manager, magic_manager)
        if not can_research:
            return False, reason

        self.current_research = magitech_name
        self.science_progress = 0.0
        self.mana_progress = 0.0
        return True, f"Started researching {magitech_name}"

    def add_progress(self, science: float, mana: float) -> Optional[str]:
        """
        Add progress to current magitech research.

        Args:
            science: Science points to add
            mana: Mana points to add

        Returns:
            Completed magitech name, or None
        """
        if not self.current_research:
            return None

        magitech = MAGITECH_TREE[self.current_research]

        self.science_progress += science
        self.mana_progress += mana

        # Both requirements must be met
        if (self.science_progress >= magitech.cost_science and
            self.mana_progress >= magitech.cost_mana):
            completed = self.current_research
            self.unlock_magitech(completed)
            self.current_research = None
            self.science_progress = 0.0
            self.mana_progress = 0.0
            return completed

        return None

    def unlock_magitech(self, magitech_name: str):
        """Unlock a magitech technology."""
        if magitech_name in MAGITECH_TREE:
            self.researched_magitech.add(magitech_name)

    def get_available_magitech(self, tech_manager, magic_manager) -> List[str]:
        """Get list of available magitech technologies."""
        available = []
        for magitech_name in MAGITECH_TREE:
            can_research, _ = self.can_research(magitech_name, tech_manager, magic_manager)
            if can_research:
                available.append(magitech_name)
        return available

    def get_progress_percentage(self) -> Tuple[float, float]:
        """Get current research progress as (science_percent, mana_percent)."""
        if not self.current_research:
            return 0.0, 0.0

        magitech = MAGITECH_TREE[self.current_research]
        science_pct = (self.science_progress / magitech.cost_science) * 100
        mana_pct = (self.mana_progress / magitech.cost_mana) * 100
        return science_pct, mana_pct


# ==================== UNIFIED MAGIC SYSTEM ====================

class UnifiedMagicSystem:
    """
    Unified system managing magic, magitech, and integration with science.
    """

    def __init__(self):
        self.magic_manager = MagicManager()
        self.magitech_manager = MagitechManager()
        self.game_state: Dict[str, Any] = {}

    def update_game_state(self, state_updates: Dict[str, Any]):
        """Update the game state used for condition checking."""
        self.game_state.update(state_updates)

    def process_turn(self, mana_per_turn: float, tech_manager) -> Dict[str, Any]:
        """
        Process one turn of magic research.

        Args:
            mana_per_turn: Mana generated this turn
            tech_manager: TechnologyManager instance for checking convergence

        Returns:
            Dict with results of this turn's processing
        """
        results = {
            "magic_completed": None,
            "magitech_completed": None,
            "inspirations_triggered": [],
            "spell_effects_updated": False
        }

        # Check for inspiration conditions
        for magic_name in MAGIC_TREE:
            if magic_name not in self.magic_manager.inspiration_progress:
                if self.magic_manager.check_inspiration_condition(magic_name, self.game_state):
                    self.magic_manager.trigger_inspiration(magic_name)
                    results["inspirations_triggered"].append(magic_name)

        # Process magic research
        magic_completed = self.magic_manager.add_mana_points(mana_per_turn)
        if magic_completed:
            results["magic_completed"] = magic_completed

        # Process magitech research (if active)
        # Magitech uses both science and mana each turn
        if self.magitech_manager.current_research:
            # This would need science_per_turn from tech_manager
            # For now, just track that it's being researched
            pass

        # Update active spell effects
        self.magic_manager.update_spell_effects()
        results["spell_effects_updated"] = True

        return results

    def get_status(self, tech_manager) -> Dict[str, Any]:
        """Get complete status of magic system."""
        return {
            "current_magic": self.magic_manager.current_research.name if self.magic_manager.current_research else None,
            "magic_progress": self.magic_manager.get_progress_percentage(),
            "current_magitech": self.magitech_manager.current_research,
            "magitech_progress": self.magitech_manager.get_progress_percentage(),
            "total_mana": self.magic_manager.total_mana,
            "mana_per_turn": self.magic_manager.mana_per_turn,
            "researched_magic": list(self.magic_manager.researched_magic),
            "researched_magitech": list(self.magitech_manager.researched_magitech),
            "available_magic": self.magic_manager.get_available_magic_techs(),
            "available_magitech": self.magitech_manager.get_available_magitech(tech_manager, self.magic_manager),
            "unlocked_spells": self.magic_manager.get_unlocked_spells(),
            "spells_cast": self.magic_manager.spells_cast,
            "active_effects": len(self.magic_manager.active_spell_effects)
        }


# ==================== UTILITY FUNCTIONS ====================

def calculate_mana_generation(buildings: List[str], districts: List[str],
                              ley_line_tiles: int = 0, race_bonus: float = 1.0) -> float:
    """
    Calculate total mana generation per turn.

    Args:
        buildings: List of magic building names in all cities
        districts: List of magic district names
        ley_line_tiles: Number of improved ley line tiles
        race_bonus: Racial mana bonus multiplier (e.g., 1.2 for Elves)

    Returns:
        Total mana per turn
    """
    total_mana = 0.0

    # Magic Districts: +2 mana each
    magic_districts = districts.count("Magic District")
    total_mana += magic_districts * 2

    # Buildings
    for building in buildings:
        if building in MAGIC_BUILDINGS:
            building_data = MAGIC_BUILDINGS[building]
            total_mana += building_data.get("yields", {}).get("mana", 0)

    # Ley Lines: +5 mana each if improved
    total_mana += ley_line_tiles * 5

    # Apply racial bonus
    total_mana *= race_bonus

    return total_mana


def get_magic_tree_summary():
    """Print a formatted summary of the magic tech tree."""
    print("=" * 80)
    print("MAGIC TECHNOLOGY TREE")
    print("=" * 80)

    for era in MagicEra:
        techs = {name: tech for name, tech in MAGIC_TREE.items() if tech.era == era}
        print(f"\n{era.value} Era ({len(techs)} technologies)")
        print("-" * 80)
        for name, tech in techs.items():
            prereqs = ", ".join(tech.prerequisites) if tech.prerequisites else "None"
            print(f"  {name} (Cost: {tech.cost_mana} mana)")
            print(f"    Prerequisites: {prereqs}")
            print(f"    Inspiration: {tech.inspiration_description}")
            unlocks = []
            for category, items in tech.unlocks.items():
                unlocks.append(f"{len(items)} {category}")
            print(f"    Unlocks: {', '.join(unlocks)}")


def get_magitech_tree_summary():
    """Print a formatted summary of the magitech tech tree."""
    print("=" * 80)
    print("MAGITECH CONVERGENCE TREE")
    print("=" * 80)

    for name, tech in MAGITECH_TREE.items():
        print(f"\n{name}")
        print(f"  Cost: {tech.cost_science} science + {tech.cost_mana} mana")
        print(f"  Requires Science: {', '.join(tech.requires_science)}")
        print(f"  Requires Magic: {', '.join(tech.requires_magic)}")
        unlocks = []
        for category, items in tech.unlocks.items():
            unlocks.append(f"{len(items)} {category}")
        print(f"  Unlocks: {', '.join(unlocks)}")
        print(f"  {tech.description}")


# ==================== EXAMPLE USAGE ====================

if __name__ == "__main__":
    print("TropicRealms Magic System")
    print("=" * 80)

    # Print magic tree
    get_magic_tree_summary()

    print("\n\n")

    # Print magitech tree
    get_magitech_tree_summary()

    # Simulate magic research
    print("\n\n" + "=" * 80)
    print("MAGIC RESEARCH SIMULATION")
    print("=" * 80)

    magic_system = UnifiedMagicSystem()

    # Start researching Basic Wizardry
    magic_system.magic_manager.start_research("Basic Wizardry")

    # Update game state
    magic_system.update_game_state({
        "cities_founded": 1,
        "mages_trained": 0,
        "battles_won": 0,
        "ley_lines_discovered": 0
    })

    # Simulate turns
    from tech_tree import TechnologyManager
    tech_manager = TechnologyManager()

    for turn in range(1, 8):
        print(f"\nTurn {turn}:")
        results = magic_system.process_turn(mana_per_turn=15, tech_manager=tech_manager)

        if results["inspirations_triggered"]:
            print(f"  Inspiration triggered: {', '.join(results['inspirations_triggered'])}")
        if results["magic_completed"]:
            print(f"  Magic completed: {results['magic_completed']}")

        status = magic_system.get_status(tech_manager)
        print(f"  Magic progress: {status['magic_progress']:.1f}%")
        print(f"  Total mana: {status['total_mana']:.0f}")

    # Test spell casting
    print("\n\n" + "=" * 80)
    print("SPELL CASTING TEST")
    print("=" * 80)

    # Unlock Basic Wizardry manually
    magic_system.magic_manager.unlock_magic_tech("Basic Wizardry")
    magic_system.magic_manager.total_mana = 100

    print(f"\nUnlocked spells: {magic_system.magic_manager.get_unlocked_spells()}")
    print(f"Total mana: {magic_system.magic_manager.total_mana:.0f}")

    # Try to cast Magic Missile
    success, msg, effect = magic_system.magic_manager.cast_spell("Magic Missile", target=(5, 5))
    print(f"\nCasting Magic Missile: {msg}")
    if success:
        print(f"  Effect: {effect}")
        print(f"  Remaining mana: {magic_system.magic_manager.total_mana:.0f}")

    # Try to cast a spell we don't have
    success, msg, effect = magic_system.magic_manager.cast_spell("Fireball")
    print(f"\nCasting Fireball: {msg}")

    print("\n" + "=" * 80)
    print("MANA GENERATION TEST")
    print("=" * 80)

    buildings = ["Wizard Tower", "Wizard Tower", "Arcane Library"]
    districts = ["Magic District", "Magic District"]
    ley_lines = 2

    mana = calculate_mana_generation(buildings, districts, ley_lines, race_bonus=1.2)
    print(f"\nBuildings: {buildings}")
    print(f"Districts: {districts}")
    print(f"Ley Line tiles: {ley_lines}")
    print(f"Race bonus: 1.2x (Elves)")
    print(f"Total mana per turn: {mana:.1f}")
