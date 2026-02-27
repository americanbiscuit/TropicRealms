"""
Victory System for TropicRealms
Handles multiple victory conditions, progress tracking, and victory screens.
"""

from typing import Dict, List, Optional, Tuple, Any
from enum import Enum
from dataclasses import dataclass, field


class VictoryType(Enum):
    """Types of victory conditions available in the game."""
    KNOWLEDGE = "Knowledge"
    CULTURAL = "Cultural"
    DOMINATION = "Domination"
    WONDER = "Wonder"


@dataclass
class VictoryRequirement:
    """Defines the requirements for a specific victory type."""
    victory_type: VictoryType
    description: str
    requirements: Dict[str, Any]
    icon: str

    def get_full_description(self) -> str:
        """Returns a detailed description of victory requirements."""
        desc = f"{self.icon} {self.victory_type.value} Victory\n"
        desc += f"{self.description}\n\n"
        desc += "Requirements:\n"

        if self.victory_type == VictoryType.KNOWLEDGE:
            desc += f"- Research all technologies in the final era\n"
            desc += f"- Build the {self.requirements['wonder']} wonder\n"
        elif self.victory_type == VictoryType.CULTURAL:
            desc += f"- Generate {self.requirements['total_culture']:,} total culture points\n"
            desc += f"- Build {self.requirements['cultural_wonders']} cultural wonders\n"
        elif self.victory_type == VictoryType.DOMINATION:
            desc += f"- Control {self.requirements['territory_percent']}% of map territory\n"
            desc += f"  OR eliminate all rival civilizations\n"
        elif self.victory_type == VictoryType.WONDER:
            desc += f"- Build {self.requirements['wonder_count']} great wonders\n"
            desc += f"- Defend them for {self.requirements['defense_turns']} turns\n"

        return desc


# Victory requirements configuration
VICTORY_REQUIREMENTS = {
    VictoryType.KNOWLEDGE: VictoryRequirement(
        victory_type=VictoryType.KNOWLEDGE,
        description="Achieve technological supremacy through research and education",
        requirements={
            "final_era_techs": "all",
            "wonder": "Grand Academy",
            "final_era": "Information Age"  # Configurable based on game
        },
        icon="🎓"
    ),

    VictoryType.CULTURAL: VictoryRequirement(
        victory_type=VictoryType.CULTURAL,
        description="Spread your culture across the world",
        requirements={
            "total_culture": 10000,
            "cultural_wonders": 3,
            "cultural_wonder_types": ["Great Library", "Museum", "Opera House",
                                     "Great Monument", "Sacred Temple"]
        },
        icon="🎭"
    ),

    VictoryType.DOMINATION: VictoryRequirement(
        victory_type=VictoryType.DOMINATION,
        description="Conquer the world through military might",
        requirements={
            "territory_percent": 60.0,
            "elimination_mode": True  # Can also win by eliminating all rivals
        },
        icon="⚔️"
    ),

    VictoryType.WONDER: VictoryRequirement(
        victory_type=VictoryType.WONDER,
        description="Build and protect magnificent wonders",
        requirements={
            "wonder_count": 5,
            "defense_turns": 20,
            "wonder_types": "any"  # Any wonders count
        },
        icon="🏛️"
    )
}


@dataclass
class VictoryProgress:
    """Tracks progress towards a specific victory condition."""
    victory_type: VictoryType
    player_id: str
    player_name: str
    progress_percent: float
    is_complete: bool
    details: Dict[str, Any] = field(default_factory=dict)

    def get_progress_bar(self, width: int = 20) -> str:
        """Returns a visual progress bar."""
        filled = int(width * (self.progress_percent / 100))
        empty = width - filled
        bar = "█" * filled + "░" * empty
        return f"[{bar}] {self.progress_percent:.1f}%"

    def get_status_text(self) -> str:
        """Returns a text description of current progress."""
        status = f"{VICTORY_REQUIREMENTS[self.victory_type].icon} "
        status += f"{self.victory_type.value}: "

        if self.is_complete:
            status += "COMPLETE ✓"
        else:
            status += f"{self.progress_percent:.1f}%"

        return status


