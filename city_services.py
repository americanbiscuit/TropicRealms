"""
City Services and RCI Demand System
Combines Cities Skylines demand mechanics with service coverage
"""
import math
from typing import Dict, List, Tuple, Set


class RCIDemandSystem:
    """
    Cities Skylines-style demand system
    R = Residential (Housing), C = Commercial (Economy), I = Industrial (Production)
    """
    def __init__(self):
        self.housing_demand = 50  # 0-100
        self.economy_demand = 50
        self.industry_demand = 50

    def update_demands(self, villages):
        """Calculate demand based on village state"""
        if not villages:
            self.housing_demand = 100
            self.economy_demand = 0
            self.industry_demand = 0
            return

        # Aggregate across all villages
        total_pop = sum(v.get('pop', 0) for v in villages)
        total_jobs = self._count_jobs(villages)
        economic_buildings = self._count_economic_buildings(villages)
        industrial_buildings = self._count_industrial_buildings(villages)

        # HOUSING DEMAND (driven by available jobs)
        if total_jobs > total_pop:
            # More jobs than workers = need housing
            excess = min(total_jobs - total_pop, 50)
            self.housing_demand = min(100, 50 + excess)
        else:
            # Enough workers or surplus
            self.housing_demand = max(0, 50 - (total_pop - total_jobs) // 2)

        # ECONOMY DEMAND (1 shop per 8 citizens)
        ideal_economic = max(1, total_pop / 8)
        if economic_buildings < ideal_economic:
            shortage = min(ideal_economic - economic_buildings, 10)
            self.economy_demand = min(100, 50 + int(shortage * 5))
        else:
            self.economy_demand = max(0, int((ideal_economic / max(1, economic_buildings)) * 100))

        # INDUSTRY DEMAND (based on unemployment)
        unemployment_rate = max(0, (total_pop - total_jobs) / max(1, total_pop))
        if unemployment_rate < 0.05:
            # Need more industry
            self.industry_demand = min(100, 70)
        elif unemployment_rate > 0.15:
            # Too much unemployment, need more industry
            self.industry_demand = min(100, 50 + int((unemployment_rate - 0.15) * 200))
        else:
            # Sweet spot
            self.industry_demand = 50

    def _count_jobs(self, villages):
        """Count total jobs from commercial and industrial buildings"""
        jobs = 0
        for v in villages:
            # Each district provides jobs
            if 'districts' in v:
                for district in v.get('districts', []):
                    if district.get('type') in ['ECONOMIC', 'INDUSTRIAL', 'MILITARY']:
                        jobs += 10  # Base jobs per district
                    # Buildings in districts provide more jobs
                    jobs += len(district.get('buildings', [])) * 5
        return jobs

    def _count_economic_buildings(self, villages):
        """Count commercial/economic buildings"""
        count = 0
        for v in villages:
            if 'districts' in v:
                for district in v.get('districts', []):
                    if district.get('type') == 'ECONOMIC':
                        count += 1
                        count += len(district.get('buildings', []))
        return count

    def _count_industrial_buildings(self, villages):
        """Count industrial/production buildings"""
        count = 0
        for v in villages:
            if 'districts' in v:
                for district in v.get('districts', []):
                    if district.get('type') in ['INDUSTRIAL', 'MILITARY']:
                        count += 1
                        count += len(district.get('buildings', []))
        return count

    def get_highest_demand(self):
        """Returns which demand is highest"""
        demands = {
            'housing': self.housing_demand,
            'economy': self.economy_demand,
            'industry': self.industry_demand
        }
        return max(demands, key=demands.get)

    def get_demand_color(self, value):
        """Get color for demand bar"""
        if value > 75:
            return (220, 80, 80)  # High demand - red
        elif value > 50:
            return (230, 180, 60)  # Medium demand - amber
        elif value > 25:
            return (160, 200, 100)  # Low demand - light green
        else:
            return (80, 140, 100)  # Very low/satisfied - green


class ServiceBuilding:
    """
    Service buildings provide coverage in a radius
    Similar to SimCity/Cities Skylines
    """
    SERVICE_TYPES = {
        'police': {
            'name': 'Police Station',
            'cost': {'production': 80, 'gold': 40},
            'upkeep': 2,
            'coverage_radius': 3,
            'effect': 'crime_reduction',
            'happiness_bonus': 10,
            'description': 'Reduces crime and increases happiness'
        },
        'fire': {
            'name': 'Fire Station',
            'cost': {'production': 80, 'gold': 30},
            'upkeep': 2,
            'coverage_radius': 3,
            'effect': 'fire_prevention',
            'description': 'Prevents building fires'
        },
        'health': {
            'name': 'Clinic',
            'cost': {'production': 100, 'gold': 50},
            'upkeep': 3,
            'coverage_radius': 4,
            'effect': 'health_boost',
            'productivity_bonus': 5,  # % boost
            'growth_bonus': 10,  # % faster growth
            'description': 'Increases health, productivity, and growth'
        },
        'education': {
            'name': 'School',
            'cost': {'production': 120, 'gold': 60},
            'upkeep': 4,
            'coverage_radius': 4,
            'effect': 'education_boost',
            'science_bonus': 15,  # % science boost
            'description': 'Increases science and citizen education'
        }
    }

    def __init__(self, service_type: str, position: Tuple[int, int]):
        if service_type not in self.SERVICE_TYPES:
            raise ValueError(f"Unknown service type: {service_type}")

        self.type = service_type
        self.position = position
        self.config = self.SERVICE_TYPES[service_type]
        self.coverage_tiles: Set[Tuple[int, int]] = set()

    def update_coverage(self, village, grid):
        """Calculate which tiles are covered by this service"""
        self.coverage_tiles.clear()
        radius = self.config['coverage_radius']

        for tile_pos in village.get('territory', set()):
            distance = self._manhattan_distance(self.position, tile_pos)
            if distance <= radius:
                self.coverage_tiles.add(tile_pos)

    def get_coverage_percentage(self, village):
        """What % of village territory is covered?"""
        territory_size = len(village.get('territory', set()))
        if territory_size == 0:
            return 0
        return (len(self.coverage_tiles) / territory_size) * 100

    def _manhattan_distance(self, pos1, pos2):
        """Calculate Manhattan distance between two positions"""
        return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])

    @staticmethod
    def get_service_name(service_type: str) -> str:
        """Get display name for service type"""
        return ServiceBuilding.SERVICE_TYPES.get(service_type, {}).get('name', service_type)

    @staticmethod
    def get_service_cost(service_type: str) -> Dict[str, int]:
        """Get cost for building a service"""
        return ServiceBuilding.SERVICE_TYPES.get(service_type, {}).get('cost', {})


