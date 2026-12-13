from __future__ import annotations

import csv
import json
import math
import re
from collections import Counter
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sacrebleu.metrics import BLEU, CHRF

LAB_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = LAB_DIR.parent
sys.path.insert(0, str(ROOT_DIR))
from common.csv_utils import sync_csv_templates

DATA_DIR = LAB_DIR / "data"
ANSWERS_DIR = LAB_DIR / "answers"

WORD_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def split_sections(text: str) -> tuple[str, str]:
    """Split model output into [A] and [B] parts robustly."""
    norm = text.replace("\r\n", "\n")
    m_b = re.search(r"(?:^|\n)\s*(?:\*\*|#+)?\s*\[?\s*B\s*\]?\s*(?:\*\*)?\s*\n", norm, re.I)
    m_a = re.search(r"(?:^|\n)\s*(?:\*\*|#+)?\s*\[?\s*A\s*\]?\s*(?:\*\*)?\s*\n", norm, re.I)
    if m_a and m_b and m_a.start() < m_b.start():
        part_a = norm[m_a.end():m_b.start()].strip()
        part_b = norm[m_b.end():].strip()
    elif m_b:
        part_a = norm[:m_b.start()].strip()
        part_b = norm[m_b.end():].strip()
    else:
        part_a = norm.strip()
        part_b = ""
    return part_a, part_b


def strip_labels(text: str) -> str:
    cleaned_lines = []
    for line in text.splitlines():
        line = re.sub(
            r"^\s*(?:\*\*|#)?\s*(?:Title|Abstract|Key\s*words?|Заголовок|Аннотация|Ключевые слова)\s*:?\s*(?:\*\*)?\s*",
            "",
            line,
            flags=re.I,
        )
        if line.strip():
            cleaned_lines.append(line.strip())
    return " ".join(cleaned_lines)


def tfidf_cosine(text1: str, text2: str) -> float:
    """Compute TF-IDF cosine similarity between two English texts (matching Lab 2 reference metric)."""
    t1 = WORD_RE.findall(text1.lower())
    t2 = WORD_RE.findall(text2.lower())
    if not t1 or not t2:
        return 0.0
    vocab = sorted(set(t1) | set(t2))
    c1, c2 = Counter(t1), Counter(t2)
    docs = [c1, c2]
    n_docs = len(docs)
    vecs = []
    for c in docs:
        tot = sum(c.values()) or 1
        vec = []
        for w in vocab:
            tf = c[w] / tot
            df = sum(1 for d in docs if d[w] > 0)
            idf = math.log((n_docs + 1) / (df + 1)) + 1.0
            vec.append(tf * idf)
        vecs.append(vec)
    dot = sum(a * b for a, b in zip(vecs[0], vecs[1]))
    n1 = math.sqrt(sum(a * a for a in vecs[0]))
    n2 = math.sqrt(sum(b * b for b in vecs[1]))
    return dot / (n1 * n2) if n1 > 0 and n2 > 0 else 0.0


def load_glossary() -> list[dict]:
    with (DATA_DIR / "glossary.csv").open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def load_existing_term_overrides() -> dict[tuple[str, str, str], dict]:
    path = ANSWERS_DIR / "term_scores.csv"
    out = {}
    if not path.exists():
        return out
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            key = (row.get("model", ""), row.get("prompt_id", ""), row.get("term_ru", ""))
            if any(row.get(c, "").strip() for c in ("manual_score", "manual_comment")):
                out[key] = row
    return out


def match_term(text: str, expected: str, alternatives_pipe: str) -> tuple[bool, str]:
    low = " ".join(text.lower().split())
    candidates = [expected.strip()] + [a.strip() for a in alternatives_pipe.split("|") if a.strip()]
    for cand in candidates:
        c_low = cand.lower()
        # Allow minor plural/hyphen variants cleanly
        pattern = re.escape(c_low).replace(r"\-", r"[-\s]?")
        if re.search(pattern, low):
            return True, cand
    return False, ""


