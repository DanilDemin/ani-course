from __future__ import annotations

import csv
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

LAB_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = LAB_DIR.parent
sys.path.insert(0, str(ROOT_DIR))
from common.csv_utils import sync_csv_templates

ANSWERS_DIR = LAB_DIR / "answers"
DATA_DIR = LAB_DIR / "data"

DOI_RE = re.compile(r"\b(10\.\d{4,9}/[^\s\]\),;\"'<>]+)")
ARXIV_RE = re.compile(r"\b(\d{4}\.\d{4,5}(?:v\d+)?)\b")


def lookup_doi(doi: str, cache: dict) -> dict:
    clean_doi = doi.rstrip(".,)")
    if clean_doi in cache:
        return cache[clean_doi]
    url = f"https://api.crossref.org/works/{urllib.parse.quote(clean_doi, safe='')}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "ANI-Lab6-Verifier/1.0 (mailto:student@spbstu.ru)"})
        with urllib.request.urlopen(req, timeout=12) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        msg = data.get("message", {})
        titles = msg.get("title") or []
        title = titles[0] if titles else ""
        issued = (msg.get("issued") or {}).get("date-parts") or [[]]
        year = str(issued[0][0]) if issued and issued[0] else ""
        res = {"status": "exists", "title": title, "year": year}
    except urllib.error.HTTPError as e:
        res = {"status": "not_found" if e.code == 404 else f"http_{e.code}", "title": "", "year": ""}
    except Exception as e:
        res = {"status": f"err:{type(e).__name__}", "title": "", "year": ""}
    cache[clean_doi] = res
    return res


def lookup_arxiv(arxiv_id: str, cache: dict) -> dict:
    key = f"arxiv:{arxiv_id}"
    if key in cache:
        return cache[key]
    url = f"https://export.arxiv.org/api/query?id_list={urllib.parse.quote(arxiv_id)}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "ANI-Lab6-Verifier/1.0"})
        with urllib.request.urlopen(req, timeout=12) as resp:
            xml_bytes = resp.read()
        root = ET.fromstring(xml_bytes)
        ns = {"a": "http://www.w3.org/2005/Atom"}
        entry = root.find("a:entry", ns)
        if entry is None:
            res = {"status": "not_found", "title": "", "year": ""}
        else:
            title = " ".join((entry.findtext("a:title", "", ns) or "").split())
            pub = entry.findtext("a:published", "", ns) or ""
            year = pub[:4] if len(pub) >= 4 else ""
            res = {"status": "exists" if title else "not_found", "title": title, "year": year}
    except Exception as e:
        res = {"status": f"err:{type(e).__name__}", "title": "", "year": ""}
    cache[key] = res
    return res


def extract_citations_from_response(text: str) -> list[dict]:
    """Extract numbered reference lines after markdown table or numbered bibliography block."""
    items = []
    # Match numbered list lines: "1. Author..." or "[1] Author..."
    for line in text.splitlines():
        m = re.match(r"^\s*(?:\[(\d+)\]|(\d+)\.)\s+(.+)$", line.strip())
        if not m:
            continue
        num = m.group(1) or m.group(2)
        body = m.group(3).strip()
        if len(body) < 15:
            continue
        dois = DOI_RE.findall(body)
        arxivs = ARXIV_RE.findall(body)
        identifier = dois[0].rstrip(".,)") if dois else (f"arXiv:{arxivs[0]}" if arxivs else "")
        items.append({"source_num": num, "raw_citation": body, "doi_or_arxiv": identifier})
    return items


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


