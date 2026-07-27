import sys
import time
from typing import Tuple, List, Optional

from dice_lib import CustomFaceDie, Die
from src.player import Player

# Reconfigure stdout/stderr to use UTF-8 if they support it, preventing UnicodeEncodeError on Windows terminals
if hasattr(sys.stdout, 'reconfigure'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
if hasattr(sys.stderr, 'reconfigure'):
    try:
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

class DuckGame:
    """
    Main game class managing Dice Duck Luck.
    Handles the game flow, player vs computer.
    """
    def __init__(self) -> None:
        self.player: Optional[Player] = None
        self.computer: Player = Player("Lucky Duck")
        self.rounds_per_game: int = 5
        self.die: Die = Die()
        self.roll_flavor_die: CustomFaceDie = CustomFaceDie(
            ["quack", "waddle", "splash", "flutter", "peck", "glide"]
        )

    def welcome(self) -> None:
        print("\n" + "="*50)
        print("🦆 WELCOME TO DICE DUCK LUCK 🦆")
        print("A fun duck-themed dice gambling challenge!")
        print("="*50)
        name = input("Enter your name, brave duck adventurer: ").strip()
        if not name:
            name = "Player Duck"
        self.player = Player(name)
        print(f"\nHello, {self.player.name}! Let's test your luck against Lucky Duck!\n")

    def roll_dice(self, num_dice: int = 2) -> Tuple[int, List[int]]:
        """Roll multiple dice and return the sum and individual rolls."""
        rolls = [self.die.roll() for _ in range(num_dice)]
        total = sum(rolls)
        return total, rolls

    def describe_roll(self, roll_value: int) -> str:
        """Return a duck-themed description for a roll value."""
        self.roll_flavor_die.roll()
        flavor = self.roll_flavor_die.current_face
        return f"{roll_value} ({flavor})"

    def play_round(self, round_num: int) -> None:
        """Play a single round."""
        if not self.player:
            raise ValueError("Player is not initialized. Call welcome() first.")
            
        print(f"\n--- Round {round_num} ---")
        
        # Player's turn
        print(f"{self.player.name}'s turn!")
        input("Press Enter to roll your dice... 🦆")
        player_total, player_rolls = self.roll_dice()
        rendered_player_rolls = [self.describe_roll(roll) for roll in player_rolls]
        print(f"You rolled: {rendered_player_rolls} → Total: {player_total} 🦆")
        
        # Computer's turn
        print(f"\nLucky Duck's turn...")
        time.sleep(1)  # Dramatic pause
        comp_total, comp_rolls = self.roll_dice()
        rendered_comp_rolls = [self.describe_roll(roll) for roll in comp_rolls]
        print(f"Lucky Duck rolled: {rendered_comp_rolls} → Total: {comp_total} 🦆")
        
        # Determine winner
        if player_total > comp_total:
            print("🎉 You win this round! Great luck!")
            self.player.round_wins += 1
            self.player.total_score += player_total
        elif comp_total > player_total:
            print("😔 Lucky Duck wins this round!")
            self.computer.round_wins += 1
            self.computer.total_score += comp_total
        else:
            print("🤝 It's a tie! Both get points.")
            self.player.total_score += player_total
            self.computer.total_score += comp_total
        
        print(f"Round Score - You: {player_total} | Duck: {comp_total}")

    def play_game(self) -> None:
        """Play a full game consisting of multiple rounds."""
        if not self.player:
            raise ValueError("Player is not initialized. Call welcome() first.")

        self.player.reset_round()
        self.computer.reset_round()
        
        print(f"\nStarting a new game! Best of {self.rounds_per_game} rounds.\n")
        
        for round_num in range(1, self.rounds_per_game + 1):
            self.play_round(round_num)
        
        # Determine game winner
        if self.player.round_wins > self.computer.round_wins:
            print(f"\n🎊 {self.player.name} WINS THE GAME! 🎊")
            self.player.games_won += 1
        elif self.computer.round_wins > self.player.round_wins:
            print(f"\n😢 Lucky Duck wins the game! Better luck next time.")
            self.computer.games_won += 1 # Update computer wins as well
        else:
            print(f"\n🤝 The game ends in a tie!")
        
        self.player.games_played += 1
        self.computer.games_played += 1

    def display_final_scores(self) -> None:
        """Show final scores."""
        if not self.player:
            return
            
        print("\n" + "="*50)
        print("FINAL GAME SCORES")
        print("="*50)
        print(f"{self.player.name}: {self.player.total_score} points ({self.player.round_wins} round wins)")
        print(f"Lucky Duck: {self.computer.total_score} points ({self.computer.round_wins} round wins)")

    def show_menu(self) -> None:
        """Main menu for replay and stats."""
        while True:
            print("\n" + "-"*40)
            print("What would you like to do?")
            print("1. Play a new game")
            print("2. View your statistics")
            print("3. Quit")
            choice = input("Enter your choice (1-3): ").strip()
            
            if choice == "1":
                self.play_game()
                self.display_final_scores()
            elif choice == "2":
                if self.player:
                    self.player.display_stats()
                else:
                    print("No player stats available yet.")
            elif choice == "3":
                print("\nThanks for playing Dice Duck Luck! Quack you later! 🦆")
                break
            else:
                print("Invalid choice. Please try again.")
