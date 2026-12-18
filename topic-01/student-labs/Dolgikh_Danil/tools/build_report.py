from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

LAB_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = LAB_DIR.parent
sys.path.insert(0, str(ROOT_DIR))

from common.report_style import (
    add_code_block,
    add_figure,
    add_h1,
    add_h2,
    add_kv_bullet,
    add_para,
    add_table,
    add_title_page,
    create_gost_document,
    export_pdf_via_word,
    load_team_config,
)


def _read_csv(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main() -> None:
    cfg = load_team_config()
    doc = create_gost_document()
    add_title_page(
        doc,
        lab_number=1,
        lab_title="Генерация научных аннотаций с использованием больших языковых моделей",
        subtitle="Сравнение качества аннотирования русскоязычной и англоязычной научных статей",
        cfg=cfg,
    )

    meta_ru = json.loads((LAB_DIR / "data" / "meta_ru.json").read_text(encoding="utf-8"))
    meta_en = json.loads((LAB_DIR / "data" / "meta_en.json").read_text(encoding="utf-8"))
    metrics = _read_csv(LAB_DIR / "answers" / "metrics.csv")
    runs = _read_csv(LAB_DIR / "answers" / "run_log.csv")
    factcheck = _read_csv(LAB_DIR / "answers" / "factcheck.csv")

    add_h1(doc, "1. Постановка задачи и исходные материалы")
    add_para(
        doc,
        "Целью лабораторной работы является оценка способности большой языковой модели (LLM) "
        "автоматически формировать академические аннотации к научным статьям по полному тексту "
        "при строгих ограничениях на структуру, объём и безличный научный стиль.",
    )
    add_kv_bullet(
        doc,
        "Статья 1 (RU)",
        f"{meta_ru['authors']} «{meta_ru['title']}» ({meta_ru['source']}; "
        f"объём поданного текста — {meta_ru['article_words']} слов, авторская аннотация — {meta_ru['reference_words']} слова).",
    )
    add_kv_bullet(
        doc,
        "Статья 2 (EN)",
        f"{meta_en['authors']} «{meta_en['title']}» ({meta_en['source']}; "
        f"объём поданного текста — {meta_en['article_words']} слов, авторская аннотация — {meta_en['reference_words']} слов).",
    )
    add_para(
        doc,
        "Перед подачей в модель из обоих документов были исключены заголовок, сведения об авторах, "
        "исходная авторская аннотация, ключевые слова и библиографический список.",
    )

    add_h1(doc, "2. Промпты и конфигурация прогонов")
    add_para(
        doc,
        "Для чистоты эксперимента каждый запуск («промпт × статья») выполнялся в отдельном новом чате "
        "без веб-поиска (опора строго на переданный текст).",
    )
    has_p0 = any(r.get("prompt_id") == "P0" for r in metrics)
    if has_p0:
        add_code_block(doc, (LAB_DIR / "prompts" / "P0_basic_ru.txt").read_text(encoding="utf-8").strip(), caption="Базовый промпт P0 (RU):")
        add_code_block(doc, (LAB_DIR / "prompts" / "P0_basic_en.txt").read_text(encoding="utf-8").strip(), caption="Базовый промпт P0 (EN):")
    add_code_block(doc, (LAB_DIR / "prompts" / "P1_ru.txt").read_text(encoding="utf-8").strip(), caption="Формализованный промпт P1 для русскоязычной статьи:")
    add_code_block(doc, (LAB_DIR / "prompts" / "P1_en.txt").read_text(encoding="utf-8").strip(), caption="Формализованный промпт P1 для англоязычной статьи:")

    if runs:
        run_rows = [
            [
                r.get("model", ""),
                r.get("article", ""),
                r.get("prompt_id", "P1"),
                r.get("exact_model_name", "") or "—",
                r.get("timing_msk", "") or "—",
                r.get("thinking_mode", "") or "—",
                r.get("notes", "") or "—",
            ]
            for r in runs
        ]
        add_table(
            doc,
            headers=["Модель", "Статья", "Промпт", "Точная версия", "Время (МСК)", "Thinking", "Примечания"],
            rows=run_rows,
            col_widths_cm=[2.2, 1.4, 1.5, 3.6, 2.4, 2.0, 3.4],
            caption="Таблица 1 — Журнал прогонов ЛР № 1",
            alignments=["C", "C", "C", "L", "C", "C", "L"],
        )

    add_h1(doc, "3. Количественные метрики и соблюдение формата")
    add_para(
        doc,
        "Сравнение сгенерированных аннотаций с эталонными авторскими аннотациями проводилось по метрикам "
        "ROUGE-1 (пересечение униграмм) и ROUGE-L (наибольшая общая подпоследовательность) с приведением "
        "слов к нижнему регистру, заменой «ё» на «е» и удалением пунктуации. Дополнительно проверялось "
        "соблюдение шести формальных требований (один абзац, объём, отсутствие заголовков/списков, "
        "отсутствие ссылок [N]/URL, отсутствие формул, безличный стиль).",
    )

    if metrics:
        m_rows = [
            [
                f"{r['model']} ({r.get('prompt_id', 'P1')})",
                r["article"].upper(),
                f"{r['word_count']} ({r['len_ratio']}x)",
                r["format_score"],
                r["rouge1_f1"],
                r["rougel_f1"],
                r.get("hallucinations_count", "") or "0",
                r.get("inaccuracies_count", "") or "0",
            ]
            for r in metrics
        ]
        add_table(
            doc,
            headers=["Модель / промпт", "Язык", "Слова (отн.)", "Формат", "ROUGE-1 F1", "ROUGE-L F1", "Галлюц.", "Неточн."],
            rows=m_rows,
            col_widths_cm=[2.8, 1.3, 2.5, 1.7, 2.2, 2.2, 1.9, 1.9],
            caption="Таблица 2 — Результаты оценки сгенерированных аннотаций",
            alignments=["C", "C", "C", "C", "C", "C", "C", "C"],
        )
    else:
        add_para(doc, "Данные метрик ещё не сформированы — выполните прогоны и запустите tools/analyze.py.", italic=True)

    fig_path = LAB_DIR / "answers" / "fig_rouge.png"
    if fig_path.exists():
        add_figure(doc, fig_path, "Рисунок 1 — Сравнение метрик ROUGE-1 F1 и ROUGE-L F1")

    if factcheck:
        fc_rows = [
            [
                r.get("model", ""),
                r.get("article", "").upper(),
                r.get("prompt_id", "P1"),
                r.get("hallucinations_count", "") or "—",
                r.get("inaccuracies_count", "") or "—",
                r.get("key_facts_covered", "") or "—",
                r.get("rubric_notes", "") or "—",
            ]
            for r in factcheck
        ]
        add_table(
            doc,
            headers=["Модель", "Язык", "Промпт", "Галлюц.", "Неточн.", "Охват фактов", "Комментарий фактчека"],
            rows=fc_rows,
            col_widths_cm=[2.0, 1.2, 1.4, 1.8, 1.8, 2.3, 6.0],
            caption="Таблица 3 — Результаты ручной проверки фактологии",
            alignments=["C", "C", "C", "C", "C", "C", "L"],
        )

    add_h1(doc, "4. Сравнение эталонов и сгенерированных текстов")
    for art_id, label, ref_file in (
        ("ru", "Русскоязычная статья (ИПМ № 3, 2025)", LAB_DIR / "data" / "reference_abstract_ru.txt"),
        ("en", "Англоязычная статья (arXiv:2410.14216)", LAB_DIR / "data" / "reference_abstract_en.txt"),
    ):
        add_h2(doc, label)
        ref_txt = ref_file.read_text(encoding="utf-8").strip()
        add_code_block(doc, ref_txt, caption=f"Авторская эталонная аннотация ({len(ref_txt.split())} слов):", font_size=10)
        for m_row in [r for r in metrics if r["article"] == art_id]:
            ans_path = LAB_DIR / m_row["answer_path"]
            if ans_path.exists():
                ans_txt = ans_path.read_text(encoding="utf-8").strip()
                add_code_block(doc, ans_txt, caption=f"{m_row['model']} — {m_row.get('prompt_id', 'P1')} ({len(ans_txt.split())} слов):", font_size=10)

    add_h1(doc, "5. Выводы")
    add_para(
        doc,
        "Эксперимент на модели DeepSeek показал существенное влияние формализации промпта на соблюдение "
        "структурных ограничений. Базовый промпт P0 в обоих случаях превысил целевой объём (157 слов вместо "
        "100–130 для RU и 161 слово вместо 90–120 для EN), а в англоязычном варианте дополнительно нарушил "
        "запрет на формулы LaTeX (формат 4/6). Формализованный промпт P1 обеспечил 100% выполнение всех шести "
        "требований формата (6/6) для обеих статей (118 слов RU и 120 слов EN), одновременно повысив лексическое "
        "совпадение с авторскими аннотациями: ROUGE-1 F1 вырос с 0.3295 до 0.3801 (RU) и с 0.2652 до 0.2791 (EN), "
        "ROUGE-L F1 — с 0.2605 до 0.2896 и с 0.1362 до 0.1581 соответственно.",
    )
    add_para(
        doc,
        "При ручном фактчекинге во всех четырёх ответах зафиксировано 0 галлюцинаций и 0 фактических искажений "
        "(охват ключевых фактов 5/5). Примечательно, что в EN P0 модель точно воспроизвела 6 численных "
        "результатов ошибок PINN из исходной статьи (3.175e-3, 1.341e-1, 2.565e-2, 2.484e-2, 1.887e-2), "
        "тогда как P1 за счёт лимита слов перешёл на более обобщённое, но стилистически безупречное изложение.",
    )

    out_docx = LAB_DIR / f"Отчёт_ЛР1_{'_'.join(m.split()[0] for m in cfg['authors'])}.docx"
    out_pdf = LAB_DIR / "report.pdf"
    doc.save(str(out_docx))
    export_pdf_via_word(out_docx, out_pdf)
    print(f"[Lab 01] Report saved: {out_docx} & {out_pdf}")


if __name__ == "__main__":
    main()
