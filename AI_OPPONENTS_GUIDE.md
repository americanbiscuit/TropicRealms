# TropicRealms AI Opponents System - Complete Guide

## Overview

The AI Opponents system provides intelligent, personality-driven computer-controlled civilizations that challenge players with strategic decision-making, military tactics, and dynamic diplomacy. Each AI opponent has a unique personality, race bonuses, and adapts to different difficulty levels.

## Key Features

### 4 Distinct AI Personalities

1. **Aggressive (Warmonger)**
   - Builds massive armies
   - Attacks early and often
   - Seeks domination victory
   - 80% war likelihood
   - Attacks when 1.3x stronger than opponent

2. **Scientific (Scientist)**
   - Prioritizes research and education
   - Builds research campuses and libraries
   - Pursues knowledge victory
   - 20% war likelihood (defensive only)
   - Only attacks when 2x stronger

3. **Economic (Merchant)**
   - Focuses on gold generation and trade
   - Builds commercial hubs and wonders
   - Pursues wonder victory
   - 30% war likelihood
   - Gains diplomatic favor faster

4. **Balanced (Strategist)**
   - Mix of all approaches
   - Adapts to game situation
   - No specific victory preference
   - 40% war likelihood
   - Well-rounded strategy

### Race-Personality Matching

Each race has a default personality that matches their lore:

- **Orcs** → Aggressive (warmongers)
- **Elves** → Scientific (scholars)
- **Dwarves** → Economic (craftsmen)
- **Humans** → Balanced (versatile)
- **Halflings** → Economic/Balanced (peaceful gardeners)

*Note: 70% chance of default personality, 30% chance of random for variety*

## AI Decision Systems

### 1. City Placement

The AI evaluates potential city locations based on:

**Scoring Factors:**
- Terrain quality (grassland +2, plains +2, forest +1.5, hills +1)
- Resource proximity (food +3, strategic +2.5, luxury +2)
- Fresh water access (+5 bonus)
- Coast access (+2 for trade)
- Defensibility (for aggressive AIs, +3)
- Science potential (for scientific AIs, jungle/mountains +2 each)

**Requirements:**
- Minimum 4 tiles from other cities
- Not on ocean or mountain terrain
- Not owned by another civilization

### 2. District Building

AI prioritizes districts based on personality:

**Aggressive Personality:**
- Military districts (priority +40)
- Industrial districts (priority +20)

**Scientific Personality:**
- Research campuses (priority +40)
- Cultural districts (priority +15)

**Economic Personality:**
- Commercial hubs (priority +40)
- Industrial districts (priority +20)
- Housing districts (priority +15)

**Balanced Personality:**
- Fills gaps (priority +25 for missing types)

**Adjacency Evaluation:**
- AI evaluates potential adjacency bonuses (+5 per adjacency point)
- Prefers locations with high yield potential

### 3. Technology Research

**Selection Criteria:**
- Personality preference (+50 for preferred techs)
- Strategic unlocks (+40 for personality-aligned buildings/units)
- Cost efficiency (+10-20 for cheaper techs)
- Eureka availability (+20 if can trigger boost)

**Preferred Technologies by Personality:**

**Aggressive:**
- Bronze Working, Iron Working, Military Tactics
- Engineering, Gunpowder

**Scientific:**
- Writing, Mathematics, Education
- Scientific Theory, Philosophy, Astronomy

**Economic:**
- Currency, Banking, Trade
- Apprenticeship, Guilds

**Balanced:**
- Adapts based on current needs

### 4. Unit Production

**Military Priority Calculation:**
- Base priority from personality (10%-70%)
- +30% if threatened by stronger enemies
- +40% if currently at war
- Minimum 70% for aggressive personalities

**Unit Selection:**

**Aggressive Personalities:**
- Prefer: Swordsman, Knight, Berserker, Warrior
- Focus on offensive melee units

**Defensive Personalities:**
- Prefer: Archer, Crossbowman, Spearman
- Focus on ranged and anti-cavalry

**Civilian Units:**
- Settler (if cities < 4 and turn > 20)
- Worker (if workers < cities)
- Scout (default for exploration)

### 5. Combat Decisions

