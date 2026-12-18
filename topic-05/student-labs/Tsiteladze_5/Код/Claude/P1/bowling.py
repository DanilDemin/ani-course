"""Модуль bowling: подсчёт очков в кегельбане."""

from __future__ import annotations

__all__ = ["BowlingGame", "BowlingError"]

_FRAMES = 10
_PINS = 10


class BowlingError(Exception):
    """Базовое исключение для ошибок игры в кегельбан."""


class BowlingGame:
    """Игра в кегельбан из десяти фреймов.

    Использование::

        game = BowlingGame()
        for pins in rolls:
            game.roll(pins)
        total = game.score()
    """

    def __init__(self) -> None:
        """Создаёт новую игру без бросков."""
        self._rolls: list[int] = []
        # Состояние текущего фрейма (для фреймов 1-9).
        self._frame: int = 1  # номер текущего фрейма (1..10)
        self._first_in_frame: int | None = None  # первый бросок незавершённого фрейма
        # Брос$ок последнего фрейма.
        self._tenth: list[int] = []
        self._finished: bool = False

    # ------------------------------------------------------------------ roll
    def roll(self, pins: int) -> None:
        """Записывает бросок.

        :param pins: число сбитых кеглей (целое от 0 до 10).
        :raises TypeError: если ``pins`` не является целым числом.
        :raises ValueError: если число кеглей вне допустимого диапазона
            или превышает число оставшихся кеглей.
        :raises BowlingError: если игра уже завершена.
        """
        if isinstance(pins, bool) or not isinstance(pins, int):
            raise TypeError(
                f"Число кеглей должно быть целым числом, получено: {type(pins).__name__}"
            )
        if self._finished:
            raise BowlingError("Игра уже завершена: дополнительные броски недопустимы")
        if pins < 0:
            raise ValueError(f"Число сбитых кеглей не может быть отрицательным: {pins}")
        if pins > _PINS:
            raise ValueError(
                f"Нельзя сбить больше {_PINS} кеглей за один бросок: {pins}"
            )

        if self._frame < _FRAMES:
            self._roll_regular(pins)
        else:
            self._roll_tenth(pins)
        self._rolls.append(pins)

    def _roll_regular(self, pins: int) -> None:
        """Обрабатывает бросок в фреймах 1-9."""
        if self._first_in_frame is None:
            if pins == _PINS:  # страйк
                self._frame += 1
            else:
                self._first_in_frame = pins
        else:
            if self._first_in_frame + pins > _PINS:
                raise ValueError(
                    f"Во фрейме {self._frame} нельзя сбить больше {_PINS} кеглей: "
                    f"{self._first_in_frame} + {pins}"
                )
            self._first_in_frame = None
            self._frame += 1

    def _roll_tenth(self, pins: int) -> None:
        """Обрабатывает бросок в десятом фрейме."""
        t = self._tenth
        n = len(t)
        if n == 0:
            standing = _PINS
        elif n == 1:
            # После страйка кегли переставляются, иначе остаются оставшиеся.
            standing = _PINS if t[0] == _PINS else _PINS - t[0]
        else:  # n == 2: допускается только при страйке или спэре
            if t[0] == _PINS:
                # Страйк в первом броске: перед последним броском кегли
                # переставляются, если второй бросок тоже страйк.
                standing = _PINS if t[1] == _PINS else _PINS - t[1]
            else:
                standing = _PINS  # после спэра кегли переставляются
        if pins > standing:
            raise ValueError(
                f"В десятом фрейме осталось кеглей: {standing}, "
                f"нельзя сбить {pins}"
            )
        t.append(pins)
        n += 1
        if n == 2 and t[0] != _PINS and t[0] + t[1] < _PINS:
            self._finished = True  # открытый фрейм: бонусных бросков нет
        elif n == 3:
            self._finished = True

    # ----------------------------------------------------------------- score
    def score(self) -> int:
        """Возвращает итоговый счёт завершённой игры.

        :raises BowlingError: если игра ещё не завершена.
        """
        if not self._finished:
            raise BowlingError(
                "Игра не завершена: счёт можно получить только после всех бросков"
            )
        rolls = self._rolls
        total = 0
        i = 0
        for _ in range(_FRAMES - 1):
            if rolls[i] == _PINS:  # страйк
                total += _PINS + rolls[i + 1] + rolls[i + 2]
                i += 1
            elif rolls[i] + rolls[i + 1] == _PINS:  # спэр
                total += _PINS + rolls[i + 2]
                i += 2
            else:
                total += rolls[i] + rolls[i + 1]
                i += 2
        total += sum(rolls[i:])  # десятый фрейм — сумма его бросков
        return total

