"""
Scraper de partidos de Alcaraz.
Lee el HTML guardado manualmente desde Chrome (google.html en la raíz del proyecto)
o desde el cache subido via endpoint /upload-html.
"""

from bs4 import BeautifulSoup
from datetime import datetime, timezone, timedelta
from pathlib import Path
import re
import logging
import time

logger = logging.getLogger(__name__)

# Busca el HTML en estas ubicaciones, en orden de prioridad
HTML_SEARCH_PATHS = [
    Path("google.html"),                          # raíz del proyecto
    Path.home() / ".alcaraz_cache.html",          # cache subido via API
]


def get_alcaraz_matches() -> list[dict]:
    html = _load_html()
    if not html:
        return []
    return _parse_matches(html)


def save_html(html: str):
    """Guarda HTML recibido via endpoint /upload-html."""
    path = Path.home() / ".alcaraz_cache.html"
    path.write_text(html, encoding="utf-8")
    logger.info(f"HTML guardado en {path} ({len(html)} chars)")


def get_cache_info() -> dict:
    """Info sobre el estado del HTML cacheado."""
    for path in HTML_SEARCH_PATHS:
        if path.exists():
            age_seconds = int(time.time() - path.stat().st_mtime)
            age_hours = age_seconds // 3600
            return {
                "found": True,
                "path": str(path),
                "age_seconds": age_seconds,
                "age_human": f"{age_hours}h {(age_seconds % 3600) // 60}m",
                "size_kb": round(path.stat().st_size / 1024, 1),
            }
    return {"found": False}


def _load_html() -> str | None:
    for path in HTML_SEARCH_PATHS:
        if path.exists():
            logger.info(f"Leyendo HTML desde {path}")
            return path.read_text(encoding="utf-8")
    logger.error(
        "No se encontró HTML de Google. "
        "Opciones: (1) pon google.html en la raíz del proyecto, "
        "o (2) usa el endpoint POST /upload-html"
    )
    return None


def _parse_matches(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "html.parser")
    matches = []

    match_table = soup.find("table", class_="sOD0Qd")
    if not match_table:
        logger.warning("No se encontró la tabla de partidos (clase sOD0Qd)")
        return []

    for cell in match_table.find_all("div", class_="tsp-cd"):
        try:
            match = _parse_match_cell(cell)
            if match:
                matches.append(match)
        except Exception as e:
            logger.warning(f"Error parseando celda: {e}")

    future = [m for m in matches if m.get("is_upcoming")]
    past   = [m for m in matches if not m.get("is_upcoming")]
    return future + past


def _parse_match_cell(cell) -> dict | None:
    led = cell.find("div", class_="tsp-led")
    led_text = led.get_text(" ", strip=True) if led else ""

    tres = cell.find("div", class_="tsp-tres")
    if not tres:
        return None

    player_cells = tres.find_all("td", class_=lambda c: c and "tsp-nm" in c)
    players = []
    for pc in player_cells:
        name_span = pc.find("span")
        name = name_span.get_text(strip=True) if name_span else pc.get_text(strip=True)
        if name:
            players.append(name)

    if len(players) < 2:
        return None

    opponent = next((p for p in players if "alcaraz" not in p.lower()), None)
    if not opponent:
        return None

    led_lower = led_text.lower()
    is_upcoming = any(w in led_lower for w in ["mañana", "tomorrow", "por definir"])
    is_today    = any(w in led_lower for w in ["hoy", "today", "en curso"])
    is_finished = any(w in led_lower for w in ["finalizado", "finished"])

    date       = _parse_date(led_text, is_upcoming, is_today)
    round_name = _extract_round(led_text)
    tournament = _extract_tournament(cell) or "ATP Tour"

    title = f"🎾 Alcaraz vs {opponent} — {tournament}"
    if round_name:
        title += f" ({round_name})"

    return {
        "title": title,
        "date": date,
        "timestamp": int(date.timestamp()) if date else 0,
        "opponent": opponent,
        "tournament": tournament,
        "round": round_name or "",
        "is_upcoming": is_upcoming or is_today,
        "is_finished": is_finished,
        "raw_label": led_text,
    }


def _parse_date(text: str, is_upcoming: bool, is_today: bool) -> datetime:
    now = datetime.now(timezone.utc)
    time_match = re.search(r"\b(\d{1,2}):(\d{2})\b", text)
    hour   = int(time_match.group(1)) if time_match else 12
    minute = int(time_match.group(2)) if time_match else 0

    if is_today:
        return now.replace(hour=hour, minute=minute, second=0, microsecond=0)
    if is_upcoming:
        return (now + timedelta(days=1)).replace(hour=hour, minute=minute, second=0, microsecond=0)

    MONTHS = {
        "ene": 1, "feb": 2, "mar": 3, "abr": 4, "may": 5, "jun": 6,
        "jul": 7, "ago": 8, "sep": 9, "oct": 10, "nov": 11, "dic": 12,
    }
    m = re.search(r"(\d{1,2})\s+(" + "|".join(MONTHS.keys()) + r")\b", text, re.IGNORECASE)
    if m:
        try:
            return datetime(now.year, MONTHS[m.group(2).lower()], int(m.group(1)), hour, minute, tzinfo=timezone.utc)
        except ValueError:
            pass
    return now


def _extract_round(text: str) -> str | None:
    rounds = [
        ("cuartos de final", "Cuartos de final"),
        ("octavos de final", "Octavos de final"),
        ("ronda de 128",     "Ronda de 128"),
        ("ronda de 64",      "Ronda de 64"),
        ("ronda de 32",      "Ronda de 32"),
        ("semifinal",        "Semifinal"),
        ("final",            "Final"),
    ]
    text_lower = text.lower()
    for key, val in rounds:
        if key in text_lower:
            return val
    return None


def _extract_tournament(cell) -> str | None:
    tournaments = [
        "Indian Wells", "Miami", "Monte Carlo", "Madrid", "Barcelona",
        "Roma", "Roland Garros", "Wimbledon", "US Open", "Australian Open",
        "Cincinnati", "Toronto", "Shanghai", "Paris", "Doha", "Dubai",
        "Halle", "Queen's", "Geneva", "ATP Finals",
    ]
    parent = cell
    for _ in range(10):
        parent = parent.parent
        if not parent:
            break
        tabs = parent.find_all(attrs={"aria-selected": "true"})
        for tab in tabs:
            tab_text = tab.get_text(strip=True)
            if tab_text and len(tab_text) > 2:
                return tab_text
        text = parent.get_text(" ", strip=True)
        if len(text) < 2000:
            for t in tournaments:
                if t.lower() in text.lower():
                    return t
    return None