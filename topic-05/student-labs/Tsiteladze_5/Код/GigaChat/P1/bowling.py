"""Модуль подсчёта очков в кегельбане (боулинг).

Предоставляет класс :class:`BowlingGame`, который записывает броски
(:meth:`BowlingGame.roll`) и считает итог завершённой игры
(:meth:`BowlingGame.score`).
"""

from __future__ import annotations

from enum import Enum


class _State(Enum):
    """Состояние игры: какой бросок ожидается следующим."""

    FRAME_FIRST = 1            # первый бросок фрейма 1-9
    FRAME_SECOND = 2           # второй бросок фрейма 1-9 (первый < 10)
    TEN_FIRST = 3              # первый бросок десятого фрейма
    TEN_SECOND = 4             # второй бросок десятого фрейма (первый < 10)
    TEN_STRIKE_SECOND = 5      # второй бросок десятого фрейма после страйка (кегли заново)
    TEN_STRIKE_THIRD_OPEN = 6  # третий бросок после страйка, второй < 10 (по оставшимся кеглям)
    TEN_STRIKE_THIRD_STRIKE = 7  # третий бросок после двух страйков (кегли заново)
    TEN_SPARE_BONUS = 8        # бонусный бросок после спэра в десятом фрейме (кегли заново)
    DONE = 9                   # игра завершена


class BowlingGame:
    """Одна игра в кегельбан: десять фреймов, правила страйков и спэров.

    Броски записываются методом :meth:`roll`, итог считается методом
    :meth:`score` только после полного завершения игры (включая
    дополнительные броски десятого фрейма). Нарушение правил игры или
    попытка подсчёта незавершённой игры вызывают :class:`ValueError`,
    некорректный аргумент :meth:`roll` — :class:`TypeError` или
    :class:`ValueError` с понятным сообщением.
    """

    def __init__(self) -> None:
        self._rolls: list[int] = []
        self._state: _State = _State.FRAME_FIRST
        self._first: int = 0  # первый бросок текущего незакрытого фрейма

    def roll(self, pins: int) -> None:
        """Записать один бросок, сбивший ``pins`` кеглей.

        :param pins: число сбитых кеглей, от 0 до 10 включительно.
        :raises TypeError: если ``pins`` не целое число.
        :raises ValueError: если ``pins`` вне диапазона 0-10, нарушено
            правило «не больше десяти кеглей за фрейм/бросок по
            оставшимся кеглям», либо игра уже завершена.
        """
        if type(pins) is not int:
            raise TypeError(
                f"pins must be an int, got {type(pins).__name__}"
            )
        if not 0 <= pins <= 10:
            raise ValueError(
                f"pins must be between 0 and 10 inclusive, got {pins}"
            )

        match self._state:
            case _State.FRAME_FIRST:
                # Первый бросок фрейма 1-9: страйк закрывает фрейм.
                self._rolls.append(pins)
                if pins == 10:
                    self._advance_frame()
                else:
                    self._first = pins
                    self._state = _State.FRAME_SECOND

            case _State.FRAME_SECOND:
                # Второй бросок фрейма 1-9: по оставшимся кеглям.
                if self._first + pins > 10:
                    raise ValueError(
                        f"frame sum exceeds 10: first roll {self._first}, "
                        f"second roll {pins}"
                    )
                self._rolls.append(pins)
                self._advance_frame()

            case _State.TEN_FIRST:
                # Первый бросок десятого фрейма.
                self._rolls.append(pins)
                if pins == 10:
                    self._state = _State.TEN_STRIKE_SECOND
                else:
                    self._first = pins
                    self._state = _State.TEN_SECOND

            case _State.TEN_SECOND:
                # Второй бросок десятого фрейма после открытого первого.
                if self._first + pins > 10:
                    raise ValueError(
                        f"tenth frame sum exceeds 10: first roll "
                        f"{self._first}, second roll {pins}"
                    )
                self._rolls.append(pins)
                if self._first + pins == 10:
                    self._state = _State.TEN_SPARE_BONUS
                else:
                    self._state = _State.DONE

            case _State.TEN_STRIKE_SECOND:
                # Первый бонусный бросок после страйка: кегли заново.
                self._rolls.append(pins)
                if pins == 10:
                    self._state = _State.TEN_STRIKE_THIRD_STRIKE
                else:
                    self._first = pins
                    self._state = _State.TEN_STRIKE_THIRD_OPEN

            case _State.TEN_STRIKE_THIRD_OPEN:
                # Последний бонусный бросок по оставшимся кеглям.
                if self._first + pins > 10:
                    raise ValueError(
                        f"tenth frame bonus sum exceeds 10: previous roll "
                        f"{self._first}, bonus roll {pins}"
                    )
                self._rolls.append(pins)
                self._state = _State.DONE

            case _State.TEN_STRIKE_THIRD_STRIKE:
                # Последний бонусный бросок после бонусного страйка:
                # кегли заново.
                self._rolls.append(pins)
                self._state = _State.DONE

            case _State.TEN_SPARE_BONUS:
                # Единственный бонусный бросок после спэра: кегли заново.
                self._rolls.append(pins)
                self._state = _State.DONE

            case _State.DONE:
                raise ValueError(
                    "game is already over: no more rolls are allowed"
                )

    def score(self) -> int:
        """Вернуть итоговый результат завершённой игры.

        :return: суммарные очки за десять фреймов с бонусами.
        :raises ValueError: если игра ещё не завершена (не все фреймы и
            положенные дополнительные броски отыграны).
        """
        if self._state is not _State.DONE:
            raise ValueError(
                "cannot score an incomplete game: all ten frames and "
                "their bonus rolls must be played first"
            )

        total = 0
        i = 0
        for _ in range(9):
            if self._rolls[i] == 10:
                # Страйк: 10 плюс два следующих реальных броска.
                total += 10 + self._rolls[i + 1] + self._rolls[i + 2]
                i += 1
            else:
                frame_sum = self._rolls[i] + self._rolls[i + 1]
                if frame_sum == 10:
                    # Спэр: 10 плюс следующий реальный бросок.
                    total += 10 + self._rolls[i + 2]
                else:
                    total += frame_sum
                i += 2

        # Десятый фрейм: просто сумма его бросков (два или три).
        total += sum(self._rolls[i:])
        return total

    def _advance_frame(self) -> None:
        """Перейти к следующему фрейму после закрытия текущего."""
        self._first = 0
        if len(self._rolls) >= 9:
            # Девятый фрейм закрыт — начинается десятый.
            self._state = _State.TEN_FIRST
        else:
            self._state = _State.FRAME_FIRST
