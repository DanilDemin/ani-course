"""ROUGE-1 и ROUGE-L для английских аннотаций, без стемминга."""
from collections import Counter
from pathlib import Path
import re


def tokens(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def scores(reference, answer):
    a, b = tokens(reference), tokens(answer)
    if not a or not b:
        raise ValueError("Пустая аннотация")
    common = sum((Counter(a) & Counter(b)).values())
    # Длина общей подпоследовательности для каждого префикса ответа.
    row = [0] * (len(b) + 1)
    for word in a:
        prev, row = row, [0]
        for j, other in enumerate(b):
            row.append(prev[j] + 1 if word == other else max(row[-1], prev[j+1]))
    return 2 * common / (len(a)+len(b)), 2 * row[-1] / (len(a)+len(b))


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    reference = (root / "reference.txt").read_text(encoding="utf-8")
    files = sorted((root / "answers").glob("*.txt"))
    if not files:
        raise SystemExit("Поместите ответы в answers/*.txt")
    print("Модель | Слов | ROUGE-1 F1 | ROUGE-L F1")
    for path in files:
        answer = path.read_text(encoding="utf-8")
        r1, rl = scores(reference, answer)
        words = len(re.findall(r"[A-Za-z0-9]+(?:[.’'-][A-Za-z0-9]+)*", answer))
        print(f"{path.stem} | {words} | {r1:.2%} | {rl:.2%}")
