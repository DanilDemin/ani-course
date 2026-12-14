"""Build the laboratory work 7 report for Frolov Ivan.

Reads prompts, preserved responses and CSV tables from the project and writes
the PDF report in the same academic style as laboratory work 6. Run with
reportlab installed, for example:

    UV_CACHE_DIR=../.tmp/uv-cache uv run --with reportlab python tools/build_report.py
"""
from __future__ import annotations

import csv
import html
import re
import shutil
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (PageBreak, Paragraph, SimpleDocTemplate, Spacer,
                                Table, TableStyle)

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / 'Отчёт_ЛР7_Фролов.pdf'
ALT_OUTPUT = ROOT / 'report.pdf'
FONT_DIR = Path('/tmp/lab5-times-fonts')
if not FONT_DIR.exists():
    FONT_DIR = Path('/usr/share/fonts/truetype/dejavu')

font_files = {
    'Body': ('Times.TTF', 'DejaVuSerif.ttf'),
    'Bold': ('Timesbd.TTF', 'DejaVuSerif-Bold.ttf'),
    'Italic': ('Timesi.TTF', 'DejaVuSerif-Italic.ttf'),
}
for name, (times, dejavu) in font_files.items():
    path = FONT_DIR / times
    if not path.exists():
        path = FONT_DIR / dejavu
    pdfmetrics.registerFont(TTFont(name, str(path)))
pdfmetrics.registerFontFamily('Body', normal='Body', bold='Bold',
                              italic='Italic', boldItalic='Bold')
_DEJAVU = Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
pdfmetrics.registerFont(TTFont('DejaVu', str(_DEJAVU)))

def mark_html(mark: str) -> str:
    if mark in ('✓', '×'):
        return f'<font name="DejaVu">{mark}</font>'
    return html.escape(mark)

styles = getSampleStyleSheet()
styles.add(ParagraphStyle('Body14', fontName='Body', fontSize=14, leading=21,
                          firstLineIndent=12.5 * mm, alignment=TA_JUSTIFY,
                          spaceAfter=0, splitLongWords=1, allowWidows=0,
                          allowOrphans=0))
styles.add(ParagraphStyle('BodySmall', fontName='Body', fontSize=11.5, leading=17,
                          alignment=TA_JUSTIFY, spaceAfter=6, splitLongWords=1))
styles.add(ParagraphStyle('H1', fontName='Bold', fontSize=14, leading=21,
                          alignment=TA_CENTER, spaceBefore=0, spaceAfter=12,
                          keepWithNext=True))
styles.add(ParagraphStyle('TitleLine', fontName='Bold', fontSize=14, leading=21,
                          alignment=TA_CENTER, spaceAfter=0, spaceBefore=0))
styles.add(ParagraphStyle('H2', fontName='Bold', fontSize=14, leading=21,
                          firstLineIndent=12.5 * mm, spaceBefore=10,
                          spaceAfter=6, keepWithNext=True))
styles.add(ParagraphStyle('H3', fontName='Bold', fontSize=12, leading=18,
                          spaceBefore=8, spaceAfter=4, keepWithNext=True))
styles.add(ParagraphStyle('Caption', fontName='Body', fontSize=12, leading=18,
                          alignment=TA_LEFT, spaceBefore=10, spaceAfter=6,
                          keepWithNext=True))
styles.add(ParagraphStyle('TableText', fontName='Body', fontSize=8.4, leading=10.2,
                          alignment=TA_LEFT, splitLongWords=1))
styles.add(ParagraphStyle('TableTextSmall', fontName='Body', fontSize=7.5,
                          leading=9.0, alignment=TA_LEFT, splitLongWords=1))
styles.add(ParagraphStyle('TableHeader', parent=styles['TableText'],
                          fontName='Bold', alignment=TA_LEFT))
styles.add(ParagraphStyle('TableHeaderSmall', parent=styles['TableTextSmall'],
                          fontName='Bold', alignment=TA_LEFT))
styles.add(ParagraphStyle('Source', fontName='Body', fontSize=11.5, leading=16,
                          alignment=TA_LEFT, spaceAfter=7, leftIndent=18,
                          firstLineIndent=-18, splitLongWords=1))
styles.add(ParagraphStyle('Prompt', fontName='Body', fontSize=11.5, leading=16,
                          alignment=TA_JUSTIFY, spaceAfter=6, splitLongWords=1))
