from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

LAB_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = LAB_DIR.parent
sys.path.insert(0, str(ROOT_DIR))
from common.csv_utils import sync_csv_templates

ANSWERS_DIR = LAB_DIR / "answers"


def extract_dbml_block(text: str) -> str:
    """Extract DBML code block from markdown response or fallback to raw text if Table declarations exist."""
    blocks = re.findall(r"```(?:dbml)?\s*\n(.*?)```", text, flags=re.DOTALL | re.I)
    if blocks:
        # Pick longest block containing 'Table '
        cand = [b for b in blocks if re.search(r"\bTable\s+", b, re.I)]
        return (max(cand, key=len) if cand else max(blocks, key=len)).strip()
    if re.search(r"^\s*(?:Table|Enum|Project)\s+", text, flags=re.M | re.I):
        return text.strip()
    return ""


def parse_dbml_metrics(dbml: str) -> dict:
    tables = re.findall(r"(?i)^\s*Table\s+([^\s{]+)", dbml, flags=re.M)
    enums = re.findall(r"(?i)^\s*Enum\s+([^\s{]+)", dbml, flags=re.M)
    inline_refs = re.findall(r"\[[^\]]*\bref\s*:", dbml, flags=re.I)
    standalone_refs = re.findall(r"(?i)^\s*Ref(?:\s+[^:]+)?\s*:", dbml, flags=re.M)
    pk_count = len(re.findall(r"\[[^\]]*\bpk\b", dbml, flags=re.I))
    fk_count = len(inline_refs) + len(standalone_refs)
    not_null_count = len(re.findall(r"\[[^\]]*\bnot\s+null\b", dbml, flags=re.I))
    index_blocks = len(re.findall(r"(?i)\bIndexes\s*\{", dbml))

    low = dbml.lower()
    checks = {
        "departments_and_beds": bool(re.search(r"dep|отдел", low) and re.search(r"bed|коек|койк|capacity", low)),
        "doctors_lifecycle": bool(re.search(r"doc|врач", low) and re.search(r"dismiss|fired|active|status|hire|увол", low)),
        "patients_in_outpatient": bool(re.search(r"pat|пациент|больн", low) and re.search(r"outpatient|ambulat|амбул|hospital|inpatient|admission|койк|bed", low)),
        "diagnoses_many_to_many": bool(re.search(r"diag|болезн|disease", low) and fk_count >= 4),
        "medicines_and_procedures": bool(re.search(r"med|drug|лекар", low) and re.search(r"proc|процед", low)),
        "overdose_and_daily_dose": bool(re.search(r"max_daily|daily_dose|max_dose|доза|dosage|overdose", low)),
        "daily_patient_state": bool(re.search(r"state|status|состоян", low) and re.search(r"reanim|intensive|dead|deceased|healthy|выпис|умер", low)),
        "transfers_and_history": bool(re.search(r"transfer|перевод|history|admission|stay|discharg", low)),
    }
    passed = sum(1 for v in checks.values() if v)
    return {
        "tables": len(tables),
        "enums": len(enums),
        "pk_fields": pk_count,
        "fk_relations": fk_count,
        "not_null_fields": not_null_count,
        "index_blocks": index_blocks,
        "domain_score": f"{passed}/8",
        "table_names": ", ".join(tables[:15]),
        **checks,
    }


def main() -> None:
    cfg = json.loads((ROOT_DIR / "common" / "team_config.json").read_text(encoding="utf-8"))
    model_dirs = [m["id"] for m in cfg.get("default_models", [])]
    for p in sorted(ANSWERS_DIR.iterdir()):
        if p.is_dir() and p.name not in model_dirs:
            model_dirs.append(p.name)

    rows = []
    for model in model_dirs:
        for stage in ("initial", "final"):
            txt_path = ANSWERS_DIR / model / f"{stage}.txt"
            dbml_path = ANSWERS_DIR / model / f"{stage}.dbml"
            if txt_path.exists() and txt_path.read_text(encoding="utf-8").strip():
                dbml = extract_dbml_block(txt_path.read_text(encoding="utf-8"))
                if dbml:
                    dbml_path.write_text(dbml + "\n", encoding="utf-8")
            if not dbml_path.exists() or not dbml_path.read_text(encoding="utf-8").strip():
                continue

            dbml = dbml_path.read_text(encoding="utf-8")
            m = parse_dbml_metrics(dbml)
            has_png = (ANSWERS_DIR / model / f"{stage}_diagram.png").exists()
            rows.append({
                "model": model,
                "stage": stage,
                "has_diagram_png": has_png,
                "tables": m["tables"],
                "enums": m["enums"],
                "pk_fields": m["pk_fields"],
                "fk_relations": m["fk_relations"],
                "not_null_fields": m["not_null_fields"],
                "index_blocks": m["index_blocks"],
                "domain_score": m["domain_score"],
                "departments_and_beds": m["departments_and_beds"],
                "doctors_lifecycle": m["doctors_lifecycle"],
                "overdose_and_daily_dose": m["overdose_and_daily_dose"],
                "daily_patient_state": m["daily_patient_state"],
                "transfers_and_history": m["transfers_and_history"],
                "table_names": m["table_names"],
            })

    out_csv = ANSWERS_DIR / "metrics.csv"
    fieldnames = [
        "model", "stage", "has_diagram_png", "tables", "enums", "pk_fields", "fk_relations",
        "not_null_fields", "index_blocks", "domain_score",
        "departments_and_beds", "doctors_lifecycle", "overdose_and_daily_dose",
        "daily_patient_state", "transfers_and_history", "table_names",
    ]
    with out_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)

    active_keys = [(r["model"], r["stage"]) for r in rows]
    sync_csv_templates(
        ANSWERS_DIR / "run_log.csv",
        ["model", "stage", "exact_model_name", "timing_msk", "thinking_mode", "web_search", "chat_mode", "notes"],
        ["model", "stage"],
        active_keys,
        lambda k: {"model": k[0], "stage": k[1], "exact_model_name": "", "timing_msk": "", "thinking_mode": "",
                   "web_search": "OFF", "chat_mode": "new_chat" if k[1] == "initial" else "same_chat", "notes": ""},
    )
    sync_csv_templates(
        ANSWERS_DIR / "checklist.csv",
        ["model", "stage", "domain_entities", "pk_fk_valid", "status_enums", "overdose_control",
         "transfer_and_beds", "history_preserved", "dbdiagram_ok", "manual_comment"],
        ["model", "stage"],
        active_keys,
        lambda k: {"model": k[0], "stage": k[1], "domain_entities": "", "pk_fk_valid": "", "status_enums": "",
                   "overdose_control": "", "transfer_and_beds": "", "history_preserved": "",
                   "dbdiagram_ok": "", "manual_comment": ""},
    )
    print(f"[Lab 03] Extracted & checked {len(rows)} DBML schema(s) -> {out_csv}")


if __name__ == "__main__":
    main()
