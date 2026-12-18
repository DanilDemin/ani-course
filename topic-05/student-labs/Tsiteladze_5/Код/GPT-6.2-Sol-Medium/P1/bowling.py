"""Модуль bowling.py для подсчёта очков в игре в боулинг."""

class BowlingGame:
    """Игра в боулинг из десяти фреймов с проверкой допустимости бросков."""

    def __init__(self) -> None:
        """Инициализирует новую игру."""
        self._frames: list[list[int]] = [[]]
        self._finished: bool = False

    def roll(self, pins: int) -> None:
        """Записывает очередной бросок.

        Args:
            pins: Количество сбитых кеглей.

        Raises:
            TypeError: Если pins не является целым числом.
            ValueError: Если количество сбитых кеглей недопустимо.
            RuntimeError: Если игра уже завершена.
        """
        if isinstance(pins, bool) or not isinstance(pins, int):
            raise TypeError("Количество сбитых кеглей должно быть целым числом.")

        if self._finished:
            raise RuntimeError("Игра уже завершена. Новые броски недопустимы.")

        if not 0 <= pins <= 10:
            raise ValueError("Количество сбитых кеглей должно быть от 0 до 10.")

        frame = self._frames[-1]
        available = self._available_pins()

        if pins > available:
            raise ValueError(
                f"Нельзя сбить {pins} кеглей: осталось только {available}."
            )

        frame.append(pins)

        if len(self._frames) < 10:
            if frame[0] == 10 or len(frame) == 2:
                self._frames.append([])
        else:
            if len(frame) == 2 and sum(frame) < 10:
                self._finished = True
            elif len(frame) == 3:
                self._finished = True

    def _available_pins(self) -> int:
        """Возвращает количество стоящих перед следующим броском кеглей."""
        frame = self._frames[-1]

        if not frame:
            return 10

        if len(self._frames) < 10:
            return 10 - frame[0]

        # Первый дополнительный бросок после страйка.
        if len(frame) == 1:
            return 10 if frame[0] == 10 else 10 - frame[0]

        # Последний бросок десятого фрейма.
        first, second = frame

        if first == 10:
            # После бонусного страйка кегли устанавливаются заново.
            return 10 if second == 10 else 10 - second

        if first + second == 10:
            # Единственный дополнительный бросок после спэра.
            return 10

        raise RuntimeError("Дополнительный бросок в этом фрейме недопустим.")

    def score(self) -> int:
        """Возвращает итоговое количество очков завершённой игры.

        Returns:
            Итоговый результат игры от 0 до 300 очков.

        Raises:
            RuntimeError: Если игра ещё не завершена.
        """
        if not self._finished:
            raise RuntimeError(
                "Невозможно подсчитать итоговый результат: игра не завершена."
            )

        rolls: list[int] = [
            pins
            for frame in self._frames
            for pins in frame
        ]

        total = 0
        index = 0

        for frame in self._frames[:9]:
            if frame[0] == 10:
                # Страйк: 10 плюс следующие два броска.
                total += 10 + rolls[index + 1] + rolls[index + 2]
            elif sum(frame) == 10:
                # Спэр: 10 плюс следующий бросок.
                total += 10 + rolls[index + 2]
            else:
                # Открытый фрейм: сумма двух бросков.
                total += sum(frame)

            index += len(frame)

        # Десятый фрейм: сумма всех его бросков без новых бонусов.
        total += sum(self._frames[9])

        return total