styles.add(ParagraphStyle('Appendix', fontName='Body', fontSize=9.3, leading=12,
                          alignment=TA_JUSTIFY, spaceAfter=5, splitLongWords=1))
styles.add(ParagraphStyle('AppendixTable', fontName='Body', fontSize=7.8,
                          leading=9.4, alignment=TA_LEFT, splitLongWords=1))
styles.add(ParagraphStyle('AppendixItem', fontName='Body', fontSize=9.3, leading=12,
                          alignment=TA_JUSTIFY, spaceAfter=5, splitLongWords=1,
                          leftIndent=16, bulletIndent=2))

PAGE_W, PAGE_H = A4
LEFT, RIGHT, TOP, BOTTOM = 30 * mm, 15 * mm, 20 * mm, 20 * mm
CONTENT_W = PAGE_W - LEFT - RIGHT
story: list = []
table_count = 0

SOURCE_SHORT = {
    'S1': 'LoRA', 'S2': 'QLoRA', 'S3': 'Houlsby (адаптеры)',
    'S4': 'Prefix-Tuning', 'S5': 'LIMA', 'S6': 'BitFit',
    'S7': 'AdaLoRA', 'S8': 'DoRA', 'S9': 'GaLore',
}
SOURCE_URL = {
    'S1': 'arXiv:2106.09685', 'S2': 'arXiv:2305.14314',
    'S3': 'arXiv:1902.00751', 'S4': 'ACL 2021 / arXiv:2101.00190',
    'S5': 'arXiv:2305.11206', 'S6': 'ACL 2022 / arXiv:2106.10199',
    'S7': 'arXiv:2303.10512', 'S8': 'arXiv:2402.09353',
    'S9': 'arXiv:2403.03507',
}


def p(text: str, style: str = 'Body14'):
    story.append(Paragraph(text, styles[style]))


def caption(text: str):
    global table_count
    table_count += 1
    story.append(Paragraph(f'Таблица {table_count} — {text}', styles['Caption']))


def make_table(rows, widths, header=True, style='TableText', repeat=True):
    data = []
    for r, row in enumerate(rows):
        out = []
        for cell in row:
            cell_style = style if not (header and r == 0) else (
                'TableHeaderSmall' if style == 'TableTextSmall' else 'TableHeader')
            out.append(Paragraph(str(cell), styles[cell_style]))
        data.append(out)
    table = Table(data, colWidths=widths,
                  repeatRows=1 if (header and repeat) else 0)
    commands = [
        ('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#777777')),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 3),
        ('RIGHTPADDING', (0, 0), (-1, -1), 3),
        ('TOPPADDING', (0, 0), (-1, -1), 2.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2.5),
    ]
    if header:
        commands.append(('BACKGROUND', (0, 0), (-1, 0),
                         colors.HexColor('#EDEDED')))
    table.setStyle(TableStyle(commands))
    return table


def add_table(rows, widths, title=None, header=True, style='TableText'):
    if title:
        caption(title)
    story.append(make_table(rows, widths, header=header, style=style))
    story.append(Spacer(1, 6))


def read_csv_rows(name: str):
    with (ROOT / 'answers' / name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def esc(text: str) -> str:
    return html.escape(text).replace('\n', '<br/>')


def clean(text: str) -> str:
    return re.sub(r'\s+', ' ', text).strip()


def inline(text: str) -> str:
    s = html.escape(text)
    s = re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)', r'\1 (\2)', s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)', r'<i>\1</i>', s)
    return s.replace('`', '')


def src_label(sid: str) -> str:
    if sid not in SOURCE_SHORT:
        return '∅'
    return f'{sid} {SOURCE_SHORT[sid]} ({SOURCE_URL[sid]})'


# --------------------------------------------------------------------------- title
story.append(Spacer(1, 12 * mm))
p('Министерство науки и высшего образования Российской Федерации', 'TitleLine')
p('Санкт-Петербургский политехнический университет Петра Великого', 'TitleLine')
story.append(Spacer(1, 22 * mm))
p('ОТЧЁТ', 'TitleLine')
p('по лабораторной работе № 7', 'TitleLine')
p('«Генерация литературного обзора»', 'TitleLine')
p('Углублённый вариант: DeepSeek V4.1 Flash, три уровня reasoning effort '
  '(low, high, max); запросы A и B', 'TitleLine')
