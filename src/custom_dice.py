import random
from typing import List, Any, Optional
from src.die import Die

class CustomFaceDie(Die):
    """
    A die that features custom values/labels on its faces (e.g., text, colors, non-sequential numbers).
    Extends Die by using the rolled integer index to select a custom face.
    """
    def __init__(self, faces: List[Any]) -> None:
        """
        Initializes the custom face die with a list of faces.
        
        Args:
            faces (List[Any]): The labels or values on each face of the die.
        """
        if not isinstance(faces, list) or len(faces) == 0:
            raise ValueError("Faces must be a non-empty list.")
            
        self._faces: List[Any] = faces
        # The number of sides is determined by the number of custom faces
        super().__init__(sides=len(faces))

    @property
    def faces(self) -> List[Any]:
        """Gets the list of custom faces."""
        return self._faces

    @property
    def current_face(self) -> Any:
        """Gets the label/value of the current face showing."""
        if self.current_value is None:
            return None
        return self._faces[self.current_value - 1]

    def __str__(self) -> str:
        return f"CustomFaceDie(faces={self._faces}, current_face='{self.current_face}')"

    def __repr__(self) -> str:
        return f"CustomFaceDie(faces={self._faces}, current_value={self.current_value})"


class WeightedDie(Die):
    """
    A die with weighted probabilities for each face.
    Extends Die by overriding the roll method to use random.choices with weights.
    """
    def __init__(self, sides: int = 6, weights: Optional[List[float]] = None) -> None:
        """
        Initializes a weighted die.
        
        Args:
            sides (int): Number of sides.
            weights (Optional[List[float]]): Relative or absolute probability weights for each face.
                                              If None, standard uniform probability is used.
        """
        if weights is not None:
            if len(weights) != sides:
                raise ValueError("The number of weights must match the number of sides.")
            if any(w < 0 for w in weights):
                raise ValueError("Weights cannot be negative.")
            if sum(weights) <= 0:
                raise ValueError("Sum of weights must be greater than zero.")
            self._weights: List[float] = list(weights)
        else:
            self._weights = [1.0] * sides

        super().__init__(sides=sides)

    @property
    def weights(self) -> List[float]:
        """Gets the weights configured for this die."""
        return self._weights

    def roll(self) -> int:
        """
        Rolls the weighted die using the configured weights.
        
        Returns:
            int: The outcome of the roll.
        """
        population = list(range(1, self._sides + 1))
        rolled_list = random.choices(population, weights=self._weights, k=1)
        self._current_value = rolled_list[0]
        return self._current_value

    def __str__(self) -> str:
        return f"Weighted d{self._sides} (current: {self._current_value}, weights: {self._weights})"

    def __repr__(self) -> str:
        return f"WeightedDie(sides={self._sides}, weights={self._weights}, current_value={self._current_value})"
