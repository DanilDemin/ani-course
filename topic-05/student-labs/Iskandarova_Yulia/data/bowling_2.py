class BowlingGame:
    """Tracks and calculates the score of a ten-frame bowling game."""

    def __init__(self) -> None:
        """Initialize an empty bowling game."""
        self._rolls: list[int] = []
        self._frame: int = 1
        self._frame_rolls: int = 0
        self._frame_pins: int = 0
        self._game_finished: bool = False
        self._fill_balls_remaining: int = 0

    def roll(self, pins: int) -> None:
        """Register a ball throw and validate the bowling rules."""

        if self._game_finished:
            raise ValueError("Cannot roll: the game is already finished.")

        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("Invalid pins value: expected an integer.")

        if not 0 <= pins <= 10:
            raise ValueError("Invalid pins value: must be between 0 and 10.")

        if self._frame == 10:
            self._roll_tenth_frame(pins)
            return

        if self._frame_rolls == 0:
            self._rolls.append(pins)

            if pins == 10:
                self._frame += 1
            else:
                self._frame_rolls = 1
                self._frame_pins = pins

            return

        if self._frame_pins + pins > 10:
            raise ValueError(
                "Invalid throw: total pins knocked down in a frame cannot exceed 10."
            )

        self._rolls.append(pins)
        self._frame += 1
        self._frame_rolls = 0
        self._frame_pins = 0

    def _roll_tenth_frame(self, pins: int) -> None:
        """Register a throw in the tenth frame, including fill balls."""

        if self._frame_rolls == 0:
            self._rolls.append(pins)
            self._frame_rolls = 1
            self._frame_pins = pins

            if pins == 10:
                self._fill_balls_remaining = 2

            return

        if self._frame_rolls == 1:
            if self._frame_pins == 10:
                self._rolls.append(pins)
                self._frame_rolls = 2

                if pins == 10:
                    self._fill_balls_remaining = 2

                return

            if self._frame_pins + pins > 10:
                raise ValueError(
                    "Invalid throw: total pins knocked down in the tenth frame "
                    "cannot exceed 10."
                )

            self._rolls.append(pins)
            self._frame_rolls = 2

            if self._frame_pins + pins == 10:
                self._fill_balls_remaining = 1
            else:
                self._game_finished = True

            return

        if self._fill_balls_remaining <= 0:
            raise ValueError("Invalid throw: no fill balls remaining.")

        if self._frame_pins == 10 and self._frame_rolls == 2:
            # First throw was a strike: second throw starts a new rack.
            self._rolls.append(pins)
            self._frame_rolls = 3

            if self._rolls[-2] != 10:
                self._frame_pins = self._rolls[-2] + pins
            else:
                self._frame_pins = pins

            self._fill_balls_remaining -= 1

            if self._fill_balls_remaining == 0:
                self._game_finished = True

            return

        if self._frame_pins + pins > 10:
            raise ValueError(
                "Invalid fill ball: total pins knocked down from the same rack "
                "cannot exceed 10."
            )

        self._rolls.append(pins)
        self._fill_balls_remaining -= 1

        if self._fill_balls_remaining == 0:
            self._game_finished = True

    def score(self) -> int:
        """Return the final score of a completed bowling game."""

        if not self._game_finished:
            raise ValueError(
                "Cannot calculate score: the bowling game is not finished."
            )

        total = 0
        index = 0

        for frame in range(10):
            first = self._rolls[index]

            if frame == 9:
                total += sum(self._rolls[index:])
                break

            if first == 10:
                total += 10 + self._rolls[index + 1] + self._rolls[index + 2]
                index += 1

            elif first + self._rolls[index + 1] == 10:
                total += 10 + self._rolls[index + 2]
                index += 2

            else:
                total += first + self._rolls[index + 1]
                index += 2

        return total
