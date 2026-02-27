"""
TropicRealms Combat System
Comprehensive turn-based combat with units, barbarians, and military buildings
"""

import random
import math
from typing import Dict, List, Tuple, Optional, Set

# ============================================================================
# UNIT DEFINITIONS
# ============================================================================

UNITS = {
    # ---- INFANTRY UNITS ----
    "Warrior": {
        "type": "infantry",
        "strength": 20,
        "cost": {"production": 40},
        "movement": 2,
        "range": 1,
        "strong_vs": ["ranged"],
        "weak_vs": ["cavalry"],
        "required_building": None,
        "description": "Basic melee unit - strong vs ranged units"
    },
    "Spearman": {
        "type": "infantry",
        "strength": 25,
        "cost": {"production": 65},
        "movement": 2,
        "range": 1,
        "strong_vs": ["cavalry"],
        "weak_vs": ["siege"],
        "required_building": "Barracks",
        "bonus_vs_cavalry": 10,
        "description": "Anti-cavalry specialist"
    },
    "Swordsman": {
        "type": "infantry",
        "strength": 36,
        "cost": {"production": 90},
        "movement": 2,
        "range": 1,
        "strong_vs": ["infantry", "ranged"],
        "weak_vs": ["cavalry"],
        "required_building": "Barracks",
        "description": "Advanced melee unit with high strength"
    },

    # ---- RANGED UNITS ----
    "Archer": {
        "type": "ranged",
        "strength": 15,
        "ranged_strength": 25,
        "cost": {"production": 60},
        "movement": 2,
        "range": 2,
        "strong_vs": ["infantry"],
        "weak_vs": ["cavalry", "siege"],
        "required_building": "Archery Range",
        "description": "Long-range attacker - vulnerable in melee"
    },
    "Crossbowman": {
        "type": "ranged",
        "strength": 17,
        "ranged_strength": 30,
        "cost": {"production": 120},
        "movement": 2,
        "range": 2,
        "strong_vs": ["infantry", "cavalry"],
        "weak_vs": ["siege"],
        "required_building": "Archery Range",
        "description": "Powerful ranged unit with armor penetration"
    },

    # ---- CAVALRY UNITS ----
    "Horseman": {
        "type": "cavalry",
        "strength": 35,
        "cost": {"production": 80},
        "movement": 4,
        "range": 1,
        "strong_vs": ["ranged", "siege"],
        "weak_vs": ["infantry"],
        "required_building": "Stable",
        "description": "Fast mobile unit - excels against ranged"
    },
    "Knight": {
        "type": "cavalry",
        "strength": 48,
        "cost": {"production": 120},
        "movement": 4,
        "range": 1,
        "strong_vs": ["ranged", "siege", "infantry"],
        "weak_vs": ["spearman"],
        "required_building": "Stable",
        "description": "Elite heavy cavalry - devastating charges"
    },

    # ---- SIEGE UNITS ----
    "Catapult": {
        "type": "siege",
        "strength": 10,
        "ranged_strength": 35,
        "cost": {"production": 100},
        "movement": 2,
        "range": 2,
        "strong_vs": ["fortified"],
        "weak_vs": ["cavalry", "infantry"],
        "required_building": "Barracks",
        "bonus_vs_cities": 20,
        "must_setup": True,
        "description": "City attacker - must setup before firing"
    },
    "Battering Ram": {
        "type": "siege",
        "strength": 20,
        "cost": {"production": 65},
        "movement": 2,
        "range": 1,
        "strong_vs": ["fortified"],
        "weak_vs": ["ranged", "cavalry"],
        "required_building": "Barracks",
        "bonus_vs_cities": 15,
        "description": "Melee siege unit for city walls"
    },

    # ---- NAVAL UNITS ----
    "Galley": {
        "type": "naval",
        "strength": 25,
        "cost": {"production": 65},
        "movement": 3,
        "range": 1,
        "naval_only": True,
        "required_building": None,
        "description": "Basic naval unit for exploration and combat"
    }
}

# ============================================================================
# MILITARY BUILDINGS
# ============================================================================

