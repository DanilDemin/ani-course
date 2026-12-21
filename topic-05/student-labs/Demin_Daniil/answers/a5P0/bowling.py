class BowlingGame:
    def __init__(self):
        self._frames = [[]]

    def _finished(self):
        if len(self._frames) < 10:
            return False
        last = self._frames[-1]
        return len(last) == 3 or (len(last) == 2 and sum(last) < 10)

    def roll(self, pins: int) -> None:
        if self._finished():
            raise ValueError("Игра уже завершена")
        if type(pins) is not int or not 0 <= pins <= 10:
            raise ValueError("Число сбитых кеглей должно быть целым от 0 до 10")

        frame = self._frames[-1]
        standing = 10
        if len(frame) == 1:
            if frame[0] != 10:
                standing -= frame[0]
        elif len(frame) == 2:
            # После страйка и неполного первого бонусного броска
            # второй бонусный бросок добивает оставшиеся кегли.
            if frame[0] == 10 and frame[1] != 10:
                standing -= frame[1]

        if pins > standing:
            raise ValueError(f"На дорожке осталось только {standing} кеглей")

        frame.append(pins)
        if len(self._frames) < 10 and (pins == 10 or len(frame) == 2):
            self._frames.append([])

    def score(self) -> int:
        if not self._finished():
            raise ValueError("Нельзя подсчитать итоговый счёт до конца игры")

        rolls = [pins for frame in self._frames for pins in frame]
        total = 0
        i = 0
        for frame in self._frames[:9]:
            if sum(frame) == 10:
                # Страйк и спэр занимают по три броска с учётом бонусов.
                total += sum(rolls[i:i + 3])
            else:
                total += sum(frame)
            i += len(frame)

        return total + sum(self._frames[-1])
