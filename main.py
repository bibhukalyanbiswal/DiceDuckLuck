import random
from src.duck_game import DuckGame

def main() -> None:
    random.seed()
    # Initialize the game with standard settings
    game = DuckGame()
    try:
        game.welcome()
        game.show_menu()
    except (KeyboardInterrupt, SystemExit):
        print("\n\n👋 Goodbye! Thanks for visiting the duck pond.")

if __name__ == "__main__":
    main()