**Target Evaluation:**
- Strength advantage (+2 per point stronger)
- Enemy health (low health +20-50)
- Distance penalty (-5 per tile)
- High-value targets (siege +40, ranged +20)

**Combat Actions:**

**Attack:**
- If strength ratio ≥ aggression threshold
- Aggressive personalities attack at 1.3x strength
- Defensive personalities need 2x strength

**Retreat:**
- If unit health < 30%
- Moves away from visible enemies

**Defend:**
- If not strong enough to attack
- Holds defensive position

### 6. Diplomatic Relationships

**Relationship Scale:** -100 (Hostile) to +100 (Allied)

**Status Levels:**
- Allied: +60 to +100
- Friendly: +20 to +59
- Neutral: -19 to +19
- Cautious: -20 to -59
- Unfriendly: -60 to -99
- Hostile: -100

**Positive Events:**
- Trade Established: +10
- Mutual Enemy War: +20
- Tech Shared: +15
- Gift Received: +8
- Alliance Formed: +30

**Negative Events:**
- Declared War: -50
- Captured City: -30
- Killed Units: -5 per unit
- Border Violation: -10
- Denounced: -20
- Broken Promise: -25
- Competing Wonder: -8

**Natural Relationship Changes:**
- At War: -1 per turn
- Allied: +1 per turn
- Trading: +1 per turn

### 7. Victory Pursuit

Each AI has a preferred victory type based on personality:

**Aggressive → Domination**
- Focuses on military conquest
- Captures cities and territory
- Sabotages other players' progress

**Scientific → Knowledge**
- Rushes research technologies
- Builds academic wonders
- Competes for scientific achievements

**Economic → Wonder**
- Builds multiple great wonders
- Accumulates resources for mega-projects
- Defends wonders vigorously

**Balanced → Cultural (Adaptable)**
- Pursues cultural achievements
- Switches strategies if blocked
- Opportunistic victory pursuit

## Difficulty Scaling

AI receives bonuses based on difficulty setting from `game_config.py`:

### Beginner
- -10% resources
- AI makes suboptimal decisions occasionally
- Lower aggression threshold

### Easy
- Standard resources
- AI plays defensively
- Prefers peace

### Normal
- Standard resources
- Balanced AI behavior
- No bonuses or penalties

### Hard
- +20% resources
- +10% tech speed
- Aggressive AI
- Perfect decision execution

### Expert
- +40% resources
- +20% tech speed
- Very aggressive
- Perfect play
- Higher unit production multiplier

## Turn Processing Order

Each AI turn processes decisions in this priority order:

1. **City Management** - Production decisions for each city
2. **Research** - Technology and civic selection
3. **Unit Movement** - Combat and exploration
4. **Diplomacy** - War declarations, trade, demands
5. **Expansion** - New city founding
6. **Strategy Update** - Reassess overall approach

## Integration with Game Systems

### Required Imports

```python
from ai_opponents import AIManager, AIPersonality, AIDiplomat

# Initialize AI manager
ai_manager = AIManager(
    num_opponents=3,
    difficulty="Normal",
    player_race="Human"
)
```

### Processing AI Turns

```python
# Each game turn
game_state = {
    "current_turn": turn_number,
    "map": map_data,
    "civilizations": civ_data,
    "all_cities": city_positions,
    "wars": active_wars
}

# Get all AI actions
ai_actions = ai_manager.process_all_ai_turns(game_state)

# Execute actions for each AI
for civ_name, actions in ai_actions.items():
    for action in actions:
        execute_action(action)
```

### Diplomatic Events

```python
from ai_opponents import DiplomaticEvent

# Handle events
ai_manager.handle_diplomatic_event(
    DiplomaticEvent.TRADE_ESTABLISHED,
    "Player",
    "Orc Empire 1"
)

# Declare war
ai_manager.declare_war("Orc Empire 1", "Elf Empire 2")

# Check relationship
status = ai_manager.get_relationship_status("Player", "Orc Empire 1")
```

### AI Status Information

```python
# Get detailed AI status
report = ai_manager.get_ai_status_report("Orc Empire 1")

# Report contains:
# - Personality and strategy
# - Cities, units, resources
# - Current research
# - Military strength
# - Memory (cities lost/captured, wonders built)
```