MILITARY_BUILDINGS = {
    "Barracks": {
        "cost": {"production": 80},
        "maintenance": 1,
        "benefits": {
            "unlocks_units": ["Spearman", "Swordsman", "Catapult", "Battering Ram"],
            "experience_bonus": 15,
            "production_bonus": 0.25  # 25% faster unit production
        },
        "description": "Train infantry and siege units. +15 XP to new units."
    },
    "Archery Range": {
        "cost": {"production": 80},
        "maintenance": 1,
        "benefits": {
            "unlocks_units": ["Archer", "Crossbowman"],
            "experience_bonus": 15,
            "production_bonus": 0.25
        },
        "description": "Train ranged units. +15 XP to new units."
    },
    "Stable": {
        "cost": {"production": 100},
        "maintenance": 1,
        "benefits": {
            "unlocks_units": ["Horseman", "Knight"],
            "experience_bonus": 15,
            "production_bonus": 0.25,
            "movement_bonus": 1  # +1 movement to cavalry
        },
        "description": "Train cavalry units. +15 XP and +1 movement to cavalry."
    },
    "Walls": {
        "cost": {"production": 80},
        "maintenance": 0,
        "benefits": {
            "city_defense": 3,  # Adds 3 strength to city defense
            "ranged_city_strike": 15  # City can perform ranged attacks
        },
        "description": "Fortify city defenses. +3 city strength, enables ranged strikes."
    }
}

# ============================================================================
# COMBAT MODIFIERS
# ============================================================================

TERRAIN_BONUSES = {
    "FOREST": {"defense": 3, "description": "Forest cover"},
    "JUNGLE": {"defense": 3, "description": "Dense jungle"},
    "MOUNTAIN": {"defense": 6, "description": "Mountain stronghold"},
    "BEACH": {"defense": -2, "description": "Exposed beach"},
    "fortified": {"defense": 6, "description": "Fortified position"}
}

# Rock-paper-scissors bonus
TYPE_BONUS = 10  # Strength bonus when strong against target
TYPE_PENALTY = 5  # Strength penalty when weak against target

# Other combat modifiers
FLANKING_BONUS = 2  # Per adjacent friendly unit
MAX_FLANKING = 4  # Maximum flanking units counted
HEALTH_PENALTY_RATIO = 0.5  # Combat strength reduced by 50% at 0 health

# Experience system
XP_THRESHOLDS = {
    "Recruit": 0,
    "Trained": 30,
    "Veteran": 60,
    "Elite": 100
}

PROMOTION_BONUSES = {
    "Trained": {"strength": 3, "description": "+3 strength"},
    "Veteran": {"strength": 5, "description": "+5 strength, +1 movement"},
    "Elite": {"strength": 8, "description": "+8 strength, +1 movement, +10% vs all"}
}

# ============================================================================
# UNIT CLASS
# ============================================================================

