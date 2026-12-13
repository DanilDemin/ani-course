# bowling.py

class BowlingGame:
    def __init__(self):
        self._rolls = []

    def roll(self, pins: int) -> None:
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise TypeError("pins must be an integer")
        if pins < 0 or pins > 10:
            raise ValueError("pins must be between 0 and 10")

        self._rolls.append(pins)

        try:
            self._validate(self._rolls, require_complete=False)
        except ValueError:
            self._rolls.pop()
            raise

    def score(self) -> int:
        self._validate(self._rolls, require_complete=True)

        total = 0
        i = 0

        for _ in range(9):
            if self._rolls[i] == 10:
                total += 10 + self._rolls[i + 1] + self._rolls[i + 2]
                i += 1
            elif self._rolls[i] + self._rolls[i + 1] == 10:
                total += 10 + self._rolls[i + 2]
                i += 2
            else:
                total += self._rolls[i] + self._rolls[i + 1]
                i += 2

        total += sum(self._rolls[i:])
        return total

    def _validate(self, rolls, require_complete: bool) -> bool:
        i = 0

        for frame in range(1, 10):
            if i >= len(rolls):
                if require_complete:
                    raise ValueError("Game is not complete")
                return False

            if rolls[i] == 10:
                i += 1
                continue

            if i + 1 >= len(rolls):
                if require_complete:
                    raise ValueError("Game is not complete")
                return False

            if rolls[i] + rolls[i + 1] > 10:
                raise ValueError(
                    f"Invalid frame {frame}: pins knocked down exceed 10"
                )

            i += 2

        if i >= len(rolls):
            if require_complete:
                raise ValueError("Game is not complete")
            return False

        first = rolls[i]

        if first == 10:
            if len(rolls) < i + 3:
                if require_complete:
                    raise ValueError("Game is not complete")
                return False

            if len(rolls) > i + 3:
                raise ValueError("Too many rolls: game is already complete")

            second = rolls[i + 1]
            third = rolls[i + 2]

            if second < 10 and second + third > 10:
                raise ValueError(
                    "Invalid tenth frame: fill balls knock down more than 10 pins"
                )

            return True

        if len(rolls) < i + 2:
            if require_complete:
                raise ValueError("Game is not complete")
            return False

        second = rolls[i + 1]

        if first + second > 10:
            raise ValueError(
                "Invalid tenth frame: pins knocked down exceed 10"
            )

        if first + second == 10:
            if len(rolls) < i + 3:
                if require_complete:
                    raise ValueError("Game is not complete")
                return False

            if len(rolls) > i + 3:
                raise ValueError("Too many rolls: game is already complete")

            return True

        if len(rolls) > i + 2:
            raise ValueError("Too many rolls: game is already complete")

        return True
