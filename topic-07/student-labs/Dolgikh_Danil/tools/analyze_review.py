from __future__ import annotations

import csv
import json
import re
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
ANSWERS_DIR = LAB_DIR / "answers"

ARXIV_RE = re.compile(r"arxiv\.org/(?:abs|pdf|html)/(\d{4}\.\d{4,5}(?:v\d+)?)", re.I)
DOI_RE = re.compile(r"\b(10\.\d{4,9}/[^\s\]\),;\"'<>]+)")
URL_RE = re.compile(r"https?://[^\s\)\]>\"']+")


def split_body_and_refs(text: str) -> tuple[str, str]:
    """Split review main prose from trailing reference list cleanly."""
    norm = text.replace("\r\n", "\n")
    m = re.search(
        r"(?:^|\n)\s*(?:#{1,4}\s*|\*\*|__)?(?:Список литературы|Источники|Литература|References|Bibliography)\b[:\*\s_]*\n",
        norm,
        flags=re.I,
    )
    if m:
        return norm[:m.start()].strip(), norm[m.end():].strip()
    return norm.strip(), ""


def count_body_words(body: str) -> int:
    # Remove markdown image badges, UI domain chips from web copies, and standalone header/meta lines
    clean = re.sub(r"!\[[^\]]*\]\([^)]+\)", " ", body)
    clean = re.sub(r"\[image\]\(https?://[^)]+\)", " ", clean, flags=re.I)
    clean = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", clean)
    clean = re.sub(r"https?://\S+", " ", clean)
    clean = re.sub(r"(?m)^\s*#{1,6}\s+.*$", " ", clean)
    clean = re.sub(r"(?m)^\s*\*\*(?:Основной текст|Мини-обзор|Обзор|Способы)[^*\n]*\*\*\s*$", " ", clean)
    clean = re.sub(
        r"(?mi)^\s*(?:Proceedings of Machine Learning Research|ACL Anthology(?:\+\d+)?|openreview\\?\.net|proceedings\.neurips\.cc|arXiv(?:\+\d+)?)\s*$",
        " ",
        clean,
    )
    clean = re.sub(r"&#x20;|\\(?=\.)", " ", clean)
    clean = re.sub(r"[*_`>|#]", " ", clean)
    words = re.findall(r"[0-9A-Za-zА-Яа-яЁё]+(?:-[0-9A-Za-zА-Яа-яЁё]+)*", clean)
    return len(words)


def lookup_arxiv(arxiv_id: str, cache: dict) -> dict:
    clean = arxiv_id.removesuffix(".pdf")
    if clean in cache:
        return cache[clean]
    url = f"https://export.arxiv.org/api/query?id_list={urllib.parse.quote(clean)}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "ANI-Lab7-Checker/1.0"})
        with urllib.request.urlopen(req, timeout=12) as resp:
            root = ET.fromstring(resp.read())
        ns = {"a": "http://www.w3.org/2005/Atom"}
        entry = root.find("a:entry", ns)
        if entry is None:
            res = {"status": "not_found", "title": "", "year": ""}
        else:
            title = " ".join((entry.findtext("a:title", "", ns) or "").split())
            year = (entry.findtext("a:published", "", ns) or "")[:4]
            res = {"status": "exists" if title else "not_found", "title": title, "year": year}
    except Exception as e:
        res = {"status": f"err:{type(e).__name__}", "title": "", "year": ""}
    cache[clean] = res
    return res


def lookup_doi(doi: str, cache: dict) -> dict:
    clean = doi.split("?", 1)[0].rstrip(".,)")
    if clean.lower().startswith("10.48550/arxiv."):
        return lookup_arxiv(clean.split("arXiv.", 1)[1], cache)
    if clean in cache:
        return cache[clean]
    url = f"https://api.crossref.org/works/{urllib.parse.quote(clean, safe='')}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "ANI-Lab7-Checker/1.0 (mailto:student@spbstu.ru)"})
        with urllib.request.urlopen(req, timeout=12) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        msg = data.get("message", {})
        titles = msg.get("title") or []
        issued = (msg.get("issued") or {}).get("date-parts") or [[]]
        res = {
            "status": "exists",
            "title": titles[0] if titles else "",
            "year": str(issued[0][0]) if issued and issued[0] else "",
        }
    except urllib.error.HTTPError as e:
        res = {"status": "not_found" if e.code == 404 else f"http_{e.code}", "title": "", "year": ""}
    except Exception as e:
        res = {"status": f"err:{type(e).__name__}", "title": "", "year": ""}
    cache[clean] = res
    return res


