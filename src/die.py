import random
from typing import Optional

class Die:
    """
    A class representing a standard or custom-sided die.
    Encapsulates dice rolling logic and is easy to extend (e.g., for custom or weighted dice).
    """
    def __init__(self, sides: int = 6) -> None:
        """
        Initializes the die with a specified number of sides.
        
        Args:
            sides (int): The number of sides on the die. Defaults to 6.
        """
        if not isinstance(sides, int):
            raise TypeError("Number of sides must be an integer.")
        if sides < 1:
            raise ValueError("A die must have at least 1 side.")
            
        self._sides: int = sides
        self._current_value: Optional[int] = None
        self.roll()

    @property
    def sides(self) -> int:
        """Gets the number of sides of the die."""
        return self._sides

    @property
    def current_value(self) -> Optional[int]:
        """Gets the last rolled value of the die."""
        return self._current_value

    def roll(self) -> int:
        """
        Rolls the die, returning a random integer between 1 and sides.
        """
        self._current_value = random.randint(1, self._sides)
        return self._current_value

    def __str__(self) -> str:
        return f"d{self._sides} (current: {self._current_value})"

    def __repr__(self) -> str:
        return f"Die(sides={self._sides}, current_value={self._current_value})"
