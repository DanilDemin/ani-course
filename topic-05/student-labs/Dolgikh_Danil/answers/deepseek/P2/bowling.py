"""Bowling game scoring implementation."""

from __future__ import annotations


class BowlingGame:
    """Track and score a ten-pin bowling game."""

    def __init__(self) -> None:
        """Initialize a new bowling game."""
        self._rolls: list[int] = []
        self._frame: int = 1
        self._ball: int = 1
        self._frame_rolls: list[int] = []
        self._complete: bool = False

    def roll(self, pins: int) -> None:
        """Record a ball throw.

        Args:
            pins: Number of pins knocked down by this throw.

        Raises:
            TypeError: If pins is not an integer.
            ValueError: If pins is outside 0..10 or exceeds the remaining pins.
            RuntimeError: If the roll is made after the game is complete.
        """
        if isinstance(pins, bool) or not isinstance(pins, int):
            raise TypeError("pins must be an integer")
        if pins < 0 or pins > 10:
            raise ValueError("pins must be between 0 and 10")
        if self._complete:
            raise RuntimeError("cannot roll after the game is complete")

        if self._frame < 10:
            self._roll_regular_frame(pins)
        else:
            self._roll_tenth_frame(pins)

    def _roll_regular_frame(self, pins: int) -> None:
        """Record a roll in frames 1 through 9."""
        if self._ball == 1:
            self._rolls.append(pins)
            self._frame_rolls.append(pins)
            if pins == 10:
                self._advance_frame()
            else:
                self._ball = 2
            return

        first = self._frame_rolls[0]
        remaining = 10 - first
        if pins > remaining:
            raise ValueError(
                f"pins ({pins}) exceed remaining pins ({remaining}) "
                f"in frame {self._frame}"
            )

        self._rolls.append(pins)
        self._frame_rolls.append(pins)
        self._advance_frame()

    def _advance_frame(self) -> None:
        """Move to the next frame after the current frame is complete."""
        self._frame += 1
        self._ball = 1
        self._frame_rolls = []

    def _roll_tenth_frame(self, pins: int) -> None:
        """Record a roll in the tenth frame, including fill balls."""
        count = len(self._frame_rolls)

        if count == 0:
            self._rolls.append(pins)
            self._frame_rolls.append(pins)
            return

        if count == 1:
            first = self._frame_rolls[0]

            if first == 10:
                self._rolls.append(pins)
                self._frame_rolls.append(pins)
                return

            remaining = 10 - first
            if pins > remaining:
                raise ValueError(
                    f"pins ({pins}) exceed remaining pins ({remaining}) "
                    "in the tenth frame"
                )

            self._rolls.append(pins)
            self._frame_rolls.append(pins)

            if first + pins == 10:
                return

            self._complete = True
            return

        if count == 2:
            first = self._frame_rolls[0]
            second = self._frame_rolls[1]

            if first == 10:
                remaining = 10 if second == 10 else 10 - second
                if pins > remaining:
                    raise ValueError(
                        f"pins ({pins}) exceed remaining pins ({remaining}) "
                        "in the tenth frame fill balls"
                    )

                self._rolls.append(pins)
                self._frame_rolls.append(pins)
                self._complete = True
                return

            if first + second == 10:
                self._rolls.append(pins)
                self._frame_rolls.append(pins)
                self._complete = True
                return

            raise RuntimeError(
                "cannot roll in the tenth frame after an open frame"
            )

        raise RuntimeError("cannot roll after the game is complete")

    def score(self) -> int:
        """Return the total score for a completed game.

        Raises:
            RuntimeError: If the game is not yet complete.
        """
        if not self._complete:
            raise RuntimeError("cannot score until the game is complete")

        total = 0
        index = 0

        for _ in range(9):
            if self._rolls[index] == 10:
                total += (
                    10
                    + self._rolls[index + 1]
                    + self._rolls[index + 2]
                )
                index += 1
            elif self._rolls[index] + self._rolls[index + 1] == 10:
                total += 10 + self._rolls[index + 2]
                index += 2
            else:
                total += self._rolls[index] + self._rolls[index + 1]
                index += 2

        total += sum(self._rolls[index:])
        return total
