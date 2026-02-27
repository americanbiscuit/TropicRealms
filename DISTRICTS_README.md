# TropicRealms Districts System

A comprehensive district system for TropicRealms based on Civilization 6 mechanics.

## Overview

The districts system adds strategic depth to TropicRealms by allowing players to specialize their villages through district placement and building construction. Each district provides unique yields and bonuses based on terrain adjacency and nearby districts.

## Features

### 7 Unique District Types

1. **Research Campus** (Blue) - Generates Science
   - Adjacency: +1 per mountain, +0.5 per jungle
   - Buildings: Library → University → Research Lab
   - Unlocked by: Writing

2. **Commercial Hub** (Gold) - Generates Gold
   - Adjacency: +2 per river, +1 per coast
   - Buildings: Market → Bank → Stock Exchange
   - Unlocked by: Currency

3. **Encampment** (Red) - Military & Defense
   - Adjacency: +0.5 per mountain/forest
   - Buildings: Barracks → Armory → Military Academy
   - Unlocked by: Bronze Working

4. **Neighborhood** (Green) - Housing & Population
   - Adjacency: +1 per coast, +0.5 per forest
   - Buildings: Granary → Aqueduct → Sewer System
   - Unlocked by: Pottery

5. **Industrial Zone** (Purple) - Production
   - Adjacency: +1 per mountain, +0.5 per forest
   - Buildings: Workshop → Factory → Power Plant
   - Unlocked by: Apprenticeship

6. **Theater Square** (Orange) - Culture
   - Adjacency: +1 per coast, +0.5 per mountain
   - Buildings: Amphitheater → Museum → Broadcast Center
   - Unlocked by: Drama and Poetry

7. **Harbor** (Cyan) - Coastal Trade
   - Adjacency: +1 per ocean (coastal only)
   - Buildings: Lighthouse → Shipyard → Seaport
   - Unlocked by: Celestial Navigation

## Core Mechanics

### Placement Rules

- **Territory**: Must be within village territory
- **Population**: 1 district allowed per 5 population
- **Exclusivity**: Cannot overlap with tile improvements
- **Terrain**: Cannot build on invalid terrain (e.g., ocean for most districts)
- **Special**: Harbor requires coastal placement (adjacent to ocean)

### Adjacency Bonuses

Districts gain bonus yields based on adjacent terrain and other districts:

```python
# Example: Research Campus next to 2 mountains and 1 jungle
Base yield: +2 science
Mountain bonus: +2 science (2 × 1.0)
Jungle bonus: +0.5 science (1 × 0.5)
Total: +4.5 science
```

### Building Progression

Each district has 3 buildings that unlock progressively:

1. **Tier 1**: Basic building (early technology)
2. **Tier 2**: Advanced building (requires Tier 1)
3. **Tier 3**: Modern building (requires Tier 2)

Buildings add yields to the district and stack with adjacency bonuses.

### Cost Scaling

District costs increase with each one built of the same type:
- Base cost: As defined in DISTRICTS
- Scaling: +15% per existing district of same type
- Formula: `base_cost × (1 + 0.15 × num_existing)`

## API Reference

### Classes

#### `District`

Represents a single district instance.

```python
district = District(district_type, position, village)

# Properties
district.name                    # Display name
district.color                   # RGB color tuple
district.config                  # Configuration dict

# Methods
district.calculate_adjacency_bonus(grid, districts)  # Returns dict of bonuses
district.can_add_building(name, techs, resources)   # Returns (bool, reason)
district.add_building(name)                         # Returns bool
district.get_total_yields()                         # Returns dict of yields
district.get_display_info()                         # Returns formatted string
```

#### `DistrictManager`

Manages all districts in the game.

```python
manager = DistrictManager()

# Add a district
success, message, district = manager.add_district(
    district_type, position, village, grid, improvements, unlocked_techs
)

# Query districts
district = manager.get_district_at(position)
districts = manager.get_village_districts(village)
yields = manager.calculate_total_yields(village)
```

#### `DistrictPlacementValidator`

Validates district placement according to game rules.

```python
can_place, reason = DistrictPlacementValidator.can_place_district(
    district_type, position, village, grid, existing_districts,
    improvements, unlocked_techs
)
```

### Helper Functions

