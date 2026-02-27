"""
TropicRealms AI Integration Example
Demonstrates how to integrate the AI Opponents system into the main game loop
"""

from ai_opponents import AIManager, AIPersonality, DiplomaticEvent


def initialize_game_with_ai(num_opponents=3, difficulty="Normal", player_race="Human"):
    """
    Initialize a new game with AI opponents

    Args:
        num_opponents: Number of AI civilizations (1-5)
        difficulty: Difficulty level (Beginner, Easy, Normal, Hard, Expert)
        player_race: Player's chosen race

    Returns:
        AIManager instance
    """
    print(f"Initializing game with {num_opponents} AI opponents on {difficulty} difficulty...")

    # Create AI manager
    ai_manager = AIManager(
        num_opponents=num_opponents,
        difficulty=difficulty,
        player_race=player_race
    )

    print(f"\nAI Opponents:")
    for ai in ai_manager.get_all_ais():
        print(f"  - {ai.civ_name} ({ai.race}) - {ai.personality.value} personality")

    return ai_manager


def game_turn_with_ai(ai_manager, game_state, current_turn):
    """
    Process a single game turn including AI decisions

    Args:
        ai_manager: AIManager instance
        game_state: Current game state dictionary
        current_turn: Current turn number

    Returns:
        Dictionary of AI actions to execute
    """
    # Update game state with current turn
    game_state["current_turn"] = current_turn

    # Process all AI turns
    ai_actions = ai_manager.process_all_ai_turns(game_state)

    # Execute AI actions
    for civ_name, actions in ai_actions.items():
        for action in actions:
            execute_ai_action(action, game_state)

    return ai_actions


def execute_ai_action(action, game_state):
    """
    Execute a single AI action

    Args:
        action: Action dictionary from AI
        game_state: Current game state
    """
    action_type = action.get("action")

    if action_type == "build_district":
        # AI wants to build a district
        city = action["city"]
        district = action["district"]
        print(f"  {action.get('civ', 'AI')} building {district} in {city}")
        # Integrate with districts.py system
        # build_district(city, district, game_state)

    elif action_type == "produce_unit":
        # AI wants to produce a unit
        city = action["city"]
        unit = action["unit"]
        print(f"  {action.get('civ', 'AI')} producing {unit} in {city}")
        # Integrate with combat.py system
        # produce_unit(city, unit, game_state)

    elif action_type == "start_research":
        # AI starts researching a tech
        tech = action["tech"]
        civ = action["civ"]
        print(f"  {civ} researching {tech}")
        # Integrate with tech_tree.py system
        # start_research(civ, tech, game_state)

    elif action_type == "found_city":
        # AI founds a new city
        position = action["position"]
        unit_id = action["unit_id"]
        print(f"  AI founding city at {position}")
        # Integrate with city founding system
        # found_city(position, unit_id, game_state)

    elif action_type == "attack":
        # AI attacks an enemy unit
        unit_id = action["unit_id"]
        target = action["target"]
        print(f"  AI unit {unit_id} attacking {target}")
        # Integrate with combat.py system
        # perform_attack(unit_id, target, game_state)

    elif action_type == "move":
        # AI moves a unit
        unit_id = action["unit_id"]
        direction = action["direction"]
        # Move unit in specified direction
        # move_unit(unit_id, direction, game_state)

    elif action_type == "retreat":
        # AI retreats a wounded unit
        unit_id = action["unit_id"]
        direction = action["direction"]
        print(f"  AI unit {unit_id} retreating {direction}")
        # move_unit(unit_id, direction, game_state)

    elif action_type == "defend":
        # AI sets unit to defensive stance
        unit_id = action["unit_id"]
        # set_unit_stance(unit_id, "defend", game_state)
        pass


def handle_player_action_diplomacy(ai_manager, player_action, player_name="Player"):
    """
    Update AI relationships based on player actions

    Args:
        ai_manager: AIManager instance
        player_action: Action performed by player
        player_name: Player's civilization name
    """
    action_type = player_action.get("type")

    if action_type == "declare_war":
        target = player_action["target"]
        ai_manager.handle_diplomatic_event(
            DiplomaticEvent.DECLARED_WAR,
            player_name,
            target
        )
        print(f"\nPlayer declared war on {target}!")
        print(f"Relationship is now: {ai_manager.get_relationship_status(player_name, target)}")

    elif action_type == "capture_city":
        owner = player_action["owner"]
        ai_manager.handle_diplomatic_event(
            DiplomaticEvent.CAPTURED_CITY,
            player_name,
            owner
        )
        print(f"\nPlayer captured city from {owner}!")

    elif action_type == "kill_unit":
        owner = player_action["owner"]
        ai_manager.handle_diplomatic_event(
            DiplomaticEvent.KILLED_UNITS,
            player_name,
            owner,
            context={"units_killed": 1}
        )

    elif action_type == "establish_trade":
        partner = player_action["partner"]
        ai_manager.handle_diplomatic_event(
            DiplomaticEvent.TRADE_ESTABLISHED,
            player_name,
            partner
        )
        print(f"\nEstablished trade route with {partner}!")
        print(f"Relationship improved: {ai_manager.get_relationship_status(player_name, partner)}")


