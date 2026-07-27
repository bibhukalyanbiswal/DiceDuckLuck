import unittest
from unittest.mock import patch, MagicMock
from src.duck_game import DuckGame
from src.player import Player

class TestDuckGame(unittest.TestCase):
    def setUp(self) -> None:
        self.game = DuckGame()

    @patch('builtins.input', side_effect=["Lucky", "3"])
    @patch('builtins.print')
    def test_welcome_and_menu_exit(self, mock_print: MagicMock, mock_input: MagicMock) -> None:
        # Run welcome then menu option 3 (Quit)
        self.game.welcome()
        self.game.show_menu()
        self.assertIsNotNone(self.game.player)
        self.assertEqual(self.game.player.name, "Lucky")
        
        # Verify it prompted for input
        mock_input.assert_any_call("Enter your name, brave duck adventurer: ")
        mock_input.assert_any_call("Enter your choice (1-3): ")

    def test_roll_dice(self) -> None:
        for _ in range(100):
            total, rolls = self.game.roll_dice()
            self.assertEqual(len(rolls), 2)
            self.assertEqual(sum(rolls), total)
            self.assertTrue(all(1 <= r <= 6 for r in rolls))

    @patch('builtins.input', return_value="")
    @patch('time.sleep', return_value=None)
    @patch('builtins.print')
    def test_play_round_player_wins(self, mock_print: MagicMock, mock_sleep: MagicMock, mock_input: MagicMock) -> None:
        self.game.player = Player("Alice")
        
        # Mock roll_dice to force player winning
        # Player rolls: total 10
        # Computer rolls: total 5
        self.game.roll_dice = MagicMock(side_effect=[(10, [5, 5]), (5, [2, 3])])
        
        self.game.play_round(1)
        self.assertEqual(self.game.player.total_score, 10)
        self.assertEqual(self.game.computer.total_score, 0)
        self.assertEqual(self.game.player.round_wins, 1)
        self.assertEqual(self.game.computer.round_wins, 0)

    @patch('builtins.input', return_value="")
    @patch('time.sleep', return_value=None)
    @patch('builtins.print')
    def test_play_game(self, mock_print: MagicMock, mock_sleep: MagicMock, mock_input: MagicMock) -> None:
        self.game.player = Player("Bob")
        
        # Mock play_round directly
        self.game.play_round = MagicMock()
        
        def mock_play_round(round_idx: int) -> None:
            if round_idx == 1:
                self.game.player.round_wins += 1
            elif round_idx == 2:
                self.game.player.round_wins += 1
            elif round_idx == 3:
                self.game.computer.round_wins += 1
            elif round_idx == 4:
                self.game.player.round_wins += 1
            elif round_idx == 5:
                self.game.computer.round_wins += 1

        self.game.play_round.side_effect = mock_play_round
        
        self.game.play_game()
        
        self.assertEqual(self.game.player.round_wins, 3)
        self.assertEqual(self.game.computer.round_wins, 2)
        self.assertEqual(self.game.player.games_played, 1)
        self.assertEqual(self.game.computer.games_played, 1)
        self.assertEqual(self.game.player.games_won, 1)
        self.assertEqual(self.game.computer.games_won, 0)

    @patch('builtins.input', side_effect=["2", "3"])
    @patch('builtins.print')
    def test_menu_options_stats_and_quit(self, mock_print: MagicMock, mock_input: MagicMock) -> None:
        self.game.player = Player("Charlie")
        self.game.player.add_score(10)
        self.game.player.add_round_win()
        self.game.player.increment_games_played()
        
        self.game.show_menu()
        
        mock_print.assert_any_call("\nThanks for playing Dice Duck Luck! Quack you later! 🦆")

if __name__ == "__main__":
    unittest.main()