```python
# Get available districts based on tech
available = get_available_districts(unlocked_techs)

# Calculate cost with scaling
cost = calculate_district_cost(district_type, num_existing, speed_multiplier)

# Get formatted summary
summary = get_district_summary(district_type)

# Rendering
draw_district_tile(surface, x, y, district, tile_size)
sprite_char = get_district_sprite_char(district_type)
```

## Integration Guide

### Step 1: Import and Initialize

```python
from districts import DistrictManager

# In main() function initialization
district_manager = DistrictManager()
unlocked_techs = {'Writing', 'Pottery', 'Currency', 'Bronze Working'}
```

### Step 2: Add Key Bindings

```python
# In event handling loop
elif ev.key == pygame.K_4 and founded and explorer:
    success, msg, dist = district_manager.add_district(
        DISTRICT_RESEARCH, explorer, founder_village,
        grid, improvements, unlocked_techs
    )
    post_msg(msg, GOLD if success else RED_MSG)
```

### Step 3: Render Districts

```python
# In rendering section, after improvements
for district in district_manager.districts:
    dc, dr = district.position
    if is_visible(dc, dr):
        sx = MAP_OX + (dc - cam_x) * TILE
        sy = MAP_OY + (dr - cam_y) * TILE
        draw_district_tile(screen, sx, sy, district, TILE)
```

### Step 4: Update HUD

```python
# Display district yields in HUD
village_districts = district_manager.get_village_districts(current_village)
for dist in village_districts:
    yields = dist.get_total_yields()
    # Display yields...
```

### Step 5: Process Yields Each Turn

```python
# In end_turn() function
for village in villages:
    district_yields = district_manager.calculate_total_yields(village)
    science += district_yields.get('science', 0)
    gold += district_yields.get('gold', 0)
    # etc...
```

## Example Usage

```python
from districts import DistrictManager, DISTRICT_RESEARCH

# Setup
manager = DistrictManager()
village = {'pos': (10, 10), 'pop': 25, 'territory': {...}}
unlocked_techs = {'Writing'}

# Place a Research Campus
success, msg, campus = manager.add_district(
    DISTRICT_RESEARCH,
    (11, 10),
    village,
    grid,
    improvements,
    unlocked_techs
)

if success:
    # Build a Library
    can_build, reason = campus.can_add_building(
        "Library",
        unlocked_techs,
        {"production": 100, "gold": 50}
    )

    if can_build:
        campus.add_building("Library")

    # Get total yields
    yields = campus.get_total_yields()
    # {'science': 5.5}  (2 base + 1.5 adjacency + 2 from Library)
```

## Advanced Features

### District Synergies

Some districts provide adjacency bonuses to each other:
- Research Campus + Industrial Zone
- Commercial Hub + Neighborhood
- Cultural District + Neighborhood

### Strategic Placement

Optimal district placement requires consideration of:
1. **Terrain adjacency** - Place Research Campus near mountains
2. **District synergies** - Group complementary districts
3. **Future expansion** - Leave room for more districts
4. **Tile value** - Don't waste high-yield tiles on districts

### Performance Considerations

The system is optimized for large maps:
- O(1) district lookup by position
- O(8) adjacency calculations (constant time)
- Lazy recalculation only when needed

## Configuration

All district definitions are in the `DISTRICTS` dictionary. To modify or add districts:

```python
DISTRICTS["NEW_DISTRICT"] = {
    "name": "Display Name",
    "cost": {"production": 100, "gold": 50},
    "base_yields": {"science": 2},
    "adjacency": {
        "mountain": 1.0,
        "district": {DISTRICT_RESEARCH: 0.5}
    },
    "buildings": [...],
    "unlocked_by": "TechName",
    "color": (R, G, B),
    "description": "...",
    "placement_rules": {...}
}
```

## Testing

Run the module directly to see example output:

```bash
python districts.py
```

This will demonstrate:
- District creation
- Adjacency calculation
- Building addition
- Yield calculation
- Display formatting

## Future Enhancements

Potential additions to the district system:
- [ ] Multi-turn construction (partial progress)
- [ ] District maintenance costs
- [ ] Special unique districts per civilization
- [ ] Great People generation from districts
- [ ] District projects (alternate to buildings)
- [ ] District pillaging and repair in combat
- [ ] Yield multipliers from policies/governments

## Compatibility

- **Python**: 3.6+
- **Dependencies**: None (pygame only for rendering functions)
- **Integration**: Designed for TropicRealms but easily adaptable

## License

Part of the TropicRealms project.

---

*For questions or suggestions, see the main TropicRealms documentation.*
