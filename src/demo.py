from src.die import Die
from src.custom_dice import CustomFaceDie, WeightedDie
from src.player import Player

def main() -> None:
    print("=== Standard Die (d6) ===")
    d6 = Die(sides=6)
    print(f"Created: {d6}")
    print("Rolling 5 times:")
    for i in range(1, 6):
        print(f"  Roll {i}: {d6.roll()}")
    print(f"Final state: {repr(d6)}")
    print()

    print("=== Custom Face Die (Rock, Paper, Scissors) ===")
    rps_die = CustomFaceDie(faces=["Rock", "Paper", "Scissors"])
    print(f"Created: {rps_die}")
    print("Rolling 5 times:")
    for i in range(1, 6):
        rps_die.roll()
        print(f"  Roll {i}: {rps_die.current_face} (Value: {rps_die.current_value})")
    print(f"Final state: {repr(rps_die)}")
    print()

    print("=== Weighted Die (d6 with biased 6) ===")
    # Heavily weight the 6 (index 5)
    biased_weights = [1.0, 1.0, 1.0, 1.0, 1.0, 10.0]
    rigged_d6 = WeightedDie(sides=6, weights=biased_weights)
    print(f"Created: {rigged_d6}")
    print("Rolling 10 times:")
    for i in range(1, 11):
        print(f"  Roll {i}: {rigged_d6.roll()}")
    print(f"Final state: {repr(rigged_d6)}")
    print()

    print("=== Player Class Demonstration ===")
    player = Player("Lucky Duck")
    print(f"Created: {repr(player)}")
    
    print("\n-- Accumulating score and wins --")
    player.add_score(24)
    player.add_round_win()
    player.increment_games_played()
    player.display_stats()
    
    print("\n-- Resetting Round (preserves lifetime stats and round wins) --")
    player.reset_round()
    player.display_stats()

    print("\n-- Accumulating more score and wins in next round --")
    player.add_score(42)
    player.add_round_win()
    player.display_stats()

if __name__ == "__main__":
    main()

