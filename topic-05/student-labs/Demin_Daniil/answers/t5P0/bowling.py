class BowlingGame:
    def __init__(self):
        self._rolls = []
        self._frame = 1
        self._frame_rolls = []
        self._complete = False

    def roll(self, pins: int) -> None:
        if self._complete:
            raise ValueError("Game is already complete")
        if type(pins) is not int or not 0 <= pins <= 10:
            raise ValueError("Pins must be an integer between 0 and 10")

        rolls = self._frame_rolls
        if self._frame < 10:
            if rolls and rolls[0] + pins > 10:
                raise ValueError("Pin count exceeds pins remaining in frame")
            rolls.append(pins)
            self._rolls.append(pins)
            if pins == 10 or len(rolls) == 2:
                self._frame += 1
                self._frame_rolls = []
            return

        # In the tenth frame, a strike resets the pins for the next ball.
        if len(rolls) == 1 and rolls[0] != 10 and rolls[0] + pins > 10:
            raise ValueError("Pin count exceeds pins remaining in frame")
        if len(rolls) == 2 and rolls[0] == 10 and rolls[1] != 10:
            if rolls[1] + pins > 10:
                raise ValueError("Pin count exceeds pins remaining after fill ball")

        rolls.append(pins)
        self._rolls.append(pins)
        if len(rolls) == 2 and rolls[0] != 10 and sum(rolls) < 10:
            self._complete = True
        elif len(rolls) == 3:
            self._complete = True

    def score(self) -> int:
        if not self._complete:
            raise ValueError("Game is not complete")

        total = 0
        i = 0
        for _ in range(10):
            if self._rolls[i] == 10:
                total += 10 + self._rolls[i + 1] + self._rolls[i + 2]
                i += 1
            elif self._rolls[i] + self._rolls[i + 1] == 10:
                total += 10 + self._rolls[i + 2]
                i += 2
            else:
                total += self._rolls[i] + self._rolls[i + 1]
                i += 2
        return total
