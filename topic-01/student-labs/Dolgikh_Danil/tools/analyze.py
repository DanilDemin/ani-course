from __future__ import annotations

import csv
import json
import re
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

LAB_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = LAB_DIR.parent
DATA_DIR = LAB_DIR / "data"
ANSWERS_DIR = LAB_DIR / "answers"

WORD_RE = re.compile(r"[0-9a-zа-я]+(?:-[0-9a-zа-я]+)*")


def tokenize(text: str) -> list[str]:
    norm = text.lower().replace("ё", "е")
    return WORD_RE.findall(norm)


def rouge_1(hyp_tokens: list[str], ref_tokens: list[str]) -> tuple[float, float, float]:
    if not hyp_tokens or not ref_tokens:
        return 0.0, 0.0, 0.0
    hyp_counts = Counter(hyp_tokens)
    ref_counts = Counter(ref_tokens)
    overlap = sum((hyp_counts & ref_counts).values())
    prec = overlap / len(hyp_tokens)
    rec = overlap / len(ref_tokens)
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) > 0 else 0.0
    return prec, rec, f1


def lcs_length(a: list[str], b: list[str]) -> int:
    if not a or not b:
        return 0
    if len(b) > len(a):
        a, b = b, a
    dp = [0] * (len(b) + 1)
    for tok_a in a:
        prev = 0
        for j, tok_b in enumerate(b, 1):
            cur = dp[j]
            if tok_a == tok_b:
                dp[j] = prev + 1
            else:
                if dp[j - 1] > dp[j]:
                    dp[j] = dp[j - 1]
            prev = cur
    return dp[-1]


def rouge_l(hyp_tokens: list[str], ref_tokens: list[str]) -> tuple[float, float, float]:
    if not hyp_tokens or not ref_tokens:
        return 0.0, 0.0, 0.0
    lcs = lcs_length(hyp_tokens, ref_tokens)
    prec = lcs / len(hyp_tokens)
    rec = lcs / len(ref_tokens)
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) > 0 else 0.0
    return prec, rec, f1


def check_format(text: str, article_id: str) -> dict:
    stripped = text.strip()
    paragraphs = [p for p in re.split(r"\n\s*\n", stripped) if p.strip()]
    single_para = len(paragraphs) == 1
    words = stripped.split()
    wc = len(words)
    len_ok = (100 <= wc <= 130) if article_id == "ru" else (90 <= wc <= 120)

    no_headers_lists = not bool(
        re.search(r"(^|\n)\s*(?:[-*•]|\d+[.)])\s+", stripped)
        or re.search(r"(?:^|\n)\s*(?:аннотация|abstract|ключевые слова|keywords)\s*:", stripped, re.I)
    )
    no_citations = not bool(re.search(r"\[\d+\]|https?://|doi:", stripped, re.I))
    no_formulas = not bool(re.search(r"[=$^\\]", stripped))
    if article_id == "ru":
        impersonal_ok = not bool(re.search(r"\b(?:мы|наш[аеиуо]?|нашем|нами|я|авторы)\b", stripped, re.I))
    else:
        impersonal_ok = not bool(re.search(r"\b(?:we|our|ours|us)\b", stripped, re.I))

    checks = [single_para, len_ok, no_headers_lists, no_citations, no_formulas, impersonal_ok]
    return {
        "word_count": wc,
        "single_paragraph": single_para,
        "length_ok": len_ok,
        "no_headers_lists": no_headers_lists,
        "no_citations": no_citations,
        "no_formulas": no_formulas,
        "impersonal_ok": impersonal_ok,
        "format_score": f"{sum(checks)}/6",
    }


