import unittest
from src.die import Die
from src.custom_dice import CustomFaceDie, WeightedDie

class TestDie(unittest.TestCase):
    def test_default_initialization(self) -> None:
        die = Die()
        self.assertEqual(die.sides, 6)
        self.assertTrue(1 <= die.current_value <= 6)

    def test_custom_sides_initialization(self) -> None:
        die = Die(sides=20)
        self.assertEqual(die.sides, 20)
        self.assertTrue(1 <= die.current_value <= 20)

    def test_invalid_initialization_value(self) -> None:
        with self.assertRaises(ValueError):
            Die(sides=0)
        with self.assertRaises(ValueError):
            Die(sides=-5)

    def test_invalid_initialization_type(self) -> None:
        with self.assertRaises(TypeError):
            Die(sides="six")  # type: ignore

    def test_roll_updates_current_value(self) -> None:
        die = Die(sides=6)
        # Roll multiple times and check bounds
        for _ in range(100):
            value = die.roll()
            self.assertEqual(value, die.current_value)
            self.assertTrue(1 <= value <= 6)


class TestCustomFaceDie(unittest.TestCase):
    def test_initialization_and_faces(self) -> None:
        faces = ["♣", "♦", "♥", "♠"]
        custom_die = CustomFaceDie(faces=faces)
        self.assertEqual(custom_die.sides, 4)
        self.assertEqual(custom_die.faces, faces)
        self.assertIn(custom_die.current_face, faces)

    def test_invalid_initialization(self) -> None:
        with self.assertRaises(ValueError):
            CustomFaceDie(faces=[])
        with self.assertRaises(ValueError):
            CustomFaceDie(faces="not a list")  # type: ignore

    def test_roll_and_face_mapping(self) -> None:
        faces = ["Yes", "No", "Maybe"]
        custom_die = CustomFaceDie(faces=faces)
        for _ in range(50):
            custom_die.roll()
            self.assertTrue(1 <= custom_die.current_value <= 3)
            self.assertEqual(custom_die.current_face, faces[custom_die.current_value - 1])


class TestWeightedDie(unittest.TestCase):
    def test_initialization(self) -> None:
        weights = [0.1, 0.1, 0.8]
        die = WeightedDie(sides=3, weights=weights)
        self.assertEqual(die.sides, 3)
        self.assertEqual(die.weights, weights)

    def test_invalid_weights_length(self) -> None:
        with self.assertRaises(ValueError):
            WeightedDie(sides=3, weights=[0.5, 0.5])

    def test_invalid_weights_negative(self) -> None:
        with self.assertRaises(ValueError):
            WeightedDie(sides=2, weights=[1.0, -0.1])

    def test_invalid_weights_sum_zero(self) -> None:
        with self.assertRaises(ValueError):
            WeightedDie(sides=3, weights=[0.0, 0.0, 0.0])

    def test_weighted_distribution_bias(self) -> None:
        # Bias the die heavily towards the 3rd side
        weights = [0.0, 0.0, 1.0]
        die = WeightedDie(sides=3, weights=weights)
        for _ in range(100):
            die.roll()
            self.assertEqual(die.current_value, 3)

if __name__ == "__main__":
    unittest.main()
