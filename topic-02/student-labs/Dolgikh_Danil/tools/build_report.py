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
        lab_number=2,
        lab_title="Перевод научной статьи с сохранением терминологии",
        subtitle="Сравнение базового перевода и перевода с предзаданным глоссарием (RU → EN)",
        cfg=cfg,
    )

    meta = json.loads((LAB_DIR / "data" / "meta.json").read_text(encoding="utf-8"))
    glossary = _read_csv(LAB_DIR / "data" / "glossary.csv")
    metrics = _read_csv(LAB_DIR / "answers" / "metrics.csv")
    terms = _read_csv(LAB_DIR / "answers" / "term_scores.csv")
    runs = _read_csv(LAB_DIR / "answers" / "run_log.csv")

    add_h1(doc, "1. Постановка задачи и выбор текста")
    add_para(
        doc,
        "Целью работы является сравнение качества машинного научного перевода с русского языка на английский "
        "большими языковыми моделями в двух режимах: базовый перевод (P1) и перевод с обязательным глоссарием "
        "и ролевой инструкцией научного редактора (P2).",
    )
    add_kv_bullet(
        doc,
        "Статья-источник",
        f"{meta['author']} «{meta['title_ru']}» ({meta['source']}, DOI: {meta['doi']}).",
    )
    add_kv_bullet(
        doc,
        "Фрагмент [A]",
        f"Заголовок, аннотация и ключевые слова ({meta['part_A_ru_words']} слов); имеется официальный авторский "
        f"перевод на английский язык ({meta['ref_A_en_words']} слов) для расчёта автоматических метрик.",
    )
    add_kv_bullet(
        doc,
        "Фрагмент [B]",
        f"Фрагмент раздела «Введение» ({meta['part_B_ru_words']} слов), содержащий физические определения, "
        "формулы и терминологию гидродинамики (используется для проверки соблюдения глоссария и связности).",
    )

    if glossary:
        add_table(
            doc,
            headers=["№", "Русский термин", "Обязательный перевод EN", "Допустимые синонимы"],
            rows=[[str(i), g["term_ru"], g["expected_en"], g["alternatives_en"].replace("|", "; ")]
                  for i, g in enumerate(glossary, 1)],
            col_widths_cm=[1.0, 5.2, 5.2, 5.1],
            caption="Таблица 1 — Предзаданный терминологический глоссарий (составлен до перевода)",
            alignments=["C", "L", "L", "L"],
        )

    add_h1(doc, "2. Промпты и журнал экспериментов")
    add_para(doc, "Ниже приведены использованные промпты P1 (базовый) и P2 (с глоссарием). Полный текст [A] и [B] подавался в каждом новом чате.", indent=True)
    p1_head = (LAB_DIR / "prompts" / "P1_basic.txt").read_text(encoding="utf-8").split("[A]")[0].strip()
    p2_head = (LAB_DIR / "prompts" / "P2_glossary.txt").read_text(encoding="utf-8").split("Текст для перевода:")[0].strip()
    add_code_block(doc, p1_head + "\n[далее текст [A] и [B]]", caption="Промпт P1 (базовый):")
    add_code_block(doc, p2_head + "\n[далее текст [A] и [B]]", caption="Промпт P2 (терминологический):")

    if runs:
        add_table(
            doc,
            headers=["Модель", "Промпт", "Версия модели", "Время (МСК)", "Thinking", "Примечания"],
            rows=[[r.get("model", ""), r.get("prompt_id", ""), r.get("exact_model_name", "") or "—",
                   r.get("timing_msk", "") or "—", r.get("thinking_mode", "") or "—", r.get("notes", "") or "—"]
                  for r in runs],
            col_widths_cm=[2.5, 1.8, 3.8, 2.5, 2.2, 3.7],
            caption="Таблица 2 — Журнал прогонов ЛР № 2",
            alignments=["C", "C", "L", "C", "C", "L"],
        )

    add_h1(doc, "3. Количественные метрики и проверка терминологии")
    if metrics:
        add_table(
            doc,
            headers=["Модель", "Промпт", "Слова A/B", "BLEU (A)", "chrF2 (A)", "Cosine TF-IDF", "Глоссарий"],
            rows=[[r["model"], r["prompt_id"], f"{r['part_A_words']}/{r['part_B_words']}",
                   r["bleu_body"], r["chrf2_body"], r["tfidf_cosine"],
                   r.get("glossary_manual_score") or r["glossary_auto_hits"]]
                  for r in metrics],
            col_widths_cm=[2.5, 1.8, 2.4, 2.2, 2.4, 2.7, 2.5],
            caption="Таблица 3 — Метрики перевода части [A] относительно эталона и точность глоссария",
            alignments=["C", "C", "C", "C", "C", "C", "C"],
        )
    else:
        add_para(doc, "Метрики не вычислены — поместите ответы моделей и запустите tools/analyze.py.", italic=True)

    fig_path = LAB_DIR / "answers" / "fig_translation_metrics.png"
    if fig_path.exists():
        add_figure(doc, fig_path, "Рисунок 1 — Сравнение BLEU-4, chrF2 и Cosine TF-IDF при использовании P1 и P2")

    if terms:
        add_h2(doc, "Проверка терминов по глоссарию")
        add_table(
            doc,
            headers=["Модель", "Промпт", "Термин RU", "Ожидаемый EN", "[A]", "[B]", "Вариант в тексте", "Оценка"],
            rows=[[t["model"], t["prompt_id"], t["term_ru"], t["expected_en"],
                   "+" if t["found_in_A"] == "True" else "-", "+" if t["found_in_B"] == "True" else "-",
                   t["matched_variant"] or "—", t["manual_score"] or "—"]
                  for t in terms],
            col_widths_cm=[1.8, 1.3, 3.4, 3.2, 0.9, 0.9, 3.5, 1.5],
            font_size=9.5,
            caption="Таблица 4 — Покрытие терминологического глоссария в переводах",
            alignments=["C", "C", "L", "L", "C", "C", "L", "C"],
        )

    add_h1(doc, "4. Эталон и переводы моделей")
    ref_en = (LAB_DIR / "data" / "reference_A_en.txt").read_text(encoding="utf-8").strip()
    add_code_block(doc, ref_en, caption="Авторский эталон части [A]:", font_size=10)
    for m_row in metrics:
        p = LAB_DIR / "answers" / m_row["model"] / m_row["prompt_id"] / "response.txt"
        if p.exists():
            add_code_block(doc, p.read_text(encoding="utf-8").strip(),
                           caption=f"{m_row['model']} — {m_row['prompt_id']}:", font_size=9.5)

    add_h1(doc, "5. Выводы")
    add_para(
        doc,
        "По поверхностным метрикам n-граммного совпадения базовый (P1) и терминологический (P2) переводы части [A] "
        "близки: BLEU-4 составил 52.34 у P1 и 52.45 у P2 (52.47 и 53.39 без удаления меток), chrF2 — 79.76 и 78.10. "
        "Однако косинусное сходство TF-IDF выросло заметно: с 0.8625 до 0.9139, что отражает сближение лексического "
        "состава перевода P2 с опубликованным авторским английским вариантом.",
    )
    add_para(
        doc,
        "Ключевая разница проявилась в соблюдении глоссария по частям [A] и [B]. В базовом переводе P1 модель "
        "использовала общенаучные синонимы (fluid вместо liquid, circular pipe вместо round pipe, regime вместо mode, "
        "establishment length вместо entrance length), набрав 7.5/10 с учётом полубаллов за синонимы (5 точных из 10). "
        "После добавления глоссария и роли научного редактора в P2 все 10 из 10 целевых терминов (10.0/10) были "
        "переданы строго единообразно в обеих частях текста без потери научного стиля и формул.",
    )

    out_docx = LAB_DIR / f"Отчёт_ЛР2_{'_'.join(m.split()[0] for m in cfg['authors'])}.docx"
    out_pdf = LAB_DIR / "report.pdf"
    doc.save(str(out_docx))
    export_pdf_via_word(out_docx, out_pdf)
    print(f"[Lab 02] Report saved: {out_docx} & {out_pdf}")


if __name__ == "__main__":
    main()