story.append(Spacer(1, 8 * mm))
p('<i>Какими способами уменьшают затраты на дообучение языковых моделей '
  'и за счёт чего?</i>', 'TitleLine')
story.append(Spacer(1, 18 * mm))
p('по дисциплине «Автоматизация научных исследований»', 'TitleLine')
story.append(Spacer(1, 38 * mm))
p('Выполнил студент группы 5040102/60201', 'TitleLine')
p('Фролов Иван', 'TitleLine')
story.append(Spacer(1, 16 * mm))
p('Санкт-Петербург', 'TitleLine')
p('2026', 'TitleLine')
story.append(PageBreak())

# --------------------------------------------------------------------------- 1
p('1 ЗАДАЧА, ТЕМА И УСЛОВИЯ ЭКСПЕРИМЕНТА', 'H1')
p('Цель работы — проверить, как языковые модели находят первичные научные '
  'публикации по заданной теме с помощью веб-поиска, составляют '
  'структурированный литературный обзор и сравнивают методы без фактических '
  'искажений. Исследовательский вопрос один для всех запусков: какими '
  'способами уменьшают затраты на дообучение языковых моделей и за счёт чего.')
p('Стандартная схема лабораторной работы сравнивает три разные языковые '
  'модели. В данной работе выбран более строгий и информативный дизайн: '
  'одна модель — DeepSeek V4.1 Flash (deepseek-flash) — на трёх уровнях '
  'reasoning effort: low, high и max. Такая постановка исключает смешивание '
  'межмодельных различий (архитектуры, обучающих данных и интерфейсов) и '
  'позволяет чисто измерить, как именно уровень рассуждения влияет на поиск '
  'первоисточников, фактологичность обзора и качество сравнения методов. '
  'Иными словами, к стандартной задаче добавлено дополнительное измерение — '
  'чувствительность результата к reasoning effort внутри одной модели. '
  'Каждая конфигурация выполнила два независимых запуска в отдельных '
  'контекстах сабагентов: A — самостоятельный поиск четырёх работ с нуля, '
  'B — поиск от двух отправных статей LoRA и QLoRA с добавлением двух новых '
  'работ. Все шесть запусков проведены 14.12.2026 в 11:49–11:53 МСК; '
  'запросы A и B приведены в приложении 1, ответы — в приложении 2.')
p('Три уровня reasoning effort образуют три тестовые конфигурации одного '
  'эксперимента; это позволяет сравнить результаты при неизменной модели и '
  'отделить вклад уровня рассуждения от вклада самого поиска. Веб-поиск '
  'выполнялся инструментами web_search и web_fetch; для каждого запуска '
  'сохранён журнал поиска с запросами, открытыми URL и пометками об '
  'использовании страниц. Скриншоты интерфейса не прилагаются: окно чата в '
  'агентной среде отсутствует, а журнал поиска фиксирует фактические '
  'действия. Несколько прямых обращений к arxiv.org не удались, поэтому '
  'использованы зеркала export.arxiv.org, ar5iv и страницы издателей; ссылки '
  'в ответах сохранены как в исходных текстах.')
p('Ответы сохранены дословно, без исправления орфографии и пунктуации; '
  'первая содержательная реплика каждого запуска считалась итоговой. '
  'Объём основного текста считался без списка литературы, URL и строк-'
  'заголовков; результаты приведены в таблице 7.')

runs = read_csv_rows('runs.csv')
rows = [['Конфигурация', 'Вар.', 'Время (МСК)', 'Режим и поиск',
         'Файл ответа']]
for r in runs:
    effort = r['model'].split('-')[-1]
    mode = f"DeepSeek V4.1 Flash, effort {effort}; саб-агент; "
    evidence = clean(r['search_evidence'])
    rows.append([esc(r['model']), esc(r['variant']), esc(r['time_msk']),
                 esc(mode + evidence), 'response.txt; search_log.md'])
add_table(rows, [25 * mm, 10 * mm, 19 * mm, 90 * mm, 21 * mm],
          'Журнал шести запусков', style='TableTextSmall')