class Unit:
    """Represents a military unit in the game"""

    def __init__(self, unit_type: str, owner: str, position: Tuple[int, int],
                 unit_id: int = None):
        if unit_type not in UNITS:
            raise ValueError(f"Unknown unit type: {unit_type}")

        self.id = unit_id if unit_id is not None else id(self)
        self.unit_type = unit_type
        self.owner = owner
        self.position = position
        self.health = 100
        self.experience = 0
        self.is_setup = False  # For siege units
        self.has_moved = False
        self.has_attacked = False

        # Cache unit stats
        self.stats = UNITS[unit_type].copy()

    def __repr__(self):
        return f"Unit({self.unit_type}, owner={self.owner}, pos={self.position}, hp={self.health})"

    @property
    def rank(self) -> str:
        """Get unit's rank based on experience"""
        for rank, threshold in reversed(list(XP_THRESHOLDS.items())):
            if self.experience >= threshold:
                return rank
        return "Recruit"

    @property
    def base_strength(self) -> int:
        """Get base combat strength"""
        return self.stats.get("strength", 0)

    @property
    def ranged_strength(self) -> int:
        """Get ranged combat strength"""
        return self.stats.get("ranged_strength", 0)

    @property
    def movement(self) -> int:
        """Get movement points"""
        base = self.stats.get("movement", 2)
        # Add rank bonuses
        if self.rank in ["Veteran", "Elite"]:
            base += 1
        return base

    @property
    def attack_range(self) -> int:
        """Get attack range"""
        return self.stats.get("range", 1)

    def can_move(self) -> bool:
        """Check if unit can move this turn"""
        return not self.has_moved and self.health > 0

    def can_attack(self) -> bool:
        """Check if unit can attack this turn"""
        return not self.has_attacked and self.health > 0

    def move_to(self, new_position: Tuple[int, int]) -> bool:
        """Move unit to new position"""
        if not self.can_move():
            return False

        # Calculate distance
        dx = abs(new_position[0] - self.position[0])
        dy = abs(new_position[1] - self.position[1])
        distance = max(dx, dy)  # Chebyshev distance

        if distance <= self.movement:
            self.position = new_position
            self.has_moved = True
            # Siege units lose setup when moving
            if self.stats.get("must_setup"):
                self.is_setup = False
            return True
        return False

    def setup(self) -> bool:
        """Setup siege unit for firing"""
        if not self.stats.get("must_setup"):
            return False
        if self.has_moved:
            return False
        self.is_setup = True
        self.has_moved = True
        return True

    def calculate_combat_strength(self, defender: 'Unit', terrain: str,
                                   flanking_units: int = 0,
                                   is_ranged_attack: bool = False) -> int:
        """
        Calculate effective combat strength for this attack

        Args:
            defender: Target unit
            terrain: Defender's terrain type
            flanking_units: Number of friendly units adjacent to defender
            is_ranged_attack: Whether this is a ranged attack

        Returns:
            Effective combat strength
        """
        # Base strength
        if is_ranged_attack and self.ranged_strength > 0:
            strength = self.ranged_strength
        else:
            strength = self.base_strength

        # Health modifier (damaged units fight worse)
        health_modifier = 1.0 - (HEALTH_PENALTY_RATIO * (1 - self.health / 100))
        strength = int(strength * health_modifier)

        # Rank bonuses
        if self.rank == "Trained":
            strength += 3
        elif self.rank == "Veteran":
            strength += 5
        elif self.rank == "Elite":
            strength += 8
            strength = int(strength * 1.1)  # +10% to all

        # Type advantages (rock-paper-scissors)
        attacker_type = self.stats.get("type")
        defender_type = defender.stats.get("type")

        if defender_type in self.stats.get("strong_vs", []):
            strength += TYPE_BONUS
        if defender_type in self.stats.get("weak_vs", []):
            strength -= TYPE_PENALTY

        # Specific bonuses (e.g., spearman vs cavalry)
        if "bonus_vs_cavalry" in self.stats and defender_type == "cavalry":
            strength += self.stats["bonus_vs_cavalry"]

        # Flanking bonus (only for melee attacks)
        if not is_ranged_attack:
            flanking = min(flanking_units, MAX_FLANKING)
            strength += flanking * FLANKING_BONUS

        # Siege units must be setup to use ranged strength
        if is_ranged_attack and self.stats.get("must_setup") and not self.is_setup:
            strength = self.base_strength  # Fall back to melee strength

        return max(1, strength)  # Minimum 1 strength

    def calculate_defense_strength(self, terrain: str) -> int:
        """
        Calculate defensive combat strength

        Args:
            terrain: Terrain type unit is on

        Returns:
            Effective defensive strength
        """
        strength = self.base_strength

        # Health modifier
        health_modifier = 1.0 - (HEALTH_PENALTY_RATIO * (1 - self.health / 100))
        strength = int(strength * health_modifier)

        # Rank bonuses
        if self.rank == "Trained":
            strength += 3
        elif self.rank == "Veteran":
            strength += 5
        elif self.rank == "Elite":
            strength += 8
            strength = int(strength * 1.1)

        # Terrain bonus
        terrain_bonus = TERRAIN_BONUSES.get(terrain, {}).get("defense", 0)
        strength += terrain_bonus

        return max(1, strength)

    def attack(self, defender: 'Unit', terrain: str, flanking_units: int = 0) -> Dict:
        """
        Attack another unit

        Returns:
            Dict with combat results
        """
        if not self.can_attack():
            return {"success": False, "reason": "Unit cannot attack"}

        # Check range
        dx = abs(self.position[0] - defender.position[0])
        dy = abs(self.position[1] - defender.position[1])
        distance = max(dx, dy)

        if distance > self.attack_range:
            return {"success": False, "reason": "Target out of range"}

        is_ranged = distance > 1 or self.ranged_strength > 0

        # Calculate combat strengths
        attacker_str = self.calculate_combat_strength(
            defender, terrain, flanking_units, is_ranged
        )
        defender_str = defender.calculate_defense_strength(terrain)

        # Calculate damage
        attacker_damage, defender_damage = self._calculate_damage(
            attacker_str, defender_str, is_ranged
        )

        # Apply damage
        defender.health = max(0, defender.health - attacker_damage)

        # Ranged units don't take counter-damage
        if not is_ranged:
            self.health = max(0, self.health - defender_damage)

        # Award experience
        xp_gain = attacker_damage // 3  # XP based on damage dealt
        if defender.health <= 0:
            xp_gain += 10  # Bonus for kill
        self.experience += xp_gain

        self.has_attacked = True

        return {
            "success": True,
            "attacker_damage": attacker_damage,
            "defender_damage": defender_damage,
            "attacker_str": attacker_str,
            "defender_str": defender_str,
            "defender_killed": defender.health <= 0,
            "xp_gained": xp_gain,
            "is_ranged": is_ranged,
            "new_rank": self.rank
        }

    def _calculate_damage(self, attacker_str: int, defender_str: int,
                          is_ranged: bool) -> Tuple[int, int]:
        """
        Calculate damage dealt by both units

        Returns:
            (damage to defender, damage to attacker)
        """
        # Base damage formula (similar to Civ games)
        strength_ratio = attacker_str / max(1, defender_str)

        # Random factor (30% variance)
        random_factor = random.uniform(0.85, 1.15)

        # Damage to defender
        base_damage = 30
        attacker_damage = int(base_damage * strength_ratio * random_factor)
        attacker_damage = max(5, min(75, attacker_damage))  # Clamp 5-75

        # Counter-damage (only if melee)
        if is_ranged:
            defender_damage = 0
        else:
            counter_ratio = defender_str / max(1, attacker_str)
            defender_damage = int(base_damage * counter_ratio * random_factor)
            defender_damage = max(5, min(75, defender_damage))

        return attacker_damage, defender_damage

    def reset_turn(self):
        """Reset unit for new turn"""
        self.has_moved = False
        self.has_attacked = False

    def heal(self, amount: int = 10):
        """Heal the unit"""
        self.health = min(100, self.health + amount)