class ServiceManager:
    """Manages all service buildings across all villages"""
    def __init__(self):
        self.services: List[ServiceBuilding] = []

    def add_service(self, service_type: str, position: Tuple[int, int],
                   village, grid) -> Tuple[bool, str]:
        """Add a new service building"""
        # Check if position is in village territory
        if position not in village.get('territory', set()):
            return False, "Not in your territory"

        # Check if position already has a service
        if any(s.position == position for s in self.services):
            return False, "Service already exists here"

        # Check resources
        cost = ServiceBuilding.get_service_cost(service_type)
        # (Resource checking would happen in main game)

        # Create service
        service = ServiceBuilding(service_type, position)
        service.update_coverage(village, grid)
        self.services.append(service)

        return True, f"{service.config['name']} built!"

    def update_all_coverage(self, villages, grid):
        """Update coverage for all services"""
        for service in self.services:
            # Find which village owns this service
            for village in villages:
                if service.position in village.get('territory', set()):
                    service.update_coverage(village, grid)
                    break

    def get_village_coverage(self, village) -> Dict[str, float]:
        """Get coverage percentages for all service types in a village"""
        coverage = {
            'police': 0.0,
            'fire': 0.0,
            'health': 0.0,
            'education': 0.0
        }

        for service in self.services:
            if service.position in village.get('territory', set()):
                coverage[service.type] = max(coverage[service.type],
                                             service.get_coverage_percentage(village))

        return coverage

    def get_total_upkeep(self) -> int:
        """Calculate total upkeep cost for all services"""
        return sum(s.config['upkeep'] for s in self.services)

    def calculate_happiness_bonus(self, village) -> int:
        """Calculate total happiness bonus from services"""
        bonus = 0
        for service in self.services:
            if service.position in village.get('territory', set()):
                if 'happiness_bonus' in service.config:
                    # Bonus scales with coverage
                    coverage_pct = service.get_coverage_percentage(village) / 100
                    bonus += int(service.config['happiness_bonus'] * coverage_pct)
        return bonus

    def calculate_science_bonus(self, village, base_science: int) -> int:
        """Calculate science bonus from education services"""
        total_bonus = 0
        for service in self.services:
            if service.type == 'education' and service.position in village.get('territory', set()):
                coverage_pct = service.get_coverage_percentage(village) / 100
                bonus_pct = service.config.get('science_bonus', 0) * coverage_pct
                total_bonus += int(base_science * bonus_pct / 100)
        return total_bonus

    def calculate_growth_bonus(self, village) -> float:
        """Calculate growth rate multiplier from health services"""
        multiplier = 1.0
        for service in self.services:
            if service.type == 'health' and service.position in village.get('territory', set()):
                coverage_pct = service.get_coverage_percentage(village) / 100
                bonus_pct = service.config.get('growth_bonus', 0) * coverage_pct
                multiplier += bonus_pct / 100
        return multiplier


