from __future__ import annotations

import json
import re
from pathlib import Path

LAB_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = LAB_DIR.parent
ANSWERS_DIR = LAB_DIR / "answers"


def extract_python_block(text: str) -> str:
    blocks = re.findall(r"```(?:python|py)?\s*\n(.*?)```", text, flags=re.DOTALL | re.I)
    if blocks:
        with_cls = [b for b in blocks if re.search(r"\bclass\s+BowlingGame\b", b)]
        return (with_cls[-1] if with_cls else max(blocks, key=len)).strip()
    if re.search(r"^\s*(?:class\s+BowlingGame|def\s+roll)\b", text, flags=re.M):
        return text.strip()
    return ""


def main() -> None:
    cfg = json.loads((ROOT_DIR / "common" / "team_config.json").read_text(encoding="utf-8"))
    model_dirs = [m["id"] for m in cfg.get("default_models", [])]
    for p in sorted(ANSWERS_DIR.iterdir()):
        if p.is_dir() and p.name not in model_dirs:
            model_dirs.append(p.name)

    extracted = 0
    for m in model_dirs:
        for p in ("P0", "P1", "P2"):
            folder = ANSWERS_DIR / m / p
            resp = folder / "response.txt"
            py_out = folder / "bowling.py"
            if resp.exists() and resp.read_text(encoding="utf-8").strip():
                code = extract_python_block(resp.read_text(encoding="utf-8"))
                if code:
                    py_out.write_text(code + "\n", encoding="utf-8")
                    extracted += 1
    print(f"[Lab 05] Extracted {extracted} bowling.py file(s) from response.txt")


if __name__ == "__main__":
    main()
