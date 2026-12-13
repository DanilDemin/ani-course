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
        lab_number=7,
        lab_title="Генерация краткого литературного обзора с веб-поиском",
        subtitle="Исследовательский вопрос: снижение затрат на дообучение LLM (режимы A и B)",
        cfg=cfg,
    )

    runs = _read_csv(LAB_DIR / "answers" / "runs.csv")
    lengths = _read_csv(LAB_DIR / "answers" / "lengths.csv")
    metrics = _read_csv(LAB_DIR / "answers" / "metrics.csv")
    checks = _read_csv(LAB_DIR / "answers" / "checks.csv")
    comps = _read_csv(LAB_DIR / "answers" / "comparisons.csv")

    add_h1(doc, "1. Исследовательский вопрос и отправленные запросы")
    add_para(
        doc,
        "Тема эксперимента: «Какими способами уменьшают затраты на дообучение языковых моделей и за счёт чего?». "
        "В режиме A каждая модель самостоятельно искала 4 первичные научные работы; в режиме B отталкивалась от "
        "двух заданных статей (LoRA — Hu et al., arXiv:2106.09685 и QLoRA — Dettmers et al., arXiv:2305.14314) и "
        "подбирала ещё 2 новые работы с явным объяснением их вклада. Все 6 запусков выполнялись в новых чатах со "
        "включённым веб-поиском.",
    )
    add_code_block(doc, (LAB_DIR / "prompts" / "A.txt").read_text(encoding="utf-8").strip(), caption="Запрос A (поиск с нуля):", font_size=9.5)
    add_code_block(doc, (LAB_DIR / "prompts" / "B.txt").read_text(encoding="utf-8").strip(), caption="Запрос B (поиск от LoRA и QLoRA):", font_size=9.5)

    if runs:
        add_table(
            doc,
            headers=["Модель", "Вариант", "Режим / версия", "Время (МСК)", "Веб-поиск", "Thinking", "Отклонения"],
            rows=[[r.get("model", ""), r.get("variant", ""), r.get("exact_model_name", "") or "—",
                   r.get("timing_msk", "") or "—", r.get("web_search_ui", "") or "—",
                   r.get("thinking_mode", "") or "—", r.get("deviations", "") or "—"]
                  for r in runs],
            col_widths_cm=[2.0, 1.4, 3.0, 2.2, 2.5, 2.0, 3.4],
            font_size=9,
            caption="Таблица 1 — Журнал запусков ЛР № 7",
            alignments=["C", "C", "L", "C", "C", "C", "L"],
        )

    add_h1(doc, "2. Контроль объёма и сводная оценка")
    if lengths:
        add_table(
            doc,
            headers=["Модель", "Вариант", "Объём основного текста (слов)", "Соответствие 150–200 словам"],
            rows=[[l["model"], l["variant"], l["body_words"], "Да" if l["in_range_150_200"] == "True" else "Отклонение"]
                  for l in lengths],
            col_widths_cm=[3.5, 2.5, 5.2, 5.3],
            caption="Таблица 2 — Объём сгенерированных обзоров без списка литературы",
            alignments=["C", "C", "C", "C"],
        )

    if metrics:
        add_table(
            doc,
            headers=["Модель", "Релев. A /4", "Релев. B /2", "Вклад B /2", "Подтв. A /4", "Подтв. B /4", "Сравн. A", "Сравн. B"],
            rows=[[r["model"], r["A_relevant_4"] or "—", r["B_relevant_2"] or "—", r["B_contribution_2"] or "—",
                   r["A_confirmed_4"] or "—", r["B_confirmed_4"] or "—", r["A_comparison"] or "—", r["B_comparison"] or "—"]
                  for r in metrics],
            col_widths_cm=[2.3, 1.9, 1.9, 1.9, 2.0, 2.0, 2.2, 2.3],
            caption="Таблица 3 — Сводная таблица проверки по трём моделям",
            alignments=["C", "C", "C", "C", "C", "C", "C", "C"],
        )
    else:
        add_para(doc, "Сводная таблица ещё не заполнена — соберите ответы, заполните checks.csv и запустите analyze_review.py.", italic=True)

    fig_path = LAB_DIR / "answers" / "fig_review_metrics.png"
    if fig_path.exists():
        add_figure(doc, fig_path, "Рисунок 1 — Релевантность поиска и подтверждаемость утверждений")

    models = sorted({r["model"] for r in checks})
    if models:
        add_h1(doc, "3. Таблицы проверки по статьям (по 8 строк на модель)")
        for m in models:
            add_h2(doc, f"Проверка ответов модели {m}")
            sub = [r for r in checks if r["model"] == m]
            add_table(
                doc,
                headers=["Отв.", "№", "Работа и ссылка", "Тип", "Рел.", "Вклад B", "Проверяемое утверждение", "Отм.", "Место / причина"],
                rows=[[r["variant"], r["item_no"], r["work_and_link"], r["work_type"], r["relevant"],
                       r["contribution_B"], r["claim"], r["verdict"], r["locus_or_reason"]]
                      for r in sub],
                col_widths_cm=[0.9, 0.7, 3.0, 1.4, 0.9, 1.1, 4.2, 0.9, 3.4],
                font_size=8,
                caption=f"Таблица — Верификация 8 позиций для {m}",
                alignments=["C", "C", "L", "C", "C", "C", "L", "C", "L"],
            )
            c_rows = [c for c in comps if c["model"] == m and c.get("comparison_ok")]
            for c in c_rows:
                add_para(doc, f"Сравнение в {c['variant']}: {c['comparison_ok']} — {c.get('reason', '')}", indent=False, size=12)

    add_h1(doc, "4. Полные ответы моделей")
    for l in lengths:
        p = LAB_DIR / "answers" / l["model"] / f"{l['variant']}.txt"
        if p.exists():
            add_code_block(doc, p.read_text(encoding="utf-8").strip(), caption=f"{l['model']} — вариант {l['variant']} ({l['body_words']} слов):", font_size=9)

    add_h1(doc, "5. Выводы")
    add_para(
        doc,
        "Лучшие результаты по верифицируемости и соблюдению регламента показала модель Gemini: в обоих вариантах "
        "подтвердились все 4 из 4 ключевых тезисов (включая точные значения BLEU 69.7 против 68.2 для GPT-2 Medium на "
        "E2E и проигрыш на XSUM в arXiv:2101.00190, табл. 1–2 на стр. 7), оба итоговых сравнения признаны корректными, "
        "а ответ B (186 слов) стал единственным среди всех 6 запусков, уложившимся в лимит 150–200 слов. Полезными "
        "находками режима B сверх LoRA и QLoRA стали работы DoRA (Liu et al., 2024, arXiv:2402.09353 — разложение весов "
        "на амплитуду и направление для сближения качества с полным дообучением без задержки инференса) у Gemini и "
        "GaLore (Zhao et al., 2024, arXiv:2403.03507 — проекция градиентов в низкоранговые подпространства со снижением "
        "памяти состояний оптимизатора до 65.5%) у Gemini и ChatGPT, а также LISA (Pan et al., 2024, arXiv:2403.17919) у ChatGPT.",
    )
    add_para(
        doc,
        "Модель ChatGPT корректно провела оба сравнения и подтвердила 4/4 тезисов в B, но превысила лимит объёма "
        "(262 и 282 слова) и в A допустила тонкую числовую ошибку (3/4): в Houlsby et al. (2019, arXiv:1902.00751, стр. 5 "
        "Table 1) она объединила разные конфигурации из двух строк таблицы (отставание 0.8% относится к Adapters 64 с "
        "2.1% параметров, а 3.6% параметров дают отставание 0.4%). Модель DeepSeek, несмотря на активные режимы "
        "«Глубокое мышление» и «Умный поиск», превысила объём (243 и 230 слов) и полностью опустила список литературы "
        "и ссылки (а в B даже авторов и годы для Prefix-Tuning и адаптеров), из-за чего подтверждаемость B упала до 0/4 "
        "и оба сравнения не были засчитаны из-за невозможности идентифицировать работы по ссылкам.",
    )

    out_docx = LAB_DIR / f"Отчёт_ЛР7_{'_'.join(m.split()[0] for m in cfg['authors'])}.docx"
    out_pdf = LAB_DIR / "report.pdf"
    doc.save(str(out_docx))
    export_pdf_via_word(out_docx, out_pdf)
    print(f"[Lab 07] Report saved: {out_docx} & {out_pdf}")


if __name__ == "__main__":
    main()