def plot_metrics(rows: list[dict], out_path: Path) -> None:
    if not rows:
        return
    models = sorted({r["model"] for r in rows})
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.2))
    metrics_spec = [
        ("bleu_body", "BLEU-4 (часть A, без меток)"),
        ("chrf2_body", "chrF2 (часть A)"),
        ("tfidf_cosine", "TF-IDF Cosine (часть A)"),
    ]
    width = 0.35
    x = list(range(len(models)))
    for ax, (col, title) in zip(axes, metrics_spec):
        p1 = [next((float(r[col]) for r in rows if r["model"] == m and r["prompt_id"] == "P1"), 0.0) for m in models]
        p2 = [next((float(r[col]) for r in rows if r["model"] == m and r["prompt_id"] == "P2"), 0.0) for m in models]
        b1 = ax.bar([i - width / 2 for i in x], p1, width, label="P1 (базовый)", color="#64748B")
        b2 = ax.bar([i + width / 2 for i in x], p2, width, label="P2 (глоссарий)", color="#2563EB")
        for bars in (b1, b2):
            for bar in bars:
                h = bar.get_height()
                if h > 0:
                    ax.text(bar.get_x() + bar.get_width() / 2, h, f"{h:.2f}",
                            ha="center", va="bottom", fontsize=8)
        ax.set_title(title, fontsize=10, fontweight="bold")
        ax.set_xticks(x)
        ax.set_xticklabels(models)
        ax.grid(axis="y", linestyle="--", alpha=0.4)
        ax.legend(fontsize=8)
    fig.suptitle("Сравнение качества перевода (ЛР № 2: P1 vs P2)", fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(out_path, dpi=200)
    plt.close(fig)


def main() -> None:
    cfg = json.loads((ROOT_DIR / "common" / "team_config.json").read_text(encoding="utf-8"))
    model_dirs = [m["id"] for m in cfg.get("default_models", [])]
    for p in sorted(ANSWERS_DIR.iterdir()):
        if p.is_dir() and p.name not in model_dirs:
            model_dirs.append(p.name)

    ref_raw = (DATA_DIR / "reference_A_en.txt").read_text(encoding="utf-8").strip()
    ref_body = strip_labels(ref_raw)
    glossary = load_glossary()
    overrides = load_existing_term_overrides()

    bleu_metric = BLEU(lowercase=True, tokenize="13a", smooth_method="exp", effective_order=True)
    chrf_metric = CHRF(beta=2)

    metric_rows = []
    term_rows = []
    for model in model_dirs:
        for prompt_id in ("P1", "P2"):
            resp_file = ANSWERS_DIR / model / prompt_id / "response.txt"
            if not resp_file.exists() or not resp_file.read_text(encoding="utf-8").strip():
                continue
            raw_resp = resp_file.read_text(encoding="utf-8").strip()
            part_a, part_b = split_sections(raw_resp)
            hyp_body = strip_labels(part_a)

            bleu_body = bleu_metric.sentence_score(hyp_body, [ref_body]).score
            bleu_raw = bleu_metric.sentence_score(part_a, [ref_raw]).score
            chrf2_body = chrf_metric.sentence_score(hyp_body, [ref_body]).score
            cos = tfidf_cosine(hyp_body, ref_body)

            term_hits = 0.0
            manual_pts = 0.0
            has_manual = False
            for g in glossary:
                in_a, var_a = match_term(part_a, g["expected_en"], g["alternatives_en"])
                in_b, var_b = match_term(part_b, g["expected_en"], g["alternatives_en"])
                if in_a or in_b:
                    term_hits += 1.0
                ov = overrides.get((model, prompt_id, g["term_ru"]), {})
                ms = ov.get("manual_score", "").strip()
                if ms:
                    has_manual = True
                    try:
                        manual_pts += float(ms)
                    except ValueError:
                        pass
                term_rows.append({
                    "model": model,
                    "prompt_id": prompt_id,
                    "term_ru": g["term_ru"],
                    "expected_en": g["expected_en"],
                    "found_in_A": in_a,
                    "found_in_B": in_b,
                    "matched_variant": var_a or var_b,
                    "manual_score": ms,
                    "manual_comment": ov.get("manual_comment", "").strip(),
                })

            metric_rows.append({
                "model": model,
                "prompt_id": prompt_id,
                "part_A_words": len(hyp_body.split()),
                "part_B_words": len(part_b.split()),
                "has_B_marker": bool(part_b),
                "bleu_body": f"{bleu_body:.2f}",
                "bleu_raw": f"{bleu_raw:.2f}",
                "chrf2_body": f"{chrf2_body:.2f}",
                "tfidf_cosine": f"{cos:.4f}",
                "glossary_auto_hits": f"{int(term_hits)}/{len(glossary)}",
                "glossary_manual_score": f"{manual_pts:.1f}/{len(glossary)}" if has_manual else "",
            })

    with (ANSWERS_DIR / "metrics.csv").open("w", encoding="utf-8", newline="") as f:
        fn = [
            "model", "prompt_id", "part_A_words", "part_B_words", "has_B_marker",
            "bleu_body", "bleu_raw", "chrf2_body", "tfidf_cosine",
            "glossary_auto_hits", "glossary_manual_score",
        ]
        w = csv.DictWriter(f, fieldnames=fn)
        w.writeheader()
        w.writerows(metric_rows)

    with (ANSWERS_DIR / "term_scores.csv").open("w", encoding="utf-8", newline="") as f:
        fn = [
            "model", "prompt_id", "term_ru", "expected_en",
            "found_in_A", "found_in_B", "matched_variant", "manual_score", "manual_comment",
        ]
        w = csv.DictWriter(f, fieldnames=fn)
        w.writeheader()
        w.writerows(term_rows)

    sync_csv_templates(
        ANSWERS_DIR / "run_log.csv",
        ["model", "prompt_id", "exact_model_name", "timing_msk", "thinking_mode", "web_search", "chat_mode", "notes"],
        ["model", "prompt_id"],
        [(r["model"], r["prompt_id"]) for r in metric_rows],
        lambda k: {"model": k[0], "prompt_id": k[1], "exact_model_name": "", "timing_msk": "",
                   "thinking_mode": "", "web_search": "OFF", "chat_mode": "new_chat", "notes": ""},
    )

    if metric_rows:
        plot_metrics(metric_rows, ANSWERS_DIR / "fig_translation_metrics.png")
    print(f"[Lab 02] Processed {len(metric_rows)} translation response(s).")


if __name__ == "__main__":
    main()
