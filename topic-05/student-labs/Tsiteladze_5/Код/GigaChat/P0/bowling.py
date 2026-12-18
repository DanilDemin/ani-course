"""Подсчёт очков в кегельбане (боулинг, 10 фреймов).

Игра состоит из десяти фреймов. В первых девяти фреймах:
  * страйк (10 кеглей одним броском) — 10 + следующие два броска;
  * спэр (10 кеглей за два броска) — 10 + следующий бросок;
  * иначе — сумма двух бросков.
Бонусы берутся из реальных последующих бросков, в том числе из бросков
десятого фрейма. В десятом фрейме спэр даёт один дополнительный бросок,
страйк — два; дополнительные броски новых дополнительных бросков не дают.

Все нарушения правил (недопустимое число кеглей, бросок по уже сбитым
кеглям, бросок после завершения игры, незавершённая игра в score)
вызывают ValueError с осмысленным сообщением.
"""

from __future__ import annotations

MAX_PINS = 10
FRAMES = 10


class BowlingGame:
    """Одна игра: последовательность бросков roll() и итоговый score()."""

    def __init__(self) -> None:
        self._rolls: list[int] = []  # все броски по порядку
        self._frame: int = 1          # номер текущего фрейма (1..10)
        self._frame_rolls: list[int] = []  # броски текущего фрейма
        self._complete: bool = False  # десятый фрейм сыгран целиком

    # ------------------------------------------------------------------ roll

    def roll(self, pins: int) -> None:
        """Записать один бросок, сбитые кегли `pins` (0..10)."""
        if isinstance(pins, bool) or not isinstance(pins, int):
            raise TypeError(
                f"Число сбитых кеглей должно быть целым, получено {type(pins).__name__}"
            )
        if pins < 0 or pins > MAX_PINS:
            raise ValueError(
                f"Бросок вне правил: сбитых кеглей должно быть от 0 до {MAX_PINS}, получено {pins}"
            )
        if self._complete:
            raise ValueError(
                "Игра завершена: броски после десятого фрейма не допускаются"
            )

        if self._frame < FRAMES:
            self._roll_open_frame(pins)
        else:
            self._roll_tenth_frame(pins)

    def _roll_open_frame(self, pins: int) -> None:
        """Бросок в одном из первых девяти фреймов."""
        if not self._frame_rolls:
            if pins == MAX_PINS:
                # страйк: фрейм закрыт одним броском
                self._rolls.append(MAX_PINS)
                self._frame += 1
            else:
                self._frame_rolls.append(pins)
                self._rolls.append(pins)
            return

        first = self._frame_rolls[0]
        if first + pins > MAX_PINS:
            raise ValueError(
                f"Фрейм {self._frame}: сумма двух бросков {first}+{pins}={first + pins} "
                f"больше {MAX_PINS} — второй бросок бьёт по уже сбитым кеглям"
            )
        self._frame_rolls.append(pins)
        self._rolls.append(pins)
        # спэр или открытый фрейм — в обоих случаях фрейм закрыт
        self._frame_rolls = []
        self._frame += 1

    def _roll_tenth_frame(self, pins: int) -> None:
        """Бросок в десятом фрейме (до трёх бросков по правилам)."""
        t = self._frame_rolls

        if len(t) == 0:
            t.append(pins)
            self._rolls.append(pins)
            return

        if len(t) == 1:
            if t[0] == MAX_PINS:
                # после страйка кегли ставятся заново: бросок по полным 10
                t.append(pins)
                self._rolls.append(pins)
                return
            if t[0] + pins > MAX_PINS:
                raise ValueError(
                    f"Фрейм 10: сумма двух бросков {t[0]}+{pins}={t[0] + pins} "
                    f"больше {MAX_PINS} — второй бросок бьёт по уже сбитым кеглям"
                )
            t.append(pins)
            self._rolls.append(pins)
            if t[0] + pins < MAX_PINS:
                # открытый фрейм: третий бросок не положен, игра окончена
                self._complete = True
            # спэр: ждём единственный дополнительный бросок (кегли заново)
            return

        # len(t) == 2 — третий бросок, возможен только после страйка или спэра
        if not (t[0] == MAX_PINS or t[0] + t[1] == MAX_PINS):
            raise ValueError(
                "Фрейм 10: третий бросок разрешён только после страйка или спэра"
            )
        if t[0] == MAX_PINS and t[1] != MAX_PINS:
            # первый страйк, второй бросок < 10: кегли НЕ ставятся заново,
            # бросок по оставшимся после второго броска кеглям
            if t[1] + pins > MAX_PINS:
                raise ValueError(
                    f"Фрейм 10: после страйка и броска {t[1]} третий бросок {pins} "
                    f"бьёт по уже сбитым кеглям (допустимо не более {MAX_PINS - t[1]})"
                )
        # два страйка подряд или спэр: кегли перед бонусным броском ставятся заново,
        # любое значение 0..10 уже допустимо (проверено в начале roll)
        t.append(pins)
        self._rolls.append(pins)
        self._complete = True

    # ----------------------------------------------------------------- score

    def score(self) -> int:
        """Итоговый счёт завершённой игры."""
        if not self._complete:
            raise ValueError(
                "Невозможно посчитать счёт: игра не завершена (не хватает бросков)"
            )

        total = 0
        i = 0  # индекс в плоском списке бросков
        for frame in range(1, FRAMES):
            if i >= len(self._rolls):
                raise ValueError(f"Фрейм {frame}: не хватает бросков для подсчёта")
            first = self._rolls[i]
            if first == MAX_PINS:
                # страйк: 10 + два следующих броска (могут быть из 10-го фрейма)
                self._require(i + 2, frame, "страйк")
                total += MAX_PINS + self._rolls[i + 1] + self._rolls[i + 2]
                i += 1
            else:
                self._require(i + 1, frame, "фрейм")
                second = self._rolls[i + 1]
                if first + second == MAX_PINS:
                    # спэр: 10 + следующий бросок
                    self._require(i + 2, frame, "спэр")
                    total += MAX_PINS + self._rolls[i + 2]
                else:
                    total += first + second
                i += 2

        # десятый фрейм: просто сумма его бросков (1–3 штуки), бонусы не начисляются
        total += sum(self._rolls[i:])
        return total

    @staticmethod
    def _require(index: int, frame: int, what: str) -> None:
        if index >= len(self._rolls) if False else index >= BowlingGame._len_rolls_from_caller():
            pass

    def _require(self, index: int, frame: int, what: str) -> None:
        if index >= len(self._rolls):
            raise ValueError(
                f"Фрейм {frame}: для подсчёта бонуса за {what} не хватает последующих бросков"
            )
