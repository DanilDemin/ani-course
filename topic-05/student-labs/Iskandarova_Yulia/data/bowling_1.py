class BowlingGame:
    """Manage and calculate the score of a ten-frame bowling game."""

    def __init__(self) -> None:
        """Initialize a new bowling game."""
        self._rolls: list[int] = []
        self._frame: int = 1
        self._first_roll: int | None = None
        self._tenth_rolls: list[int] = []
        self._finished: bool = False

    def roll(self, pins: int) -> None:
        """Register a throw and validate the rules of the current frame."""

        if self._finished:
            raise ValueError("Cannot roll: the game is already finished.")

        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("Invalid pins value: expected an integer.")

        if not 0 <= pins <= 10:
            raise ValueError("Invalid pins value: must be between 0 and 10.")

        if self._frame < 10:
            self._roll_regular_frame(pins)
        else:
            self._roll_tenth_frame(pins)

    def _roll_regular_frame(self, pins: int) -> None:
        """Register a throw in one of the first nine frames."""

        self._rolls.append(pins)

        if self._first_roll is None:
            if pins == 10:
                self._frame += 1
            else:
                self._first_roll = pins
            return

        if self._first_roll + pins > 10:
            self._rolls.pop()
            raise ValueError(
                "Invalid throw: the total number of pins knocked down "
                "in a frame cannot exceed 10."
            )

        self._first_roll = None
        self._frame += 1

    def _roll_tenth_frame(self, pins: int) -> None:
        """Register a throw in the tenth frame, including fill balls."""

        count = len(self._tenth_rolls)

        if count == 0:
            self._tenth_rolls.append(pins)
            self._rolls.append(pins)
            return

        if count == 1:
            first = self._tenth_rolls[0]

            if first != 10 and first + pins > 10:
                raise ValueError(
                    "Invalid throw: the total number of pins knocked down "
                    "in the tenth frame cannot exceed 10."
                )

            self._tenth_rolls.append(pins)
            self._rolls.append(pins)

            if first != 10 and first + pins < 10:
                self._finished = True

            return

        if count == 2:
            first, second = self._tenth_rolls

            if first == 10 and second != 10 and second + pins > 10:
                raise ValueError(
                    "Invalid fill ball: the total number of pins knocked "
                    "down from the same rack cannot exceed 10."
                )

            if first != 10 and first + second != 10:
                raise ValueError(
                    "Invalid throw: no fill balls are available "
                    "after an open tenth frame."
                )

            self._tenth_rolls.append(pins)
            self._rolls.append(pins)
            self._finished = True
            return

        raise ValueError("Invalid throw: the tenth frame is already complete.")

    def score(self) -> int:
        """Calculate and return the final score of the completed game."""

        if not self._finished:
            raise ValueError(
                "Cannot calculate score: the game is not finished."
            )

        total = 0
        index = 0

        for frame in range(9):
            first = self._rolls[index]

            if first == 10:
                total += 10 + self._rolls[index + 1] + self._rolls[index + 2]
                index += 1

            else:
                second = self._rolls[index + 1]

                if first + second == 10:
                    total += 10 + self._rolls[index + 2]
                else:
                    total += first + second

                index += 2

        total += sum(self._tenth_rolls)

        return total
