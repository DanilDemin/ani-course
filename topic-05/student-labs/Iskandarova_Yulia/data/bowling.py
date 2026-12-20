
class BowlingGame:
    def __init__(self):
        self.rolls = []

    def roll(self, pins: int):
        # Проверяем корректность количества сбитых кеглей
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("Pins must be an integer")

        if pins < 0 or pins > 10:
            raise ValueError("Pins must be between 0 and 10")

        # Проверяем, не закончена ли игра
        if self.is_game_complete():
            raise ValueError("Game is already complete")

        # Проверяем, сколько кеглей осталось в текущем фрейме
        frame_rolls = self.get_current_frame_rolls()

        if len(frame_rolls) == 1:
            # Если первый бросок не был страйком,
            # второй бросок не может сбить больше оставшихся кеглей
            if frame_rolls[0] != 10:
                if frame_rolls[0] + pins > 10:
                    raise ValueError("Cannot knock down more than 10 pins in a frame")

        self.rolls.append(pins)

    def get_current_frame_rolls(self):
        """Возвращает броски текущего фрейма."""
        rolls = []
        index = 0
        frame = 0

        while frame < 10 and index < len(self.rolls):
            first = self.rolls[index]
            rolls = [first]
            index += 1

            if first == 10:
                frame += 1
                continue

            if index < len(self.rolls):
                rolls.append(self.rolls[index])
                index += 1

            frame += 1

        if frame == 10:
            return rolls

        return rolls

    def is_game_complete(self):
        """Проверяет, закончена ли игра."""
        index = 0

        for frame in range(10):
            if index >= len(self.rolls):
                return False

            first = self.rolls[index]
            index += 1

            if frame == 9:
                # В десятом фрейме возможны дополнительные броски
                if first == 10:
                    return len(self.rolls) >= index + 2

                if index >= len(self.rolls):
                    return False

                second = self.rolls[index]
                index += 1

                if first + second == 10:
                    return len(self.rolls) >= index + 1

                return True

            if first != 10:
                if index >= len(self.rolls):
                    return False
                index += 1

        return True

    def score(self) -> int:
        if not self.is_game_complete():
            raise ValueError("Game is not complete")

        total = 0
        index = 0

        for frame in range(10):
            first = self.rolls[index]

            if first == 10:
                # STRIKE: 10 + следующие два броска
                total += 10 + self.rolls[index + 1] + self.rolls[index + 2]
                index += 1

            else:
                second = self.rolls[index + 1]

                if first + second == 10:
                    # SPARE: 10 + следующий бросок
                    total += 10 + self.rolls[index + 2]
                else:
                    # OPEN FRAME: сумма двух бросков
                    total += first + second

                index += 2

        # Добавляем очки десятого фрейма отдельно,
        # поскольку его броски уже учитываются в обычном подсчёте.
        return total