class VictoryCondition:
    """Base class for checking victory conditions."""

    def __init__(self, victory_type: VictoryType):
        self.victory_type = victory_type
        self.requirement = VICTORY_REQUIREMENTS[victory_type]

    def check_victory(self, player: Dict[str, Any], game_state: Dict[str, Any]) -> bool:
        """
        Checks if the player has achieved this victory condition.

        Args:
            player: Player data dictionary
            game_state: Current game state dictionary

        Returns:
            True if victory condition is met
        """
        if self.victory_type == VictoryType.KNOWLEDGE:
            return self._check_knowledge_victory(player, game_state)
        elif self.victory_type == VictoryType.CULTURAL:
            return self._check_cultural_victory(player, game_state)
        elif self.victory_type == VictoryType.DOMINATION:
            return self._check_domination_victory(player, game_state)
        elif self.victory_type == VictoryType.WONDER:
            return self._check_wonder_victory(player, game_state)
        return False

    def get_progress(self, player: Dict[str, Any], game_state: Dict[str, Any]) -> VictoryProgress:
        """
        Calculates progress towards this victory condition.

        Args:
            player: Player data dictionary
            game_state: Current game state dictionary

        Returns:
            VictoryProgress object with current progress
        """
        if self.victory_type == VictoryType.KNOWLEDGE:
            return self._get_knowledge_progress(player, game_state)
        elif self.victory_type == VictoryType.CULTURAL:
            return self._get_cultural_progress(player, game_state)
        elif self.victory_type == VictoryType.DOMINATION:
            return self._get_domination_progress(player, game_state)
        elif self.victory_type == VictoryType.WONDER:
            return self._get_wonder_progress(player, game_state)

    def get_description(self) -> str:
        """Returns the victory condition description."""
        return self.requirement.get_full_description()

    # Knowledge Victory Methods
    def _check_knowledge_victory(self, player: Dict[str, Any], game_state: Dict[str, Any]) -> bool:
        """Check if Knowledge victory is achieved."""
        req = self.requirement.requirements

        # Check if player has researched all final era techs
        final_era = req['final_era']
        final_era_techs = game_state.get('tech_tree', {}).get(final_era, [])
        player_techs = set(player.get('researched_techs', []))

        all_final_techs = all(tech in player_techs for tech in final_era_techs)

        # Check if player has built the required wonder
        player_wonders = player.get('wonders', [])
        has_wonder = req['wonder'] in player_wonders

        return all_final_techs and has_wonder

    def _get_knowledge_progress(self, player: Dict[str, Any], game_state: Dict[str, Any]) -> VictoryProgress:
        """Calculate Knowledge victory progress."""
        req = self.requirement.requirements
        final_era = req['final_era']
        final_era_techs = game_state.get('tech_tree', {}).get(final_era, [])
        player_techs = set(player.get('researched_techs', []))

        # Calculate tech progress (70% of total)
        if final_era_techs:
            tech_count = sum(1 for tech in final_era_techs if tech in player_techs)
            tech_progress = (tech_count / len(final_era_techs)) * 70
        else:
            tech_progress = 0

        # Calculate wonder progress (30% of total)
        player_wonders = player.get('wonders', [])
        wonder_progress = 30 if req['wonder'] in player_wonders else 0

        total_progress = tech_progress + wonder_progress
        is_complete = total_progress >= 100

        return VictoryProgress(
            victory_type=self.victory_type,
            player_id=player.get('id', ''),
            player_name=player.get('name', 'Unknown'),
            progress_percent=total_progress,
            is_complete=is_complete,
            details={
                'final_era_techs': len([t for t in final_era_techs if t in player_techs]),
                'total_final_techs': len(final_era_techs),
                'has_wonder': req['wonder'] in player_wonders,
                'wonder_name': req['wonder']
            }
        )

    # Cultural Victory Methods
    def _check_cultural_victory(self, player: Dict[str, Any], game_state: Dict[str, Any]) -> bool:
        """Check if Cultural victory is achieved."""
        req = self.requirement.requirements

        # Check total culture points
        total_culture = player.get('total_culture', 0)
        culture_met = total_culture >= req['total_culture']

        # Check cultural wonders
        player_wonders = player.get('wonders', [])
        cultural_wonder_types = req['cultural_wonder_types']
        cultural_wonders = [w for w in player_wonders if w in cultural_wonder_types]
        wonders_met = len(cultural_wonders) >= req['cultural_wonders']

        return culture_met and wonders_met

    def _get_cultural_progress(self, player: Dict[str, Any], game_state: Dict[str, Any]) -> VictoryProgress:
        """Calculate Cultural victory progress."""
        req = self.requirement.requirements

        # Calculate culture progress (60% of total)
        total_culture = player.get('total_culture', 0)
        culture_progress = min((total_culture / req['total_culture']) * 60, 60)

        # Calculate wonder progress (40% of total)
        player_wonders = player.get('wonders', [])
        cultural_wonder_types = req['cultural_wonder_types']
        cultural_wonders = [w for w in player_wonders if w in cultural_wonder_types]
        wonder_progress = min((len(cultural_wonders) / req['cultural_wonders']) * 40, 40)

        total_progress = culture_progress + wonder_progress
        is_complete = total_progress >= 100

        return VictoryProgress(
            victory_type=self.victory_type,
            player_id=player.get('id', ''),
            player_name=player.get('name', 'Unknown'),
            progress_percent=total_progress,
            is_complete=is_complete,
            details={
                'total_culture': total_culture,
                'required_culture': req['total_culture'],
                'cultural_wonders': len(cultural_wonders),
                'required_wonders': req['cultural_wonders'],
                'wonder_names': cultural_wonders
            }
        )

    # Domination Victory Methods
    def _check_domination_victory(self, player: Dict[str, Any], game_state: Dict[str, Any]) -> bool:
        """Check if Domination victory is achieved."""
        req = self.requirement.requirements

        # Check territory control
        total_territory = game_state.get('total_territory', 100)
        player_territory = player.get('controlled_territory', 0)
        territory_percent = (player_territory / total_territory) * 100 if total_territory > 0 else 0
        territory_met = territory_percent >= req['territory_percent']

        # Check elimination (alternative condition)
        if req['elimination_mode']:
            all_players = game_state.get('players', [])
            active_rivals = [p for p in all_players
                           if p.get('id') != player.get('id') and not p.get('eliminated', False)]
            elimination_met = len(active_rivals) == 0
        else:
            elimination_met = False

        return territory_met or elimination_met

    def _get_domination_progress(self, player: Dict[str, Any], game_state: Dict[str, Any]) -> VictoryProgress:
        """Calculate Domination victory progress."""
        req = self.requirement.requirements

        # Calculate territory progress
        total_territory = game_state.get('total_territory', 100)
        player_territory = player.get('controlled_territory', 0)
        territory_percent = (player_territory / total_territory) * 100 if total_territory > 0 else 0
        territory_progress = min((territory_percent / req['territory_percent']) * 100, 100)

        # Calculate elimination progress
        all_players = game_state.get('players', [])
        total_rivals = len([p for p in all_players if p.get('id') != player.get('id')])
        eliminated_rivals = len([p for p in all_players
                                if p.get('id') != player.get('id') and p.get('eliminated', False)])

        if total_rivals > 0:
            elimination_progress = (eliminated_rivals / total_rivals) * 100
        else:
            elimination_progress = 100

        # Use the better of the two progress metrics
        total_progress = max(territory_progress, elimination_progress)
        is_complete = total_progress >= 100

        return VictoryProgress(
            victory_type=self.victory_type,
            player_id=player.get('id', ''),
            player_name=player.get('name', 'Unknown'),
            progress_percent=total_progress,
            is_complete=is_complete,
            details={
                'territory_percent': territory_percent,
                'required_territory_percent': req['territory_percent'],
                'controlled_territory': player_territory,
                'total_territory': total_territory,
                'eliminated_rivals': eliminated_rivals,
                'total_rivals': total_rivals
            }
        )

    # Wonder Victory Methods
    def _check_wonder_victory(self, player: Dict[str, Any], game_state: Dict[str, Any]) -> bool:
        """Check if Wonder victory is achieved."""
        req = self.requirement.requirements

        # Check wonder count
        player_wonders = player.get('wonders', [])
        wonder_count_met = len(player_wonders) >= req['wonder_count']

        # Check defense turns
        wonder_defense_turn = player.get('wonder_defense_start_turn', -1)
        current_turn = game_state.get('current_turn', 0)

        if wonder_defense_turn > 0:
            turns_defended = current_turn - wonder_defense_turn
            defense_met = turns_defended >= req['defense_turns']
        else:
            defense_met = False

        return wonder_count_met and defense_met

    def _get_wonder_progress(self, player: Dict[str, Any], game_state: Dict[str, Any]) -> VictoryProgress:
        """Calculate Wonder victory progress."""
        req = self.requirement.requirements

        # Calculate wonder count progress (50% of total)
        player_wonders = player.get('wonders', [])
        wonder_progress = min((len(player_wonders) / req['wonder_count']) * 50, 50)

        # Calculate defense progress (50% of total)
        wonder_defense_turn = player.get('wonder_defense_start_turn', -1)
        current_turn = game_state.get('current_turn', 0)

        if len(player_wonders) >= req['wonder_count']:
            # Start tracking defense if we have enough wonders
            if wonder_defense_turn < 0:
                # This would be set externally when condition is first met
                defense_progress = 0
                turns_remaining = req['defense_turns']
            else:
                turns_defended = current_turn - wonder_defense_turn
                defense_progress = min((turns_defended / req['defense_turns']) * 50, 50)
                turns_remaining = max(0, req['defense_turns'] - turns_defended)
        else:
            defense_progress = 0
            turns_remaining = req['defense_turns']

        total_progress = wonder_progress + defense_progress
        is_complete = total_progress >= 100

        return VictoryProgress(
            victory_type=self.victory_type,
            player_id=player.get('id', ''),
            player_name=player.get('name', 'Unknown'),
            progress_percent=total_progress,
            is_complete=is_complete,
            details={
                'wonder_count': len(player_wonders),
                'required_wonders': req['wonder_count'],
                'wonder_names': player_wonders,
                'turns_defended': max(0, current_turn - wonder_defense_turn) if wonder_defense_turn > 0 else 0,
                'turns_remaining': turns_remaining,
                'defense_active': wonder_defense_turn > 0
            }
        )


