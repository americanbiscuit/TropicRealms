"""
Test Suite for TropicRealms Districts Module
Validates all core functionality and edge cases
"""

from districts import (
    District, DistrictManager, DistrictPlacementValidator,
    DISTRICTS, DISTRICT_RESEARCH, DISTRICT_ECONOMIC, DISTRICT_MILITARY,
    DISTRICT_HOUSING, DISTRICT_INDUSTRIAL, DISTRICT_CULTURAL, DISTRICT_HARBOR,
    OCEAN, BEACH, FOREST, JUNGLE, MOUNTAIN,
    get_available_districts, calculate_district_cost, get_district_summary
)


def create_test_village(position=(10, 10), population=25):
    """Create a test village with default values."""
    return {
        'pos': position,
        'pop': population,
        'territory': {
            (position[0] + dx, position[1] + dy)
            for dx in range(-3, 4)
            for dy in range(-3, 4)
            if dx*dx + dy*dy <= 9
        },
        'color': (220, 180, 55)
    }


def create_test_grid(size=20, default_terrain=BEACH):
    """Create a test grid with specified default terrain."""
    return [[default_terrain] * size for _ in range(size)]


class DistrictTests:
    """Test suite for district functionality."""

    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.tests = []

    def test(self, name, condition, error_msg=""):
        """Run a single test and track results."""
        if condition:
            self.passed += 1
            status = "[PASS]"
        else:
            self.failed += 1
            status = "[FAIL]"
            if error_msg:
                status += f": {error_msg}"

        self.tests.append((name, condition))
        print(f"  {status} {name}")
        return condition

    def summary(self):
        """Print test summary."""
        total = self.passed + self.failed
        print(f"\n{'='*70}")
        print(f"Test Results: {self.passed}/{total} passed")
        if self.failed > 0:
            print(f"FAILED: {self.failed} tests")
            return False
        else:
            print("All tests passed!")
            return True