def draw_demand_bars(surface, font, rci_system, x, y, width=200):
    """Draw RCI demand bars (for HUD)"""
    import pygame

    bar_height = 16
    spacing = 22

    # Draw title
    title = font.render("DEMAND", True, (160, 180, 220))
    surface.blit(title, (x, y - 20))

    # Housing demand (Green)
    pygame.draw.rect(surface, (40, 50, 60), (x, y, width, bar_height))
    fill_width = int(width * (rci_system.housing_demand / 100))
    color = rci_system.get_demand_color(rci_system.housing_demand)
    pygame.draw.rect(surface, color, (x, y, fill_width, bar_height))
    pygame.draw.rect(surface, (100, 110, 130), (x, y, width, bar_height), 1)

    label = font.render(f"Housing: {int(rci_system.housing_demand)}%", True, (180, 200, 180))
    surface.blit(label, (x + width + 10, y))

    # Economy demand (Blue)
    y += spacing
    pygame.draw.rect(surface, (40, 50, 60), (x, y, width, bar_height))
    fill_width = int(width * (rci_system.economy_demand / 100))
    color = rci_system.get_demand_color(rci_system.economy_demand)
    pygame.draw.rect(surface, color, (x, y, fill_width, bar_height))
    pygame.draw.rect(surface, (100, 110, 130), (x, y, width, bar_height), 1)

    label = font.render(f"Economy: {int(rci_system.economy_demand)}%", True, (180, 200, 220))
    surface.blit(label, (x + width + 10, y))

    # Industry demand (Yellow)
    y += spacing
    pygame.draw.rect(surface, (40, 50, 60), (x, y, width, bar_height))
    fill_width = int(width * (rci_system.industry_demand / 100))
    color = rci_system.get_demand_color(rci_system.industry_demand)
    pygame.draw.rect(surface, color, (x, y, fill_width, bar_height))
    pygame.draw.rect(surface, (100, 110, 130), (x, y, width, bar_height), 1)

    label = font.render(f"Industry: {int(rci_system.industry_demand)}%", True, (220, 200, 140))
    surface.blit(label, (x + width + 10, y))


def draw_service_coverage(surface, font, service_manager, village, x, y):
    """Draw service coverage percentages"""
    import pygame

    coverage = service_manager.get_village_coverage(village)

    title = font.render("SERVICE COVERAGE", True, (160, 180, 220))
    surface.blit(title, (x, y))
    y += 18

    services = [
        ('police', 'Police:', (100, 150, 220)),
        ('fire', 'Fire:', (220, 100, 80)),
        ('health', 'Health:', (100, 200, 100)),
        ('education', 'Education:', (220, 180, 100))
    ]

    for service_type, label, color in services:
        pct = coverage[service_type]
        bar_width = 120
        bar_height = 12

        # Background
        pygame.draw.rect(surface, (40, 50, 60), (x + 80, y, bar_width, bar_height))

        # Fill
        fill_width = int(bar_width * (pct / 100))
        pygame.draw.rect(surface, color, (x + 80, y, fill_width, bar_height))

        # Border
        pygame.draw.rect(surface, (100, 110, 130), (x + 80, y, bar_width, bar_height), 1)

        # Label
        text = font.render(f"{label} {int(pct)}%", True, (180, 200, 220))
        surface.blit(text, (x, y - 2))

        y += 15


if __name__ == "__main__":
    # Test the RCI system
    print("Testing RCI Demand System...")

    rci = RCIDemandSystem()

    # Mock village data
    test_villages = [
        {
            'pop': 50,
            'districts': [
                {'type': 'ECONOMIC', 'buildings': ['Market']},
                {'type': 'INDUSTRIAL', 'buildings': []},
            ]
        }
    ]

    rci.update_demands(test_villages)
    print(f"Housing Demand: {rci.housing_demand}")
    print(f"Economy Demand: {rci.economy_demand}")
    print(f"Industry Demand: {rci.industry_demand}")
    print(f"Highest Need: {rci.get_highest_demand()}")

    print("\nTesting Service System...")
    service_mgr = ServiceManager()

    test_village = {
        'territory': {(5, 5), (5, 6), (6, 5), (6, 6), (7, 5), (7, 6)}
    }

    success, msg = service_mgr.add_service('police', (5, 5), test_village, None)
    print(f"Add police: {msg}")

    coverage = service_mgr.get_village_coverage(test_village)
    print(f"Coverage: {coverage}")

    print("\n✅ All systems operational!")
