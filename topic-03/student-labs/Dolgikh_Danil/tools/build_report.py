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
        lab_number=3,
        lab_title="Проектирование схемы базы данных в формате DBML с использованием LLM",
        subtitle="Вариант № 12 «Больница»: первичная генерация и итерационное исправление",
        cfg=cfg,
    )

    metrics = _read_csv(LAB_DIR / "answers" / "metrics.csv")
    runs = _read_csv(LAB_DIR / "answers" / "run_log.csv")
    checklist = _read_csv(LAB_DIR / "answers" / "checklist.csv")

    add_h1(doc, "1. Предметная область и задача")
    add_para(
        doc,
        "В рамках лабораторной работы исследуется способность больших языковых моделей проектировать "
        "реляционную схему базы данных (в нотации DBML с последующей визуализацией в dbdiagram.io) для "
        "информационной системы «Больница», включая обработку сложных связей M:N и жизненных граничных случаев.",
    )
    variant_txt = (LAB_DIR / "data" / "variant_hospital.md").read_text(encoding="utf-8")
    cond_block = variant_txt.split("---")[0].replace("# Вариант «Больница» (ЛР № 3)", "").strip()
    add_code_block(doc, cond_block, caption="Условие предметной области «Больница»:", font_size=9.5)

    add_h1(doc, "2. Методика и промпты")
    add_para(
        doc,
        "Каждая модель тестировалась в две итерации в рамках одного диалога: сначала по промпту P0 "
        "строилась исходная схема DBML (initial), затем после проверки предметных и жизненных ограничений "
        "модель получала замечания по шаблону P1 для построения исправленной схемы (final).",
    )
    add_code_block(doc, (LAB_DIR / "prompts" / "P0_initial.txt").read_text(encoding="utf-8").strip(), caption="Стартовый промпт P0:", font_size=9)
    add_code_block(doc, (LAB_DIR / "prompts" / "P1_fix_template.txt").read_text(encoding="utf-8").strip(), caption="Шаблон уточняющего промпта P1:", font_size=9)

    if runs:
        add_table(
            doc,
            headers=["Модель", "Этап", "Версия модели", "Время (МСК)", "Thinking", "Примечания"],
            rows=[[r.get("model", ""), r.get("stage", ""), r.get("exact_model_name", "") or "—",
                   r.get("timing_msk", "") or "—", r.get("thinking_mode", "") or "—", r.get("notes", "") or "—"]
                  for r in runs],
            col_widths_cm=[2.5, 1.8, 3.8, 2.5, 2.2, 3.7],
            caption="Таблица 1 — Журнал прогонов ЛР № 3",
            alignments=["C", "C", "L", "C", "C", "L"],
        )

    add_h1(doc, "3. Количественный и структурный анализ схем")
    if metrics:
        add_table(
            doc,
            headers=["Модель", "Этап", "Таблицы", "Enum", "PK", "FK", "Домен", "Доза/сутки", "Переводы"],
            rows=[[r["model"], r["stage"], r["tables"], r["enums"], r["pk_fields"], r["fk_relations"],
                   r["domain_score"], "+" if r["overdose_and_daily_dose"] == "True" else "-",
                   "+" if r["transfers_and_history"] == "True" else "-"]
                  for r in metrics],
            col_widths_cm=[2.3, 1.6, 1.7, 1.4, 1.4, 1.4, 2.0, 2.4, 2.3],
            caption="Таблица 2 — Структурные метрики извлечённых DBML-схем",
            alignments=["C", "C", "C", "C", "C", "C", "C", "C", "C"],
        )
    else:
        add_para(doc, "Схемы DBML ещё не обработаны — выполните extract_and_check_dbml.py после прогонов.", italic=True)

    if checklist and any(r.get("dbdiagram_ok") for r in checklist):
        add_table(
            doc,
            headers=["Модель", "Этап", "PK/FK", "Передоз.", "Переводы", "История", "dbdiagram", "Комментарий"],
            rows=[[r["model"], r["stage"], r["pk_fk_valid"], r["overdose_control"],
                   r["transfer_and_beds"], r["history_preserved"], r["dbdiagram_ok"], r["manual_comment"]]
                  for r in checklist],
            col_widths_cm=[2.0, 1.4, 1.4, 1.8, 1.8, 1.6, 1.8, 4.7],
            font_size=9.5,
            caption="Таблица 3 — Результаты проверки жизненных ситуаций",
            alignments=["C", "C", "C", "C", "C", "C", "C", "L"],
        )

    add_h1(doc, "4. Визуализации схем и код DBML")
    models = sorted({r["model"] for r in metrics})
    fig_idx = 1
    for m in models:
        add_h2(doc, f"Модель {m}")
        for stage, label in (("initial", "первичная схема"), ("final", "исправленная схема")):
            png = LAB_DIR / "answers" / m / f"{stage}_diagram.png"
            dbml = LAB_DIR / "answers" / m / f"{stage}.dbml"
            if png.exists():
                add_figure(doc, png, f"Рисунок {fig_idx} — ER-диаграмма ({m}, {label})")
                fig_idx += 1
            if dbml.exists():
                add_code_block(doc, dbml.read_text(encoding="utf-8").strip(), caption=f"Код DBML ({m}, {stage}):", font_size=8.5)

    add_h1(doc, "5. Выводы")
    add_para(
        doc,
        "Первичная генерация DeepSeek (initial) в режиме рассуждений сформировала связный каркас базы данных «Больница» "
        "из 17 таблиц, 8 перечислений (Enum), 17 суррогатных первичных ключей, 30 внешних связей, 69 полей NOT NULL и "
        "13 индексных блоков, обеспечив базовую нормализацию и отделение истории переводов (bed_stays, "
        "doctor_employments). Однако ручная проверка предметных и жизненных ограничений показала существенные пробелы: "
        "в таблице отделений departments отсутствовал явный лимит коек (bed_limit), в справочнике medications не была "
        "задана предельно допустимая суточная доза (max_daily_dose) для предотвращения передозировки при нескольких "
        "диагнозах, в medication_orders и procedure_orders не было полей patient_id, prescribed_date и суточных "
        "уникальных индексов, а признак основного диагноза is_primary перезаписывался без сохранения истории изменений.",
    )
    add_para(
        doc,
        "На второй итерации (final) по уточняющему промпту P1 модель целенаправленно устранила все выявленные замечания: "
        "схема расширена до 18 таблиц, 8 Enum, 18 PK, 34 внешних связей, 79 полей NOT NULL и 14 индексных блоков за счёт "
        "добавления departments.bed_limit, medications.max_daily_dose, полей patient_id и prescribed_date с уникальными "
        "суточными индексами в ордерах, а также таблицы patient_primary_disease_history. Итоговая схема прошла все 8 "
        "автоматических доменных проверок, все 7 ручных проверок жизненных ситуаций и успешно визуализирована в "
        "dbdiagram.io (как для initial, так и для final).",
    )

    out_docx = LAB_DIR / f"Отчёт_ЛР3_{'_'.join(m.split()[0] for m in cfg['authors'])}.docx"
    out_pdf = LAB_DIR / "report.pdf"
    doc.save(str(out_docx))
    export_pdf_via_word(out_docx, out_pdf)
    print(f"[Lab 03] Report saved: {out_docx} & {out_pdf}")


if __name__ == "__main__":
    main()