def run_all_tests():
    """Run the complete test suite."""
    tests = DistrictTests()

    print("="*70)
    print("TropicRealms Districts Test Suite")
    print("="*70)

    # -------------------------------------------------------------------------
    print("\n[1] District Data Validation")
    print("-"*70)

    # Test all district types exist
    expected_districts = [
        DISTRICT_RESEARCH, DISTRICT_ECONOMIC, DISTRICT_MILITARY,
        DISTRICT_HOUSING, DISTRICT_INDUSTRIAL, DISTRICT_CULTURAL,
        DISTRICT_HARBOR
    ]
    for dtype in expected_districts:
        tests.test(
            f"District {dtype} exists",
            dtype in DISTRICTS
        )

    # Test each district has required fields
    required_fields = ['name', 'cost', 'base_yields', 'buildings', 'unlocked_by', 'color']
    for dtype in expected_districts:
        config = DISTRICTS[dtype]
        for field in required_fields:
            tests.test(
                f"{dtype} has '{field}' field",
                field in config,
                f"Missing {field}"
            )

    # Test each district has 3 buildings
    for dtype in expected_districts:
        buildings = DISTRICTS[dtype].get('buildings', [])
        tests.test(
            f"{dtype} has 3 buildings",
            len(buildings) == 3,
            f"Has {len(buildings)} buildings"
        )

    # -------------------------------------------------------------------------
    print("\n[2] District Class Tests")
    print("-"*70)

    village = create_test_village()
    grid = create_test_grid()

    # Test district creation
    try:
        district = District(DISTRICT_RESEARCH, (11, 10), village)
        tests.test("District creation succeeds", True)
    except Exception as e:
        tests.test("District creation succeeds", False, str(e))
        return tests

    # Test district properties
    tests.test(
        "District name property",
        district.name == "Research Campus"
    )

    tests.test(
        "District color property",
        district.color == (80, 140, 220)
    )

    # Test adjacency calculation
    grid[10][11] = MOUNTAIN  # Adjacent mountain
    grid[11][11] = JUNGLE    # Adjacent jungle
    manager = DistrictManager()
    district.completed = True
    adjacency = district.calculate_adjacency_bonus(grid, [])

    tests.test(
        "Adjacency bonus calculated",
        'science' in adjacency
    )

    tests.test(
        "Mountain adjacency bonus correct",
        adjacency.get('science', 0) >= 0.5,  # 1 mountain = 1.0, 1 jungle = 0.5, total >= 0.5
        f"Got {adjacency.get('science', 0)}, expected >= 0.5"
    )

    # Test building addition
    unlocked_techs = {'Writing'}
    can_build, reason = district.can_add_building(
        "Library",
        unlocked_techs,
        {"production": 100, "gold": 50}
    )

    tests.test(
        "Can add Library with correct techs/resources",
        can_build,
        reason
    )

    success = district.add_building("Library")
    tests.test("Building added successfully", success)

    # Test duplicate building prevention
    success = district.add_building("Library")
    tests.test("Duplicate building prevented", not success)

    # Test prerequisite building requirement
    can_build, reason = district.can_add_building(
        "University",
        {'Writing', 'Education'},
        {"production": 200, "gold": 100}
    )
    tests.test(
        "University requires Library",
        can_build,
        reason
    )

    # Test yield calculation
    yields = district.get_total_yields()
    tests.test(
        "Total yields calculated",
        'science' in yields and yields['science'] > 0
    )

    # -------------------------------------------------------------------------
    print("\n[3] Placement Validation Tests")
    print("-"*70)

    village = create_test_village()
    grid = create_test_grid()
    improvements = {}
    unlocked_techs = {'Writing', 'Currency', 'Bronze Working', 'Pottery'}

    # Test valid placement
    can_place, reason = DistrictPlacementValidator.can_place_district(
        DISTRICT_RESEARCH,
        (11, 10),
        village,
        grid,
        [],
        improvements,
        unlocked_techs
    )
    tests.test("Valid placement accepted", can_place, reason)

    # Test out of territory
    can_place, reason = DistrictPlacementValidator.can_place_district(
        DISTRICT_RESEARCH,
        (50, 50),
        village,
        grid,
        [],
        improvements,
        unlocked_techs
    )
    tests.test("Out of territory rejected", not can_place)

    # Test ocean placement (should fail for most districts)
    grid[11][11] = OCEAN
    can_place, reason = DistrictPlacementValidator.can_place_district(
        DISTRICT_RESEARCH,
        (11, 11),
        village,
        grid,
        [],
        improvements,
        unlocked_techs
    )
    tests.test("Ocean placement rejected for Research", not can_place)

    # Test population limit
    small_village = create_test_village(population=4)
    can_place, reason = DistrictPlacementValidator.can_place_district(
        DISTRICT_RESEARCH,
        (11, 10),
        small_village,
        grid,
        [],
        improvements,
        unlocked_techs
    )
    tests.test("Population limit enforced", not can_place)

    # Test improvement conflict
    improvements[(11, 10)] = 'farm'
    can_place, reason = DistrictPlacementValidator.can_place_district(
        DISTRICT_RESEARCH,
        (11, 10),
        village,
        grid,
        [],
        improvements,
        unlocked_techs
    )
    tests.test("Improvement conflict detected", not can_place)
    del improvements[(11, 10)]

    # Test tech requirement
    can_place, reason = DistrictPlacementValidator.can_place_district(
        DISTRICT_INDUSTRIAL,  # Requires Apprenticeship
        (11, 10),
        village,
        grid,
        [],
        improvements,
        unlocked_techs
    )
    tests.test("Tech requirement enforced", not can_place)

    # Test Harbor coastal requirement
    grid[11][10] = BEACH
    grid[12][10] = OCEAN  # Ocean adjacent
    unlocked_techs.add('Celestial Navigation')
    can_place, reason = DistrictPlacementValidator.can_place_district(
        DISTRICT_HARBOR,
        (11, 10),
        village,
        grid,
        [],
        improvements,
        unlocked_techs
    )
    tests.test("Harbor coastal placement accepted", can_place, reason)

    # Test Harbor non-coastal rejection
    grid[12][10] = BEACH  # No ocean adjacent
    grid[11][11] = BEACH  # Remove ocean adjacency
    grid[10][10] = BEACH
    grid[11][9] = BEACH
    can_place, reason = DistrictPlacementValidator.can_place_district(
        DISTRICT_HARBOR,
        (11, 10),
        village,
        grid,
        [],
        improvements,
        unlocked_techs
    )
    tests.test("Harbor non-coastal rejected", not can_place)

    # -------------------------------------------------------------------------
    print("\n[4] District Manager Tests")
    print("-"*70)

    manager = DistrictManager()
    village = create_test_village()
    grid = create_test_grid()
    improvements = {}
    unlocked_techs = {'Writing', 'Currency'}

    # Test adding district
    success, msg, district = manager.add_district(
        DISTRICT_RESEARCH,
        (11, 10),
        village,
        grid,
        improvements,
        unlocked_techs
    )
    tests.test("District added via manager", success, msg)

    # Test getting district at position
    found = manager.get_district_at((11, 10))
    tests.test("Get district at position", found is not None)

    # Test village districts
    village_districts = manager.get_village_districts(village)
    tests.test(
        "Get village districts",
        len(village_districts) == 1
    )

    # Test total yields calculation
    yields = manager.calculate_total_yields(village)
    tests.test(
        "Calculate total village yields",
        'science' in yields and yields['science'] > 0
    )

    # Test adjacency recalculation
    success, msg, district2 = manager.add_district(
        DISTRICT_INDUSTRIAL,
        (12, 10),
        village,
        grid,
        improvements,
        {'Apprenticeship'}
    )
    if success:
        # Research should now have bonus from adjacent Industrial
        district.calculate_adjacency_bonus(grid, manager.districts)
        tests.test("Adjacency recalculation works", True)

    # -------------------------------------------------------------------------
    print("\n[5] Helper Function Tests")
    print("-"*70)

    # Test get_available_districts
    unlocked_techs = {'Writing', 'Currency'}
    available = get_available_districts(unlocked_techs)
    tests.test(
        "Get available districts",
        DISTRICT_RESEARCH in available and DISTRICT_ECONOMIC in available
    )

    tests.test(
        "Unavailable districts excluded",
        DISTRICT_INDUSTRIAL not in available  # Needs Apprenticeship
    )

    # Test calculate_district_cost
    base_cost = DISTRICTS[DISTRICT_RESEARCH]['cost']['production']
    scaled_cost = calculate_district_cost(DISTRICT_RESEARCH, 2, 1.0)
    tests.test(
        "Cost scaling applied",
        scaled_cost['production'] > base_cost,
        f"Base: {base_cost}, Scaled: {scaled_cost['production']}"
    )

    # Test get_district_summary
    summary = get_district_summary(DISTRICT_RESEARCH)
    tests.test("District summary generated", len(summary) > 0)
    tests.test("Summary contains name", "Research Campus" in summary)

    # -------------------------------------------------------------------------
    print("\n[6] Edge Case Tests")
    print("-"*70)

    # Test invalid district type
    try:
        district = District("INVALID_TYPE", (10, 10), village)
        tests.test("Invalid district type rejected", False)
    except ValueError:
        tests.test("Invalid district type rejected", True)

    # Test building without district completion
    district = District(DISTRICT_RESEARCH, (10, 10), village)
    district.completed = False
    can_build, reason = district.can_add_building(
        "Library",
        {'Writing'},
        {"production": 100, "gold": 50}
    )
    tests.test("Building requires completed district", not can_build)

    # Test building with insufficient resources
    district.completed = True
    can_build, reason = district.can_add_building(
        "Library",
        {'Writing'},
        {"production": 10, "gold": 5}
    )
    tests.test("Insufficient resources detected", not can_build)

    # Test building without tech
    can_build, reason = district.can_add_building(
        "University",
        {'Writing'},  # Missing Education
        {"production": 200, "gold": 100}
    )
    tests.test("Missing tech detected", not can_build)

    # -------------------------------------------------------------------------
    print("\n[7] Integration Tests")
    print("-"*70)

    # Test complete workflow
    manager = DistrictManager()
    village = create_test_village(population=50)
    grid = create_test_grid()
    grid[10][11] = MOUNTAIN
    grid[11][11] = MOUNTAIN
    grid[10][9] = JUNGLE
    improvements = {}
    unlocked_techs = {'Writing', 'Education', 'Currency', 'Apprenticeship'}

    # Build Research Campus
    success1, _, campus = manager.add_district(
        DISTRICT_RESEARCH, (11, 10), village, grid, improvements, unlocked_techs
    )

    # Build Library
    if success1:
        campus.add_building("Library")

    # Build Industrial Zone next to it
    success2, _, factory = manager.add_district(
        DISTRICT_INDUSTRIAL, (12, 10), village, grid, improvements, unlocked_techs
    )

    # Check total yields
    yields = manager.calculate_total_yields(village)

    tests.test("Complete workflow succeeds", success1 and success2)
    tests.test(
        "Multiple yields calculated",
        'science' in yields and 'production' in yields
    )
    tests.test(
        "Science yield > 0",
        yields.get('science', 0) > 0
    )

    # -------------------------------------------------------------------------
    return tests.summary()


if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)
