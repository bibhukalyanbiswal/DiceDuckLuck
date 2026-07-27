import random
from typing import Any, List, Optional


class Die:
    """A simple random die with configurable sides."""

    def __init__(self, sides: int = 6) -> None:
        if not isinstance(sides, int):
            raise TypeError("Number of sides must be an integer.")
        if sides < 1:
            raise ValueError("A die must have at least 1 side.")

        self._sides = sides
        self._current_value: Optional[int] = None
        self.roll()

    @property
    def sides(self) -> int:
        return self._sides

    @property
    def current_value(self) -> Optional[int]:
        return self._current_value

    def roll(self) -> int:
        self._current_value = random.randint(1, self._sides)
        return self._current_value

    def __str__(self) -> str:
        return f"d{self._sides} (current: {self._current_value})"

    def __repr__(self) -> str:
        return f"Die(sides={self._sides}, current_value={self._current_value})"


class CustomFaceDie(Die):
    """A die whose faces have custom labels, while still returning numeric values."""

    def __init__(self, faces: List[Any]) -> None:
        if not isinstance(faces, list) or len(faces) == 0:
            raise ValueError("Faces must be a non-empty list.")

        self._faces = faces
        super().__init__(sides=len(faces))

    @property
    def faces(self) -> List[Any]:
        return self._faces

    @property
    def current_face(self) -> Any:
        if self.current_value is None:
            return None
        return self._faces[self.current_value - 1]

    @property
    def current_face_index(self) -> Optional[int]:
        return self.current_value

    def __str__(self) -> str:
        return f"CustomFaceDie(faces={self._faces}, current_face='{self.current_face}')"

    def __repr__(self) -> str:
        return f"CustomFaceDie(faces={self._faces}, current_value={self.current_value})"


class WeightedDie(Die):
    """A die with configurable probabilities for each face."""

    def __init__(self, sides: int = 6, weights: Optional[List[float]] = None) -> None:
        if weights is not None:
            if len(weights) != sides:
                raise ValueError("The number of weights must match the number of sides.")
            if any(weight < 0 for weight in weights):
                raise ValueError("Weights cannot be negative.")
            if sum(weights) <= 0:
                raise ValueError("Sum of weights must be greater than zero.")
            self._weights = list(weights)
        else:
            self._weights = [1.0] * sides

        super().__init__(sides=sides)

    @property
    def weights(self) -> List[float]:
        return self._weights

    def roll(self) -> int:
        population = list(range(1, self._sides + 1))
        rolled_list = random.choices(population, weights=self._weights, k=1)
        self._current_value = rolled_list[0]
        return self._current_value

    def __str__(self) -> str:
        return f"Weighted d{self._sides} (current: {self._current_value}, weights: {self._weights})"

    def __repr__(self) -> str:
        return f"WeightedDie(sides={self._sides}, weights={self._weights}, current_value={self._current_value})"
