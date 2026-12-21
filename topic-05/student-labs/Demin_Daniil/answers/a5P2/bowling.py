class GameError(ValueError):
    """Raised when a roll or scoring attempt violates bowling rules."""


class BowlingGame:
    """Track a single ten-frame game, including tenth-frame fill balls."""

    def __init__(self) -> None:
        """Start with ten empty frames and a full rack."""
        self._frames: list[list[int]] = [[] for _ in range(10)]
        self._current = 0

    def roll(self, pins: int) -> None:
        """Record a legal roll, leaving the game unchanged on error."""
        if self._current == 10:
            raise GameError("Cannot roll after the game is complete")
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise GameError("The number of pins must be an integer")
        if pins < 0:
            raise GameError("The number of pins cannot be negative")
        if pins > 10:
            raise GameError("A roll cannot knock down more than ten pins")

        frame = self._frames[self._current]
        standing = 10
        if len(frame) == 1 and frame[0] != 10:
            standing -= frame[0]
        elif len(frame) == 2 and frame[0] == 10 and frame[1] != 10:
            # After a strike, the two fill balls share a rack unless
            # the first fill ball is itself a strike.
            standing -= frame[1]
        if pins > standing:
            raise GameError(f"Cannot knock down {pins} pins with {standing} standing")

        frame.append(pins)
        if self._current < 9:
            if pins == 10 or len(frame) == 2:
                self._current += 1
        elif len(frame) == 3 or (len(frame) == 2 and sum(frame) < 10):
            self._current += 1

    def score(self) -> int:
        """Return the final score, including all strike and spare bonuses."""
        if self._current != 10:
            raise GameError("Cannot score an incomplete game")

        rolls = [pins for frame in self._frames for pins in frame]
        total = 0
        start = 0
        for frame in self._frames[:9]:
            # Both strikes and spares count three rolls from the frame start.
            count = 3 if sum(frame) == 10 else 2
            total += sum(rolls[start:start + count])
            start += len(frame)
        return total + sum(self._frames[9])