# --------------------------------------------------------------------------- 2
p('2 ЗАПРОСЫ И ПРАВИЛА ПРОВЕРКИ', 'H1')
p('Общий блок запроса требует четыре разные первичные научные работы, для '
  'каждой — название, первого автора, год и устойчивую ссылку; по одному '
  'короткому абзацу на работу, где первое предложение является проверяемым '
  'утверждением; завершающее сравнение хотя бы двух работ по одному критерию '
  'с указанием существенных различий в условиях; объём 150–200 слов. '
  'В варианте A модель сама ищет четыре работы. В варианте B задаются LoRA '
  '(Hu et al., 2021) и QLoRA (Dettmers et al., 2023), к которым нужно найти '
  'ещё две первичные работы и объяснить их вклад.')
p('Проверка велась по первоисточникам: открывались аннотации, полные тексты '
  'arXiv/ar5iv, таблицы и страницы издателей. Для каждого ответа брались '
  'первые четыре разные работы, явно используемые в основном тексте. '
  'Релевантность: в A оценивались все четыре найденные работы, в B — две '
  'самостоятельно найденные; отправные статьи в оценку поиска B не входят. '
  'Вклад B: для каждой найденной работы проверялось, добавляет ли она метод, '
  'результат или важное ограничение к LoRA/QLoRA. Подтверждённость: по каждой '
  'из четырёх работ проверялось первое самостоятельное утверждение с '
  'существенными условиями; всего 24 утверждения. Сравнение оценивалось '
  'отдельно: «да» ставилось, если работы сопоставлены по одному критерию, '
  'обе определимы, а вывод подтверждается источниками с учётом условий.')
p('Всего проверено девять уникальных первоисточников (S1–S9): LoRA, QLoRA, '
  'адаптеры Houlsby, Prefix-Tuning, LIMA, BitFit, AdaLoRA, DoRA и GaLore. '
  'Проверенные версии и точные места указаны в таблице 8 и в '
  'answers/sources.csv. В работе Houlsby et al. зафиксировано расхождение: '
  'HTML-аннотация PMLR содержит 0,8%, тогда как таблица arXiv v2 и PDF дают '
  '80,0 против 80,4, то есть 0,4 пункта; для проверки использована таблица.')

# --------------------------------------------------------------------------- 3
p('3 ПРОВЕРКА ОТВЕТОВ', 'H1')
p('Во всех шести ответах четыре работы идентифицированы однозначно и '
  'релевантны теме. Все 24 первых самостоятельных утверждения подтверждены '
  'первоисточниками с учётом условий: в таблицах 2–4 стоит отметка <font name="DejaVu">✓</font>. '
  'Обе найденные работы в каждом B действительно добавляют к LoRA/QLoRA '
  'новый метод или результат. Основные различия между конфигурациями '
  'проявились не в подтверждённости первых тезисов, а в выборе работ и в '
  'качестве итоговых сравнений (раздел 4).')

checks = read_csv_rows('checks.csv')
for model, label, title in [
    ('deepseek-low', 'DeepSeek low', 'Проверка ответов DeepSeek low'),
    ('deepseek-high', 'DeepSeek high', 'Проверка ответов DeepSeek high'),
    ('deepseek-max', 'DeepSeek max', 'Проверка ответов DeepSeek max'),
]:
    rows = [['Поз.', 'Работа', 'Тип; рел.; вклад', 'Первое утверждение '
             'и отметка', 'Место в статье и причина']]
    for r in [x for x in checks if x['model'] == model]:
        pos = f"{r['variant']}{r['position']}"
        work = src_label(r['source_id'])
        meta = f"{r['type']}; рел. {r['relevant']}; вклад {r['contribution_B']}"
        claim = f"{esc(r['claim'])}<br/><b>{mark_html(r['mark'])}</b>"
        loc = f"{esc(r['location'])}<br/>{esc(r['comment'])}"
        rows.append([esc(pos), esc(work), esc(meta), claim, loc])
    add_table(rows, [11 * mm, 31 * mm, 20 * mm, 55 * mm, 48 * mm],
              title, style='TableTextSmall')

