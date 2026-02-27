"""
Example Integration of Districts Module with TropicRealms
Demonstrates how to integrate the districts system into island_game.py
"""

from districts import (
    DistrictManager, DISTRICTS, DISTRICT_RESEARCH, DISTRICT_ECONOMIC,
    DISTRICT_MILITARY, DISTRICT_HOUSING, DISTRICT_INDUSTRIAL, DISTRICT_CULTURAL,
    DISTRICT_HARBOR, get_available_districts, calculate_district_cost,
    draw_district_tile
)

# ---------------------------------------------------------------------------
# Integration Steps for island_game.py
# ---------------------------------------------------------------------------

"""
STEP 1: Add to game initialization (in main() function)
--------------------------------------------------------
After line 380 (after improvements = {}), add:

    from districts import DistrictManager
    district_manager = DistrictManager()
    unlocked_techs = set()  # Will be expanded when tech tree is added

STEP 2: Add district placement validation
------------------------------------------
Add this function alongside other game functions:

def can_place_district_here(dc, dr):
    v = village_at_tile(villages, dc, dr)
    if v is None:
        return False, "Not in village territory"

    from districts import DistrictPlacementValidator
    return DistrictPlacementValidator.can_place_district(
        selected_district_type,  # You'll need to track this
        (dc, dr),
        v,
        grid,
        district_manager.districts,
        improvements,
        unlocked_techs
    )

STEP 3: Add district building key bindings
-------------------------------------------
In the event handling section, add new key bindings (around line 573):

    elif ev.key == pygame.K_4 and founded and explorer and not in_boat:
        # Build Research Campus
        ec, er = explorer
        success, msg, dist = district_manager.add_district(
            DISTRICT_RESEARCH, (ec, er), founder_village,
            grid, improvements, unlocked_techs
        )
        post_msg(msg, GOLD if success else RED_MSG)

    elif ev.key == pygame.K_5 and founded and explorer and not in_boat:
        # Build Commercial Hub
        ec, er = explorer
        success, msg, dist = district_manager.add_district(
            DISTRICT_ECONOMIC, (ec, er), founder_village,
            grid, improvements, unlocked_techs
        )
        post_msg(msg, GOLD if success else RED_MSG)

    # Add similar bindings for other district types (6, 7, 8, 9)

STEP 4: Render districts on the map
------------------------------------
In the rendering section (around line 648), after drawing improvements:

    # Draw districts
    for district in district_manager.districts:
        dc, dr = district.position
        if (cam_x <= dc <= cam_x + VIEW_COLS
                and cam_y <= dr <= cam_y + VIEW_ROWS
                and not fog[dr][dc]):
            sx = MAP_OX + (dc - cam_x) * TILE
            sy = MAP_OY + (dr - cam_y) * TILE
            draw_district_tile(screen, sx, sy, district, TILE)

STEP 5: Display district info in HUD
-------------------------------------
In the HUD section (around line 762), add district information:

    if founder_village and not in_boat:
        village_districts = district_manager.get_village_districts(founder_village)
        if village_districts:
            hline(screen, y); y += 8
            draw_text(screen, fn_sm, f"DISTRICTS ({len(village_districts)})", hud_x, y, GOLD)
            y += 14

            for dist in village_districts[:3]:  # Show up to 3
                dname = dist.name[:12]  # Truncate if needed
                yields = dist.get_total_yields()
                yield_str = ", ".join(f"+{v:.0f}{k[0].upper()}" for k, v in yields.items())
                draw_text(screen, fn_sm, f"{dname}: {yield_str}", hud_x, y, dist.color)
                y += 13

STEP 6: Add district building panel
------------------------------------
In the build panel (around line 780), add district options:

    # After existing improvement options
    hline(screen, y); y += 8
    draw_text(screen, fn_sm, "DISTRICTS", hud_x, y, GOLD); y += 14

    available = get_available_districts(unlocked_techs)
    for i, dtype in enumerate(available[:4], 4):  # Keys 4-7
        config = DISTRICTS[dtype]
        can_build, reason = district_manager.can_place_district(
            dtype, (ec, er), founder_village, grid,
            district_manager.districts, improvements, unlocked_techs
        )
        color = config['color'] if can_build else BTN_DIS_T
        cost = config['cost']['production']
        draw_text(screen, fn_sm, f"{i}-{config['name'][:10]} {cost}P",
                  hud_x, y, color)
        y += 13

STEP 7: Update end turn to calculate district yields
-----------------------------------------------------
In do_end_turn() function, add district yield calculation:

    # Calculate district yields for each village
    for v in villages:
        district_yields = district_manager.calculate_total_yields(v)

        # Add yields to resources
        food += int(district_yields.get('food', 0))
        prod += int(district_yields.get('production', 0))
        # Note: science, culture, etc. will need their own variables

STEP 8: Add unlocking basic techs
----------------------------------
For initial testing, unlock some basic techs on first village founding:

    In try_found_village(), add:
        unlocked_techs.update(['Writing', 'Pottery', 'Currency', 'Bronze Working'])

"""

# ---------------------------------------------------------------------------
# Complete Example: Minimal District Integration
# ---------------------------------------------------------------------------

