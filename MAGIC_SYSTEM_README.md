# TropicRealms Magic System Documentation

## Overview

The Magic System introduces a **dual Science/Magic progression** that runs parallel to the existing tech tree and eventually **converges into Magitech** - a fusion of scientific knowledge and arcane power.

## Core Concepts

### Dual Resource System

1. **Science Points** - From Research Districts, Libraries, Universities
2. **Mana Points** - From Magic Districts, Wizard Towers, Ley Lines
3. Both progress separate tech trees that can eventually merge

### Three Magical Eras

#### 1. Mystical Era (Early Magic)
- **Basic Wizardry** - Foundation of magic
- **Elemental Magic** - Fire, Ice, Lightning spells
- **Enchanting** - Enhance weapons and armor
- **Alchemy** - Potions and transmutation

#### 2. Arcane Era (Advanced Magic)
- **Advanced Spells** - Powerful magic like Teleportation
- **Summoning** - Conjure elemental creatures
- **Divination** - Reveal map, see enemy movements
- **Necromancy** - Raise undead armies
- **Arcane Mastery** - Ultimate magical power

#### 3. Convergence Era (Magitech Fusion)
- **Magitech Fusion** - Unlock hybrid technology
- **Magical Engineering** - Flying machines, golems, automatons
- **Enchanted Industry** - Magically enhanced factories
- **Reality Manipulation** - Terraform tiles, create resources
- **Planar Technology** - Interdimensional gateways

## Magic Tech Tree

### Mystical Era

```
Basic Wizardry (30 mana)
├── Unlocks: Wizard Tower, Apprentice Mage
├── Spells: Magic Missile, Light
└── Inspiration: Found your first city

Elemental Magic (50 mana)
├── Prerequisites: Basic Wizardry
├── Unlocks: Fire Mage, Frost Mage, Elemental Shrine
├── Spells: Fireball, Frost Nova, Lightning Bolt
└── Inspiration: Train 3 magic units

Enchanting (55 mana)
├── Prerequisites: Basic Wizardry
├── Unlocks: Enchanter's Workshop, Enchant abilities
├── Abilities: Enchant Weapon, Enchant Armor
└── Inspiration: Win a battle

Alchemy (60 mana)
├── Prerequisites: Basic Wizardry
├── Unlocks: Alchemist's Lab, Transmutation
├── Abilities: Brew Potion, Transmute Resource
└── Inspiration: Discover a Ley Line
```

### Arcane Era

```
Advanced Spells (100 mana)
├── Prerequisites: Elemental Magic, Enchanting
├── Unlocks: Arcane Library, Battle Mage
├── Spells: Teleportation, Mass Fireball, Chain Lightning
└── Inspiration: Cast 50 spells

Summoning (120 mana)
├── Prerequisites: Elemental Magic
├── Unlocks: Summoning Circle, Elementals
├── Units: Fire/Water/Earth Elemental
├── Spells: Summon Creature, Banish
└── Inspiration: Build 3 Wizard Towers

Divination (110 mana)
├── Prerequisites: Advanced Spells
├── Unlocks: Oracle's Sanctum
├── Spells: Reveal Map, Scrying, Future Sight
└── Inspiration: Explore 100 tiles

Necromancy (130 mana)
├── Prerequisites: Summoning, Alchemy
├── Unlocks: Necropolis, Undead units
├── Units: Skeleton Warrior, Zombie, Lich
├── Spells: Raise Dead, Death Coil, Animate Army
└── Inspiration: Lose 10 units in battle

Arcane Mastery (150 mana)
├── Prerequisites: Divination, Summoning
├── Unlocks: Arcane Nexus Tower, Archmage
├── Spells: Meteor Swarm, Time Stop, Dimension Door
└── Inspiration: Earn 500 total mana
```

## Magitech Convergence

### Requirements
Magitech technologies require **BOTH** Science and Magic prerequisites:

#### Magitech Fusion
- **Science Required**: Education, Engineering
- **Magic Required**: Advanced Spells, Enchanting
- **Cost**: 100 Science + 100 Mana
- **Unlocks**: Magitech Workshop, Crystal Forge

#### Magical Engineering
- **Science Required**: Engineering, Machinery
- **Magic Required**: Enchanting, Advanced Spells
- **Cost**: 150 Science + 150 Mana
- **Unlocks**: Golem, Sky Ship, Automaton, Flying Machine Hangar