def check_ai_war_declarations(ai_manager, game_state):
    """
    Check if any AI wants to declare war this turn

    Args:
        ai_manager: AIManager instance
        game_state: Current game state

    Returns:
        List of war declarations (aggressor, target) tuples
    """
    declarations = []

    for ai in ai_manager.get_all_ais():
        # Check if AI wants to declare war on player
        if ai.evaluate_war_declaration("Player", game_state, ai_manager.diplomat, game_state["current_turn"]):
            declarations.append((ai.civ_name, "Player"))
            ai_manager.declare_war(ai.civ_name, "Player")
            print(f"\n[WAR] {ai.civ_name} has declared war on you!")

        # Check if AI wants to declare war on other AIs
        for other_ai in ai_manager.get_all_ais():
            if other_ai.civ_name != ai.civ_name:
                if ai.evaluate_war_declaration(other_ai.civ_name, game_state, ai_manager.diplomat, game_state["current_turn"]):
                    declarations.append((ai.civ_name, other_ai.civ_name))
                    ai_manager.declare_war(ai.civ_name, other_ai.civ_name)
                    print(f"\n[WAR] {ai.civ_name} declared war on {other_ai.civ_name}!")

    return declarations


def display_ai_status(ai_manager):
    """
    Display status of all AI opponents

    Args:
        ai_manager: AIManager instance
    """
    print("\n" + "=" * 70)
    print("AI OPPONENT STATUS")
    print("=" * 70)

    for ai in ai_manager.get_all_ais():
        report = ai_manager.get_ai_status_report(ai.civ_name)

        print(f"\n{report['civ_name']} ({report['race']})")
        print(f"  Personality: {report['personality']}")
        print(f"  Strategy: {report['current_strategy']}")
        print(f"  Cities: {report['num_cities']} | Units: {report['num_units']}")
        print(f"  Resources: Gold:{report['gold']} Science:{report['science']} Culture:{report['culture']}")
        print(f"  Research: {report['current_research'] or 'None'}")
        print(f"  Military Strength: {report['military_strength']}")

        # Show relationship with player
        rel_status = ai_manager.get_relationship_status(ai.civ_name, "Player")
        print(f"  Relationship with Player: {rel_status}")


def display_diplomatic_summary(ai_manager):
    """
    Display summary of all diplomatic relationships

    Args:
        ai_manager: AIManager instance
    """
    print("\n" + "=" * 70)
    print("DIPLOMATIC RELATIONSHIPS")
    print("=" * 70)

    all_civs = ["Player"] + [ai.civ_name for ai in ai_manager.get_all_ais()]

    # Create relationship matrix
    for i, civ_a in enumerate(all_civs):
        for civ_b in all_civs[i+1:]:
            status = ai_manager.get_relationship_status(civ_a, civ_b)
            rel = ai_manager.diplomat.get_relationship(civ_a, civ_b)

            war_indicator = " [WAR]" if rel.at_war else ""
            trade_indicator = " [TRADE]" if rel.trade_active else ""

            print(f"  {civ_a} <-> {civ_b}: {status} ({rel.relationship:+d}){war_indicator}{trade_indicator}")


# ============================================================================
# EXAMPLE GAME LOOP
# ============================================================================

def example_game_loop():
    """Example of a complete game loop with AI"""

    print("=" * 70)
    print("TROPICROEALMS - AI INTEGRATION EXAMPLE")
    print("=" * 70)

    # Initialize game
    ai_manager = initialize_game_with_ai(
        num_opponents=3,
        difficulty="Normal",
        player_race="Human"
    )

    # Simple game state
    game_state = {
        "current_turn": 1,
        "map": {
            "width": 80,
            "height": 60,
            "tiles": {}
        },
        "civilizations": {
            "Player": {
                "gold": 100,
                "science": 10,
                "culture": 5,
                "military_strength": 40
            }
        },
        "all_cities": [],
        "wars": []
    }

    # Simulate 5 turns
    for turn in range(1, 6):
        print(f"\n{'='*70}")
        print(f"TURN {turn}")
        print('='*70)

        # Update game state for this turn
        game_state["current_turn"] = turn

        # Process AI turns
        print("\nAI Actions:")
        ai_actions = game_turn_with_ai(ai_manager, game_state, turn)

        # Check for war declarations (only on turn 3 for demo)
        if turn == 3:
            print("\n--- Checking for war declarations ---")
            check_ai_war_declarations(ai_manager, game_state)

        # Simulate player action (declare war on turn 4)
        if turn == 4:
            print("\n--- Player Actions ---")
            player_action = {
                "type": "declare_war",
                "target": ai_manager.get_all_ais()[0].civ_name
            }
            handle_player_action_diplomacy(ai_manager, player_action)

    # Display final status
    display_ai_status(ai_manager)
    display_diplomatic_summary(ai_manager)

    print("\n" + "=" * 70)
    print("AI Integration Example Complete!")
    print("=" * 70)
    print("\nIntegrate these functions into your main game loop in island_game.py")
    print("to add intelligent AI opponents to TropicRealms!")


# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    example_game_loop()