# ============================================================================
# BARBARIAN SYSTEM
# ============================================================================

class BarbarianCamp:
    """Represents a barbarian camp that spawns units"""

    def __init__(self, position: Tuple[int, int]):
        self.position = position
        self.health = 100
        self.turns_until_spawn = 3
        self.units_spawned = 0
        self.max_units = 3

    def __repr__(self):
        return f"BarbarianCamp(pos={self.position}, hp={self.health})"

    def take_damage(self, damage: int) -> bool:
        """
        Apply damage to camp

        Returns:
            True if camp destroyed
        """
        self.health = max(0, self.health - damage)
        return self.health <= 0

    def should_spawn(self, active_barbarians: int) -> bool:
        """Check if camp should spawn a new unit"""
        self.turns_until_spawn -= 1
        if self.turns_until_spawn <= 0 and active_barbarians < self.max_units:
            self.turns_until_spawn = random.randint(3, 5)
            return True
        return False


class BarbarianManager:
    """Manages barbarian camps and units"""

    def __init__(self, difficulty_multiplier: float = 1.0):
        self.camps: List[BarbarianCamp] = []
        self.units: List[Unit] = []
        self.difficulty_multiplier = difficulty_multiplier
        self.turns_until_next_camp = 10
        self.next_unit_id = 10000

    def spawn_camp(self, fog_tiles: List[Tuple[int, int]],
                   existing_camps: List[Tuple[int, int]],
                   player_positions: List[Tuple[int, int]]) -> Optional[BarbarianCamp]:
        """
        Spawn a new barbarian camp in fog of war

        Args:
            fog_tiles: List of tiles still in fog
            existing_camps: Positions of existing camps
            player_positions: Positions of player units/cities

        Returns:
            New camp or None if couldn't spawn
        """
        if not fog_tiles:
            return None

        # Filter tiles that are far from players
        valid_tiles = []
        for tile in fog_tiles:
            # Must be at least 6 tiles from any player position
            min_dist = min(
                max(abs(tile[0] - pos[0]), abs(tile[1] - pos[1]))
                for pos in player_positions
            ) if player_positions else 999

            if min_dist >= 6:
                valid_tiles.append(tile)

        if not valid_tiles:
            return None

        # Choose random position
        position = random.choice(valid_tiles)
        camp = BarbarianCamp(position)
        self.camps.append(camp)

        return camp

    def spawn_unit(self, camp: BarbarianCamp, turn_number: int) -> Optional[Unit]:
        """
        Spawn a barbarian unit from a camp

        Args:
            camp: The camp spawning the unit
            turn_number: Current game turn (affects unit strength)

        Returns:
            New barbarian unit or None
        """
        # Unit type based on turn number
        if turn_number < 20:
            unit_type = "Warrior"
        elif turn_number < 40:
            unit_type = random.choice(["Warrior", "Archer", "Horseman"])
        elif turn_number < 80:
            unit_type = random.choice(["Spearman", "Archer", "Horseman"])
        else:
            unit_type = random.choice(["Swordsman", "Crossbowman", "Knight"])

        unit = Unit(unit_type, "Barbarians", camp.position, self.next_unit_id)
        self.next_unit_id += 1

        # Give barbarians a slight boost on higher difficulties
        if self.difficulty_multiplier > 1.0:
            boost = int(10 * (self.difficulty_multiplier - 1.0))
            unit.experience = boost

        self.units.append(unit)
        camp.units_spawned += 1

        return unit

    def update_barbarians(self, game_state: Dict, turn_number: int):
        """
        Update all barbarian camps and units

        Args:
            game_state: Dict with 'cities', 'units', 'fog' info
            turn_number: Current turn number
        """
        # Spawn new camps periodically
        self.turns_until_next_camp -= 1
        if self.turns_until_next_camp <= 0:
            spawn_chance = 0.3 * self.difficulty_multiplier
            if random.random() < spawn_chance:
                fog_tiles = game_state.get("fog_tiles", [])
                camp_positions = [c.position for c in self.camps]
                player_positions = game_state.get("player_positions", [])

                new_camp = self.spawn_camp(fog_tiles, camp_positions, player_positions)
                if new_camp:
                    self.turns_until_next_camp = int(15 / self.difficulty_multiplier)
                else:
                    self.turns_until_next_camp = 5  # Try again soon
            else:
                self.turns_until_next_camp = 5

        # Update camps and spawn units
        for camp in self.camps[:]:  # Copy list since we might modify
            active_count = sum(1 for u in self.units if u.health > 0)

            if camp.should_spawn(active_count):
                self.spawn_unit(camp, turn_number)

        # Move barbarian units toward nearest target
        player_targets = game_state.get("player_positions", [])
        for unit in self.units:
            if unit.health > 0 and not unit.has_moved:
                self._move_barbarian_unit(unit, player_targets, game_state)

    def _move_barbarian_unit(self, unit: Unit, targets: List[Tuple[int, int]],
                             game_state: Dict):
        """
        Simple AI: move barbarian unit toward nearest target

        Args:
            unit: Barbarian unit to move
            targets: List of player positions (cities, units)
            game_state: Game state info
        """
        if not targets:
            # Random wander
            dx = random.randint(-1, 1)
            dy = random.randint(-1, 1)
            new_pos = (unit.position[0] + dx, unit.position[1] + dy)
            unit.move_to(new_pos)
            return

        # Find nearest target
        current_pos = unit.position
        nearest = min(targets, key=lambda t:
                      max(abs(t[0] - current_pos[0]), abs(t[1] - current_pos[1])))

        # Move toward target
        dx = 0 if nearest[0] == current_pos[0] else (1 if nearest[0] > current_pos[0] else -1)
        dy = 0 if nearest[1] == current_pos[1] else (1 if nearest[1] > current_pos[1] else -1)

        new_pos = (current_pos[0] + dx, current_pos[1] + dy)

        # Check if position is valid (not occupied, not ocean, etc.)
        # This would need actual map checking in real implementation
        unit.move_to(new_pos)

    def destroy_camp(self, camp: BarbarianCamp) -> Dict:
        """
        Destroy a barbarian camp and award rewards

        Returns:
            Dict with rewards (gold, culture, etc.)
        """
        if camp in self.camps:
            self.camps.remove(camp)

        # Rewards for clearing camp
        return {
            "gold": random.randint(20, 50),
            "culture": random.randint(5, 15),
            "message": "Barbarian camp destroyed!"
        }

    def cleanup_dead_units(self):
        """Remove destroyed units"""
        self.units = [u for u in self.units if u.health > 0]