class VictoryManager:
    """Manages all victory conditions and tracks progress."""

    def __init__(self, enabled_victories: Optional[List[VictoryType]] = None):
        """
        Initialize the victory manager.

        Args:
            enabled_victories: List of enabled victory types. If None, all are enabled.
        """
        if enabled_victories is None:
            enabled_victories = list(VictoryType)

        self.enabled_victories = enabled_victories
        self.victory_conditions = {
            vtype: VictoryCondition(vtype) for vtype in enabled_victories
        }
        self.winner = None
        self.winning_type = None
        self.victory_turn = None

    def check_all_victories(self, game_state: Dict[str, Any]) -> Optional[Tuple[Dict[str, Any], VictoryType]]:
        """
        Checks all victory conditions for all players.

        Args:
            game_state: Current game state dictionary

        Returns:
            Tuple of (winning_player, victory_type) if a victory is achieved, None otherwise
        """
        players = game_state.get('players', [])

        for player in players:
            if player.get('eliminated', False):
                continue

            for vtype, condition in self.victory_conditions.items():
                if condition.check_victory(player, game_state):
                    self.winner = player
                    self.winning_type = vtype
                    self.victory_turn = game_state.get('current_turn', 0)
                    return (player, vtype)

        return None

    def get_all_progress(self, game_state: Dict[str, Any]) -> Dict[str, List[VictoryProgress]]:
        """
        Gets progress for all victory types for all players.

        Args:
            game_state: Current game state dictionary

        Returns:
            Dictionary mapping victory type to list of progress for each player
        """
        players = game_state.get('players', [])
        progress_by_type = {vtype: [] for vtype in self.enabled_victories}

        for vtype, condition in self.victory_conditions.items():
            for player in players:
                if not player.get('eliminated', False):
                    progress = condition.get_progress(player, game_state)
                    progress_by_type[vtype].append(progress)

            # Sort by progress percentage (descending)
            progress_by_type[vtype].sort(key=lambda p: p.progress_percent, reverse=True)

        return progress_by_type

    def get_player_progress(self, player: Dict[str, Any], game_state: Dict[str, Any]) -> Dict[VictoryType, VictoryProgress]:
        """
        Gets progress for all victory types for a specific player.

        Args:
            player: Player data dictionary
            game_state: Current game state dictionary

        Returns:
            Dictionary mapping victory type to progress
        """
        progress = {}
        for vtype, condition in self.victory_conditions.items():
            progress[vtype] = condition.get_progress(player, game_state)
        return progress

    def show_victory_screen(self, winner: Dict[str, Any], victory_type: VictoryType) -> str:
        """
        Generates a victory screen message.

        Args:
            winner: Winning player data
            victory_type: Type of victory achieved

        Returns:
            Formatted victory screen text
        """
        req = VICTORY_REQUIREMENTS[victory_type]
        lines = []

        lines.append("=" * 60)
        lines.append("")
        lines.append(f"{'VICTORY!':^60}")
        lines.append("")
        lines.append("=" * 60)
        lines.append("")
        lines.append(f"{req.icon} {victory_type.value} Victory {req.icon}")
        lines.append("")
        lines.append(f"Civilization: {winner.get('name', 'Unknown')}")
        lines.append(f"Leader: {winner.get('leader', 'Unknown')}")
        lines.append(f"Turn: {self.victory_turn}")
        lines.append("")
        lines.append("-" * 60)
        lines.append("")
        lines.append(req.description)
        lines.append("")

        # Add specific victory details
        if victory_type == VictoryType.KNOWLEDGE:
            lines.append("Through dedication to research and education,")
            lines.append("your civilization has achieved technological supremacy!")
            lines.append(f"The {req.requirements['wonder']} stands as a testament")
            lines.append("to your commitment to knowledge and learning.")

        elif victory_type == VictoryType.CULTURAL:
            lines.append("Your culture has spread across the known world!")
            lines.append("The wonders you have built inspire people everywhere,")
            lines.append("and your civilization's influence is unmatched.")

        elif victory_type == VictoryType.DOMINATION:
            lines.append("Through military might and strategic conquest,")
            lines.append("you have dominated the world!")
            lines.append("All rivals bow before your superior forces.")

        elif victory_type == VictoryType.WONDER:
            lines.append("The magnificent wonders you have built stand eternal!")
            lines.append("Despite all challenges, you have defended your legacy")
            lines.append("and proven the greatness of your civilization.")

        lines.append("")
        lines.append("=" * 60)
        lines.append("")
        lines.append("Congratulations on your victory!")
        lines.append("")
        lines.append("=" * 60)

        return "\n".join(lines)

    def get_victory_rankings(self, game_state: Dict[str, Any]) -> List[Tuple[str, float]]:
        """
        Gets overall victory rankings based on combined progress.

        Args:
            game_state: Current game state dictionary

        Returns:
            List of (player_name, average_progress) tuples sorted by progress
        """
        players = game_state.get('players', [])
        rankings = []

        for player in players:
            if player.get('eliminated', False):
                continue

            progress_sum = 0
            for condition in self.victory_conditions.values():
                progress = condition.get_progress(player, game_state)
                progress_sum += progress.progress_percent

            avg_progress = progress_sum / len(self.victory_conditions) if self.victory_conditions else 0
            rankings.append((player.get('name', 'Unknown'), avg_progress))

        rankings.sort(key=lambda x: x[1], reverse=True)
        return rankings

    def display_progress_summary(self, game_state: Dict[str, Any]) -> str:
        """
        Generates a formatted summary of all players' progress.

        Args:
            game_state: Current game state dictionary

        Returns:
            Formatted progress summary text
        """
        lines = []
        lines.append("=" * 60)
        lines.append(f"{'VICTORY PROGRESS SUMMARY':^60}")
        lines.append("=" * 60)
        lines.append("")

        all_progress = self.get_all_progress(game_state)

        for vtype in self.enabled_victories:
            req = VICTORY_REQUIREMENTS[vtype]
            lines.append(f"{req.icon} {vtype.value} Victory")
            lines.append("-" * 60)

            progress_list = all_progress[vtype]
            for progress in progress_list:
                lines.append(f"{progress.player_name:20} {progress.get_progress_bar()}")

                # Add specific details
                details = progress.details
                if vtype == VictoryType.KNOWLEDGE:
                    lines.append(f"{'':20} Techs: {details.get('final_era_techs', 0)}/{details.get('total_final_techs', 0)} | "
                               f"Wonder: {'✓' if details.get('has_wonder') else '✗'}")

                elif vtype == VictoryType.CULTURAL:
                    lines.append(f"{'':20} Culture: {details.get('total_culture', 0):,}/{details.get('required_culture', 0):,} | "
                               f"Wonders: {details.get('cultural_wonders', 0)}/{details.get('required_wonders', 0)}")

                elif vtype == VictoryType.DOMINATION:
                    lines.append(f"{'':20} Territory: {details.get('territory_percent', 0):.1f}% | "
                               f"Rivals eliminated: {details.get('eliminated_rivals', 0)}/{details.get('total_rivals', 0)}")

                elif vtype == VictoryType.WONDER:
                    lines.append(f"{'':20} Wonders: {details.get('wonder_count', 0)}/{details.get('required_wonders', 0)} | "
                               f"Defended: {details.get('turns_defended', 0)}/{details.get('turns_remaining', 0) + details.get('turns_defended', 0)} turns")

            lines.append("")

        lines.append("=" * 60)
        return "\n".join(lines)

    def enable_victory_type(self, victory_type: VictoryType):
        """Enable a specific victory type."""
        if victory_type not in self.enabled_victories:
            self.enabled_victories.append(victory_type)
            self.victory_conditions[victory_type] = VictoryCondition(victory_type)

    def disable_victory_type(self, victory_type: VictoryType):
        """Disable a specific victory type."""
        if victory_type in self.enabled_victories:
            self.enabled_victories.remove(victory_type)
            if victory_type in self.victory_conditions:
                del self.victory_conditions[victory_type]

    def is_victory_enabled(self, victory_type: VictoryType) -> bool:
        """Check if a victory type is enabled."""
        return victory_type in self.enabled_victories


