"""
Debug: descarga el HTML de Google y muestra qué tablas/clases tsp encontró.
"""
from pathlib import Path
from bs4 import BeautifulSoup

cache = Path.home() / ".alcaraz_cache.html"

if not cache.exists():
    print("No hay caché. Descargando...")
    from curl_cffi import requests as curl_requests
    resp = curl_requests.get(
        "https://www.google.com/search",
        params={"q": "carlos alcaraz", "hl": "es", "gl": "es"},
        impersonate="chrome",
        timeout=15,
    )
    cache.write_text(resp.text, encoding="utf-8")
    print(f"Guardado en {cache}  (status {resp.status_code})")

html = cache.read_text(encoding="utf-8")
soup = BeautifulSoup(html, "html.parser")

print(f"\nTamaño HTML: {len(html)} chars")
print(f"Título: {soup.title.string if soup.title else 'N/A'}")

# ¿Hay tabla sOD0Qd?
t = soup.find("table", class_="sOD0Qd")
print(f"\ntabla sOD0Qd: {'✅ encontrada' if t else '❌ NO encontrada'}")

# ¿Hay algo con clases tsp-?
tsp = soup.find_all(class_=lambda c: c and any("tsp-" in x for x in c))
print(f"elementos con clase tsp-*: {len(tsp)}")

# ¿Hay alguna tabla?
tables = soup.find_all("table")
print(f"\nTablas en el HTML: {len(tables)}")
for table in tables[:10]:
    print(f"  class={table.get('class')}  texto={table.get_text(' ', strip=True)[:80]}")

# Buscar texto "alcaraz" en el HTML
import re
alcaraz_count = len(re.findall(r"alcaraz", html, re.I))
print(f"\nApariciones de 'alcaraz': {alcaraz_count}")

# ¿Aparece "captcha" o "unusual traffic"?
for keyword in ["captcha", "unusual traffic", "robot", "CAPTCHA", "recaptcha"]:
    if keyword.lower() in html.lower():
        print(f"⚠️  Detectado: '{keyword}' en el HTML — Google nos bloqueó con captcha")