# ============================================================================
# COMBAT UTILITIES
# ============================================================================

def auto_resolve_combat(attacker: Unit, defender: Unit, terrain: str,
                        flanking: int = 0) -> Dict:
    """
    Quick auto-resolve combat without detailed animation

    Returns:
        Combat results summary
    """
    result = attacker.attack(defender, terrain, flanking)
    return result


def get_flanking_count(unit_pos: Tuple[int, int],
                       friendly_units: List[Unit]) -> int:
    """
    Count number of friendly units adjacent to target position

    Args:
        unit_pos: Position to check around
        friendly_units: List of friendly units

    Returns:
        Number of adjacent friendly units
    """
    count = 0
    for unit in friendly_units:
        if unit.health <= 0:
            continue
        dx = abs(unit.position[0] - unit_pos[0])
        dy = abs(unit.position[1] - unit_pos[1])
        if max(dx, dy) == 1:  # Adjacent
            count += 1
    return count


def can_train_unit(unit_type: str, city_buildings: List[str]) -> bool:
    """
    Check if a city can train a specific unit type

    Args:
        unit_type: Name of unit to train
        city_buildings: List of buildings in the city

    Returns:
        True if city can train this unit
    """
    if unit_type not in UNITS:
        return False

    required = UNITS[unit_type].get("required_building")
    if required is None:
        return True

    return required in city_buildings