## AI Memory System

Each AI maintains memory of important events:

- **Last city founded turn** - Paces expansion
- **Last war declared turn** - Prevents war spam
- **Cities lost/captured** - Affects strategy
- **Wonders built** - Victory progress tracking
- **Current focus** - Expansion, military, science, economy, culture
- **Combat statistics** - Failed/successful attacks, units lost/killed

## Example Scenarios

### Scenario 1: Aggressive Orc AI

```python
# Orc Empire starts with aggressive personality
# Turn 10: Builds Barracks and Warriors
# Turn 15: Founds second city in strategic location
# Turn 25: Declares war on weakest neighbor (relationship < -20, strength ratio > 1.3)
# Turn 30: Attacks with coordinated units
# Continues military production and conquest
```

### Scenario 2: Scientific Elf AI

```python
# Elf Empire starts with scientific personality
# Turn 5: Researches Writing
# Turn 10: Builds Research Campus near mountains
# Turn 15: Founds city near jungle for science bonus
# Turn 20: Builds Library in capital
# Turn 30: Researches Education, builds University
# Avoids war unless attacked (only fights if 2x stronger)
```

### Scenario 3: Economic Dwarf AI

```python
# Dwarf Empire starts with economic personality
# Turn 8: Researches Currency
# Turn 12: Builds Commercial Hub near river
# Turn 18: Establishes trade routes
# Turn 25: Begins wonder construction
# Turn 35: Builds second wonder
# Defends wonders aggressively, focuses on gold generation
```

## Advanced Customization

### Creating Custom AI Personalities

```python
from ai_opponents import AIOpponent, AIPersonality

# Create custom AI with specific personality
custom_ai = AIOpponent(
    civ_name="Custom Empire",
    race="Human",
    personality=AIPersonality.SCIENTIFIC,
    difficulty="Hard",
    color=(255, 0, 0)
)
```

### Modifying Personality Traits

Edit `PERSONALITY_TRAITS` in `ai_opponents.py`:

```python
AIPersonality.CUSTOM: {
    "name": "Custom Name",
    "description": "Custom description",
    "preferred_victory": VictoryType.DOMINATION,
    "military_priority": 0.5,
    "science_priority": 0.3,
    # ... other traits
}
```

## Performance Considerations

- AI decisions are optimized for quick processing
- Complex pathfinding is simplified for speed
- Adjacency calculations use estimated values
- Turn processing scales with number of AIs and units

**Estimated Processing Time:**
- 3 AIs: ~50-100ms per turn
- 5 AIs: ~100-200ms per turn
- 6 AIs: ~150-300ms per turn

## Troubleshooting

### AI Not Declaring War

**Check:**
- Relationship status (must be < -20 for most personalities)
- Military strength ratio (AI must be strong enough)
- Personality war likelihood (scientific AIs rarely attack)
- Turn spacing (AIs wait 10+ turns between war checks)

### AI Not Expanding

**Check:**
- Available settlers (AI needs settler units)
- Turn spacing (15+ turns between cities)
- Available territory (4+ tiles from other cities)
- Expansion rate (personality-dependent)

### AI Research Seems Random

**Check:**
- Personality preferences (each has preferred tech paths)
- Tech prerequisites (AI can only research available techs)
- Empty TECH_TREE (fallback mode uses limited data)

## Future Enhancements

Potential improvements for future versions:

1. **Naval AI** - Ship movement and naval combat
2. **Spy Network** - Espionage and intelligence
3. **Coalition Warfare** - Multi-AI alliances
4. **Peace Treaties** - Negotiated settlements
5. **Trade Routes** - Active trade management
6. **City-State Diplomacy** - Influence and alliances
7. **Wonder Races** - Competing for wonders
8. **Tech Trading** - Research agreements
9. **Cultural Influence** - Tourism and pressure
10. **Adaptive Difficulty** - AI scales to player skill

## Credits

TropicRealms AI Opponents System
Inspired by Civilization series AI behaviors
Designed for strategic depth and personality-driven gameplay

---

**Note:** This AI system is designed to be fun and challenging, not perfect. AI opponents may make mistakes, especially on lower difficulties, to provide an engaging gameplay experience.
