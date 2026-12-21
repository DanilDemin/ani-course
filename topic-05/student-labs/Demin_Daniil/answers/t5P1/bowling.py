class Game:
    """Record and score one ten-frame game of ten-pin bowling."""

    def __init__(self) -> None:
        """Create a game with no rolls."""
        self._rolls: list[int] = []
        self._frame = 1
        self._frame_rolls: list[int] = []
        self._complete = False

    def roll(self, pins: int) -> None:
        """Record a roll, rejecting invalid pin counts or a completed game."""
        if self._complete:
            raise ValueError("Cannot roll after the game is complete")
        if type(pins) is not int:
            raise TypeError("Pins must be an integer")
        if not 0 <= pins <= 10:
            raise ValueError("Pins must be between 0 and 10")

        frame_rolls = self._frame_rolls
        if self._frame < 10:
            if frame_rolls and frame_rolls[0] + pins > 10:
                raise ValueError("Roll exceeds the pins remaining in the frame")
            self._rolls.append(pins)
            frame_rolls.append(pins)
            if pins == 10 or len(frame_rolls) == 2:
                self._frame += 1
                self._frame_rolls = []
            return

        if len(frame_rolls) == 1:
            if frame_rolls[0] != 10 and frame_rolls[0] + pins > 10:
                raise ValueError("Roll exceeds the pins remaining in the tenth frame")
        elif len(frame_rolls) == 2:
            first, second = frame_rolls
            if first == 10 and second != 10 and second + pins > 10:
                raise ValueError("Fill ball exceeds the pins remaining after the previous roll")

        self._rolls.append(pins)
        frame_rolls.append(pins)
        if len(frame_rolls) == 2:
            if frame_rolls[0] != 10 and sum(frame_rolls) < 10:
                self._complete = True
        elif len(frame_rolls) == 3:
            self._complete = True

    def score(self) -> int:
        """Return the final score of a completed game."""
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