#### Enchanted Industry
- **Science Required**: Apprenticeship
- **Magic Required**: Enchanting, Alchemy
- **Cost**: 180 Science + 180 Mana
- **Unlocks**: Enchanted Factory, Transmutation Plant, Crystal Mine

#### Reality Manipulation
- **Science Required**: Education, Engineering
- **Magic Required**: Arcane Mastery, Divination
- **Cost**: 250 Science + 250 Mana
- **Unlocks**: Terraform spell, Reality Engine, Arcane Nexus (Wonder)

#### Planar Technology
- **Science Required**: Education
- **Magic Required**: Summoning, Arcane Mastery
- **Cost**: 300 Science + 300 Mana
- **Unlocks**: Planar Gateway, Planar Titan, Void Walker

## Magic Buildings

### Pure Magic Buildings

**Wizard Tower** (Basic Wizardry)
- Cost: 80 Production + 40 Gold
- Yields: +3 Mana, +1 Science
- Special: Can train magic units

**Mana Well** (Basic Wizardry)
- Cost: 100 Production + 50 Gold
- Yields: +5 Mana
- Special: Must be built on Ley Line tile

**Arcane Library** (Advanced Spells)
- Cost: 120 Production + 60 Gold
- Yields: +2 Mana, +3 Science
- Special: Bonus when both Wizard Tower and University exist

**Enchanter's Workshop** (Enchanting)
- Cost: 90 Production + 45 Gold
- Yields: +2 Mana, +1 Production
- Special: +10% combat strength to units trained in city

**Alchemist's Lab** (Alchemy)
- Cost: 85 Production + 40 Gold
- Yields: +2 Mana, +2 Gold
- Special: Can convert gold ↔ mana

**Summoning Circle** (Summoning)
- Cost: 150 Production + 75 Gold
- Yields: +4 Mana
- Special: Can summon elemental units

**Oracle's Sanctum** (Divination)
- Cost: 130 Production + 65 Gold
- Yields: +3 Mana, +2 Culture
- Special: Reveals fog of war in 5-tile radius

**Necropolis** (Necromancy)
- Cost: 140 Production + 70 Gold
- Yields: +3 Mana, +2 Production
- Special: 30% chance killed enemies rise as undead

### Magitech Buildings

**Magitech Workshop** (Magitech Fusion)
- Cost: 200 Production + 100 Gold + 50 Mana
- Yields: +3 Mana, +3 Science, +3 Production
- Special: Unlocks magitech units

**Crystal Forge** (Magitech Fusion)
- Cost: 180 Production + 90 Gold + 60 Mana
- Yields: +2 Mana, +5 Production
- Special: +20% production for units and buildings

**Flying Machine Hangar** (Magical Engineering)
- Cost: 250 Production + 125 Gold + 80 Mana
- Yields: +2 Mana, +3 Production
- Special: Can train flying units

**Enchanted Factory** (Enchanted Industry)
- Cost: 220 Production + 110 Gold + 70 Mana
- Yields: +3 Mana, +6 Production
- Special: +30% production, -20% building costs

**Reality Engine** (Reality Manipulation)
- Cost: 400 Production + 200 Gold + 150 Mana
- Yields: +5 Mana, +5 Science
- Special: Can terraform adjacent tiles

**Planar Gateway** (Planar Technology)
- Cost: 350 Production + 175 Gold + 120 Mana
- Yields: +4 Mana, +3 Science
- Special: Instant unit teleportation between gateways

## Magic Units

### Mystical Era Units

**Apprentice Mage** (Basic Wizardry)
- Cost: 50 Production + 20 Mana
- Combat: 15 Ranged Strength, Range 2
- Maintenance: 2 Gold + 1 Mana/turn
- Abilities: Magic Missile

**Fire Mage** (Elemental Magic)
- Cost: 80 Production + 40 Mana
- Combat: 25 Ranged Strength, Range 2
- Maintenance: 3 Gold + 2 Mana/turn
- Abilities: Fireball, Flame Strike
- Special: Area damage - hits adjacent enemies

**Frost Mage** (Elemental Magic)
- Cost: 80 Production + 40 Mana
- Combat: 20 Ranged Strength, Range 2
- Maintenance: 3 Gold + 2 Mana/turn
- Abilities: Frost Nova, Ice Armor
- Special: Slows enemy units by 50% for 1 turn

