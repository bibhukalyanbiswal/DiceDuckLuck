# DiceDuckLuck - Dice Game in Python

A clean, object-oriented dice rolling game in Python. Designed to be simple, robust, and highly extensible.

## Screenshots

| Game Lobby | Player Setup |
|---|---|
| ![Lobby](assets/lobby.png) | ![Player Setup](assets/setup.png) |

| Gameplay | Events & Popups |
|---|---|
| ![Gameplay](assets/gameplay.png) | ![Lucky Star Event](assets/event.png) |

## Structure


- **[die.py](file:///c:/Users/asus/Documents/DiceDuckLuck/src/die.py)**: The base `Die` class that handles the core initialization, property definitions, and uniform random rolling logic.
- **[custom_dice.py](file:///c:/Users/asus/Documents/DiceDuckLuck/src/custom_dice.py)**: Demonstrates extensibility by implementing:
  - `CustomFaceDie`: Maps rolls to custom face labels (e.g., colors, symbols, text).
  - `WeightedDie`: Uses customized weights to bias the rolling outcome of each face.
- **[player.py](file:///c:/Users/asus/Documents/DiceDuckLuck/src/player.py)**: The `Player` data model storing profile details, round progress, and cumulative lifetime stats.
- **[duck_game.py](file:///c:/Users/asus/Documents/DiceDuckLuck/src/duck_game.py)**: The core game engine coordinating rounds, turns, roll checks, duck-themed events, and the user interface.
- **[main.py](file:///c:/Users/asus/Documents/DiceDuckLuck/main.py)**: The application entry point which starts the interactive game menu.

## Running the Game

To play the interactive console game:
```bash
py main.py
```

## Running the Demo

To run the OOP demonstration showcasing classes and extension capabilities:
```bash
py -m src.demo
```

## Running the Tests

To run the full unit test suite:
```bash
py -m unittest discover -s tests -p "test_*.py"
```

