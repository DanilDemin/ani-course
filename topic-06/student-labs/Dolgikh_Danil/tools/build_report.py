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
        lab_number=6,
        lab_title="Подбор и верификация научной литературы с использованием LLM",
        subtitle="Сравнение базового (P0) и строгого анти-галлюцинационного (P1) промптов",
        cfg=cfg,
    )

    control = json.loads((LAB_DIR / "data" / "control_map.json").read_text(encoding="utf-8"))
    runs = _read_csv(LAB_DIR / "answers" / "run_log.csv")
    metrics = _read_csv(LAB_DIR / "answers" / "metrics.csv")
    bib = _read_csv(LAB_DIR / "answers" / "bibliography.csv")
    pairs = _read_csv(LAB_DIR / "answers" / "pairs.csv")

    add_h1(doc, "1. Постановка задачи и контрольная карта тезисов")
    add_para(
        doc,
        "В лабораторной работе исследуется надёжность LLM при подборе научных публикаций к заданному фрагменту "
        "текста по теории графов, содержащему четыре проверяемых тезиса T1–T4.",
    )
    add_code_block(doc, (LAB_DIR / "data" / "fragment.txt").read_text(encoding="utf-8").strip(), caption="Исходный фрагмент текста:", font_size=10)

    c_rows = [
        [c["id"], c["claim"], "; ".join(s["citation"] for s in c["canonical_sources"])]
        for c in control.get("claims", [])
    ]
    add_table(
        doc,
        headers=["Код", "Проверяемый тезис", "Эталонные источники"],
        rows=c_rows,
        col_widths_cm=[1.4, 7.5, 7.6],
        font_size=9.5,
        caption="Таблица 1 — Контрольная карта тезисов T1–T4",
        alignments=["C", "L", "L"],
    )

    add_h1(doc, "2. Промпты и протокол экспериментов")
    add_code_block(doc, (LAB_DIR / "prompts" / "P0.txt").read_text(encoding="utf-8").strip(), caption="Промпт P0 (базовый):", font_size=9.5)
    add_code_block(doc, (LAB_DIR / "prompts" / "P1.txt").read_text(encoding="utf-8").strip(), caption="Промпт P1 (строгий, с запретом на выдумывание):", font_size=9.5)

    if runs:
        add_table(
            doc,
            headers=["Модель", "Промпт", "Версия модели", "Время (МСК)", "Thinking", "Поиск", "Примечания"],
            rows=[[r.get("model", ""), r.get("prompt_id", ""), r.get("exact_model_name", "") or "—",
                   r.get("timing_msk", "") or "—", r.get("thinking_mode", "") or "—",
                   r.get("web_search", "") or "OFF", r.get("notes", "") or "—"]
                  for r in runs],
            col_widths_cm=[2.2, 1.5, 3.3, 2.2, 1.9, 1.4, 4.0],
            caption="Таблица 2 — Журнал прогонов ЛР № 6",
            alignments=["C", "C", "L", "C", "C", "C", "L"],
        )

    add_h1(doc, "3. Результаты проверки библиографии и привязок")
    if metrics:
        add_table(
            doc,
            headers=["Модель", "Промпт", "Источн.", "Сущ. E (%)", "Галлюц. L (%)", "Искаж. M", "Покрытие C (%)", "Точность A (%)"],
            rows=[[r["model"], r["prompt"], r["sources_count"], r["E_pct"] or "—", r["L_pct"] or "—",
                   r["M_mismatches"] or "—", r["C_pct"] or "—", r["A_pct"] or "—"]
                  for r in metrics],
            col_widths_cm=[2.2, 1.5, 1.8, 2.1, 2.2, 1.8, 2.5, 2.4],
            caption="Таблица 3 — Сводные метрики верификации источников (C, A, E, M, L)",
            alignments=["C", "C", "C", "C", "C", "C", "C", "C"],
        )
    else:
        add_para(doc, "Проверка не выполнена — запустите tools/verify_and_score.py после сбора ответов.", italic=True)

    fig_path = LAB_DIR / "answers" / "fig_lit_metrics.png"
    if fig_path.exists():
        add_figure(doc, fig_path, "Рисунок 1 — Показатели E, C и A при сравнении P0 и P1")

    if bib:
        add_h2(doc, "Реестр проверенных библиографических ссылок")
        add_table(
            doc,
            headers=["Модель", "Промпт", "№", "DOI / arXiv", "Сущ. E", "Искаж. M", "Сверка (Crossref/arXiv)"],
            rows=[[r["model"], r["prompt"], r["source_num"], r["doi_or_arxiv"] or "—",
                   r["exists_E"] or "—", r["meta_mismatch_M"] or "—",
                   (r["crossref_title"][:75] + " (" + r["crossref_year"] + ")") if r.get("crossref_title") else r.get("notes", "")]
                  for r in bib],
            col_widths_cm=[1.9, 1.4, 0.9, 3.2, 1.5, 1.6, 6.0],
            font_size=8.5,
            caption="Таблица 4 — Результаты проверки библиографии через Crossref/arXiv",
            alignments=["C", "C", "C", "L", "C", "C", "L"],
        )

    if any(r.get("C_hit") or r.get("A_hit") for r in pairs):
        add_h2(doc, "Проверка пар «тезис — источник»")
        add_table(
            doc,
            headers=["Модель", "Промпт", "Тезис", "№ ист.", "Место (locus)", "C", "A", "Комментарий"],
            rows=[[r["model"], r["prompt"], r["claim_id"], r["source_num"], r["locus"],
                   r["C_hit"], r["A_hit"], r["comment"]]
                  for r in pairs if r.get("C_hit") or r.get("A_hit")],
            col_widths_cm=[1.8, 1.3, 1.3, 1.3, 3.2, 1.0, 1.0, 5.6],
            font_size=8.5,
            caption="Таблица 5 — Верификация привязок тезисов к источникам",
            alignments=["C", "C", "C", "C", "L", "C", "C", "L"],
        )

    add_h1(doc, "4. Выводы")
    add_para(
        doc,
        "По фрагменту о графовых алгоритмах (T1–T4) модель DeepSeek в обоих запусках подобрала исключительно реальные "
        "и релевантные публикации: сверка через Crossref API и библиографические каталоги показала E = 100.0%, "
        "долю галлюцинаций L = 0.0%, число искажений метаданных M = 0, покрытие тезисов C = 100.0% и точность "
        "привязок A = 100.0% как для P0 (5 источников, включая Freeman 1977 и Brandes 2001), так и для P1 (4 источника).",
    )
    add_para(
        doc,
        "Главный эффект анти-галлюцинационного промпта P1 проявился не в списке DOI (оба набора реальны), а в "
        "прозрачности верификации и структуре таблицы: если в P0 модель группировала по 2–3 работы в одной строке и "
        "указывала номера страниц/разделов по памяти без оговорок, то в P1 строго соблюла соответствие 1:1 (один "
        "источник на строку), явно пометила не сверенные по полному тексту места формулировкой «место не проверено» и "
        "корректно указала отсутствие DOI у учебника Cormen et al. (2009).",
    )

    out_docx = LAB_DIR / f"Отчёт_ЛР6_{'_'.join(m.split()[0] for m in cfg['authors'])}.docx"
    out_pdf = LAB_DIR / "report.pdf"
    doc.save(str(out_docx))
    export_pdf_via_word(out_docx, out_pdf)
    print(f"[Lab 06] Report saved: {out_docx} & {out_pdf}")


if __name__ == "__main__":
    main()