# Utility functions for easy integration

def create_victory_manager(game_settings: Dict[str, Any]) -> VictoryManager:
    """
    Creates a VictoryManager based on game settings.

    Args:
        game_settings: Dictionary containing game configuration

    Returns:
        Configured VictoryManager instance
    """
    enabled_victories = []

    # Check which victories are enabled in settings
    for vtype in VictoryType:
        setting_key = f"enable_{vtype.value.lower()}_victory"
        if game_settings.get(setting_key, True):  # Default to enabled
            enabled_victories.append(vtype)

    return VictoryManager(enabled_victories if enabled_victories else None)


def get_victory_icon(victory_type: VictoryType) -> str:
    """Get the icon for a specific victory type."""
    return VICTORY_REQUIREMENTS[victory_type].icon


def get_victory_name(victory_type: VictoryType) -> str:
    """Get the name of a specific victory type."""
    return victory_type.value


def update_wonder_defense_tracking(player: Dict[str, Any], game_state: Dict[str, Any]):
    """
    Updates the wonder defense tracking for Wonder victory.
    Should be called each turn to track defense progress.

    Args:
        player: Player data dictionary (will be modified)
        game_state: Current game state dictionary
    """
    req = VICTORY_REQUIREMENTS[VictoryType.WONDER].requirements
    player_wonders = player.get('wonders', [])

    # Start tracking defense when player has enough wonders
    if len(player_wonders) >= req['wonder_count']:
        if 'wonder_defense_start_turn' not in player or player['wonder_defense_start_turn'] < 0:
            player['wonder_defense_start_turn'] = game_state.get('current_turn', 0)
    else:
        # Reset if wonders are lost
        player['wonder_defense_start_turn'] = -1


