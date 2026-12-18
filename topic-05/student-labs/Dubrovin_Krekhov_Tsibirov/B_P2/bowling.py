"""Реализация игры в боулинг."""


class BowlingGame:
    """Регистрирует броски и вычисляет итог игры."""

    def __init__(self) -> None:
        self._frames: list[list[int]] = [[]]

    def roll(self, pins: int) -> None:
        """Зарегистрировать один бросок."""
        if type(pins) is not int:
            raise TypeError("Количество кеглей должно быть целым")
        if not 0 <= pins <= 10:
            raise ValueError("Количество кеглей должно быть от 0 до 10")
        if self._complete():
            raise ValueError("Игра завершена")
        frame = self._frames[-1]
        if len(self._frames) < 10:
            if sum(frame) + pins > 10:
                raise ValueError("Во фрейме доступно только 10 кеглей")
            frame.append(pins)
            if pins == 10 or len(frame) == 2:
                self._frames.append([])
        else:
            self._final_roll(frame, pins)

    @staticmethod
    def _final_roll(frame: list[int], pins: int) -> None:
        if len(frame) == 1 and frame[0] != 10 and frame[0] + pins > 10:
            raise ValueError("Превышен лимит кеглей десятого фрейма")
        if (len(frame) == 2 and frame[0] == 10
                and frame[1] != 10 and frame[1] + pins > 10):
            raise ValueError("Превышен лимит кеглей на бонусной стойке")
        frame.append(pins)

    def _complete(self) -> bool:
        if len(self._frames) != 10:
            return False
        frame = self._frames[-1]
        return len(frame) == 3 or (len(frame) == 2 and sum(frame) < 10)

    def score(self) -> int:
        """Вернуть итоговый счёт завершённой игры."""
        if not self._complete():
            raise ValueError("Игра ещё не завершена")
        rolls = [pin for frame in self._frames for pin in frame]
        result = offset = 0
        for _ in range(9):
            first, second = rolls[offset:offset + 2]
            if first == 10:
                result += sum(rolls[offset:offset + 3])
                offset += 1
            else:
                result += first + second
                if first + second == 10:
                    result += rolls[offset + 2]
                offset += 2
        return result + sum(rolls[offset:])
