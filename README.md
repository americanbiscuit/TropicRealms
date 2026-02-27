# 🏝️ TropicRealms

**A Civilization Founding Game**

Inspired by Civilization 6, Cities Skylines, Age of Empires, and SimCity - with fantasy races and magic!

![Version](https://img.shields.io/badge/version-0.2.0-blue)
![Python](https://img.shields.io/badge/python-3.6%2B-brightgreen)
![License](https://img.shields.io/badge/license-MIT-green)

---

## 🎮 What is TropicRealms?

TropicRealms is a turn-based civilization building game where you:
- **Found cities** on procedurally generated islands
- **Choose your race** (Human, Elf, Orc, Dwarf, or Halfling)
- **Build districts** like Research Campuses, Economic Hubs, and Military Encampments
- **Research technologies** in both Science and Magic paths
- **Command armies** with rock-paper-scissors combat mechanics
- **Pursue victory** through Knowledge, Culture, Domination, or Wonders
- **Compete against AI** with distinct personalities and strategies

### Unique Features

✨ **Dual Science/Magic Progression** - Research both tech trees and unlock powerful Magitech!
🧝 **Fantasy Races** - Each race has unique bonuses, units, and buildings
🏛️ **Civ 6-Style Districts** - Strategic placement with adjacency bonuses
🏙️ **Cities Skylines Demand** - Dynamic RCI (Residential/Commercial/Industrial) feedback
⚔️ **Optional Combat** - Play peacefully or conquer the world
🎯 **Multiple Victory Paths** - Win your way!

---

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/americanbiscuit/TropicRealms.git
cd TropicRealms

# Install dependencies
pip install pygame

# Run the game
python tropicalms_integrated.py
```

### System Requirements

- **Python**: 3.6 or higher
- **pygame**: Latest version
- **OS**: Windows, macOS, or Linux
- **RAM**: 512 MB minimum
- **Display**: 1200x800 or higher recommended

---

## 🎯 Game Features

### 🗺️ Map Generation

- **5 Map Sizes**: Tiny (40x30) to Huge (120x90)
- **4 Map Types**:
  - **Archipelago**: Many small islands, naval focus
  - **Pangaea**: One massive continent
  - **Continents**: 2-3 large landmasses
  - **Islands & Lakes**: Mixed land and water

### 🧙 Fantasy Races

Each race has unique gameplay:

| Race | Strengths | Unique Unit | Unique Building |
|------|-----------|-------------|-----------------|
| **Humans** | Diplomacy, Trade | Crusader | Trade Guild |
| **Elves** | Science, Culture | Ranger | Ancient Library |
| **Orcs** | Military, Production | Berserker | War Forge |
| **Dwarves** | Production, Defense | Axe Thrower | Mine Network |
| **Halflings** | Food, Growth | Shireling Scout | Great Feast Hall |

### 🏛️ Districts (7 Types)

- **Research Campus** (+Science, benefits from mountains)
- **Commercial Hub** (+Gold, benefits from rivers)
- **Encampment** (+Defense, trains military)
- **Neighborhood** (+Housing capacity)
- **Industrial Zone** (+Production, boosts nearby cities)
- **Theater Square** (+Culture, houses Great Works)
- **Harbor** (+Gold +Food, enables naval units)

Each district has 3 buildings with tier progression!

### 🔬 Tech & Magic Trees

**Science Tree** (17 Technologies):
- Ancient Era: Agriculture, Mining, Writing, Bronze Working...
- Classical Era: Currency, Engineering, Mathematics...
- Medieval Era: Gunpowder, Education, Banking...

**Magic Tree** (9 Spells):
- Mystical Era: Basic Wizardry, Elemental Magic, Alchemy...
- Arcane Era: Advanced Spells, Summoning, Necromancy...
- **Convergence Era**: Magitech Fusion! 🔥⚡

**Magitech** unlocks reality-bending technologies:
- Golems (constructs immune to magic)
- Sky Ships (flying naval units)
- Reality Engines (terraform tiles!)
- Planar Titans (teleport anywhere)

### ⚔️ Combat System

**10 Unit Types**:
- Infantry: Warrior, Spearman, Swordsman
- Ranged: Archer, Crossbowman
- Cavalry: Horseman, Knight
- Siege: Catapult, Battering Ram
- Naval: Galley

**Rock-Paper-Scissors Mechanics**:
- Infantry > Ranged
- Ranged > Cavalry
- Cavalry > Infantry

**Terrain Bonuses**, **Flanking**, and **Experience System** (Recruit → Elite)

### 🎯 Victory Conditions

- **Knowledge Victory**: Research all techs + build Grand Academy
- **Cultural Victory**: Generate 10,000 culture + build 3 wonders
- **Domination Victory**: Control 60% of map OR eliminate all rivals
- **Wonder Victory**: Build 5 great wonders + defend for 20 turns

### 🤖 AI Opponents

**4 AI Personalities**:
- **Aggressive**: Military powerhouse, early aggression (Orcs)
- **Scientific**: Research focused, peaceful builder (Elves)
- **Economic**: Trade and wonders, diplomatic (Dwarves)
- **Balanced**: Adaptable strategy (Humans)

### ⚙️ Difficulty Levels

| Difficulty | Combat | Barbarians | AI Bonuses | Description |
|-----------|--------|------------|------------|-------------|
| **Safe Mode** | ❌ | ❌ | None | Pure building, no threats |
| **Passive** | ❌ | ❌ | None | Peaceful coexistence |
| **Beginner** | ✅ | ❌ | -10% | Combat rare, AI handicapped |
| **Easy** | ✅ | ✅ (30%) | None | Light challenge |
| **Normal** | ✅ | ✅ (100%) | None | Balanced experience |
| **Hard** | ✅ | ✅ (150%) | +20% | Aggressive AI |
| **Expert** | ✅ | ✅ (200%) | +40% | Brutal challenge |

---

## 📚 Documentation

- **[Districts Guide](DISTRICTS_README.md)** - Complete district system documentation
- **[Magic System](MAGIC_SYSTEM_README.md)** - Magic and Magitech guide
- **[AI Guide](AI_OPPONENTS_GUIDE.md)** - AI personalities and difficulty

---

## 🎮 Controls

### Main Game
- **Mouse**: Select units, click tiles, interact with UI
- **WASD / Arrow Keys**: Move selected unit
- **Q/E/Z/C**: Diagonal movement
- **1/2/3**: Build improvements (Farm/Orchard/Housing)
- **4-0**: Build districts (hotkeys)
- **F**: Found new city
- **B**: Build dock
- **Space**: End turn

### District Hotkeys
- **4**: Research Campus
- **5**: Commercial Hub
- **6**: Encampment
- **7**: Neighborhood
- **8**: Industrial Zone
- **9**: Theater Square
- **0**: Harbor

---

## 🏗️ Project Structure

```
TropicRealms/
├── tropicalms_integrated.py    # Main integrated game
├── island_game.py               # Original prototype
├── game_config.py               # Game settings and difficulty
├── menu.py                      # Main menu and game setup
├── races.py                     # Fantasy race system
├── districts.py                 # District system (Civ 6 style)
├── tech_tree.py                 # Technology and Civics trees
├── magic_system.py              # Magic and Magitech
├── combat.py                    # Units, combat, barbarians
├── victory.py                   # Victory conditions
├── city_services.py             # RCI demand & services
├── ai_opponents.py              # AI civilizations
├── test_districts.py            # Unit tests
└── README.md                    # This file!
```

---

## 🧪 Testing

Run the district system tests:
```bash
python test_districts.py
```

**91/91 tests passing!** ✅

---

## 🛠️ Development

### Branching Strategy

- **`main`**: Stable releases only
- **`staging`**: Testing before production
- **`dev`**: Active development

### Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 🗺️ Roadmap

### ✅ Completed (v0.2.0)
- [x] Districts system with 7 types
- [x] Dual Science/Magic progression
- [x] Fantasy races with unique bonuses
- [x] Combat with 10 unit types
- [x] 4 victory conditions
- [x] AI opponents with personalities
- [x] RCI demand system
- [x] Service buildings
- [x] Barbarian camps
- [x] Game setup menu with customization

### 🚧 In Progress (v0.3.0)
- [ ] Complete main game integration
- [ ] Polish UI and visual effects
- [ ] Add sound effects and music
- [ ] Tutorial system
- [ ] Save/Load system

### 🔮 Planned (v0.4.0+)
- [ ] Diplomacy screen (trade, alliances, wars)
- [ ] Great People system
- [ ] Wonders (unique buildings)
- [ ] Policy cards system
- [ ] Religion system
- [ ] Multiplayer (hot-seat)
- [ ] Map editor
- [ ] Mod support

---

## 📝 License

This project is licensed under the MIT License - see LICENSE file for details.

---

## 🙏 Acknowledgments

- **Civilization VI** - Districts, tech trees, and victory conditions
- **Cities: Skylines** - RCI demand and service coverage systems
- **Age of Empires** - Combat mechanics and resource gathering
- **SimCity** - City management and sandbox appeal
- **Skyrim/D&D/LOTR** - Fantasy races and magic inspiration

---

## 👨‍💻 Credits

**Lead Developer**: Tanner Hughes (@americanbiscuit)

**AI Assistant**: Claude Sonnet 4.5 (Anthropic)

---

## 📞 Contact & Support

- **GitHub Issues**: [Report bugs or request features](https://github.com/americanbiscuit/TropicRealms/issues)
- **Discussions**: [Share ideas and get help](https://github.com/americanbiscuit/TropicRealms/discussions)

---

**Enjoy building your tropical empire!** 🏝️👑
