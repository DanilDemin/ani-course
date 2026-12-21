class BowlingGame:
    """Track and score a single game of ten-pin bowling."""

    def __init__(self) -> None:
        """Start a game with ten empty frames."""
        self._frames: list[list[int]] = [[] for _ in range(10)]
        self._frame_index = 0

    def roll(self, pins: int) -> None:
        """Record a legal roll, or raise an error without changing the game."""
        if self._frame_index == len(self._frames):
            raise ValueError("Cannot roll after the game is complete.")
        if isinstance(pins, bool) or not isinstance(pins, int):
            raise TypeError("The number of pins must be an integer.")
        if not 0 <= pins <= 10:
            raise ValueError("The number of pins must be between 0 and 10.")

        frame = self._frames[self._frame_index]
        is_final_frame = self._frame_index == len(self._frames) - 1
        standing = 10
        if len(frame) == 1 and frame[0] != 10:
            standing -= frame[0]
        elif len(frame) == 2 and frame[0] == 10 and frame[1] != 10:
            standing -= frame[1]
        if pins > standing:
            raise ValueError(
                f"Cannot knock down {pins} pins when only {standing} are standing."
            )

        frame.append(pins)
        if is_final_frame:
            if len(frame) == 3 or (len(frame) == 2 and sum(frame) < 10):
                self._frame_index += 1
        elif frame[0] == 10 or len(frame) == 2:
            self._frame_index += 1

    def score(self) -> int:
        """Return the total score after all required rolls have been recorded."""
        if self._frame_index < len(self._frames):
            raise ValueError("Cannot score before the game is complete.")

        rolls = [pins for frame in self._frames for pins in frame]
        total = sum(self._frames[-1])
        offset = 0
        for frame in self._frames[:-1]:
            frame_score = sum(frame)
            next_offset = offset + len(frame)
            if frame[0] == 10:
                frame_score += sum(rolls[next_offset : next_offset + 2])
            elif frame_score == 10:
                frame_score += rolls[next_offset]
            total += frame_score
            offset = next_offset
        return total
