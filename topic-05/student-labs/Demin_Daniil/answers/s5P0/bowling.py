class BowlingGame:
    def __init__(self) -> None:
        self._frames: list[list[int]] = [[]]

    def _finished(self) -> bool:
        if len(self._frames) != 10:
            return False

        last = self._frames[-1]
        if len(last) < 2:
            return False

        earns_fill = last[0] == 10 or last[0] + last[1] == 10
        return len(last) == (3 if earns_fill else 2)

    def roll(self, pins: int) -> None:
        if self._finished():
            raise ValueError("The game is already over.")
        if isinstance(pins, bool) or not isinstance(pins, int) or not 0 <= pins <= 10:
            raise ValueError("A roll must knock down an integer from 0 to 10 pins.")

        frame = self._frames[-1]
        standing = 10
        if len(frame) == 1 and frame[0] < 10:
            standing -= frame[0]
        elif len(frame) == 2 and frame[0] == 10 and frame[1] < 10:
            standing -= frame[1]

        if pins > standing:
            raise ValueError(f"Only {standing} pins are standing.")

        frame.append(pins)
        if len(self._frames) < 10 and (frame[0] == 10 or len(frame) == 2):
            self._frames.append([])

    def score(self) -> int:
        if not self._finished():
            raise ValueError("The game is not over yet.")

        rolls = [pins for frame in self._frames for pins in frame]
        total = sum(self._frames[-1])
        offset = 0

        for frame in self._frames[:-1]:
            frame_score = sum(frame)
            next_roll = offset + len(frame)
            if frame[0] == 10:
                frame_score += sum(rolls[next_roll:next_roll + 2])
            elif frame_score == 10:
                frame_score += rolls[next_roll]

            total += frame_score
            offset = next_roll

        return total