# --------------------------------------------------------------------------- 4
p('4 СРАВНЕНИЯ, СВОДНЫЕ ПОКАЗАТЕЛИ И ОБЪЁМ', 'H1')
p('Итоги сравнений различаются сильнее, чем подтверждённость первых тезисов. '
  'В режиме B все три сравнения обоснованы: работы сопоставлены по источнику '
  'экономии памяти, условия названы, проценты из разных постановок не '
  'складываются и не сравниваются напрямую. В режиме A обосновано только '
  'сравнение high: LoRA и Prefix-Tuning сопоставлены по накладным расходам '
  'на инференсе, условия названы. В low A и max A сравнения не засчитаны '
  'из-за ошибки в условиях и неверного вывода соответственно. Иными словами, '
  'внутри одной модели уровень reasoning effort избирательно повлиял на '
  'качество синтеза: high дал единственное обоснованное сравнение в A, тогда '
  'как в B справились все три уровня при неизменной точности первых тезисов.')
comparisons = read_csv_rows('comparisons.csv')
rows = [['Ответ', 'Критерий', 'Оценка', 'Обоснование']]
for r in comparisons:
    rows.append([esc(f"{r['model']} {r['variant']}"), esc(r['criterion']),
                 esc(r['verdict']), esc(r['explanation'])])
add_table(rows, [25 * mm, 30 * mm, 14 * mm, 96 * mm],
          'Оценка итоговых сравнений', style='TableTextSmall')

metrics = read_csv_rows('metrics.csv')
rows = [['Конфигурация', 'Находки A /4', 'Находки B /2', 'Вклад B /2',
         'Подтв. A /4', 'Подтв. B /4', 'Сравн. A', 'Сравн. B']]
for r in metrics:
    rows.append([esc(r['model']), esc(r['relevant_A_out_of_4']),
                 esc(r['relevant_B_out_of_2']),
                 esc(r['contribution_B_out_of_2']),
                 esc(r['confirmed_A_out_of_4']),
                 esc(r['confirmed_B_out_of_4']),
                 esc(r['comparison_A']), esc(r['comparison_B'])])
add_table(rows, [38 * mm] + [16 * mm] * 5 + [17.5 * mm, 17.5 * mm],
          'Сводная таблица результатов')

lengths = read_csv_rows('lengths.csv')
rows = [['Конфигурация', 'Вариант', 'Слов', 'Цель', 'В диапазоне']]
for r in lengths:
    rows.append([esc(r['model']), esc(r['variant']), esc(r['words']),
                 esc(r['target']), esc(r['within_target'])])
add_table(rows, [45 * mm, 22 * mm, 22 * mm, 36 * mm, 40 * mm],
          'Контроль объёма основного текста')
p('Объём всех шести ответов находится в пределах 150–200 слов: от 178 слов '
  '(max B) до 196 слов (max A). Формальные требования к числу работ, '
  'ссылкам и объёму выполнены во всех запусках; различие между low, high и '
  'max проявилось не в объёме, а в выборе дополнительных работ и в '
  'аккуратности сравнений.')

# --------------------------------------------------------------------------- 5
p('5 УДАЧНАЯ НАХОДКА И ХАРАКТЕРНЫЕ ОШИБКИ', 'H1')
p('5.1 Удачная находка B: AdaLoRA, DoRA и GaLore', 'H3')
p('Во всех трёх запусках B модель нашла AdaLoRA (Zhang et al., 2023, '
  'arXiv:2303.10512) как прямое развитие LoRA. AdaLoRA параметризует '
  'обновление в виде PΛQ, оценивает важность сингулярных триплетов через '
  'чувствительность и неопределённость и перераспределяет бюджет между '
  'матрицами. В high B утверждение «+1,2% F1 на SQuAD2.0 при менее 0,1% '
  'обучаемых параметров» точно совпадает с аннотацией статьи; вклад '
  'относительно LoRA — замена равномерного ранга адаптивным распределением '
  'бюджета. Это содержательная находка: она не просто повторяет LoRA, а '
  'показывает ограничение равномерного бюджета и способ его снятия.')
p('В low и high B найдена DoRA (Liu et al., 2024, arXiv:2402.09353): вес '
  'раскладывается на модуль и направление, LoRA применяется к направлению, '
  'что даёт +3,7 балла на commonsense-задачах LLaMA-7B без дополнительной '
  'задержки вывода; отцепление нормы снижает память обучения примерно на '
  '24,4% (§4.3). В max B найден GaLore (Zhao et al., 2024, arXiv:2403.03507): '
  'проекция градиентов позволяет обновлять все параметры и снижает память '
  'состояний оптимизатора на величину до 65,5% (в 8-битной версии — на величину до 82,5%) на '
  'предобучении LLaMA 1B/7B и дообучении RoBERTa. Все три находки прямо '
  'соотносятся с LoRA/QLoRA: AdaLoRA и DoRA развивают LoRA, а GaLore '
  'предлагает альтернативу низкоранговой адаптации, что и позволяет '
  'сопоставлять их с отправной парой.')
