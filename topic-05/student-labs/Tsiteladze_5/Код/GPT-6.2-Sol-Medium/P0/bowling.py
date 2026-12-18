class BowlingGame:
    """Игра в кегельбан из десяти фреймов."""

    def __init__(self) -> None:
        self._frames: list[list[int]] = [[] for _ in range(10)]
        self._current_frame = 0

    def roll(self, pins: int) -> None:
        """Записывает очередной бросок."""

        if type(pins) is not int:
            raise TypeError("Количество кеглей должно быть целым числом.")

        if not 0 <= pins <= 10:
            raise ValueError("Количество кеглей должно быть от 0 до 10.")

        if self._current_frame >= 10:
            raise RuntimeError("Игра уже завершена.")

        frame = self._frames[self._current_frame]
        available = self._available_pins()

        if pins > available:
            raise ValueError(
                f"Нельзя сбить {pins} кеглей: "
                f"осталось только {available}."
            )

        frame.append(pins)

        if self._is_frame_complete():
            self._current_frame += 1

    def _available_pins(self) -> int:
        """Возвращает число стоящих перед броском кеглей."""

        frame = self._frames[self._current_frame]

        if not frame:
            return 10

        # Первые девять фреймов.
        if self._current_frame < 9:
            return 10 - frame[0]

        # Второй бросок десятого фрейма.
        if len(frame) == 1:
            return 10 if frame[0] == 10 else 10 - frame[0]

        # Третий бросок после страйка.
        if frame[0] == 10:
            return 10 if frame[1] == 10 else 10 - frame[1]

        # Третий бросок после спэра.
        return 10

    def _is_frame_complete(self) -> bool:
        """Проверяет, завершён ли текущий фрейм."""

        frame = self._frames[self._current_frame]

        # Первые девять фреймов заканчиваются
        # после страйка или двух бросков.
        if self._current_frame < 9:
            return frame[0] == 10 or len(frame) == 2

        # В десятом фрейме необходимо минимум два броска.
        if len(frame) < 2:
            return False

        # Страйк или спэр дают право на третий бросок.
        if frame[0] == 10 or sum(frame[:2]) == 10:
            return len(frame) == 3

        # Открытый десятый фрейм.
        return True

    def score(self) -> int:
        """Возвращает итоговое количество очков."""

        if self._current_frame != 10:
            raise RuntimeError(
                "Нельзя подсчитать очки незавершённой игры."
            )

        # Объединяем все реальные броски в один список.
        rolls = [
            pins
            for frame in self._frames
            for pins in frame
        ]

        total = 0
        index = 0

        # Подсчитываем очки первых девяти фреймов.
        for frame in self._frames[:9]:

            if frame[0] == 10:
                # Страйк: 10 + два следующих броска.
                total += 10 + rolls[index + 1] + rolls[index + 2]

            elif sum(frame) == 10:
                # Спэр: 10 + следующий бросок.
                total += 10 + rolls[index + 2]

            else:
                # Открытый фрейм.
                total += sum(frame)

            index += len(frame)

        # Десятый фрейм: сумма всех его бросков.
        total += sum(self._frames[9])

        return total
