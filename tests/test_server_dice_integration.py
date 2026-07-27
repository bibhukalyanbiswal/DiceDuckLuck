import os
import tempfile
import unittest

from server import GameState, load_game_state, roll_dice, save_game_state


class TestServerDiceIntegration(unittest.TestCase):
    def test_roll_dice_returns_two_valid_values(self) -> None:
        values = roll_dice()

        self.assertEqual(len(values), 2)
        self.assertTrue(all(isinstance(value, int) for value in values))
        self.assertTrue(all(1 <= value <= 6 for value in values))

    def test_save_and_load_game_state_round_trip(self) -> None:
        state = GameState()
        state.players['red']['score'] = 12
        state.players['blue']['tokens'][0] = 6
        state.log.append('🦆 Saved round')

        with tempfile.NamedTemporaryFile('w+', delete=False) as handle:
            path = handle.name

        try:
            save_game_state(path=path, state=state)
            restored = load_game_state(path=path)
            self.assertEqual(restored.players['red']['score'], 12)
            self.assertEqual(restored.players['blue']['tokens'][0], 6)
            self.assertTrue(any('Saved round' in entry for entry in restored.log))
        finally:
            if os.path.exists(path):
                os.remove(path)


if __name__ == "__main__":
    unittest.main()
