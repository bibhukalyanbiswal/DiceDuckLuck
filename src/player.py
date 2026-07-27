class Player:
    """
    Represents a player in the game.
    Stores name, scores, round wins, and lifetime stats.
    """
    def __init__(self, name: str) -> None:
        """
        Initializes a player with a name.
        """
        if not name or not name.strip():
            raise ValueError("Player name cannot be empty.")
        self.name: str = name.strip()
        self.total_score: int = 0
        self.round_wins: int = 0
        self.games_played: int = 0
        self.games_won: int = 0

    def reset_round(self) -> None:
        """
        Reset for a new round/game.
        """
        self.total_score = 0
        self.round_wins = 0

    def reset_game(self) -> None:
        """
        Resets score and round wins.
        """
        self.reset_round()

    def add_score(self, points: int) -> None:
        """Adds score points to the player's total score."""
        self.total_score += points

    def add_round_win(self) -> None:
        """Increments the count of rounds won."""
        self.round_wins += 1

    def increment_games_played(self) -> None:
        """Increments the count of games played."""
        self.games_played += 1

    def increment_games_won(self) -> None:
        """Increments the count of games won."""
        self.games_won += 1

    def display_stats(self) -> None:
        """
        Display player statistics.
        """
        win_rate = (self.games_won / self.games_played * 100) if self.games_played > 0 else 0.0
        print(f"\n--- {self.name}'s Stats ---")
        print(f"Games Played: {self.games_played}")
        print(f"Games Won: {self.games_won}")
        print(f"Win Rate: {win_rate:.1f}%")

    def __str__(self) -> str:
        return f"{self.name} (Score: {self.total_score}, Wins: {self.round_wins})"

    def __repr__(self) -> str:
        return f"Player(name='{self.name}', total_score={self.total_score}, round_wins={self.round_wins})"