### Arcane Era Units

**Battle Mage** (Advanced Spells)
- Cost: 120 Production + 60 Mana
- Combat: 30 Melee / 35 Ranged, Range 2
- Maintenance: 4 Gold + 3 Mana/turn
- Abilities: Chain Lightning, Magic Shield, Teleport

**Fire/Water/Earth Elemental** (Summoning)
- Cost: 100 Production + 80 Mana
- Combat: 35-50 Melee Strength (varies by type)
- Maintenance: 5 Mana/turn (no gold!)
- Special: **Temporary units - last 10 turns**
  - Fire Elemental: Immolate ability
  - Water Elemental: +10 strength on water
  - Earth Elemental: +10 strength on mountains

**Skeleton Warrior** (Necromancy)
- Cost: 40 Production + 30 Mana
- Combat: 20 Melee Strength
- Maintenance: 2 Mana/turn (no gold!)
- Abilities: Undead, Reforming

**Lich** (Necromancy)
- Cost: 150 Production + 100 Mana
- Combat: 40 Ranged Strength, Range 2
- Maintenance: 5 Gold + 5 Mana/turn
- Abilities: Raise Dead, Death Coil, Life Drain
- Special: Can raise killed enemies as skeleton warriors

**Archmage** (Arcane Mastery)
- Cost: 200 Production + 120 Mana
- Combat: 50 Ranged Strength, Range 3
- Maintenance: 6 Gold + 6 Mana/turn
- Abilities: Meteor Swarm, Time Stop, Dimension Door, Dispel Magic
- Special: Can cast any unlocked spell

### Magitech Units

**Golem** (Magical Engineering)
- Cost: 180 Production + 80 Mana
- Combat: 55 Melee Strength
- Maintenance: 5 Gold + 3 Mana/turn
- Abilities: Magic Immunity, Unstoppable
- Special: +50% defense, immune to magic damage

**Sky Ship** (Magical Engineering)
- Cost: 220 Production + 100 Mana
- Combat: 45 Ranged Strength, Range 2, Movement 4
- Maintenance: 6 Gold + 4 Mana/turn
- Abilities: Flying, Bombardment
- Special: Ignores terrain, can fly over mountains

**Automaton** (Magical Engineering)
- Cost: 150 Production + 60 Mana
- Combat: 45 Melee / 40 Ranged Strength
- Maintenance: 4 Gold + 3 Mana/turn
- Abilities: Self-Repair, Rapid Fire
- Special: Repairs 10 HP per turn

**Planar Titan** (Planar Technology)
- Cost: 300 Production + 150 Mana
- Combat: 70 Melee Strength, Movement 3
- Maintenance: 8 Gold + 8 Mana/turn
- Abilities: Reality Warp, Planar Strike, Dimension Shift
- Special: Can teleport anywhere on map once per 5 turns

**Void Walker** (Planar Technology)
- Cost: 250 Production + 130 Mana
- Combat: 60 Ranged Strength, Range 3, Movement 4
- Maintenance: 7 Gold + 7 Mana/turn
- Abilities: Phase Shift, Void Blast
- Special: Can move through enemy units and terrain

## Spell System

Spells cost mana and have various effects:

### Combat Spells
- **Magic Missile** (5 mana) - Basic damage
- **Fireball** (15 mana) - Area damage
- **Lightning Bolt** (10 mana) - Instant single-target damage
- **Frost Nova** (12 mana) - Area damage + slow
- **Chain Lightning** (30 mana) - Jumps between 3 enemies
- **Mass Fireball** (40 mana) - Large area damage
- **Meteor Swarm** (80 mana) - Devastating area damage

### Utility Spells
- **Light** (3 mana) - Reveal fog of war
- **Teleportation** (25 mana) - Move unit instantly
- **Reveal Map** (50 mana) - Temporarily reveal entire map
- **Scrying** (20 mana) - Observe distant location
- **Future Sight** (35 mana) - See incoming enemy attacks
- **Dimension Door** (40 mana) - Create portal for travel
- **Time Stop** (100 mana) - Take an extra turn immediately!

### Necromancy Spells
- **Raise Dead** (20 mana) - Summon skeleton
- **Death Coil** (25 mana) - Damage enemy, heal self
- **Animate Army** (60 mana) - Summon 3 skeletons

