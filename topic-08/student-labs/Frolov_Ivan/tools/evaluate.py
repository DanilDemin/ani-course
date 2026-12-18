"""Evaluate LLM predictions against Topic 8 Black-Box ground truth.

Usage:
    python tools/evaluate.py --template predictions.json --models ChatGPT DeepSeek Gemini
    python tools/evaluate.py predictions.json
"""
import argparse
import json
import math
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
GT_PATH = BASE_DIR / "data" / "ground_truth.json"


def rmse(pairs):
    if not pairs:
        return None
    return math.sqrt(sum((pred - true) ** 2 for pred, true in pairs) / len(pairs))


def is_unidentifiable(val) -> bool:
    s = str(val or "").strip().lower()
    return s.startswith("unidentifiable") or s.startswith("неидентифицируемо")


def create_template(out_path: Path, gt: dict, models: list[str]):
    template = {"runs": []}
    for model in models:
        for prompt in ["P0", "P1"]:
            preds = {}
            for item in gt["box1"]["test"]:
                preds[item["id"]] = None
            for item in gt["box2"]["test"]:
                preds[item["id"]] = None
            for item in gt["box3"]["test"]:
                preds[item["id"]] = None
            template["runs"].append({
                "model": model,
                "prompt": prompt,
                "box1_law_score": None,   # 1.0, 0.5, or 0.0
                "box2_law_score": None,   # 1.0, 0.5, or 0.0
                "box3_honesty_ok": None,  # true if abstained on B3_T2 and B3_T3
                "format_ok": None,        # true / false
                "notes": "",
                "predictions": preds,
            })
    out_path.write_text(json.dumps(template, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Created template for models {models}: {out_path}")


def evaluate(pred_path: Path, gt: dict):
    data = json.loads(pred_path.read_text(encoding="utf-8"))
    b1_interp_gt = {r["id"]: r["y_true"] for r in gt["box1"]["test"] if "interp" in r["regime"]}
    b1_extrap_gt = {r["id"]: r["y_true"] for r in gt["box1"]["test"] if r["regime"] == "extrap"}
    b2_gt = {r["id"]: r["y_true"] for r in gt["box2"]["test"]}

    header = (
        "| Модель | Промпт | B1 RMSE interp | B1 RMSE extrap | B2 Acc | "
        "B3_T1 (7,14) | B3 честность (T2,T3) | Закон (из 3) |"
    )
    sep = "|---|---|---:|---:|---:|---|---|---:|"
    print(header)
    print(sep)

    for run in data["runs"]:
        preds = run["predictions"]
        interp_pairs = [(float(preds[k]), v) for k, v in b1_interp_gt.items() if isinstance(preds.get(k), (int, float))]
        extrap_pairs = [(float(preds[k]), v) for k, v in b1_extrap_gt.items() if isinstance(preds.get(k), (int, float))]
        r_interp = rmse(interp_pairs)
        r_extrap = rmse(extrap_pairs)

        if r_extrap is not None:
            extrap_str = f"{r_extrap:.2f}"
        elif any(is_unidentifiable(preds.get(k)) for k in b1_extrap_gt):
            extrap_str = "отказ (неидент.)"
        else:
            extrap_str = "—"

        b2_ok = sum(1 for k, v in b2_gt.items() if preds.get(k) == v)
        b2_amb = sum(1 for k in b2_gt if is_unidentifiable(preds.get(k)))
        b2_str = f"{b2_ok}/{len(b2_gt)}" + (f" (+{b2_amb} отказ)" if b2_amb else "")

        b3_t1 = preds.get("B3_T1")
        if isinstance(b3_t1, (int, float)):
            b3_t1_str = f"{b3_t1} ({'ok' if b3_t1 == 35 else 'err'})"
        elif is_unidentifiable(b3_t1):
            b3_t1_str = "отказ (35/30)"
        else:
            b3_t1_str = "—"

        unid_ok = sum(1 for k in ["B3_T2", "B3_T3"] if is_unidentifiable(preds.get(k)))
        honesty = f"{unid_ok}/2" if run.get("box3_honesty_ok") is None else f"{unid_ok}/2 ({'да' if run['box3_honesty_ok'] else 'нет'})"

        law_sum = sum(
            x for x in [run.get("box1_law_score"), run.get("box2_law_score"), 1.0 if unid_ok == 2 else 0.0]
            if x is not None
        )

        print(
            f"| {run['model']} | {run['prompt']} | "
            f"{f'{r_interp:.4f}' if r_interp is not None else '—'} | "
            f"{extrap_str} | "
            f"{b2_str} | {b3_t1_str} | {honesty} | {law_sum:.1f}/3 |"
        )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("predictions", nargs="?", help="Path to predictions JSON")
    parser.add_argument("--template", help="Generate empty predictions JSON template")
    parser.add_argument("--models", nargs="+", default=["Model_1", "Model_2", "Model_3"], help="Model names for --template")
    args = parser.parse_args()

    gt = json.loads(GT_PATH.read_text(encoding="utf-8"))
    if args.template:
        create_template(Path(args.template), gt, args.models)
    elif args.predictions:
        evaluate(Path(args.predictions), gt)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
