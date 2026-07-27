import sys
import random
import time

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

class Die:
    """Represents a single six-sided die."""
    def roll(self):
        return random.randint(1, 6)

class Player:
    """Represents a player in the game."""
    def __init__(self, name):
        self.name = name
        self.total_score = 0
        self.round_wins = 0
        self.games_played = 0
        self.games_won = 0

    def reset_round(self):
        """Reset for a new round/game."""
        self.total_score = 0
        self.round_wins = 0

    def display_stats(self):
        """Display player statistics."""
        win_rate = (self.games_won / self.games_played * 100) if self.games_played > 0 else 0
        print(f"\n--- {self.name}'s Stats ---")
        print(f"Games Played: {self.games_played}")
        print(f"Games Won: {self.games_won}")
        print(f"Win Rate: {win_rate:.1f}%")

class DuckGame:
    """Main game class managing Dice Duck Luck."""
    def __init__(self):
        self.player = None
        self.computer = Player("Lucky Duck")
        self.rounds_per_game = 5
        self.die = Die()

    def welcome(self):
        print("\n" + "="*50)
        print("🦆 WELCOME TO DICE DUCK LUCK 🦆")
        print("A fun duck-themed dice gambling challenge!")
        print("="*50)
        name = input("Enter your name, brave duck adventurer: ").strip()
        if not name:
            name = "Player Duck"
        self.player = Player(name)
        print(f"\nHello, {self.player.name}! Let's test your luck against Lucky Duck!\n")

    def roll_dice(self, num_dice=2):
        """Roll multiple dice and return the sum and individual rolls."""
        rolls = [self.die.roll() for _ in range(num_dice)]
        total = sum(rolls)
        return total, rolls

    def play_round(self, round_num):
        """Play a single round."""
        print(f"\n--- Round {round_num} ---")
        
        # Player's turn
        print(f"{self.player.name}'s turn!")
        input("Press Enter to roll your dice... 🦆")
        player_total, player_rolls = self.roll_dice()
        print(f"You rolled: {player_rolls} → Total: {player_total} 🦆")
        
        # Computer's turn
        print(f"\nLucky Duck's turn...")
        time.sleep(1)  # Dramatic pause
        comp_total, comp_rolls = self.roll_dice()
        print(f"Lucky Duck rolled: {comp_rolls} → Total: {comp_total} 🦆")
        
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

    def play_game(self):
        """Play a full game consisting of multiple rounds."""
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
            self.computer.games_won += 1
        else:
            print(f"\n🤝 The game ends in a tie!")
        
        self.player.games_played += 1
        self.computer.games_played += 1

    def display_final_scores(self):
        """Show final scores."""
        print("\n" + "="*50)
        print("FINAL GAME SCORES")
        print("="*50)
        print(f"{self.player.name}: {self.player.total_score} points ({self.player.round_wins} round wins)")
        print(f"Lucky Duck: {self.computer.total_score} points ({self.computer.round_wins} round wins)")

    def show_menu(self):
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
                self.player.display_stats()
            elif choice == "3":
                print("\nThanks for playing Dice Duck Luck! Quack you later! 🦆")
                break
            else:
                print("Invalid choice. Please try again.")

def main():
    """Entry point for the game."""
    random.seed()  # Ensure randomness
    game = DuckGame()
    game.welcome()
    game.show_menu()

if __name__ == "__main__":
    main()
