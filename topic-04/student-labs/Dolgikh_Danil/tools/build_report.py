from __future__ import annotations

import csv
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
        lab_number=4,
        lab_title="Построение UML-диаграмм с использованием больших языковых моделей",
        subtitle="Кейс «Прокат фотокамер» (R1–R8): сравнение базового (P0) и строгого (P1) промптов",
        cfg=cfg,
    )

    runs = _read_csv(LAB_DIR / "answers" / "run_log.csv")
    renders = _read_csv(LAB_DIR / "answers" / "render.csv")
    matrix = _read_csv(LAB_DIR / "answers" / "matrix.csv")
    scenarios = _read_csv(LAB_DIR / "answers" / "scenarios.csv")

    add_h1(doc, "1. Постановка задачи и контрольные сценарии")
    add_para(
        doc,
        "В работе оценивается способность больших языковых моделей строить согласованный комплект из четырёх UML-диаграмм "
        "(Use Case, Class, Sequence, State Machine) в синтаксисе PlantUML по формальным требованиям R1–R8.",
    )
    prob = (LAB_DIR / "data" / "problem_statement.md").read_text(encoding="utf-8").strip()
    add_code_block(doc, prob, caption="Условие R1–R8 и сценарии S1–S4:", font_size=9.5)

    add_h1(doc, "2. Промпты и протокол запусков")
    add_code_block(doc, (LAB_DIR / "prompts" / "P0.txt").read_text(encoding="utf-8").strip(), caption="Промпт P0 (базовый):", font_size=9.5)
    add_code_block(doc, (LAB_DIR / "prompts" / "P1.txt").read_text(encoding="utf-8").strip(), caption="Промпт P1 (с проверками и трассировкой):", font_size=9.5)

    if runs:
        add_table(
            doc,
            headers=["Модель", "Промпт", "Версия модели", "Время (МСК)", "Thinking", "Примечания"],
            rows=[[r.get("model", ""), r.get("prompt_id", ""), r.get("exact_model_name", "") or "—",
                   r.get("timing_msk", "") or "—", r.get("thinking_mode", "") or "—", r.get("notes", "") or "—"]
                  for r in runs],
            col_widths_cm=[2.5, 1.8, 3.8, 2.5, 2.2, 3.7],
            caption="Таблица 1 — Протокол прогонов ЛР № 4",
            alignments=["C", "C", "L", "C", "C", "L"],
        )

    add_h1(doc, "3. Синтаксическая корректность и рендеринг PlantUML")
    if renders:
        add_table(
            doc,
            headers=["Модель", "Промпт", "Диаграмма", "Блок найден", "Рендер ОК", "Ошибка рендера"],
            rows=[[r["model"], r["prompt_id"], r["diagram"], r["found_block"], r["render_ok"], r["error"] or "—"]
                  for r in renders],
            col_widths_cm=[2.5, 1.6, 2.4, 2.2, 2.0, 5.8],
            font_size=9.5,
            caption="Таблица 2 — Результаты автоматического рендеринга диаграмм PlantUML",
            alignments=["C", "C", "C", "C", "C", "L"],
        )
    else:
        add_para(doc, "Диаграммы ещё не обработаны — запустите tools/process_uml.py после прогонов.", italic=True)

    if any(r.get("status") for r in matrix):
        add_h2(doc, "Матрица трассировки R1–R8")
        add_table(
            doc,
            headers=["Модель", "Промпт", "Треб.", "Статус", "Элемент / строка", "Обоснование"],
            rows=[[r["model"], r["prompt_id"], r["req_id"], r["status"], r["element_or_line"], r["rationale"]]
                  for r in matrix if r.get("status")],
            col_widths_cm=[2.0, 1.3, 1.3, 2.2, 3.8, 5.9],
            font_size=9,
            caption="Таблица 3 — Матрица соответствия требованиям R1–R8",
            alignments=["C", "C", "C", "C", "L", "L"],
        )

    if any(r.get("passed") for r in scenarios):
        add_h2(doc, "Проверка интервальных сценариев")
        add_table(
            doc,
            headers=["Модель", "Промпт", "Сцен.", "Ожидание", "Результат", "Комментарий"],
            rows=[[r["model"], r["prompt_id"], r["scenario_id"], r["expected"], r["passed"], r["comment"]]
                  for r in scenarios if r.get("passed")],
            col_widths_cm=[2.0, 1.4, 1.4, 2.5, 1.8, 7.4],
            font_size=9.5,
            caption="Таблица 4 — Результаты мысленного прогона сценариев S1–S4",
            alignments=["C", "C", "C", "C", "C", "L"],
        )

    add_h1(doc, "4. Сгенерированные комплекты диаграмм")
    models = sorted({r["model"] for r in renders})
    fig_idx = 1
    for m in models:
        for p in ("P0", "P1"):
            collage = LAB_DIR / "answers" / m / p / "collage.png"
            if collage.exists():
                add_figure(doc, collage, f"Рисунок {fig_idx} — Комплект 4 диаграмм ({m}, промпт {p})")
                fig_idx += 1

    add_h1(doc, "5. Выводы")
    add_para(
        doc,
        "Все 8 диаграмм PlantUML (4 для P0 и 4 для P1) в ответах DeepSeek сгенерированы синтаксически корректно "
        "и отрендерились сервером PlantUML с первой попытки (8/8). Однако смысловой анализ выявил принципиальные "
        "ошибки базового промпта P0: модель ввела фиктивное состояние «Проверка» и статус отказа BookingStatus.REJECTED / "
        "«Отклонена», несмотря на требование о том, что при отказе бронь не создаётся, смешала английские (Class) и "
        "русские (Sequence/State) имена и не показала границу системы в Sequence.",
    )
    add_para(
        doc,
        "Строгий промпт P1 устранил перечисленные дефекты: все 8 требований R1–R8 выполнены полностью, 4 интервальных "
        "сценария S1–S4 пройдены без противоречий, введена граница системы (box), унифицированы русские имена и статусы "
        "(«Подтверждена», «Отменена»), а в Class и State явно закреплено несоздание сущности Бронь при отказе. "
        "Единственным мелким недочётом P1 остаётся использование в Use Case пунктирной стрелки без стереотипа <<extend>> "
        "для веток подтверждения/отказа от шага проверки пересечений.",
    )

    out_docx = LAB_DIR / f"Отчёт_ЛР4_{'_'.join(m.split()[0] for m in cfg['authors'])}.docx"
    out_pdf = LAB_DIR / "report.pdf"
    doc.save(str(out_docx))
    export_pdf_via_word(out_docx, out_pdf)
    print(f"[Lab 04] Report saved: {out_docx} & {out_pdf}")


if __name__ == "__main__":
    main()