# Example usage and testing
if __name__ == "__main__":
    # Example game state
    game_state = {
        'current_turn': 150,
        'total_territory': 1000,
        'tech_tree': {
            'Information Age': ['AI', 'Quantum Computing', 'Robotics', 'Nanotechnology']
        },
        'players': [
            {
                'id': 'player1',
                'name': 'Tropical Empire',
                'leader': 'Queen Marina',
                'researched_techs': ['AI', 'Quantum Computing', 'Robotics', 'Nanotechnology'],
                'wonders': ['Grand Academy', 'Great Library', 'Museum'],
                'total_culture': 8500,
                'controlled_territory': 450,
                'eliminated': False,
                'wonder_defense_start_turn': 130
            },
            {
                'id': 'player2',
                'name': 'Desert Caliphate',
                'leader': 'Sultan Omar',
                'researched_techs': ['AI', 'Quantum Computing'],
                'wonders': ['Sacred Temple', 'Great Monument', 'Opera House', 'Great Library', 'Museum'],
                'total_culture': 12000,
                'controlled_territory': 350,
                'eliminated': False,
                'wonder_defense_start_turn': 140
            }
        ]
    }

    # Create victory manager with all victories enabled
    print("Creating Victory Manager...")
    manager = VictoryManager()

    print("\n" + "=" * 60)
    print("VICTORY TYPES ENABLED:")
    print("=" * 60)
    for vtype in manager.enabled_victories:
        print(manager.victory_conditions[vtype].get_description())
        print("")

    # Check for victories
    print("\nChecking for victories...")
    result = manager.check_all_victories(game_state)

    if result:
        winner, vtype = result
        print(manager.show_victory_screen(winner, vtype))
    else:
        print("No victories achieved yet.\n")

    # Display progress summary
    print(manager.display_progress_summary(game_state))

    # Display rankings
    print("\nOVERALL RANKINGS:")
    print("-" * 60)
    rankings = manager.get_victory_rankings(game_state)
    for i, (player_name, avg_progress) in enumerate(rankings, 1):
        print(f"{i}. {player_name:20} {avg_progress:5.1f}% average progress")