p('5.2 Ошибка low A: условие Houlsby в сравнении', 'H3')
p('В low A сравнение Houlsby и QLoRA утверждает, что «адаптеры уменьшают '
  'долю обучаемых параметров у 32-битного BERT-base на 26 задачах». В статье '
  'Houlsby et al. (2019) на GLUE используются адаптеры BERT-Large: средний '
  'балл 80,0 против 80,4 у полного дообучения, то есть 0,4 пункта, а 3,6% '
  'параметров добавляются на задачу (§3.2, табл. 1). Дополнительные задачи '
  'из 26 действительно используют BERT-Base (§3.3), но обобщение «BERT-base '
  'на 26 задачах» неверно; 32-битность в статье не указана. Поскольку '
  'сравнение опирается на неверно названное условие и сводится лишь к '
  'констатации несопоставимости, оно не засчитано.')
p('5.3 Ошибка max A: «эффекты не складываются»', 'H3')
p('В max A сравнение LoRA и QLoRA по источнику экономии памяти завершается '
  'словами «условия различны (175B в fp16 против 65B в NF4), поэтому эффекты '
  'не складываются, а выигрыш QLoRA включает квантование». Последняя часть '
  'верна, но утверждение о нескладываемости эффектов противоречит устройству '
  'QLoRA: по аннотации и §3 QLoRA проводит градиенты через замороженную '
  '4-битную модель в LoRA-адаптеры, то есть сочетает квантование базы и '
  'LoRA. Механизмы дополняют друг друга; складывать нельзя только проценты, '
  'полученные в разных постановках. Сравнение не засчитано из-за неверного '
  'существенного вывода, хотя фактическая часть про квантование подтверждена.')
p('5.4 Мелкие замечания', 'H3')
p('В high B сравнение QLoRA и AdaLoRA указывает, что AdaLoRA проверена «в '
  '16 битах»; в статье AdaLoRA точность явно не указана (эксперименты на '
  'V100, §4), поэтому этот элемент условия не подтверждён, хотя вывод о '
  'несопоставимости моделей и задач остаётся верным. В high A накладные '
  'расходы Prefix-Tuning описаны качественно («префикс занимает часть '
  'контекста»); статья не измеряет задержку инференса, но архитектурное '
  'различие с LoRA передано верно. Эти замечания не меняют отметки первых '
  'утверждений и итоговые оценки соответствующих сравнений.')

# --------------------------------------------------------------------------- 6
p('6 ВЫВОД И ГРАНИЦЫ ПРИМЕНИМОСТИ', 'H1')
p('В этом эксперименте наличие двух исходных статей не повысило точность '
  'первых утверждений: все 24 утверждения подтвердились и в A, и в B, а '
  'объём всех ответов уложился в 150–200 слов. Сравнение уровней reasoning '
  'effort внутри одной модели дало дополнительный результат: при стабильной '
  'точности первых тезисов и объёме качество сравнений зависело от уровня — '
  'в A обоснованное сравнение дал только high, а low и max ошиблись; в B '
  'справились все три уровня. Влияние исходной пары '
  'проявилось в фокусе и качестве синтеза: B-запуски искали работы вокруг '
  'LoRA/QLoRA (AdaLoRA, DoRA, GaLore) и во всех трёх случаях построили '
  'обоснованное сравнение по единому критерию с учётом условий, тогда как '
  'A-запуски чаще выбирали более широкие работы и в двух случаях из трёх '
  'допустили ошибку в условиях или выводе сравнения. Таким образом, исходные '
  'статьи работают прежде всего как рамка для отбора сопоставимых работ и '
  'проверки условий, а не как гарантия безошибочности текста.')
