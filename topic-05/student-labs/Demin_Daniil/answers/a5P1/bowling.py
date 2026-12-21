class BowlingGame:
    """Track a single ten-frame game of bowling."""

    def __init__(self) -> None:
        """Start the first frame with ten standing pins."""
        self._rolls: list[int] = []
        self._frame = 1
        self._ball = 1
        self._standing = 10

    def roll(self, pins: int) -> None:
        """Record a legal throw, rejecting invalid rolls without changing state."""
        if self._frame > 10:
            raise ValueError("Cannot roll after the game is complete.")
        if isinstance(pins, bool) or not isinstance(pins, int):
            raise TypeError("The number of pins must be an integer.")
        if pins < 0:
            raise ValueError("The number of pins knocked down cannot be negative.")
        if pins > self._standing:
            raise ValueError(
                f"Cannot knock down {pins} pins with only {self._standing} standing."
            )

        self._rolls.append(pins)
        self._standing -= pins
        if self._frame < 10:
            frame_over = self._ball == 2 or self._standing == 0
        else:
            # A third ball is earned by a strike or spare on the initial rack.
            frame_over = self._ball == 3 or (
                self._ball == 2 and self._rolls[-2] + pins < 10
            )

        if frame_over:
            self._frame += 1
            self._ball = 1
            self._standing = 10
        else:
            self._ball += 1
            if self._standing == 0:
                self._standing = 10

    def score(self) -> int:
        """Return the final score once all required balls have been rolled."""
        if self._frame <= 10:
            raise ValueError("Cannot score an incomplete game.")

        total = 0
        index = 0
        for _ in range(9):
            first = self._rolls[index]
            second = self._rolls[index + 1]
            total += first + second
            if first + second >= 10:
                total += self._rolls[index + 2]
            index += 1 if first == 10 else 2

        return total + sum(self._rolls[index:])
