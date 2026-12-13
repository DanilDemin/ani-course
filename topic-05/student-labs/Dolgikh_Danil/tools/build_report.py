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
        lab_number=5,
        lab_title="Генерация и автоматический анализ качества программного кода на Python",
        subtitle="Задача Bowling (31 канонический тест): сравнение промптов P0, P1 и P2",
        cfg=cfg,
    )

    runs = _read_csv(LAB_DIR / "answers" / "run_log.csv")
    metrics = _read_csv(LAB_DIR / "answers" / "metrics.csv")
    failures = _read_csv(LAB_DIR / "answers" / "failures.csv")
    supp_path = LAB_DIR / "answers" / "supplementary.json"
    supp = json.loads(supp_path.read_text(encoding="utf-8")) if supp_path.exists() else []

    add_h1(doc, "1. Постановка задачи и методика эксперимента")
    add_para(
        doc,
        "В работе оценивается влияние детализации промпта (P0 — базовое условие; P1 — инженерные требования и "
        "контракт API; P2 — предгенерационная самопроверка по доменному чек-листу) на корректность и качество "
        "Python-реализации игры в боулинг (класс BowlingGame).",
    )
    add_para(
        doc,
        "Каждое извлечённое решение проверяется на 31 эталонном тесте (Exercism Python Bowling), оценивается "
        "цикломатическая сложность (Radon CC) и качество стиля (Pylint), а также выполняются дополнительные "
        "поведенческие пробы на устойчивость к некорректным типам (bool, float, str) и восстановление состояния.",
    )

    add_h1(doc, "2. Промпты и протокол запусков")
    for p in ("P0", "P1", "P2"):
        txt = (LAB_DIR / "prompts" / f"{p}.txt").read_text(encoding="utf-8").strip()
        add_code_block(doc, txt, caption=f"Промпт {p}:", font_size=8.5)

    if runs:
        add_table(
            doc,
            headers=["Модель", "Промпт", "Версия модели", "Время (МСК)", "Thinking", "Примечания"],
            rows=[[r.get("model", ""), r.get("prompt_id", ""), r.get("exact_model_name", "") or "—",
                   r.get("timing_msk", "") or "—", r.get("thinking_mode", "") or "—", r.get("notes", "") or "—"]
                  for r in runs],
            col_widths_cm=[2.5, 1.8, 3.8, 2.5, 2.2, 3.7],
            caption="Таблица 1 — Журнал запусков ЛР № 5",
            alignments=["C", "C", "L", "C", "C", "L"],
        )

    add_h1(doc, "3. Результаты тестирования и статического анализа")
    if metrics:
        add_table(
            doc,
            headers=["Модель", "Промпт", "Синт.", "Тесты", "TPR", "CC max", "Pylint", "E / W / R / C"],
            rows=[[r["model"], r["prompt_id"], "+" if r["syntax_ok"] == "True" else "-",
                   f"{r['tests_passed']}/{r['tests_total']}", r["tpr"], r["cc_max"] or "—",
                   r["pylint_score"] or "—", f"{r['pylint_E']}/{r['pylint_W']}/{r['pylint_R']}/{r['pylint_C']}"]
                  for r in metrics],
            col_widths_cm=[2.2, 1.5, 1.3, 1.9, 1.6, 1.8, 1.8, 4.4],
            caption="Таблица 2 — Сводные метрики корректности, сложности и стиля кода",
            alignments=["C", "C", "C", "C", "C", "C", "C", "C"],
        )
    else:
        add_para(doc, "Метрики не вычислены — запустите extract_code.py и analyze.py после прогонов.", italic=True)

    fig_path = LAB_DIR / "answers" / "fig_code_metrics.png"
    if fig_path.exists():
        add_figure(doc, fig_path, "Рисунок 1 — Сравнение TPR, Pylint Score и Max CC по моделям и промптам")

    if supp:
        add_h2(doc, "Дополнительные граничные проверки (supplementary.py)")
        add_table(
            doc,
            headers=["Модель", "Промпт", "Отклоняет bool", "Отклоняет float", "Отклоняет str", "Восст. после ошибки"],
            rows=[[s["model"], s["prompt_id"],
                   "+" if s.get("rejects_bool_true") else "-",
                   "+" if s.get("rejects_float_1_5") else "-",
                   "+" if s.get("rejects_str_3") else "-",
                   "+" if s.get("resume_after_rejection") else "-"]
                  for s in supp],
            col_widths_cm=[2.4, 1.8, 3.0, 3.0, 3.0, 3.3],
            caption="Таблица 3 — Устойчивость решений к граничным типам и сбою броска",
            alignments=["C", "C", "C", "C", "C", "C"],
        )

    if failures:
        add_h2(doc, "Зафиксированные падения тестов")
        add_table(
            doc,
            headers=["Модель", "Промпт", "Тест", "Тип", "Сообщение"],
            rows=[[fl["model"], fl["prompt_id"], fl["test"], fl["kind"], fl["message"]] for fl in failures],
            col_widths_cm=[2.0, 1.5, 4.5, 1.8, 6.7],
            font_size=9,
            caption="Таблица 4 — Список непройденных unit-тестов",
            alignments=["C", "C", "L", "C", "L"],
        )

    add_h1(doc, "4. Выводы")
    add_para(
        doc,
        "Все три сгенерированные версии BowlingGame (P0, P1, P2) от DeepSeek успешно прошли 31 из 31 канонического "
        "unit-теста (TPR = 1.0), однако статический и дополнительный поведенческий анализ выявил критические различия "
        "в инженерном качестве кода. Базовая реализация P0 (89 строк) сконцентрировала всю валидацию в одном методе "
        "_validate с высокой цикломатической сложностью (CC max = 24, Pylint = 9.14; 3 рефакторинг-замечания и 4 "
        "нарушения стиля).",
    )
    add_para(
        doc,
        "Инженерный промпт P1 улучшил архитектуру (CC max снизился до 9, Pylint вырос до 9.87), но допустил тонкий "
        "дефект типизации Python: проверка isinstance(pins, int) пропустила логическое значение True (т.к. bool — "
        "подкласс int), из-за чего P1 провалил пробу rejects_bool_true в supplementary.py. Итоговый промпт P2 с "
        "самопроверкой объединил чистую модульную декомпозицию 10-го фрейма (CC max = 11, CC mean = 5.0), идеальную "
        "оценку Pylint 10.00/10.00 (0 замечаний) и 100% прохождение всех четырёх дополнительных граничных проб.",
    )

    out_docx = LAB_DIR / f"Отчёт_ЛР5_{'_'.join(m.split()[0] for m in cfg['authors'])}.docx"
    out_pdf = LAB_DIR / "report.pdf"
    doc.save(str(out_docx))
    export_pdf_via_word(out_docx, out_pdf)
    print(f"[Lab 05] Report saved: {out_docx} & {out_pdf}")


if __name__ == "__main__":
    main()
