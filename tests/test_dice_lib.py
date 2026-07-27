import unittest

from dice_lib import CustomFaceDie, Die, WeightedDie


class TestDiceLib(unittest.TestCase):
    def test_die_rolls_within_bounds(self) -> None:
        die = Die(8)
        for _ in range(20):
            value = die.roll()
            self.assertTrue(1 <= value <= 8)
            self.assertEqual(value, die.current_value)

    def test_custom_face_die_returns_face_labels(self) -> None:
        faces = ["quack", "waddle", "splash"]
        die = CustomFaceDie(faces)
        die.roll()
        self.assertIn(die.current_face, faces)
        self.assertEqual(die.current_value, die.current_face_index)

    def test_weighted_die_respects_weighting(self) -> None:
        die = WeightedDie(3, [0.0, 0.0, 1.0])
        for _ in range(20):
            self.assertEqual(die.roll(), 3)


if __name__ == "__main__":
    unittest.main()
