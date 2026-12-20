"""Собирает index.html из run_report.json (результат ноутбука оптимизации) и template.html.
Зарплаты, рейтинги model и S из ML берутся прямо из run_report.json, поэтому совпадают с ноутбуком.
Если положить рядом barca_logo.png (или .svg/.jpg), он встроится в страницу; иначе будет простая заглушка.
Запуск: python build_html.py"""
import json, base64, os

BUDGET_MIN, BUDGET_MAX, BUDGET_DEFAULT = 100, 205, 127   # млн € в год (127 ≈ B из основного сценария ноутбука)

rep = json.load(open("optimization/output/run_report.json", encoding="utf-8"))
players = [dict(name=c["player"], pos=c["pos"], age=c["age_next"], min=c["min_pred"],
                rating=c["rating"], s=c["S_ml"], salary=c["salary_per_match_eur"])
           for c in rep["candidates"]]
seed = rep["meta"]["salary_seed"]

logo = None
for fn, mime in (("barca_logo.png", "image/png"), ("barca_logo.svg", "image/svg+xml"), ("barca_logo.jpg", "image/jpeg")):
    if os.path.exists(fn):
        logo = f'<img alt="FC Barcelona" src="data:{mime};base64,{base64.b64encode(open(fn,"rb").read()).decode()}">'
        break
if logo is None:   # простая заглушка в цветах клуба, НЕ официальная эмблема
    logo = ('<svg viewBox="0 0 64 64"><path d="M6 4h52v30c0 14-12 22-26 26C18 56 6 48 6 34z" fill="#004d98" stroke="#edbb00" stroke-width="3"/>'
            '<path d="M6 4h26v56C18 56 6 48 6 34z" fill="#a50044"/><path d="M19 4v54M32 4v56M45 4v54" stroke="#004d98" stroke-width="5" opacity=".0"/>'
            '<text x="32" y="38" font-size="18" font-weight="700" text-anchor="middle" fill="#fff" font-family="sans-serif">FCB</text></svg>')

html = open("template.html", encoding="utf-8").read()
html = (html.replace("/*DATA*/", json.dumps({"players": players}, ensure_ascii=False)).replace("/*SEED*/", str(seed))
            .replace("/*BMIN*/", str(BUDGET_MIN)).replace("/*BMAX*/", str(BUDGET_MAX)).replace("/*BVAL*/", str(BUDGET_DEFAULT))
            .replace("/*LOGO*/", logo))
open("index.html", "w", encoding="utf-8").write(html)
print("index.html готов:", len(players), "игроков, SEED", seed)