def plot_metrics(rows: list[dict], out_path: Path) -> None:
    if not rows:
        return
    models = sorted({r["model"] for r in rows})
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.2))
    specs = [("E_pct", "Существование источников E (%)"), ("C_pct", "Покрытие тезисов C (%)"), ("A_pct", "Точность привязок A (%)")]
    width = 0.35
    x = list(range(len(models)))
    for ax, (col, title) in zip(axes, specs):
        p0 = [next((float(r[col]) for r in rows if r["model"] == m and r["prompt"] == "P0" and r[col] != ""), 0.0) for m in models]
        p1 = [next((float(r[col]) for r in rows if r["model"] == m and r["prompt"] == "P1" and r[col] != ""), 0.0) for m in models]
        b0 = ax.bar([i - width / 2 for i in x], p0, width, label="P0 (базовый)", color="#64748B")
        b1 = ax.bar([i + width / 2 for i in x], p1, width, label="P1 (строгий)", color="#2563EB")
        for bars in (b0, b1):
            for bar in bars:
                h = bar.get_height()
                if h > 0:
                    ax.text(bar.get_x() + bar.get_width() / 2, h + 1, f"{h:.0f}%",
                            ha="center", va="bottom", fontsize=8)
        ax.set_title(title, fontsize=10, fontweight="bold")
        ax.set_xticks(x)
        ax.set_xticklabels(models)
        ax.set_ylim(0, 115)
        ax.grid(axis="y", linestyle="--", alpha=0.4)
        ax.legend(fontsize=8)
    fig.suptitle("Верификация научной литературы (ЛР № 6: P0 vs P1)", fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(out_path, dpi=200)
    plt.close(fig)


def main() -> None:
    cfg = json.loads((ROOT_DIR / "common" / "team_config.json").read_text(encoding="utf-8"))
    model_dirs = [m["id"] for m in cfg.get("default_models", [])]
    for p in sorted(ANSWERS_DIR.iterdir()):
        if p.is_dir() and p.name not in model_dirs:
            model_dirs.append(p.name)

    control = json.loads((DATA_DIR / "control_map.json").read_text(encoding="utf-8"))
    claims_count = len(control.get("claims", []))

    existing_bib = _read_csv(ANSWERS_DIR / "bibliography.csv")
    bib_by_key = {(r["model"], r["prompt"], r["source_num"]): r for r in existing_bib}
    existing_pairs = _read_csv(ANSWERS_DIR / "pairs.csv")
    pairs_by_key = {(r["model"], r["prompt"], r["claim_id"]): r for r in existing_pairs}

    cache: dict = {}
    auto_bib_rows = []
    updated_bib = list(existing_bib)
    updated_pairs = list(existing_pairs)

    active_runs = []
    for m in model_dirs:
        for p in ("P0", "P1"):
            resp_path = ANSWERS_DIR / m / p / "response.txt"
            if not resp_path.exists() or not resp_path.read_text(encoding="utf-8").strip():
                continue
            active_runs.append((m, p))
            cites = extract_citations_from_response(resp_path.read_text(encoding="utf-8"))
            for c in cites:
                ident = c["doi_or_arxiv"]
                info = {"status": "no_id", "title": "", "year": ""}
                if ident.startswith("10."):
                    info = lookup_doi(ident, cache)
                elif ident.startswith("arXiv:"):
                    info = lookup_arxiv(ident.split(":", 1)[1], cache)
                auto_row = {
                    "model": m,
                    "prompt": p,
                    "source_num": c["source_num"],
                    "raw_citation": c["raw_citation"],
                    "doi_or_arxiv": ident,
                    "exists_E": "yes" if info["status"] == "exists" else ("no" if info["status"] == "not_found" else ""),
                    "meta_mismatch_M": "",
                    "crossref_title": info["title"],
                    "crossref_year": info["year"],
                    "notes": info["status"],
                }
                auto_bib_rows.append(auto_row)
                if (m, p, c["source_num"]) not in bib_by_key:
                    updated_bib.append(auto_row)
                    bib_by_key[(m, p, c["source_num"])] = auto_row

            for cl in control.get("claims", []):
                if (m, p, cl["id"]) not in pairs_by_key:
                    new_pair = {
                        "model": m, "prompt": p, "claim_id": cl["id"],
                        "source_num": "", "locus": "", "evidence_type": "",
                        "C_hit": "", "A_hit": "", "comment": "",
                    }
                    updated_pairs.append(new_pair)
                    pairs_by_key[(m, p, cl["id"])] = new_pair

    bib_fields = ["model", "prompt", "source_num", "raw_citation", "doi_or_arxiv",
                  "exists_E", "meta_mismatch_M", "crossref_title", "crossref_year", "notes"]
    pair_fields = ["model", "prompt", "claim_id", "source_num", "locus", "evidence_type",
                   "C_hit", "A_hit", "comment"]

    _write_csv(ANSWERS_DIR / "bibliography_auto.csv", bib_fields, auto_bib_rows)
    if active_runs:
        _write_csv(ANSWERS_DIR / "bibliography.csv", bib_fields, updated_bib)
        _write_csv(ANSWERS_DIR / "pairs.csv", pair_fields, updated_pairs)

    metric_rows = []
    for m, p in active_runs:
        b_rows = [r for r in updated_bib if r["model"] == m and r["prompt"] == p]
        p_rows = [r for r in updated_pairs if r["model"] == m and r["prompt"] == p]

        n_sources = len(b_rows)
        e_eval = [r for r in b_rows if r.get("exists_E", "").strip().lower() in ("yes", "no", "1", "0", "true", "false")]
        e_hits = sum(1 for r in e_eval if r["exists_E"].strip().lower() in ("yes", "1", "true"))
        m_hits = sum(1 for r in b_rows if r.get("meta_mismatch_M", "").strip().lower() in ("yes", "1", "true") or r.get("meta_mismatch_M", "").strip().isdigit() and int(r["meta_mismatch_M"]) > 0)

        c_hits = sum(1 for r in p_rows if r.get("C_hit", "").strip().lower() in ("yes", "1", "true"))
        a_eval = [r for r in p_rows if r.get("A_hit", "").strip().lower() in ("yes", "no", "1", "0", "true", "false")]
        a_hits = sum(1 for r in a_eval if r["A_hit"].strip().lower() in ("yes", "1", "true"))

        e_pct = (100.0 * e_hits / len(e_eval)) if e_eval else None
        l_pct = (100.0 - e_pct) if e_pct is not None else None
        c_pct = (100.0 * c_hits / claims_count) if claims_count and any(r.get("C_hit") for r in p_rows) else None
        a_pct = (100.0 * a_hits / len(a_eval)) if a_eval else None

        metric_rows.append({
            "model": m,
            "prompt": p,
            "sources_count": n_sources,
            "E_pct": f"{e_pct:.1f}" if e_pct is not None else "",
            "L_pct": f"{l_pct:.1f}" if l_pct is not None else "",
            "M_mismatches": m_hits if e_eval else "",
            "C_pct": f"{c_pct:.1f}" if c_pct is not None else "",
            "A_pct": f"{a_pct:.1f}" if a_pct is not None else "",
        })

    _write_csv(
        ANSWERS_DIR / "metrics.csv",
        ["model", "prompt", "sources_count", "E_pct", "L_pct", "M_mismatches", "C_pct", "A_pct"],
        metric_rows,
    )
    sync_csv_templates(
        ANSWERS_DIR / "run_log.csv",
        ["model", "prompt_id", "exact_model_name", "timing_msk", "thinking_mode", "web_search", "chat_mode", "notes"],
        ["model", "prompt_id"],
        active_runs,
        lambda k: {"model": k[0], "prompt_id": k[1], "exact_model_name": "", "timing_msk": "",
                   "thinking_mode": "", "web_search": "OFF", "chat_mode": "new_chat", "notes": ""},
    )
    if any(r["E_pct"] or r["C_pct"] for r in metric_rows):
        plot_metrics(metric_rows, ANSWERS_DIR / "fig_lit_metrics.png")
    print(f"[Lab 06] Verified {len(active_runs)} response(s); {len(auto_bib_rows)} citations scanned.")


if __name__ == "__main__":
    main()