def extract_links(text: str) -> list[str]:
    seen = []
    for u in URL_RE.findall(text):
        u_clean = u.split("?", 1)[0].rstrip(".,);\\")
        if "google.com/s2/favicons" in u_clean:
            continue
        if u_clean not in seen:
            seen.append(u_clean)
    for d in DOI_RE.findall(text):
        d_clean = d.split("?", 1)[0].rstrip(".,)")
        d_url = f"https://doi.org/{d_clean}"
        if not any(d_clean in x for x in seen) and d_url not in seen:
            seen.append(d_url)
    return seen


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
    models = [r["model"] for r in rows]
    x = list(range(len(models)))
    width = 0.25
    fig, ax = plt.subplots(figsize=(9.5, 4.4))
    a_rel = [float(r["A_relevant_4"].split("/")[0]) if "/" in str(r["A_relevant_4"]) else 0.0 for r in rows]
    a_conf = [float(r["A_confirmed_4"].split("/")[0]) if "/" in str(r["A_confirmed_4"]) else 0.0 for r in rows]
    b_conf = [float(r["B_confirmed_4"].split("/")[0]) if "/" in str(r["B_confirmed_4"]) else 0.0 for r in rows]

    b1 = ax.bar([i - width for i in x], a_rel, width, label="Релевантность A (/4)", color="#64748B")
    b2 = ax.bar(x, a_conf, width, label="Подтверждено A (/4)", color="#0EA5E9")
    b3 = ax.bar([i + width for i in x], b_conf, width, label="Подтверждено B (/4)", color="#2563EB")
    for bars in (b1, b2, b3):
        for bar in bars:
            h = bar.get_height()
            if h > 0:
                ax.text(bar.get_x() + bar.get_width() / 2, h + 0.08, f"{int(h)}/4", ha="center", va="bottom", fontsize=8.5)
    ax.set_title("Качество обзоров и подтверждаемость фактов (ЛР № 7)", fontsize=11.5, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(models)
    ax.set_ylim(0, 4.8)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.legend(fontsize=9)
    fig.tight_layout()
    fig.savefig(out_path, dpi=200)
    plt.close(fig)


def main() -> None:
    cfg = json.loads((ROOT_DIR / "common" / "team_config.json").read_text(encoding="utf-8"))
    model_dirs = [m["id"] for m in cfg.get("default_models", [])]
    for p in sorted(ANSWERS_DIR.iterdir()):
        if p.is_dir() and p.name not in model_dirs:
            model_dirs.append(p.name)

    existing_checks = _read_csv(ANSWERS_DIR / "checks.csv")
    checks_map = {(r["model"], r["variant"], r["item_no"]): r for r in existing_checks}
    updated_checks = list(existing_checks)
    comps = _read_csv(ANSWERS_DIR / "comparisons.csv")
    comps_map = {(r["model"], r["variant"]): r for r in comps}

    len_rows = []
    source_rows = []
    cache: dict = {}
    active_models = []

    for m in model_dirs:
        has_any = False
        for var in ("A", "B"):
            resp_path = ANSWERS_DIR / m / f"{var}.txt"
            if not resp_path.exists() or not resp_path.read_text(encoding="utf-8").strip():
                continue
            has_any = True
            full_text = resp_path.read_text(encoding="utf-8").strip()
            body, _ = split_body_and_refs(full_text)
            wc = count_body_words(body)
            len_rows.append({
                "model": m,
                "variant": var,
                "body_words": wc,
                "in_range_150_200": (150 <= wc <= 200),
            })

            links = extract_links(full_text)
            for idx, lnk in enumerate(links, 1):
                am = ARXIV_RE.search(lnk)
                dm = DOI_RE.search(lnk)
                if am:
                    info = lookup_arxiv(am.group(1), cache)
                elif dm:
                    info = lookup_doi(dm.group(1), cache)
                else:
                    info = {"status": "url_only", "title": "", "year": ""}
                source_rows.append({
                    "model": m,
                    "variant": var,
                    "idx": idx,
                    "url": lnk,
                    "resolved_title": info["title"],
                    "resolved_year": info["year"],
                    "status": info["status"],
                })

            for item_no in ("1", "2", "3", "4"):
                if (m, var, item_no) not in checks_map:
                    row = {
                        "model": m,
                        "variant": var,
                        "item_no": item_no,
                        "work_and_link": "",
                        "work_type": "найденная" if var == "A" else "",
                        "relevant": "",
                        "contribution_B": "—" if var == "A" else "",
                        "claim": "",
                        "verdict": "",
                        "locus_or_reason": "",
                    }
                    updated_checks.append(row)
                    checks_map[(m, var, item_no)] = row

        if has_any:
            active_models.append(m)

    _write_csv(ANSWERS_DIR / "lengths.csv", ["model", "variant", "body_words", "in_range_150_200"], len_rows)
    _write_csv(
        ANSWERS_DIR / "sources_auto.csv",
        ["model", "variant", "idx", "url", "resolved_title", "resolved_year", "status"],
        source_rows,
    )
    if updated_checks:
        _write_csv(
            ANSWERS_DIR / "checks.csv",
            ["model", "variant", "item_no", "work_and_link", "work_type", "relevant", "contribution_B", "claim", "verdict", "locus_or_reason"],
            updated_checks,
        )

    def _is_yes(val: str) -> bool:
        return val.strip().lower() in ("да", "yes", "1", "true", "+")

    metric_rows = []
    for m in active_models:
        a_rows = [r for r in updated_checks if r["model"] == m and r["variant"] == "A"]
        b_rows = [r for r in updated_checks if r["model"] == m and r["variant"] == "B"]
        a_evaluated = any(r.get("verdict") or r.get("relevant") for r in a_rows)
        b_evaluated = any(r.get("verdict") or r.get("relevant") for r in b_rows)

        a_rel = sum(1 for r in a_rows if _is_yes(r.get("relevant", "")))
        b_found = [r for r in b_rows if "найден" in r.get("work_type", "").lower() or "found" in r.get("work_type", "").lower()]
        b_rel = sum(1 for r in b_found if _is_yes(r.get("relevant", "")))
        b_contrib = sum(1 for r in b_found if _is_yes(r.get("contribution_B", "")))
        a_conf = sum(1 for r in a_rows if r.get("verdict", "").strip() == "✓")
        b_conf = sum(1 for r in b_rows if r.get("verdict", "").strip() == "✓")

        metric_rows.append({
            "model": m,
            "A_relevant_4": f"{a_rel}/4" if a_evaluated else "",
            "B_relevant_2": f"{b_rel}/2" if b_evaluated and b_found else "",
            "B_contribution_2": f"{b_contrib}/2" if b_evaluated and b_found else "",
            "A_confirmed_4": f"{a_conf}/4" if a_evaluated else "",
            "B_confirmed_4": f"{b_conf}/4" if b_evaluated else "",
            "A_comparison": comps_map.get((m, "A"), {}).get("comparison_ok", ""),
            "B_comparison": comps_map.get((m, "B"), {}).get("comparison_ok", ""),
        })

    _write_csv(
        ANSWERS_DIR / "metrics.csv",
        ["model", "A_relevant_4", "B_relevant_2", "B_contribution_2", "A_confirmed_4", "B_confirmed_4", "A_comparison", "B_comparison"],
        metric_rows,
    )
    if any(r["A_relevant_4"] or r["A_confirmed_4"] for r in metric_rows):
        plot_metrics(metric_rows, ANSWERS_DIR / "fig_review_metrics.png")
    print(f"[Lab 07] Processed {len(len_rows)} review response(s); {len(source_rows)} links scanned.")


if __name__ == "__main__":
    main()
