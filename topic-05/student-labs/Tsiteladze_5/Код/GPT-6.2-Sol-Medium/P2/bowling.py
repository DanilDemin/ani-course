class BowlingGame:
    """Игра в кегельбан из десяти фреймов с проверкой правил."""

    def __init__(self) -> None:
        """Создаёт новую игру без зарегистрированных бросков."""
        self._frames: list[list[int]] = [[] for _ in range(10)]
        self._current_frame: int = 0

    def roll(self, pins: int) -> None:
        """Регистрирует очередной бросок.

        Args:
            pins: количество сбитых кеглей.

        Raises:
            TypeError: количество кеглей не является целым числом.
            ValueError: количество сбитых кеглей недопустимо.
            RuntimeError: игра уже завершена.
        """
        if isinstance(pins, bool) or not isinstance(pins, int):
            raise TypeError("Количество сбитых кеглей должно быть целым числом.")

        if not 0 <= pins <= 10:
            raise ValueError("Количество сбитых кеглей должно быть от 0 до 10.")

        if self._current_frame == 10:
            raise RuntimeError("Игра уже завершена. Бросок невозможен.")

        frame = self._frames[self._current_frame]
        available = self._available_pins()

        if pins > available:
            raise ValueError(
                f"Нельзя сбить {pins} кеглей: осталось только {available}."
            )

        frame.append(pins)

        if self._current_frame < 9:
            if frame[0] == 10 or len(frame) == 2:
                self._current_frame += 1
        elif self._tenth_frame_complete():
            self._current_frame += 1

    def score(self) -> int:
        """Возвращает итоговое количество очков завершённой игры.

        Raises:
            RuntimeError: игра ещё не завершена.
        """
        if self._current_frame != 10:
            raise RuntimeError("Нельзя подсчитать очки незавершённой игры.")

        rolls = [pins for frame in self._frames for pins in frame]
        total = 0
        index = 0

        for frame in self._frames[:9]:
            if frame[0] == 10:
                # Страйк: 10 очков и два следующих броска.
                total += 10 + rolls[index + 1] + rolls[index + 2]
            elif sum(frame) == 10:
                # Спэр: 10 очков и следующий бросок.
                total += 10 + rolls[index + 2]
            else:
                # Открытый фрейм: сумма двух бросков.
                total += sum(frame)

            index += len(frame)

        # Десятый фрейм: сумма основных и бонусных бросков.
        total += sum(self._frames[9])

        return total

    def _available_pins(self) -> int:
        """Возвращает количество кеглей перед следующим броском."""
        frame = self._frames[self._current_frame]

        if not frame:
            return 10

        if self._current_frame < 9:
            return 10 - frame[0]

        # Второй бросок десятого фрейма.
        if len(frame) == 1:
            return 10 if frame[0] == 10 else 10 - frame[0]

        # Третий бросок десятого фрейма после страйка.
        if frame[0] == 10:
            return 10 if frame[1] == 10 else 10 - frame[1]

        # Третий бросок десятого фрейма после спэра.
        if frame[0] + frame[1] == 10:
            return 10

        raise RuntimeError("Дополнительный бросок не предусмотрен правилами.")

    def _tenth_frame_complete(self) -> bool:
        """Проверяет, завершён ли десятый фрейм."""
        frame = self._frames[9]

        if len(frame) < 2:
            return False

        if len(frame) == 3:
            return True

        # Страйк требует двух бонусных бросков,
        # спэр — одного бонусного броска.
        if frame[0] == 10 or frame[0] + frame[1] == 10:
            return False

        # Открытый фрейм заканчивается после двух бросков.
        return True
