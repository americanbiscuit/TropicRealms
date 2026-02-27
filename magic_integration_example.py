"""
Example Integration of Magic System with Tech Tree
Demonstrates how Science and Magic progress in parallel and converge into Magitech
"""

from tech_tree import TechnologyManager, ResearchSystem
from magic_system import (
    UnifiedMagicSystem,
    calculate_mana_generation,
    MAGIC_TREE,
    MAGITECH_TREE,
    SPELLS
)


def print_separator():
    print("\n" + "=" * 80 + "\n")


def main():
    print("TropicRealms: Dual Science/Magic Progression Demo")
    print_separator()

    # Initialize both systems
    research_system = ResearchSystem()
    magic_system = UnifiedMagicSystem()

    # Start initial research
    research_system.tech_manager.start_research("Agriculture")
    research_system.civics_manager.start_research("Code of Laws")
    magic_system.magic_manager.start_research("Basic Wizardry")

    # Initialize game state
    game_state = {
        "cities_founded": 1,
        "cities_near_river": 1,
        "mages_trained": 0,
        "battles_won": 0,
        "ley_lines_discovered": 1,
        "wizard_towers_built": 0
    }

    research_system.update_game_state(game_state)
    magic_system.update_game_state(game_state)

    print("INITIAL STATE")
    print("-" * 80)
    print("Science Research: Agriculture")
    print("Civic Research: Code of Laws")
    print("Magic Research: Basic Wizardry")
    print_separator()

    # Simulate 20 turns of dual progression
    print("TURN-BY-TURN PROGRESSION")
    print("-" * 80)

    # Track buildings for mana generation
    magic_buildings = []
    magic_districts = []
    ley_line_tiles = 1  # Discovered one ley line

    for turn in range(1, 21):
        # Calculate yields
        science_per_turn = 10 + (turn * 0.5)  # Gradually increasing
        culture_per_turn = 8 + (turn * 0.3)

        # Calculate mana based on buildings
        mana_per_turn = calculate_mana_generation(
            magic_buildings,
            magic_districts,
            ley_line_tiles,
            race_bonus=1.0  # Normal race, Elves would be 1.2
        )

        # Base mana even without buildings
        mana_per_turn = max(mana_per_turn, 5 + (turn * 0.4))

        # Process both systems
        science_results = research_system.process_turn(science_per_turn, culture_per_turn)
        magic_results = magic_system.process_turn(mana_per_turn, research_system.tech_manager)

        # Print turn summary
        print(f"Turn {turn}:")
        print(f"  Yields: {science_per_turn:.1f} science, {culture_per_turn:.1f} culture, {mana_per_turn:.1f} mana")

        # Tech completions
        if science_results["tech_completed"]:
            print(f"  >>> SCIENCE COMPLETED: {science_results['tech_completed']}")

            # Start next tech
            available = research_system.tech_manager.get_available_techs()
            if available:
                research_system.tech_manager.start_research(available[0])
                print(f"      Started: {available[0]}")

        if science_results["civic_completed"]:
            print(f"  >>> CIVIC COMPLETED: {science_results['civic_completed']}")

            # Start next civic
            available = research_system.civics_manager.get_available_civics()
            if available:
                research_system.civics_manager.start_research(available[0])
                print(f"      Started: {available[0]}")

        if magic_results["magic_completed"]:
            print(f"  >>> MAGIC COMPLETED: {magic_results['magic_completed']}")

            # Add building if we just unlocked Wizard Tower
            if magic_results["magic_completed"] == "Basic Wizardry":
                magic_buildings.append("Wizard Tower")
                magic_districts.append("Magic District")
                game_state["wizard_towers_built"] = 1
                print(f"      Built: Wizard Tower (now generating +3 mana/turn)")

            # Start next magic tech
            available = magic_system.magic_manager.get_available_magic_techs()
            if available:
                magic_system.magic_manager.start_research(available[0])
                print(f"      Started: {available[0]}")

        # Inspirations/Eurekas
        if science_results["eurekas_triggered"]:
            print(f"  EUREKA! {', '.join(science_results['eurekas_triggered'])}")

        if magic_results["inspirations_triggered"]:
            print(f"  INSPIRATION! {', '.join(magic_results['inspirations_triggered'])}")

    print_separator()

    # Show final status
    print("FINAL STATUS AFTER 20 TURNS")
    print("-" * 80)

    tech_status = research_system.get_research_status()
    magic_status = magic_system.get_status(research_system.tech_manager)

    print("\nSCIENCE TREE:")
    print(f"  Researched Technologies: {len(tech_status['researched_techs'])}")
    for tech in sorted(tech_status['researched_techs']):
        print(f"    - {tech}")

    print("\nCIVICS TREE:")
    print(f"  Researched Civics: {len(tech_status['researched_civics'])}")
    for civic in sorted(tech_status['researched_civics']):
        print(f"    - {civic}")

    print("\nMAGIC TREE:")
    print(f"  Researched Magic: {len(magic_status['researched_magic'])}")
    for magic in sorted(magic_status['researched_magic']):
        print(f"    - {magic}")

    print(f"\n  Total Mana: {magic_status['total_mana']:.0f}")
    print(f"  Mana per Turn: {mana_per_turn:.1f}")
    print(f"  Spells Cast: {magic_status['spells_cast']}")

    print("\nUNLOCKED SPELLS:")
    for spell in magic_status['unlocked_spells']:
        spell_data = SPELLS[spell]
        print(f"  - {spell}: {spell_data['description']} (Cost: {spell_data['mana_cost']} mana)")

    print_separator()

    # Check for Magitech readiness
    print("MAGITECH CONVERGENCE CHECK")
    print("-" * 80)

    for magitech_name, magitech in MAGITECH_TREE.items():
        can_research, reason = magic_system.magitech_manager.can_research(
            magitech_name,
            research_system.tech_manager,
            magic_system.magic_manager
        )

        status_icon = "[READY]" if can_research else "[LOCKED]"
        print(f"\n{status_icon} {magitech_name}")
        print(f"  Status: {reason if not can_research else 'READY TO RESEARCH!'}")
        print(f"  Requires Science: {', '.join(magitech.requires_science)}")
        print(f"  Requires Magic: {', '.join(magitech.requires_magic)}")
        print(f"  Cost: {magitech.cost_science} science + {magitech.cost_mana} mana")

        if can_research:
            print(f"  >>> THIS IS AMAZING! You can now research {magitech_name}!")
            print(f"      Unlocks: {magitech.unlocks}")

    print_separator()

    # Demonstrate spell casting
    print("SPELL CASTING DEMONSTRATION")
    print("-" * 80)

    unlocked_spells = magic_status['unlocked_spells']
    print(f"Available spells: {', '.join(unlocked_spells)}")
    print(f"Current mana: {magic_system.magic_manager.total_mana:.0f}")

    if "Magic Missile" in unlocked_spells:
        print("\nCasting Magic Missile at enemy unit...")
        success, msg, effect = magic_system.magic_manager.cast_spell("Magic Missile", target=(10, 15))
        print(f"  {msg}")
        if success:
            print(f"  Damage: {effect['effect']['damage']}")
            print(f"  Remaining mana: {magic_system.magic_manager.total_mana:.0f}")

    if "Light" in unlocked_spells:
        print("\nCasting Light to reveal fog of war...")
        success, msg, effect = magic_system.magic_manager.cast_spell("Light", target=(5, 5))
        print(f"  {msg}")
        if success:
            print(f"  Reveals {effect['effect']['reveal']} tiles around target")
            print(f"  Remaining mana: {magic_system.magic_manager.total_mana:.0f}")

    # Try to cast spell we don't have
    print("\nTrying to cast Fireball (not yet unlocked)...")
    success, msg, effect = magic_system.magic_manager.cast_spell("Fireball")
    print(f"  {msg}")

    print_separator()

    # Show mana generation breakdown
    print("MANA GENERATION BREAKDOWN")
    print("-" * 80)
    print(f"Magic Districts: {len(magic_districts)} × 2 mana = {len(magic_districts) * 2}")
    print("Magic Buildings:")
    for building in magic_buildings:
        print(f"  - {building}: +3 mana")
    print(f"Ley Line Tiles (improved): {ley_line_tiles} × 5 mana = {ley_line_tiles * 5}")
    print(f"TOTAL: {calculate_mana_generation(magic_buildings, magic_districts, ley_line_tiles):.1f} mana/turn")

    print_separator()

    # Show what's possible with continued research
    print("FUTURE POSSIBILITIES")
    print("-" * 80)
    print("\nWith continued research, you can unlock:")
    print("\nPOWERFUL MAGIC UNITS:")
    print("  - Archmage: Master of all magic schools")
    print("  - Lich: Undead sorcerer who raises fallen enemies")
    print("  - Fire/Water/Earth Elementals: Temporary but devastating")

    print("\nMAGITECH WONDERS:")
    print("  - Golem: Magically animated construct (immune to magic)")
    print("  - Sky Ship: Flying vessel powered by arcane energy")
    print("  - Planar Titan: Godlike being from another dimension")

    print("\nREALITY-BENDING SPELLS:")
    print("  - Terraform: Change terrain types")
    print("  - Create Resource: Conjure valuable resources")
    print("  - Time Stop: Take an extra turn")
    print("  - Meteor Swarm: Devastating area damage")

    print("\nULTIMATE CONVERGENCE:")
    print("  - Arcane Nexus (Wonder): Combines ALL magic and science yields")
    print("  - Reality Engine: Manipulate fundamental forces")
    print("  - Planar Gateway: Instant teleportation network")

    print_separator()


if __name__ == "__main__":
    main()
