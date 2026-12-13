from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

LAB_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = LAB_DIR.parent
ANSWERS_DIR = LAB_DIR / "answers"

PROBE_CODE = r"""
import json
from bowling import BowlingGame

def probe():
    out = {}
    for label, arg in [("rejects_bool_true", True), ("rejects_float_1_5", 1.5), ("rejects_str_3", "3")]:
        g = BowlingGame()
        try:
            g.roll(arg)
            out[label] = False
        except Exception:
            out[label] = True

    g2 = BowlingGame()
    try:
        try:
            g2.roll(11)
        except Exception:
            pass
        for _ in range(20):
            g2.roll(1)
        out["resume_after_rejection"] = (g2.score() == 20)
    except Exception:
        out["resume_after_rejection"] = False
    print(json.dumps(out))

probe()
"""


def main() -> None:
    cfg = json.loads((ROOT_DIR / "common" / "team_config.json").read_text(encoding="utf-8"))
    model_dirs = [m["id"] for m in cfg.get("default_models", [])]
    for p in sorted(ANSWERS_DIR.iterdir()):
        if p.is_dir() and p.name not in model_dirs:
            model_dirs.append(p.name)

    rows = []
    for model in model_dirs:
        for prompt_id in ("P0", "P1", "P2"):
            folder = ANSWERS_DIR / model / prompt_id
            py_path = folder / "bowling.py"
            if not py_path.exists() or not py_path.read_text(encoding="utf-8").strip():
                continue
            env = os.environ.copy()
            env["PYTHONPATH"] = str(folder) + os.pathsep + env.get("PYTHONPATH", "")
            res = subprocess.run([sys.executable, "-c", PROBE_CODE], env=env, capture_output=True, text=True, check=False)
            if res.returncode == 0 and res.stdout.strip():
                data = json.loads(res.stdout.strip().splitlines()[-1])
            else:
                data = {"rejects_bool_true": False, "rejects_float_1_5": False, "rejects_str_3": False, "resume_after_rejection": False, "error": res.stderr.strip()[:200]}
            rows.append({"model": model, "prompt_id": prompt_id, **data})

    (ANSWERS_DIR / "supplementary.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[Lab 05] Ran supplementary probes on {len(rows)} solution(s).")


if __name__ == "__main__":
    main()
