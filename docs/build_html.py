
"""Собирает сайт из optimization/output/run_report.json."""

import json
import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = Path(__file__).resolve().parent

BUDGET_MIN = 50
BUDGET_MAX = 205
BUDGET_DEFAULT = 127

REPORT_PATH = ROOT / "optimization" / "output" / "run_report.json"

if not REPORT_PATH.exists() or REPORT_PATH.stat().st_size == 0:
    raise FileNotFoundError(
        f"Не найден или пуст файл: {REPORT_PATH}"
    )

with REPORT_PATH.open(encoding="utf-8") as f:
    rep = json.load(f)

players = [
    dict(
        name=c["player"],
        pos=c["pos"],
        age=c["age_next"],
        min=c["min_pred"],
        rating=c["rating"],
        s=c["S_ml"],
        salary=c["salary_per_match_eur"]
    )
    for c in rep["candidates"]
]

seed = rep["meta"]["salary_seed"]

logo = None

for filename, mime in (
    ("barca_logo.png", "image/png"),
    ("barca_logo.svg", "image/svg+xml"),
    ("barca_logo.jpg", "image/jpeg"),
):
    path = DOCS / filename

    if path.exists():
        encoded = base64.b64encode(path.read_bytes()).decode()
        logo = f'<img alt="FC Barcelona" src="data:{mime};base64,{encoded}">'
        break

if logo is None:
    logo = (
        '<svg viewBox="0 0 64 64">'
        '<path d="M6 4h52v30c0 14-12 22-26 26C18 56 6 48 6 34z" '
        'fill="#004d98" stroke="#edbb00" stroke-width="3"/>'
        '<path d="M6 4h26v56C18 56 6 48 6 34z" fill="#a50044"/>'
        '<text x="32" y="38" font-size="18" font-weight="700" '
        'text-anchor="middle" fill="#fff" font-family="sans-serif">FCB</text>'
        '</svg>'
    )

template_path = DOCS / "template.html"

with template_path.open(encoding="utf-8") as f:
    html = f.read()

html = (
    html
    .replace(
        "/*DATA*/",
        json.dumps({"players": players}, ensure_ascii=False)
    )
    .replace("/*SEED*/", str(seed))
    .replace("/*BMIN*/", str(BUDGET_MIN))
    .replace("/*BMAX*/", str(BUDGET_MAX))
    .replace("/*BVAL*/", str(BUDGET_DEFAULT))
    .replace("/*LOGO*/", logo)
)

output_path = DOCS / "index.html"

with output_path.open("w", encoding="utf-8") as f:
    f.write(html)

print(f"index.html готов: {len(players)} игроков, SEED {seed}")
