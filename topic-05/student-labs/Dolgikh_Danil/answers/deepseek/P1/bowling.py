"""Ten-pin bowling game scoring.

Implements a single-game tracker: callers invoke :meth:`BowlingGame.roll`
once per ball thrown and :meth:`BowlingGame.score` once, after the game
is complete, to obtain the final score.
"""


class BowlingGame:
    """Tracks a single ten-pin bowling game and computes its final score."""

    def __init__(self) -> None:
        """Initialize an empty bowling game."""
        self._rolls: list[int] = []
        self._frame: int = 1  # 1..10 while playing, 11 once finished
        self._roll_in_frame: int = 0  # 0-based index of the next roll in frame
        self._frame_pins: list[int] = []  # pins knocked down in current frame

    def roll(self, pins: int) -> None:
        """Record a single ball throw.

        Args:
            pins: Number of pins knocked down by this throw. Must be a
                non-negative ``int`` no greater than the number of pins
                currently standing in the active frame.

        Raises:
            TypeError: If ``pins`` is not an ``int``.
            ValueError: If ``pins`` is negative, exceeds 10, or exceeds
                the number of pins currently standing.
            RuntimeError: If the game has already finished and no
                further rolls are allowed.
        """
        if not isinstance(pins, int):
            raise TypeError(
                f"roll() expects pins to be int, got {type(pins).__name__}"
            )
        if self._frame > 10:
            raise RuntimeError(
                "Cannot roll: the game has already finished"
            )
        if pins < 0:
            raise ValueError(
                f"pins must be non-negative, got {pins}"
            )
        if pins > 10:
            raise ValueError(
                f"pins cannot exceed 10 in a single roll, got {pins}"
            )

        max_pins = self._max_pins_available()
        if pins > max_pins:
            raise ValueError(
                f"pins rolled ({pins}) exceeds pins standing ({max_pins}) "
                f"in frame {self._frame}"
            )

        self._rolls.append(pins)
        self._frame_pins.append(pins)
        self._advance(pins)

    def score(self) -> int:
        """Return the total score of a completed game.

        Returns:
            The final accumulated score for the finished game.

        Raises:
            RuntimeError: If the game has not yet finished (i.e. more
                rolls are still expected before scoring is valid).
        """
        if self._frame <= 10:
            raise RuntimeError(
                "Cannot score: the game is not finished yet"
            )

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

    def _max_pins_available(self) -> int:
        """Return the number of pins currently standing for the next roll."""
        if self._frame < 10:
            if self._roll_in_frame == 0:
                return 10
            return 10 - self._frame_pins[0]

        # Tenth frame has special fill-ball semantics.
        if self._roll_in_frame == 0:
            return 10
        if self._roll_in_frame == 1:
            if self._frame_pins[0] == 10:
                return 10
            return 10 - self._frame_pins[0]
        # Third roll of the tenth frame (fill ball).
        first, second = self._frame_pins[0], self._frame_pins[1]
        if first == 10:
            if second == 10:
                return 10
            return 10 - second
        # First two rolls formed a spare → fresh rack.
        return 10

    def _advance(self, pins: int) -> None:
        """Advance the internal state after a recorded roll."""
        if self._frame < 10:
            if self._roll_in_frame == 0 and pins == 10:
                self._frame += 1
                self._roll_in_frame = 0
                self._frame_pins = []
            elif self._roll_in_frame == 1:
                self._frame += 1
                self._roll_in_frame = 0
                self._frame_pins = []
            else:
                self._roll_in_frame = 1
            return

        # Tenth frame progression.
        n = len(self._frame_pins)
        if n == 1:
            self._roll_in_frame = 1
            return
        if n == 2:
            first, second = self._frame_pins[0], self._frame_pins[1]
            if first == 10 or first + second == 10:
                self._roll_in_frame = 2
            else:
                self._frame = 11
            return
        # n == 3: third roll of the tenth frame completes the game.
        self._frame = 11
