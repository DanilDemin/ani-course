class BowlingGame:
    """Track the rolls and final score of a ten-frame bowling game."""

    def __init__(self) -> None:
        """Start a new game with an empty first frame."""
        self._frames: list[list[int]] = [[]]
        self._complete: bool = False

    def roll(self, pins: int) -> None:
        """Record one roll, raising ValueError if it violates the game rules."""
        if self._complete:
            raise ValueError("Cannot roll after the game is complete.")
        if not isinstance(pins, int) or isinstance(pins, bool) or not 0 <= pins <= 10:
            raise ValueError("Roll must knock down a whole number of pins from 0 to 10.")

        frame = self._frames[-1]
        is_final_frame = len(self._frames) == 10
        standing = 10
        if len(frame) == 1 and frame[0] != 10:
            standing -= frame[0]
        elif len(frame) == 2 and frame[0] == 10 and frame[1] != 10:
            standing -= frame[1]

        if pins > standing:
            raise ValueError(f"Cannot knock down {pins} pins when only {standing} are standing.")

        frame.append(pins)
        if is_final_frame:
            self._complete = len(frame) == 3 or (len(frame) == 2 and sum(frame) < 10)
        elif pins == 10 or len(frame) == 2:
            self._frames.append([])

    def score(self) -> int:
        """Return the final score, raising ValueError if the game is incomplete."""
        if not self._complete:
            raise ValueError("Cannot score before all ten frames and earned fill rolls are complete.")

        rolls = [pins for frame in self._frames for pins in frame]
        total = 0
        offset = 0
        for frame in self._frames[:-1]:
            offset += len(frame)
            frame_score = sum(frame)
            total += frame_score
            if len(frame) == 1:
                total += rolls[offset] + rolls[offset + 1]
            elif frame_score == 10:
                total += rolls[offset]

        return total + sum(self._frames[-1])
