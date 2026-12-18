"""Модуль bowling: подсчёт очков в кегельбане."""

from __future__ import annotations

from typing import List


class BowlingGame:
    """Игра в кегельбан из десяти фреймов.

    Использование:
        game = BowlingGame()
        game.roll(10)
        ...
        total = game.score()
    """

    _FRAMES: int = 10
    _PINS: int = 10

    def __init__(self) -> None:
        """Создаёт новую игру без бросков."""
        self._rolls: List[int] = []
        # Состояние разбора бросков по фреймам.
        self._frame: int = 1  # номер текущего фрейма (1..10), 11 — игра окончена
        self._ball_in_frame: int = 0  # сколько бросков уже сделано во фрейме
        self._standing: int = self._PINS  # кегли, стоящие перед следующим броском
        self._finished: bool = False
        self._tenth: List[int] = []  # броски десятого фрейма

    def roll(self, pins: int) -> None:
        """Записывает бросок, сбивший ``pins`` кеглей.

        Args:
            pins: число сбитых кеглей.

        Raises:
            TypeError: если ``pins`` не целое число.
            ValueError: если ``pins`` отрицательно или больше числа
                стоящих кеглей.
            RuntimeError: если игра уже завершена.
        """
        if isinstance(pins, bool) or not isinstance(pins, int):
            raise TypeError(
                f"Число сбитых кеглей должно быть целым числом, получено: {type(pins).__name__}"
            )
        if self._finished:
            raise RuntimeError("Игра уже завершена: дополнительные броски недопустимы")
        if pins < 0:
            raise ValueError(f"Число сбитых кеглей не может быть отрицательным: {pins}")
        if pins > self._standing:
            raise ValueError(
                f"Нельзя сбить {pins} кеглей: стоит только {self._standing}"
            )

        self._rolls.append(pins)

        if self._frame < self._FRAMES:
            self._advance_regular_frame(pins)
        else:
            self._advance_tenth_frame(pins)

    def _advance_regular_frame(self, pins: int) -> None:
        """Обновляет состояние после броска в одном из первых девяти фреймов."""
        self._ball_in_frame += 1
        self._standing -= pins
        if pins == self._PINS or self._ball_in_frame == 2:
            self._frame += 1
            self._ball_in_frame = 0
            self._standing = self._PINS

    def _advance_tenth_frame(self, pins: int) -> None:
        """Обновляет состояние после броска в десятом фрейме."""
        self._tenth.append(pins)
        n = len(self._tenth)
        first = self._tenth[0]

        if n == 1:
            self._standing = self._PINS if pins == self._PINS else self._PINS - pins
        elif n == 2:
            if first == self._PINS:
                # Бонусный бросок после страйка: стойка заново или остаток.
                self._standing = (
                    self._PINS if pins == self._PINS else self._PINS - pins
                )
            elif first + pins == self._PINS:
                # Спэр: стойка заново для единственного бонусного броска.
                self._standing = self._PINS
            else:
                self._finished = True
        else:  # n == 3
            self._finished = True

    def score(self) -> int:
        """Возвращает итоговый результат завершённой игры.

        Returns:
            Сумма очков за все десять фреймов.

        Raises:
            RuntimeError: если игра ещё не завершена.
        """
        if not self._finished:
            raise RuntimeError(
                "Игра не завершена: нельзя посчитать итоговый результат"
            )

        rolls = self._rolls
        total = 0
        i = 0
        for _ in range(self._FRAMES - 1):
            if rolls[i] == self._PINS:  # страйк
                total += self._PINS + rolls[i + 1] + rolls[i + 2]
                i += 1
            elif rolls[i] + rolls[i + 1] == self._PINS:  # спэр
                total += self._PINS + rolls[i + 2]
                i += 2
            else:
                total += rolls[i] + rolls[i + 1]
                i += 2

        total += sum(rolls[i:])  # десятый фрейм — сумма его бросков
        return total

