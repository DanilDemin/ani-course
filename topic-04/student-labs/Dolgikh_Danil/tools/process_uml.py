from __future__ import annotations

import csv
import json
import re
import string
import sys
import urllib.error
import urllib.request
import zlib
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.image as mpimg

LAB_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = LAB_DIR.parent
sys.path.insert(0, str(ROOT_DIR))
from common.csv_utils import sync_csv_templates

ANSWERS_DIR = LAB_DIR / "answers"

PLANTUML_ALPHABET = string.digits + string.ascii_uppercase + string.ascii_lowercase + "-_"
PLANTUML_BASE64_STD = string.ascii_uppercase + string.ascii_lowercase + string.digits + "+/"
DIAGRAM_TYPES = ("usecase", "class", "sequence", "state")


def encode_plantuml(text: str) -> str:
    """Encode PlantUML source using raw deflate + PlantUML custom 64-char alphabet."""
    data = zlib.compress(text.encode("utf-8"), level=9)[2:-4]
    out = []
    i = 0
    n = len(data)
    while i < n:
        b1 = data[i]
        b2 = data[i + 1] if i + 1 < n else 0
        b3 = data[i + 2] if i + 2 < n else 0
        c1 = b1 >> 2
        c2 = ((b1 & 0x3) << 4) | (b2 >> 4)
        c3 = ((b2 & 0xF) << 2) | (b3 >> 6)
        c4 = b3 & 0x3F
        out.append(PLANTUML_ALPHABET[c1 & 0x3F])
        out.append(PLANTUML_ALPHABET[c2 & 0x3F])
        out.append(PLANTUML_ALPHABET[c3 & 0x3F])
        out.append(PLANTUML_ALPHABET[c4 & 0x3F])
        i += 3
    return "".join(out)


def classify_diagram(block: str, fallback_idx: int) -> str:
    low = block.lower()
    if re.search(r"\busecase\b", low) or (re.search(r"\bactor\b", low) and re.search(r"\([^)]+\)", block) and "participant" not in low):
        return "usecase"
    if re.search(r"\[\*\]\s*-->|\bstate\s+", low) and "participant" not in low:
        return "state"
    if re.search(r"\b(?:class|interface|enum)\s+\w+", low):
        return "class"
    if re.search(r"\b(?:participant|autonumber|alt|opt|loop|activate)\b", low) or re.search(r"(?<!-)->(?!>)\s*[^:\n]+:", block):
        return "sequence"
    return DIAGRAM_TYPES[min(fallback_idx, len(DIAGRAM_TYPES) - 1)]


def extract_puml_blocks(text: str) -> dict[str, str]:
    raw_blocks = re.findall(r"@startuml.*?@enduml", text, flags=re.DOTALL | re.I)
    assigned: dict[str, str] = {}
    unassigned: list[str] = []
    for idx, blk in enumerate(raw_blocks):
        kind = classify_diagram(blk, idx)
        if kind not in assigned:
            assigned[kind] = blk.strip()
        else:
            unassigned.append(blk.strip())
    for kind in DIAGRAM_TYPES:
        if kind not in assigned and unassigned:
            assigned[kind] = unassigned.pop(0)
    return assigned


