# test rápido sin levantar FastAPI
# test_parse.py  (en la raíz del proyecto)
from bs4 import BeautifulSoup
import re

with open("google.html", "r", encoding="utf-8") as f:
    soup = BeautifulSoup(f.read(), "html.parser")

# Buscar todos los divs que mencionen Alcaraz
for div in soup.find_all(True):
    text = div.get_text(" ", strip=True)
    if "alcaraz" in text.lower() and len(text) < 500:
        print("=== TAG:", div.name, "| CLASS:", div.get("class"), "| ATTRID:", div.get("data-attrid"))
        print(text[:200])
        print()