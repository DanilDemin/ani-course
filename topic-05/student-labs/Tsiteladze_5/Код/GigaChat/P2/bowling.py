"""Модуль подсчёта очков в кегельбане (боулинг).

Класс BowlingGame реализует интерфейс roll(pins) / score() для
десятифреймовой партии: страйк и спэр в первых девяти фреймах дают
бонусы из реальных последующих бросков (включая броски десятого
фрейма); десятый фрейм допускает до трёх бросков без новых
дополнительных бросков, с расстановкой кеглей заново после страйка
и спэра. Нарушения правил и подсчёта вызывают исключения с
осмысленными сообщениями.
"""


class BowlingGame:
    """Игра в кегельбан: запись бросков и итоговый счёт завершённой партии."""

    _MAX_FRAMES = 10
    _PINS = 10

    def __init__(self) -> None:
        self._rolls: list[int] = []          # все броски подряд, в т.ч. 10-го фрейма
        self._frame: int = 1                 # текущий фрейм, 1..10
        self._first_roll: int | None = None  # первый бросок текущего фрейма 1..9
        self._tenth_phase: int = 0           # 0, 1, 2 — номер броска в 10-м фрейме
        self._tenth_strike: bool = False     # страйк первым броском 10-го фрейма
        self._tenth_second_strike: bool = False  # страйк вторым броском 10-го фрейма
        self._game_over: bool = False

    def roll(self, pins: int) -> None:
        """Записать один бросок, сбивший `pins` кеглей (0..10).

        Raises:
            TypeError: `pins` не является целым числом.
            ValueError: значение вне 0..10, бросок после завершения партии
                или сбито больше кеглей, чем стояло в текущем фрейме.
        """
        self._check_pins(pins)
        if self._game_over:
            raise ValueError("игра уже завершена: бросок после десятого фрейма")
        if self._frame <= 9:
            self._roll_open_frame(pins)
        else:
            self._roll_tenth(pins)

    def score(self) -> int:
        """Вернуть итоговый счёт завершённой партии.

        Бонусы страйков и спэров берутся из реальных последующих бросков,
        включая броски десятого фрейма; очки десятого фрейма — сумма его
        бросков (двух или трёх).

        Raises:
            ValueError: партия не завершена (не хватает бросков десятого
                фрейма или бонусных бросков для страйков/спэров).
        """
        if not self._game_over:
            raise ValueError(
                "игра не завершена: очки недоступны до конца десятого фрейма"
            )
        total = 0
        i = 0
        for _ in range(9):
            if self._rolls[i] == self._PINS:  # страйк
                total += self._PINS + self._rolls[i + 1] + self._rolls[i + 2]
                i += 1
            elif self._rolls[i] + self._rolls[i + 1] == self._PINS:  # спэр
                total += self._PINS + self._rolls[i + 2]
                i += 2
            else:
                total += self._rolls[i] + self._rolls[i + 1]
                i += 2
        total += sum(self._rolls[i:])
        return total

    # ------------------------------------------------------------------ #
    # Внутренние помощники
    # ------------------------------------------------------------------ #

    def _check_pins(self, pins: int) -> None:
        if isinstance(pins, bool) or not isinstance(pins, int):
            raise TypeError(
                f"число сбитых кеглей должно быть int, получено {type(pins).__name__}"
            )
        if pins < 0 or pins > self._PINS:
            raise ValueError(
                f"число сбитых кеглей должно быть от 0 до {self._PINS}, получено {pins}"
            )

    def _roll_open_frame(self, pins: int) -> None:
        if self._first_roll is None:
            self._first_roll = pins
            if pins == self._PINS:  # страйк закрывает фрейм 1..9
                self._rolls.append(pins)
                self._first_roll = None
                self._advance_frame()
        else:
            remaining = self._PINS - self._first_roll
            if pins > remaining:
                raise ValueError(
                    f"недопустимый бросок: во фрейме {self._frame} уже сбито "
                    f"{self._first_roll} кеглей, можно сбить не более {remaining}"
                )
            self._rolls.append(self._first_roll)
            self._rolls.append(pins)
            self._first_roll = None
            self._advance_frame()

    def _advance_frame(self) -> None:
        self._frame += 1
        if self._frame > self._MAX_FRAMES:
            self._game_over = True

    def _roll_tenth(self, pins: int) -> None:
        if self._tenth_phase == 0:
            self._rolls.append(pins)
            self._tenth_strike = pins == self._PINS
            self._tenth_phase = 1
        elif self._tenth_phase == 1:
            max_pins = self._PINS if self._tenth_strike else self._PINS - self._rolls[-1]
            if pins > max_pins:
                raise ValueError(
                    f"недопустимый бросок: во втором броске десятого фрейма можно "
                    f"сбить не более {max_pins} кеглей, получено {pins}"
                )
            self._rolls.append(pins)
            self._tenth_second_strike = self._tenth_strike and pins == self._PINS
            self._tenth_phase = 2
            if not self._tenth_strike and self._rolls[-2] + pins < self._PINS:
                self._game_over = True  # открытый десятый фрейм — конец партии
        else:  # третий (бонусный) бросок десятого фрейма
            if self._tenth_strike:
                max_pins = self._PINS if self._tenth_second_strike else self._PINS - self._rolls[-1]
            else:  # спэр: кегли перед бонусным броском ставятся заново
                max_pins = self._PINS
            if pins > max_pins:
                raise ValueError(
                    f"недопустимый бросок: в третьем броске десятого фрейма можно "
                    f"сбить не более {max_pins} кеглей, получено {pins}"
                )
            self._rolls.append(pins)
            self._tenth_phase = 3
            self._game_over = True
