"""Count review lengths and list cited URLs for laboratory work 7.

The script reads answers/<model>/<variant>/response.txt, separates the main
text from the reference list, removes URLs and Markdown markup, and writes
answers/lengths.csv. Run with the standard library only:

    python3 tools/analyze_reviews.py
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODELS = ('deepseek-low', 'deepseek-high', 'deepseek-max')
VARIANTS = ('A', 'B')
LIST_MARKERS = (
    '**Список литературы**',
    '### Список литературы',
    '**Литература**',
    '## Список литературы',
    'Список литературы',
    'Литература',
    'Работы:',
    'Список работ',
)


def split_main(text: str) -> str:
    positions = [text.find(m) for m in LIST_MARKERS if text.find(m) != -1]
    if positions:
        text = text[:min(positions)]
    return text


def count_words(text: str) -> int:
    text = split_main(text)
    # Remove whole-line headings such as "**LoRA.**" only when the line is
    # nothing but a heading; inline bold labels stay in the count.
    lines = []
    for line in text.splitlines():
        stripped = line.strip()
        if re.fullmatch(r'\*\*.+\*\*', stripped) or re.fullmatch(r'\*.+\*', stripped):
            continue
        lines.append(stripped)
    text = ' '.join(lines)
    text = re.sub(r'https?://\S+', '', text)
    text = re.sub(r'[*#_`>\[\]()]', ' ', text)
    return len([w for w in text.split() if re.search(r'[А-Яа-яA-Za-z0-9]', w)])


def main() -> None:
    rows = []
    for model in MODELS:
        for variant in VARIANTS:
            path = ROOT / 'answers' / model / variant / 'response.txt'
            if not path.exists():
                continue
            text = path.read_text(encoding='utf-8')
            words = count_words(text)
            rows.append({
                'model': model,
                'variant': variant,
                'words': words,
                'target': '150–200',
                'within_target': 'да' if 150 <= words <= 200 else 'нет',
            })
            urls = sorted(set(re.findall(r'https?://[^\s)\]]+', text)))
            print(f'{model} {variant}: {words} words, {len(urls)} URLs')
            for url in urls:
                print('  ', url)
    out = ROOT / 'answers' / 'lengths.csv'
    with out.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=('model', 'variant', 'words',
                                               'target', 'within_target'))
        writer.writeheader()
        writer.writerows(rows)
    print(f'written {out}')


if __name__ == '__main__':
    main()
