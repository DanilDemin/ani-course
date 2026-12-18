"""Подсчёт очков в кегельбане."""

FRAMES = 10
PINS = 10


class BowlingGame:
    def __init__(self):
        self._rolls = []          # все броски игры
        self._frame = 1           # номер текущего фрейма (1..10)
        self._frame_rolls = []    # броски текущего фрейма
        self._finished = False

    def roll(self, pins: int) -> None:
        if isinstance(pins, bool) or not isinstance(pins, int):
            raise TypeError(f"Число кеглей должно быть целым, получено: {pins!r}")
        if self._finished:
            raise ValueError("Игра уже завершена: бросать больше нельзя")
        if pins < 0:
            raise ValueError(f"Число сбитых кеглей не может быть отрицательным: {pins}")
        if pins > PINS:
            raise ValueError(f"За бросок нельзя сбить больше {PINS} кеглей: {pins}")

        if self._frame < FRAMES:
            self._roll_regular(pins)
        else:
            self._roll_last(pins)

    def _roll_regular(self, pins: int) -> None:
        fr = self._frame_rolls
        if fr and fr[0] + pins > PINS:
            raise ValueError(
                f"Во фрейме {self._frame} сбито больше {PINS} кеглей: {fr[0]} + {pins}"
            )
        fr.append(pins)
        self._rolls.append(pins)
        if pins == PINS or len(fr) == 2:   # страйк или второй бросок
            self._frame += 1
            self._frame_rolls = []

    def _roll_last(self, pins: int) -> None:
        fr = self._frame_rolls
        n = len(fr)
        if n == 1:
            # после страйка кегли переставлены, иначе остаются только оставшиеся
            if fr[0] < PINS and fr[0] + pins > PINS:
                raise ValueError(
                    f"В десятом фрейме сбито больше {PINS} кеглей: {fr[0]} + {pins}"
                )
        elif n == 2:
            first, second = fr
            if first == PINS:
                # кегли переставлены только если вторым броском был страйк
                if second < PINS and second + pins > PINS:
                    raise ValueError(
                        "В бонусном броске десятого фрейма сбито больше кеглей, "
                        f"чем осталось: {second} + {pins}"
                    )
            # после спэра кегли переставлены — любое число до 10

        fr.append(pins)
        self._rolls.append(pins)

        n = len(fr)
        if n == 3:
            self._finished = True
        elif n == 2 and fr[0] != PINS and fr[0] + fr[1] < PINS:
            self._finished = True      # открытый фрейм — бонусов нет

    def score(self) -> int:
        if not self._finished:
            raise ValueError("Игра ещё не завершена: результат подсчитать нельзя")

        rolls = self._rolls
        total = 0
        i = 0
        for _ in range(FRAMES):
            if rolls[i] == PINS:                          # страйк
                total += PINS + rolls[i + 1] + rolls[i + 2]
                i += 1
            elif rolls[i] + rolls[i + 1] == PINS:         # спэр
                total += PINS + rolls[i + 2]
                i += 2
            else:                                         # открытый фрейм
                total += rolls[i] + rolls[i + 1]
                i += 2
        return total