### City Spells
- **Growth Boost** (30 mana) - +50% food for 5 turns
- **Production Boost** (35 mana) - +50% production for 5 turns
- **Mana Surge** (40 mana) - +100% mana generation for 5 turns

### Reality Manipulation Spells
- **Terraform** (75 mana) - Change terrain type
- **Create Resource** (100 mana) - Conjure valuable resources

## Mana Generation

### Sources of Mana

1. **Magic Districts**: +2 mana/turn each
2. **Wizard Tower**: +3 mana/turn
3. **Arcane Library**: +2 mana/turn
4. **Mana Well** (on Ley Line): +5 mana/turn
5. **Other Magic Buildings**: Various amounts
6. **Ley Line Tiles** (improved): +5 mana/turn

### Example Calculation

```
Magic Districts: 2 × 2 mana = 4
Wizard Towers: 2 × 3 mana = 6
Arcane Library: 1 × 2 mana = 2
Ley Line Tiles: 1 × 5 mana = 5
                         ─────
Base Total:                 17 mana/turn

With Elf racial bonus (×1.2): 20.4 mana/turn
```

## Ley Lines

Special tiles that generate extra mana:

- Randomly spawned on map generation
- Visible as special terrain markers
- Generate +5 mana/turn when improved with Mana Well
- Discovery triggers "Alchemy" inspiration
- Typically 5-10 ley lines per map

## Magitech Convergence Strategy

To unlock Magitech, you need to balance both Science and Magic:

### Early Game (Turns 1-50)
- Build both Research Districts AND Magic Districts
- Research Basic Wizardry while progressing Science
- Construct Wizard Towers alongside Libraries

### Mid Game (Turns 50-100)
- Progress both trees simultaneously
- Aim for Education (Science) + Advanced Spells (Magic)
- Build Universities AND Wizard Towers in same cities

### Late Game (Convergence)
- Unlock Magitech Fusion first
- Build Magitech Workshop to enable hybrid units
- Research remaining Magitech techs
- Dominate with Golems, Sky Ships, and Planar Titans!

## Integration with Existing Systems

### With Tech Tree
- Science and Magic progress in parallel
- Some buildings benefit from both (Arcane Library)
- Magitech requires both Science and Magic techs

### With Districts
- Magic Districts (new type) function like Research Districts
- Can build magic buildings in Magic Districts
- Some Magitech buildings can go in Industrial or Magic Districts

### With Combat
- Magic units provide ranged and area damage
- Spells can be cast during combat
- Some units are immune to magic (Golems)
- Undead units can be raised from fallen enemies

### With Races
- Elves get +20% mana generation
- Other races might get science or gold bonuses
- Balances different playstyles

## Usage Example

```python
from tech_tree import TechnologyManager
from magic_system import UnifiedMagicSystem, calculate_mana_generation

# Initialize both systems
tech_manager = TechnologyManager()
magic_system = UnifiedMagicSystem()

# Start research
tech_manager.start_research("Agriculture")
magic_system.magic_manager.start_research("Basic Wizardry")

# Each turn
science_per_turn = 10
mana_per_turn = calculate_mana_generation(
    buildings=["Wizard Tower"],
    districts=["Magic District"],
    ley_line_tiles=1
)

# Process turn
tech_completed = tech_manager.add_science_points(science_per_turn)
magic_completed = magic_system.magic_manager.add_mana_points(mana_per_turn)

# Cast spell
if magic_system.magic_manager.can_cast_spell("Fireball")[0]:
    success, msg, effect = magic_system.magic_manager.cast_spell(
        "Fireball",
        target=(10, 15)
    )

# Check Magitech availability
can_research, reason = magic_system.magitech_manager.can_research(
    "Magitech Fusion",
    tech_manager,
    magic_system.magic_manager
)
```

## Design Philosophy

The magic system is designed to feel **POWERFUL and DISTINCT** from science while having **AMAZING SYNERGIES** when combined:

- **Magic alone**: Powerful spells, summoned creatures, reality manipulation
- **Science alone**: Industrial production, advanced units, infrastructure
- **Combined (Magitech)**: Best of both worlds - flying machines, golems, reality engines

The convergence creates a whole new level of gameplay where players who invested in both paths are rewarded with game-changing capabilities!