def render_puml_remote(puml_text: str, out_png: Path) -> tuple[bool, str]:
    encoded = encode_plantuml(puml_text)
    png_url = f"https://www.plantuml.com/plantuml/png/{encoded}"
    txt_url = f"https://www.plantuml.com/plantuml/txt/{encoded}"

    # Check ASCII/text endpoint first if possible for clear syntax diagnostics, and fetch PNG
    err_msg = ""
    try:
        req = urllib.request.Request(png_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            status = getattr(resp, "status", 200)
            png_bytes = resp.read()
        out_png.write_bytes(png_bytes)
        # Also verify against txt endpoint for syntax errors (PlantUML returns 400 or error text on syntax issues)
        try:
            t_req = urllib.request.Request(txt_url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(t_req, timeout=15) as tresp:
                txt_body = tresp.read().decode("utf-8", errors="replace")
            if "Syntax Error" in txt_body or "Error line" in txt_body:
                return False, txt_body.strip().splitlines()[0]
        except urllib.error.HTTPError as he:
            return False, f"PlantUML HTTP {he.code} syntax check"
        except Exception:
            pass
        return (status == 200 and len(png_bytes) > 200), ""
    except urllib.error.HTTPError as e:
        err_msg = f"HTTP {e.code}"
        if e.fp:
            err_body = e.fp.read()
            if err_body.startswith(b"\x89PNG"):
                out_png.write_bytes(err_body)
        return False, err_msg
    except Exception as e:
        return False, str(e)


def make_collage(png_map: dict[str, Path], out_collage: Path, title: str) -> None:
    if not any(p.exists() for p in png_map.values()):
        return
    titles = {
        "usecase": "Use Case Diagram",
        "class": "Class Diagram",
        "sequence": "Sequence Diagram",
        "state": "State Machine Diagram",
    }
    fig, axes = plt.subplots(2, 2, figsize=(12, 9))
    for ax, kind in zip(axes.flat, DIAGRAM_TYPES):
        ax.set_title(titles[kind], fontsize=10.5, fontweight="bold")
        ax.axis("off")
        p = png_map.get(kind)
        if p and p.exists():
            try:
                img = mpimg.imread(str(p))
                ax.imshow(img)
            except Exception as e:
                ax.text(0.5, 0.5, f"Read error: {e}", ha="center", va="center")
        else:
            ax.text(0.5, 0.5, "No diagram PNG", ha="center", va="center", color="#64748B")
    fig.suptitle(title, fontsize=12.5, fontweight="bold")
    fig.tight_layout()
    fig.savefig(out_collage, dpi=180)
    plt.close(fig)


def seed_manual_templates(active_pairs: list[tuple[str, str]]) -> None:
    reqs = [
        ("R1", "Клиент подает заявку с камерой, началом и концом интервала"),
        ("R2", "Пересечение с подтвержденной бронью -> отказ; иначе подтвержденная бронь"),
        ("R3", "Клиент видит свои брони и может отменить подтвержденную бронь"),
        ("R4", "Сотрудник проката видит все брони"),
        ("R5", "У камеры серийный номер и модель; у клиента ФИО и почта"),
        ("R6", "Бронь к 1 камере и 1 клиенту; у камеры и клиента несколько броней"),
        ("R7", "Начало < конца; соседние интервалы могут соприкасаться"),
        ("R8", "Отмена сохраняет запись; отмененная бронь не блокирует интервал"),
    ]
    matrix_keys = [(m, p, rid) for m, p in active_pairs for rid, _ in reqs]
    req_desc = dict(reqs)
    sync_csv_templates(
        ANSWERS_DIR / "matrix.csv",
        ["model", "prompt_id", "req_id", "requirement", "element_or_line", "status", "rationale"],
        ["model", "prompt_id", "req_id"],
        matrix_keys,
        lambda k: {"model": k[0], "prompt_id": k[1], "req_id": k[2], "requirement": req_desc[k[2]],
                   "element_or_line": "", "status": "", "rationale": ""},
    )

    scenarios = [
        ("S1", "10:30-11:30 камера 301 (пересечение)", "Отказ"),
        ("S2", "11:00-12:00 камера 301 (соприкосновение)", "Подтверждение"),
        ("S3", "10:30-11:30 камера 302 (другая камера)", "Подтверждение"),
        ("S4", "10:30-11:30 камера 301 после отмены", "Подтверждение"),
    ]
    scen_keys = [(m, p, sid) for m, p in active_pairs for sid, _, _ in scenarios]
    scen_meta = {sid: (sdesc, exp) for sid, sdesc, exp in scenarios}
    sync_csv_templates(
        ANSWERS_DIR / "scenarios.csv",
        ["model", "prompt_id", "scenario_id", "scenario", "expected", "actual_diagram_behavior", "passed", "comment"],
        ["model", "prompt_id", "scenario_id"],
        scen_keys,
        lambda k: {"model": k[0], "prompt_id": k[1], "scenario_id": k[2], "scenario": scen_meta[k[2]][0],
                   "expected": scen_meta[k[2]][1], "actual_diagram_behavior": "", "passed": "", "comment": ""},
    )

    sync_csv_templates(
        ANSWERS_DIR / "run_log.csv",
        ["model", "prompt_id", "exact_model_name", "timing_msk", "thinking_mode", "web_search", "chat_mode", "notes"],
        ["model", "prompt_id"],
        active_pairs,
        lambda k: {"model": k[0], "prompt_id": k[1], "exact_model_name": "", "timing_msk": "",
                   "thinking_mode": "", "web_search": "OFF", "chat_mode": "new_chat", "notes": ""},
    )


def main() -> None:
    cfg = json.loads((ROOT_DIR / "common" / "team_config.json").read_text(encoding="utf-8"))
    model_dirs = [m["id"] for m in cfg.get("default_models", [])]
    for p in sorted(ANSWERS_DIR.iterdir()):
        if p.is_dir() and p.name not in model_dirs:
            model_dirs.append(p.name)

    active_pairs = []
    render_rows = []

    for model in model_dirs:
        for prompt_id in ("P0", "P1"):
            folder = ANSWERS_DIR / model / prompt_id
            resp = folder / "response.txt"
            if not resp.exists() or not resp.read_text(encoding="utf-8").strip():
                continue
            active_pairs.append((model, prompt_id))
            blocks = extract_puml_blocks(resp.read_text(encoding="utf-8"))
            png_map: dict[str, Path] = {}
            ok_count = 0
            for kind in DIAGRAM_TYPES:
                puml_file = folder / f"{kind}.puml"
                png_file = folder / f"{kind}.png"
                blk = blocks.get(kind, "")
                if not blk:
                    render_rows.append({"model": model, "prompt_id": prompt_id, "diagram": kind,
                                        "found_block": False, "render_ok": False, "error": "Block not found"})
                    continue
                puml_file.write_text(blk + "\n", encoding="utf-8")
                ok, err = render_puml_remote(blk, png_file)
                if ok:
                    ok_count += 1
                png_map[kind] = png_file
                render_rows.append({"model": model, "prompt_id": prompt_id, "diagram": kind,
                                    "found_block": True, "render_ok": ok, "error": err})
            make_collage(png_map, folder / "collage.png", f"{model} — {prompt_id} ({ok_count}/4 valid)")

    with (ANSWERS_DIR / "render.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["model", "prompt_id", "diagram", "found_block", "render_ok", "error"])
        w.writeheader()
        w.writerows(render_rows)
    if active_pairs:
        seed_manual_templates(active_pairs)
    print(f"[Lab 04] Processed {len(render_rows)} UML diagram entry/entries.")


if __name__ == "__main__":
    main()
