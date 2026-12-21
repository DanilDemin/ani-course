class Game:
    """Record and score one ten-frame bowling game."""

    def __init__(self) -> None:
        """Initialize an empty game."""
        self._rolls: list[int] = []
        self._frame = 1
        self._frame_rolls: list[int] = []
        self._complete = False

    def roll(self, pins: int) -> None:
        """Record a roll, rejecting invalid pin counts and finished games."""
        if self._complete:
            raise ValueError("Cannot roll after the game is complete")
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("Pins must be an integer")
        if not 0 <= pins <= 10:
            raise ValueError("Pins must be between 0 and 10")

        frame_rolls = self._frame_rolls
        if self._frame < 10:
            if frame_rolls and frame_rolls[0] + pins > 10:
                raise ValueError("Frame rolls cannot knock down more than 10 pins")
            self._rolls.append(pins)
            frame_rolls.append(pins)
            if pins == 10 or len(frame_rolls) == 2:
                self._frame += 1
                self._frame_rolls = []
            return

        if len(frame_rolls) == 1:
            if frame_rolls[0] != 10 and frame_rolls[0] + pins > 10:
                raise ValueError("Tenth-frame rolls cannot exceed standing pins")
        elif len(frame_rolls) == 2:
            if frame_rolls[0] == 10 and frame_rolls[1] != 10:
                if frame_rolls[1] + pins > 10:
                    raise ValueError("Fill-ball rolls cannot exceed standing pins")

        self._rolls.append(pins)
        frame_rolls.append(pins)
        if len(frame_rolls) == 2:
            if frame_rolls[0] != 10 and sum(frame_rolls) < 10:
                self._complete = True
        elif len(frame_rolls) == 3:
            self._complete = True

    def score(self) -> int:
        """Return the final score, or reject scoring an unfinished game."""
        if not self._complete:
            raise ValueError("Cannot score an incomplete game")

        total = 0
        index = 0
        for _ in range(9):
            first = self._rolls[index]
            if first == 10:
                total += 10 + self._rolls[index + 1] + self._rolls[index + 2]
                index += 1
            else:
                second = self._rolls[index + 1]
                total += first + second
                if first + second == 10:
                    total += self._rolls[index + 2]
                index += 2
        return total + sum(self._rolls[index:])
