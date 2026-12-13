from __future__ import annotations

import ast
import csv
import importlib.metadata
import json
import os
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

LAB_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = LAB_DIR.parent
sys.path.insert(0, str(ROOT_DIR))
from common.csv_utils import sync_csv_templates

TESTS_FILE = LAB_DIR / "tests" / "bowling_test.py"
ANSWERS_DIR = LAB_DIR / "answers"


def get_env_info() -> dict:
    pkgs = {}
    for pkg in ("pytest", "radon", "pylint"):
        try:
            pkgs[pkg] = importlib.metadata.version(pkg)
        except Exception:
            pkgs[pkg] = "unknown"
    return {
        "python_version": sys.version.split()[0],
        "executable": sys.executable,
        "packages": pkgs,
    }


def check_syntax(py_path: Path) -> tuple[bool, str]:
    src = py_path.read_text(encoding="utf-8")
    try:
        ast.parse(src, filename=str(py_path), feature_version=(3, 11))
        return True, ""
    except SyntaxError as e:
        return False, f"Line {e.lineno}: {e.msg}"


def run_pytest(solution_dir: Path) -> dict:
    with tempfile.NamedTemporaryFile(suffix=".xml", delete=False) as tf:
        junit_path = Path(tf.name)
    try:
        env = os.environ.copy()
        env["PYTHONPATH"] = str(solution_dir) + os.pathsep + env.get("PYTHONPATH", "")
        subprocess.run(
            [sys.executable, "-m", "pytest", str(TESTS_FILE), f"--junitxml={junit_path}", "-q"],
            env=env,
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        failures = []
        total = passed = failed = errors = skipped = 0
        if junit_path.exists() and junit_path.stat().st_size > 0:
            root = ET.parse(junit_path).getroot()
            found_suite = root.find(".//testsuite")
            suite = found_suite if found_suite is not None else root
            total = int(suite.attrib.get("tests", 0))
            failed = int(suite.attrib.get("failures", 0))
            errors = int(suite.attrib.get("errors", 0))
            skipped = int(suite.attrib.get("skipped", 0))
            passed = max(0, total - failed - errors - skipped)
            for tc in root.findall(".//testcase"):
                fail_el = tc.find("failure")
                err_el = tc.find("error")
                node = fail_el if fail_el is not None else err_el
                if node is not None:
                    failures.append({
                        "test": tc.attrib.get("name", ""),
                        "kind": "failure" if fail_el is not None else "error",
                        "message": (node.attrib.get("message") or (node.text or "")).splitlines()[0][:200],
                    })
        tpr = (passed / total) if total > 0 else 0.0
        return {
            "tests_total": total,
            "tests_passed": passed,
            "tests_failed": failed,
            "tests_errors": errors,
            "tpr": round(tpr, 4),
            "failures": failures,
        }
    finally:
        junit_path.unlink(missing_ok=True)


def run_radon(py_path: Path) -> dict:
    res = subprocess.run(
        [sys.executable, "-m", "radon", "cc", "-s", "-j", str(py_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode != 0 or not res.stdout.strip():
        return {"cc_max": None, "cc_mean": None, "blocks": 0}
    data = json.loads(res.stdout)
    items = next(iter(data.values()), []) if isinstance(data, dict) else []
    comps = [it.get("complexity", 0) for it in items if isinstance(it, dict)]
    return {
        "cc_max": max(comps) if comps else 0,
        "cc_mean": round(sum(comps) / len(comps), 2) if comps else 0.0,
        "blocks": len(comps),
    }


def run_pylint(py_path: Path) -> dict:
    res = subprocess.run(
        [sys.executable, "-m", "pylint", f"--rcfile={os.devnull}", "--persistent=n",
         "--py-version=3.11", "--output-format=json2", str(py_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    if not res.stdout.strip():
        return {"pylint_score": None, "E": 0, "W": 0, "R": 0, "C": 0, "F": 0}
    data = json.loads(res.stdout)
    stats = data.get("statistics", {})
    counts = stats.get("messageTypeCount", {})
    score = stats.get("score")
    return {
        "pylint_score": round(float(score), 2) if score is not None else None,
        "E": int(counts.get("error", 0)),
        "W": int(counts.get("warning", 0)),
        "R": int(counts.get("refactor", 0)),
        "C": int(counts.get("convention", 0)),
        "F": int(counts.get("fatal", 0)),
    }


def plot_metrics(rows: list[dict], out_path: Path) -> None:
    if not rows:
        return
    models = sorted({r["model"] for r in rows})
    prompts = ["P0", "P1", "P2"]
    colors = {"P0": "#64748B", "P1": "#0EA5E9", "P2": "#2563EB"}
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.2))
    specs = [("tpr", "Test Pass Rate (TPR, 0–1)"), ("pylint_score", "Pylint Score (0–10)"), ("cc_max", "Max Cyclomatic Complexity")]
    width = 0.25
    x = list(range(len(models)))
    for ax, (col, title) in zip(axes, specs):
        for idx, p in enumerate(prompts):
            vals = []
            for m in models:
                row = next((r for r in rows if r["model"] == m and r["prompt_id"] == p), None)
                v = row.get(col) if row else None
                vals.append(float(v) if v not in (None, "") else 0.0)
            bars = ax.bar([i + (idx - 1) * width for i in x], vals, width, label=p, color=colors[p])
            for bar in bars:
                h = bar.get_height()
                if h > 0:
                    ax.text(bar.get_x() + bar.get_width() / 2, h, f"{h:.2f}" if col != "cc_max" else f"{int(h)}",
                            ha="center", va="bottom", fontsize=8)
        ax.set_title(title, fontsize=10, fontweight="bold")
        ax.set_xticks(x)
        ax.set_xticklabels(models)
        ax.grid(axis="y", linestyle="--", alpha=0.4)
        ax.legend(fontsize=8)
    fig.suptitle("Сравнение качества Python-кода (ЛР № 5: P0 / P1 / P2)", fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(out_path, dpi=200)
    plt.close(fig)


def main() -> None:
    cfg = json.loads((ROOT_DIR / "common" / "team_config.json").read_text(encoding="utf-8"))
    model_dirs = [m["id"] for m in cfg.get("default_models", [])]
    for p in sorted(ANSWERS_DIR.iterdir()):
        if p.is_dir() and p.name not in model_dirs:
            model_dirs.append(p.name)

    (ANSWERS_DIR / "environment.json").write_text(json.dumps(get_env_info(), ensure_ascii=False, indent=2), encoding="utf-8")

    metric_rows = []
    failure_rows = []
    results_full = []

    for model in model_dirs:
        for prompt_id in ("P0", "P1", "P2"):
            folder = ANSWERS_DIR / model / prompt_id
            py_path = folder / "bowling.py"
            if not py_path.exists() or not py_path.read_text(encoding="utf-8").strip():
                continue

            syntax_ok, syntax_err = check_syntax(py_path)
            loc = len([l for l in py_path.read_text(encoding="utf-8").splitlines() if l.strip()])
            if syntax_ok:
                pt = run_pytest(folder)
                rd = run_radon(py_path)
                pl = run_pylint(py_path)
            else:
                pt = {"tests_total": 31, "tests_passed": 0, "tests_failed": 0, "tests_errors": 31, "tpr": 0.0, "failures": [{"test": "syntax", "kind": "SyntaxError", "message": syntax_err}]}
                rd = {"cc_max": None, "cc_mean": None, "blocks": 0}
                pl = {"pylint_score": None, "E": 0, "W": 0, "R": 0, "C": 0, "F": 1}

            for fl in pt["failures"]:
                failure_rows.append({"model": model, "prompt_id": prompt_id, **fl})

            row = {
                "model": model,
                "prompt_id": prompt_id,
                "syntax_ok": syntax_ok,
                "loc_nonempty": loc,
                "tests_passed": pt["tests_passed"],
                "tests_total": pt["tests_total"],
                "tpr": pt["tpr"],
                "cc_max": rd["cc_max"] if rd["cc_max"] is not None else "",
                "cc_mean": rd["cc_mean"] if rd["cc_mean"] is not None else "",
                "pylint_score": pl["pylint_score"] if pl["pylint_score"] is not None else "",
                "pylint_E": pl["E"],
                "pylint_W": pl["W"],
                "pylint_R": pl["R"],
                "pylint_C": pl["C"],
            }
            metric_rows.append(row)
            results_full.append({**row, "syntax_error": syntax_err, "failures": pt["failures"]})

    m_fields = ["model", "prompt_id", "syntax_ok", "loc_nonempty", "tests_passed", "tests_total",
                "tpr", "cc_max", "cc_mean", "pylint_score", "pylint_E", "pylint_W", "pylint_R", "pylint_C"]
    with (ANSWERS_DIR / "metrics.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=m_fields)
        w.writeheader()
        w.writerows(metric_rows)

    with (ANSWERS_DIR / "failures.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["model", "prompt_id", "test", "kind", "message"])
        w.writeheader()
        w.writerows(failure_rows)

    (ANSWERS_DIR / "results.json").write_text(json.dumps(results_full, ensure_ascii=False, indent=2), encoding="utf-8")
    sync_csv_templates(
        ANSWERS_DIR / "run_log.csv",
        ["model", "prompt_id", "exact_model_name", "timing_msk", "thinking_mode", "web_search", "chat_mode", "notes"],
        ["model", "prompt_id"],
        [(r["model"], r["prompt_id"]) for r in metric_rows],
        lambda k: {"model": k[0], "prompt_id": k[1], "exact_model_name": "", "timing_msk": "",
                   "thinking_mode": "", "web_search": "OFF", "chat_mode": "new_chat", "notes": ""},
    )
    if metric_rows:
        plot_metrics(metric_rows, ANSWERS_DIR / "fig_code_metrics.png")
    print(f"[Lab 05] Analyzed {len(metric_rows)} Python solution(s).")


if __name__ == "__main__":
    main()