def get_available_units(city_buildings: List[str]) -> List[str]:
    """
    Get list of units this city can train

    Args:
        city_buildings: List of buildings in the city

    Returns:
        List of trainable unit names
    """
    available = []
    for unit_name, unit_data in UNITS.items():
        if can_train_unit(unit_name, city_buildings):
            available.append(unit_name)
    return available


def calculate_city_defense_strength(base_strength: int,
                                    city_buildings: List[str],
                                    garrison: Optional[Unit] = None) -> int:
    """
    Calculate total defensive strength of a city

    Args:
        base_strength: Base city strength
        city_buildings: Buildings in the city
        garrison: Unit garrisoned in city (if any)

    Returns:
        Total city defense strength
    """
    strength = base_strength

    # Add walls bonus
    if "Walls" in city_buildings:
        strength += MILITARY_BUILDINGS["Walls"]["benefits"]["city_defense"]

    # Add garrison bonus
    if garrison and garrison.health > 0:
        strength += garrison.base_strength // 2

    return strength


def get_combat_preview(attacker: Unit, defender: Unit, terrain: str,
                       flanking: int = 0) -> Dict:
    """
    Preview combat outcome without executing

    Returns:
        Dict with estimated damage ranges
    """
    is_ranged = attacker.attack_range > 1 or attacker.ranged_strength > 0

    attacker_str = attacker.calculate_combat_strength(
        defender, terrain, flanking, is_ranged
    )
    defender_str = defender.calculate_defense_strength(terrain)

    # Calculate min/max damage with variance
    strength_ratio = attacker_str / max(1, defender_str)
    base_damage = 30

    min_damage = int(base_damage * strength_ratio * 0.85)
    max_damage = int(base_damage * strength_ratio * 1.15)
    min_damage = max(5, min(75, min_damage))
    max_damage = max(5, min(75, max_damage))

    # Counter damage
    if is_ranged:
        counter_min = counter_max = 0
    else:
        counter_ratio = defender_str / max(1, attacker_str)
        counter_min = int(base_damage * counter_ratio * 0.85)
        counter_max = int(base_damage * counter_ratio * 1.15)
        counter_min = max(5, min(75, counter_min))
        counter_max = max(5, min(75, counter_max))

    return {
        "attacker_str": attacker_str,
        "defender_str": defender_str,
        "damage_to_defender": (min_damage, max_damage),
        "damage_to_attacker": (counter_min, counter_max),
        "is_ranged": is_ranged,
        "odds": "favorable" if attacker_str > defender_str else
                "even" if attacker_str == defender_str else "unfavorable"
    }