def example_game_loop_with_districts():
    """
    Simplified example showing how districts integrate into the game loop.
    This is a conceptual example, not runnable code.
    """

    # Game state
    villages = []
    district_manager = DistrictManager()
    unlocked_techs = {'Writing', 'Pottery', 'Currency'}
    grid = [[0] * 80 for _ in range(60)]  # Simplified
    improvements = {}

    # Example village
    test_village = {
        'pos': (40, 30),
        'pop': 25,
        'territory': set(),
        'color': (220, 180, 55)
    }
    villages.append(test_village)

    # Build a district
    position = (41, 30)
    success, message, district = district_manager.add_district(
        DISTRICT_RESEARCH,
        position,
        test_village,
        grid,
        improvements,
        unlocked_techs
    )

    if success:
        print(f"Built {district.name}!")

        # Calculate total yields
        total_yields = district_manager.calculate_total_yields(test_village)
        print(f"Village yields: {total_yields}")

        # Build a building in the district
        can_build, reason = district.can_add_building(
            "Library",
            unlocked_techs,
            {"production": 100, "gold": 50}
        )

        if can_build:
            district.add_building("Library")
            print("Library constructed!")

            # Recalculate yields
            total_yields = district_manager.calculate_total_yields(test_village)
            print(f"Updated yields: {total_yields}")


# ---------------------------------------------------------------------------
# Quick Reference: District Keys
# ---------------------------------------------------------------------------

DISTRICT_HOTKEYS = """
Suggested Hotkey Layout for District Building:
-----------------------------------------------
4 - Research Campus     (Blue)     +Science
5 - Commercial Hub      (Gold)     +Gold
6 - Encampment         (Red)      +Defense
7 - Neighborhood       (Green)    +Housing
8 - Industrial Zone    (Purple)   +Production
9 - Theater Square     (Orange)   +Culture
0 - Harbor             (Cyan)     +Gold, +Food (coastal only)

District Requirements:
- Must be in village territory
- 1 district per 5 population
- Cannot overlap with improvements
- Tech requirement must be met
- Costs production and gold (scales with number built)

Adjacency Bonuses:
- Research Campus: +1 per mountain, +0.5 per jungle
- Commercial Hub: +2 per river, +1 per coast
- Military: +0.5 per mountain/forest
- Neighborhood: +1 per coast, +0.5 per forest
- Industrial: +1 per mountain, +0.5 per forest
- Cultural: +1 per coast, +0.5 per mountain
- Harbor: +1 per ocean (must be coastal)

Buildings (3 per district):
Each district has 3 buildings that unlock progressively
- Tier 1: Basic building (early tech)
- Tier 2: Advanced building (mid tech, requires tier 1)
- Tier 3: Modern building (late tech, requires tier 2)
"""


# ---------------------------------------------------------------------------
# UI Helper Functions
# ---------------------------------------------------------------------------

def format_district_yields_compact(yields: dict) -> str:
    """
    Format yields into a compact string for HUD display.

    Args:
        yields: Dict of yield_type -> amount

    Returns:
        Formatted string like "+5S +3G +2P"
    """
    abbreviations = {
        'science': 'S',
        'gold': 'G',
        'production': 'P',
        'culture': 'C',
        'food': 'F',
        'housing': 'H',
        'defense': 'D'
    }

    parts = []
    for yield_type in ['science', 'gold', 'production', 'culture', 'food', 'housing', 'defense']:
        if yield_type in yields and yields[yield_type] > 0:
            abbr = abbreviations.get(yield_type, yield_type[0].upper())
            parts.append(f"+{int(yields[yield_type])}{abbr}")

    return " ".join(parts) if parts else "+0"


def get_district_build_menu_items(unlocked_techs: set, village: dict,
                                  position: tuple, grid, districts, improvements):
    """
    Get list of districts available to build with their status.

    Returns:
        List of (district_type, config, can_build, reason) tuples
    """
    from districts import DISTRICTS, DistrictPlacementValidator

    available = get_available_districts(unlocked_techs)
    menu_items = []

    for dtype in available:
        config = DISTRICTS[dtype]
        can_build, reason = DistrictPlacementValidator.can_place_district(
            dtype, position, village, grid, districts, improvements, unlocked_techs
        )
        menu_items.append((dtype, config, can_build, reason))

    return menu_items


def calculate_village_district_limit(population: int) -> int:
    """
    Calculate how many districts a village can have based on population.

    Args:
        population: Current village population

    Returns:
        Maximum number of districts allowed
    """
    return population // 5


# ---------------------------------------------------------------------------
# Testing and Validation
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("TropicRealms Districts Integration Guide")
    print("=" * 70)
    print()
    print(DISTRICT_HOTKEYS)
    print()
    print("=" * 70)
    print()

    # Test the helper functions
    test_yields = {
        'science': 5.5,
        'gold': 3.0,
        'production': 2.0,
        'culture': 1.5
    }

    print("Example yield formatting:")
    print(f"  Full: {test_yields}")
    print(f"  Compact: {format_district_yields_compact(test_yields)}")
    print()

    # Test district limit calculation
    print("District limits by population:")
    for pop in [5, 10, 15, 20, 25, 30, 50, 100]:
        limit = calculate_village_district_limit(pop)
        print(f"  Population {pop:3d} -> {limit} districts")
    print()

    # Show all district types
    print("All District Types:")
    from districts import DISTRICTS
    for dtype, config in DISTRICTS.items():
        print(f"  {dtype:20s} - {config['name']:20s} ({config['unlocked_by']})")
    print()

    print("Integration complete! See comments above for implementation steps.")
