"""
Test parseando directamente el google.html guardado localmente.
Uso: python test_local.py
"""
from bs4 import BeautifulSoup
from app.scraper import _parse_matches
import json

with open("google.html", "r", encoding="utf-8") as f:
    html = f.read()

matches = _parse_matches(html)

if matches:
    print(f"✅ {len(matches)} partido(s) encontrado(s):\n")
    for m in matches:
        print(json.dumps(m, default=str, indent=2, ensure_ascii=False))
else:
    print("❌ No se encontraron partidos.")
    # Debug: mostrar si la tabla existe
    soup = BeautifulSoup(html, "html.parser")
    t = soup.find("table", class_="sOD0Qd")
    print(f"   tabla sOD0Qd encontrada: {t is not None}")
    cds = soup.find_all("div", class_="tsp-cd")
    print(f"   divs tsp-cd encontrados: {len(cds)}")