# ============================================================================
# COMBAT SETTINGS INTEGRATION
# ============================================================================

def is_combat_enabled(difficulty_config: Dict) -> bool:
    """Check if combat is enabled based on difficulty settings"""
    return difficulty_config.get("combat_enabled", True)


def are_barbarians_enabled(difficulty_config: Dict) -> bool:
    """Check if barbarians are enabled based on difficulty settings"""
    return difficulty_config.get("barbarians", False)


def get_barbarian_spawn_rate(difficulty_config: Dict) -> float:
    """Get barbarian spawn rate multiplier from difficulty"""
    return difficulty_config.get("barbarian_spawn_rate", 1.0)


# ============================================================================
# EXAMPLE USAGE AND TESTING
# ============================================================================

if __name__ == "__main__":
    print("=== TropicRealms Combat System ===\n")

    # Create some test units
    warrior1 = Unit("Warrior", "Player1", (10, 10))
    warrior2 = Unit("Warrior", "Player2", (11, 10))
    archer = Unit("Archer", "Player1", (10, 12))
    knight = Unit("Knight", "Player2", (15, 15))

    print("Test Units Created:")
    print(f"  {warrior1}")
    print(f"  {warrior2}")
    print(f"  {archer}")
    print(f"  {knight}\n")

    # Test combat preview
    print("Combat Preview: Warrior vs Warrior")
    preview = get_combat_preview(warrior1, warrior2, "BEACH")
    print(f"  Attacker Strength: {preview['attacker_str']}")
    print(f"  Defender Strength: {preview['defender_str']}")
    print(f"  Estimated Damage to Defender: {preview['damage_to_defender']}")
    print(f"  Estimated Damage to Attacker: {preview['damage_to_attacker']}")
    print(f"  Odds: {preview['odds']}\n")

    # Execute combat
    print("Executing Combat...")
    result = warrior1.attack(warrior2, "FOREST", flanking_units=1)
    if result['success']:
        print(f"  Attacker dealt {result['attacker_damage']} damage")
        print(f"  Defender dealt {result['defender_damage']} damage")
        print(f"  Defender {'KILLED' if result['defender_killed'] else 'survived'}")
        print(f"  Attacker gained {result['xp_gained']} XP")
        print(f"  Attacker HP: {warrior1.health}/100")
        print(f"  Defender HP: {warrior2.health}/100\n")

    # Test unit types and bonuses
    print("Type Advantages:")
    print(f"  Knight vs Archer (cavalry strong vs ranged):")
    knight_str = knight.calculate_combat_strength(archer, "BEACH", is_ranged_attack=False)
    archer_str = archer.calculate_defense_strength("BEACH")
    print(f"    Knight: {knight_str}, Archer: {archer_str}\n")

    # Test barbarian system
    print("Barbarian System Test:")
    barb_manager = BarbarianManager(difficulty_multiplier=1.0)

    # Spawn a camp
    fog_tiles = [(x, y) for x in range(50, 60) for y in range(50, 60)]
    player_pos = [(10, 10), (15, 15)]
    camp = barb_manager.spawn_camp(fog_tiles, [], player_pos)

    if camp:
        print(f"  Spawned camp at {camp.position}")

        # Spawn a unit
        barb_unit = barb_manager.spawn_unit(camp, turn_number=10)
        if barb_unit:
            print(f"  Spawned {barb_unit.unit_type} at {barb_unit.position}")

    # Test military buildings
    print("\nMilitary Buildings:")
    for building, data in MILITARY_BUILDINGS.items():
        print(f"  {building}: {data['description']}")

    # Test unit availability
    print("\nAvailable Units with Barracks:")
    city_buildings = ["Barracks"]
    available = get_available_units(city_buildings)
    print(f"  {', '.join(available)}")

    print("\n=== Combat System Ready ===")