def _read_csv(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def _write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def discover_abstract_files(model: str) -> list[tuple[str, str, Path]]:
    """Support both answers/<model>/<ru|en>/abstract.txt and answers/<model>/<ru|en>/<P0|P1>/abstract.txt."""
    found = []
    for art_id in ("ru", "en"):
        art_dir = ANSWERS_DIR / model / art_id
        if not art_dir.exists():
            continue
        direct = art_dir / "abstract.txt"
        if direct.exists() and direct.read_text(encoding="utf-8").strip():
            found.append((art_id, "P1", direct))
        for p_id in ("P0", "P1"):
            sub = art_dir / p_id / "abstract.txt"
            if sub.exists() and sub.read_text(encoding="utf-8").strip():
                found.append((art_id, p_id, sub))
    return found


def plot_metrics(rows: list[dict], out_path: Path) -> None:
    if not rows:
        return
    has_multi_prompt = len({r["prompt_id"] for r in rows}) > 1
    labels = sorted({f"{r['model']} ({r['prompt_id']})" if has_multi_prompt else r["model"] for r in rows})
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2), sharey=True)
    articles = [("ru", "Статья RU (ИПМ № 3, 2025)"), ("en", "Статья EN (arXiv:2410.14216)")]
    width = 0.35
    x = list(range(len(labels)))

    for ax, (art_id, title) in zip(axes, articles):
        sub = {(f"{r['model']} ({r['prompt_id']})" if has_multi_prompt else r["model"]): r
               for r in rows if r["article"] == art_id}
        r1 = [float(sub[lb]["rouge1_f1"]) if lb in sub else 0.0 for lb in labels]
        rl = [float(sub[lb]["rougel_f1"]) if lb in sub else 0.0 for lb in labels]
        b1 = ax.bar([i - width / 2 for i in x], r1, width, label="ROUGE-1 F1", color="#2563EB")
        b2 = ax.bar([i + width / 2 for i in x], rl, width, label="ROUGE-L F1", color="#0EA5E9")
        for bars in (b1, b2):
            for bar in bars:
                h = bar.get_height()
                if h > 0:
                    ax.text(bar.get_x() + bar.get_width() / 2, h + 0.01, f"{h:.3f}",
                            ha="center", va="bottom", fontsize=8.5)
        ax.set_title(title, fontsize=10.5, fontweight="bold")
        ax.set_xticks(x)
        ax.set_xticklabels(labels)
        ax.set_ylim(0, max(0.65, max(r1 + rl, default=0.5) + 0.12))
        ax.grid(axis="y", linestyle="--", alpha=0.4)
        ax.legend(fontsize=8.5)
    axes[0].set_ylabel("F1-мера")
    fig.suptitle("Сравнение ROUGE-1 и ROUGE-L сгенерированных аннотаций", fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(out_path, dpi=200)
    plt.close(fig)


def main() -> None:
    cfg = json.loads((ROOT_DIR / "common" / "team_config.json").read_text(encoding="utf-8"))
    model_dirs = [m["id"] for m in cfg.get("default_models", [])]
    for p in sorted(ANSWERS_DIR.iterdir()):
        if p.is_dir() and p.name not in model_dirs and p.name != "figures":
            model_dirs.append(p.name)

    refs = {
        "ru": (DATA_DIR / "reference_abstract_ru.txt").read_text(encoding="utf-8").strip(),
        "en": (DATA_DIR / "reference_abstract_en.txt").read_text(encoding="utf-8").strip(),
    }
    ref_toks = {k: tokenize(v) for k, v in refs.items()}

    existing_fc = _read_csv(ANSWERS_DIR / "factcheck.csv")
    fc_map = {(r.get("model", ""), r.get("article", ""), r.get("prompt_id", "P1") or "P1"): r for r in existing_fc}
    existing_runs = _read_csv(ANSWERS_DIR / "run_log.csv")
    runs_map = {(r.get("model", ""), r.get("article", ""), r.get("prompt_id", "P1") or "P1"): r for r in existing_runs}

    rows = []
    for model in model_dirs:
        for art_id, prompt_id, cand_file in discover_abstract_files(model):
            hyp_text = cand_file.read_text(encoding="utf-8").strip()
            hyp_toks = tokenize(hyp_text)
            r1_p, r1_r, r1_f = rouge_1(hyp_toks, ref_toks[art_id])
            rl_p, rl_r, rl_f = rouge_l(hyp_toks, ref_toks[art_id])
            fmt = check_format(hyp_text, art_id)

            key = (model, art_id, prompt_id)
            if key not in fc_map:
                fc_map[key] = {
                    "model": model, "article": art_id, "prompt_id": prompt_id,
                    "hallucinations_count": "", "inaccuracies_count": "",
                    "key_facts_covered": "", "rubric_notes": "",
                }
            if key not in runs_map:
                runs_map[key] = {
                    "model": model, "article": art_id, "prompt_id": prompt_id,
                    "exact_model_name": "", "timing_msk": "", "thinking_mode": "",
                    "web_search": "OFF", "chat_mode": "new_chat", "notes": "",
                }
            fc = fc_map[key]
            ref_wc = len(refs[art_id].split())
            rows.append({
                "model": model,
                "article": art_id,
                "prompt_id": prompt_id,
                "word_count": fmt["word_count"],
                "ref_words": ref_wc,
                "len_ratio": f"{fmt['word_count'] / ref_wc:.2f}",
                "single_paragraph": fmt["single_paragraph"],
                "length_ok": fmt["length_ok"],
                "no_headers_lists": fmt["no_headers_lists"],
                "no_citations": fmt["no_citations"],
                "no_formulas": fmt["no_formulas"],
                "impersonal_ok": fmt["impersonal_ok"],
                "format_score": fmt["format_score"],
                "rouge1_p": f"{r1_p:.4f}",
                "rouge1_r": f"{r1_r:.4f}",
                "rouge1_f1": f"{r1_f:.4f}",
                "rougel_p": f"{rl_p:.4f}",
                "rougel_r": f"{rl_r:.4f}",
                "rougel_f1": f"{rl_f:.4f}",
                "hallucinations_count": fc.get("hallucinations_count", ""),
                "inaccuracies_count": fc.get("inaccuracies_count", ""),
                "key_facts_covered": fc.get("key_facts_covered", ""),
                "answer_path": str(cand_file.relative_to(LAB_DIR)).replace("\\", "/"),
            })

    fieldnames = [
        "model", "article", "prompt_id", "word_count", "ref_words", "len_ratio",
        "single_paragraph", "length_ok", "no_headers_lists", "no_citations",
        "no_formulas", "impersonal_ok", "format_score",
        "rouge1_p", "rouge1_r", "rouge1_f1",
        "rougel_p", "rougel_r", "rougel_f1",
        "hallucinations_count", "inaccuracies_count", "key_facts_covered", "answer_path",
    ]
    out_csv = ANSWERS_DIR / "metrics.csv"
    _write_csv(out_csv, fieldnames, rows)
    _write_csv(
        ANSWERS_DIR / "factcheck.csv",
        ["model", "article", "prompt_id", "hallucinations_count", "inaccuracies_count", "key_facts_covered", "rubric_notes"],
        list(fc_map.values()),
    )
    _write_csv(
        ANSWERS_DIR / "run_log.csv",
        ["model", "article", "prompt_id", "exact_model_name", "timing_msk", "thinking_mode", "web_search", "chat_mode", "notes"],
        list(runs_map.values()),
    )
    (ANSWERS_DIR / "summary.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    if rows:
        plot_metrics(rows, ANSWERS_DIR / "fig_rouge.png")
    print(f"[Lab 01] Processed {len(rows)} abstract(s) -> {out_csv}")


if __name__ == "__main__":
    main()