p('Границы применимости: работа сфокусирована на одной модели DeepSeek '
  'V4.1 Flash и трёх уровнях reasoning effort — это сознательное углубление '
  'стандартной схемы, которое точнее измеряет вклад уровня рассуждения. '
  'На каждый вариант и уровень выполнен один запуск в один день на одной '
  'теме; история поиска провайдера не сохранялась, вместо неё — журналы '
  'инструментов web_search и web_fetch; часть прямых обращений к arxiv.org '
  'не удалась, использованы зеркала и страницы издателей; оценивалось первое '
  'самостоятельное утверждение по каждой работе, а не весь текст, ошибки в '
  'последующих предложениях вынесены в замечания. Выводы относятся к '
  'DeepSeek V4.1 Flash на уровнях low, high и max; для других моделей и '
  'уровней их можно проверить отдельным запуском.')

# --------------------------------------------------------------------------- 7
p('7 ПРОВЕРЕННЫЕ ИСТОЧНИКИ', 'H1')
p('Дата обращения: 14.12.2026. Номера S1–S9 совпадают с answers/sources.csv '
  'и столбцом «Работа» в таблицах проверки.', 'BodySmall')
sources = read_csv_rows('sources.csv')
rows = [['№', 'Работа, авторы, год', 'Ссылка', 'Место и примечание']]
for r in sources:
    rows.append([esc(r['id']),
                 esc(f"{r['work']}. {r['authors']}. {r['year']}."),
                 esc(f"{r['model_source_url']}; проверено: "
                     f"{r['verified_url']}"),
                 esc(f"{r['location']}. {r['verification_notes']}")])
add_table(rows, [8 * mm, 43 * mm, 42 * mm, 72 * mm],
          'Проверенные первоисточники', style='TableTextSmall')

# --------------------------------------------------------------------------- appendices
story.append(PageBreak())
p('ПРИЛОЖЕНИЕ 1. ЗАПРОС A', 'H1')
p((ROOT / 'prompts/A.txt').read_text(encoding='utf-8').strip(), 'Prompt')
story.append(PageBreak())
p('ПРИЛОЖЕНИЕ 1. ЗАПРОС B', 'H1')
p((ROOT / 'prompts/B.txt').read_text(encoding='utf-8').strip(), 'Prompt')


def append_markdown(text: str):
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        stripped = line.strip()
        if not stripped:
            story.append(Spacer(1, 3))
            i += 1
            continue
        if stripped.startswith('### '):
            story.append(Paragraph(inline(stripped[4:]), styles['H3']))
            i += 1
            continue
        if stripped.startswith('## '):
            story.append(Paragraph(inline(stripped[3:]), styles['H2']))
            i += 1
            continue
        if stripped.startswith('- '):
            story.append(Paragraph(inline(stripped[2:]), styles['AppendixItem'],
                                   bulletText='•'))
            i += 1
            continue
        m = re.match(r'^(\d+)\.\s+(.*)$', stripped)
        if m:
            story.append(Paragraph(inline(m.group(2)), styles['AppendixItem'],
                                   bulletText=m.group(1) + '.'))
            i += 1
            continue
        if re.fullmatch(r'\*\*.+\*\*', stripped):
            story.append(Paragraph(inline(stripped), styles['H3']))
            i += 1
            continue
        story.append(Paragraph(inline(stripped), styles['Appendix']))
        i += 1


for model, label in [('deepseek-low', 'DeepSeek low'),
                     ('deepseek-high', 'DeepSeek high'),
                     ('deepseek-max', 'DeepSeek max')]:
    for variant in ('A', 'B'):
        story.append(PageBreak())
        p(f'ПРИЛОЖЕНИЕ 2. ОТВЕТ {label} {variant}', 'H1')
        text = (ROOT / 'answers' / model / variant / 'response.txt').read_text(
            encoding='utf-8').strip()
        append_markdown(text)


def page_number(canvas, doc):
    if doc.page == 1:
        return
    canvas.saveState()
    canvas.setFont('Body', 10)
    canvas.drawCentredString(PAGE_W / 2, 10 * mm, str(doc.page))
    canvas.restoreState()


doc = SimpleDocTemplate(
    str(OUTPUT), pagesize=A4,
    leftMargin=LEFT, rightMargin=RIGHT, topMargin=TOP, bottomMargin=BOTTOM,
    title='Отчёт по лабораторной работе № 7',
    author='Фролов Иван',
    subject='Генерация литературного обзора',
)
doc.build(story, onFirstPage=page_number, onLaterPages=page_number)
shutil.copyfile(OUTPUT, ALT_OUTPUT)
print(f'written {OUTPUT} and {ALT_OUTPUT}')
