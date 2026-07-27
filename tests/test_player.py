import unittest
from unittest.mock import patch, MagicMock
from src.player import Player

class TestPlayer(unittest.TestCase):
    def test_initialization(self) -> None:
        player = Player("Alice")
        self.assertEqual(player.name, "Alice")
        self.assertEqual(player.total_score, 0)
        self.assertEqual(player.round_wins, 0)
        self.assertEqual(player.games_played, 0)
        self.assertEqual(player.games_won, 0)

    def test_invalid_name(self) -> None:
        with self.assertRaises(ValueError):
            Player("")
        with self.assertRaises(ValueError):
            Player("   ")

    def test_score_updates(self) -> None:
        player = Player("Bob")
        player.add_score(15)
        self.assertEqual(player.total_score, 15)

        player.add_score(10)
        self.assertEqual(player.total_score, 25)

    def test_round_wins_updates(self) -> None:
        player = Player("Charlie")
        player.add_round_win()
        self.assertEqual(player.round_wins, 1)

    def test_games_won_updates(self) -> None:
        player = Player("Diana")
        player.increment_games_won()
        self.assertEqual(player.games_won, 1)

    def test_reset_round(self) -> None:
        player = Player("David")
        player.add_score(50)
        player.add_round_win()
        
        player.reset_round()
        self.assertEqual(player.total_score, 0)
        self.assertEqual(player.round_wins, 0)

    def test_reset_game(self) -> None:
        player = Player("Eve")
        player.add_score(30)
        player.add_round_win()
        player.increment_games_played()
        player.increment_games_won()
        
        player.reset_game()
        self.assertEqual(player.total_score, 0)
        self.assertEqual(player.round_wins, 0)
        self.assertEqual(player.games_played, 1)
        self.assertEqual(player.games_won, 1)

    @patch('builtins.print')
    def test_display_stats(self, mock_print: MagicMock) -> None:
        player = Player("Frank")
        player.increment_games_played()
        player.increment_games_won()
        
        player.display_stats()
        
        mock_print.assert_any_call("\n--- Frank's Stats ---")
        mock_print.assert_any_call("Games Played: 1")
        mock_print.assert_any_call("Games Won: 1")
        mock_print.assert_any_call("Win Rate: 100.0%")

if __name__ == "__main__":
    unittest.main()
