from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
from app.scraper import get_alcaraz_matches, save_html, get_cache_info
from app.calendar_gen import generate_ics

app = FastAPI(title="Alcaraz Calendar API")


class HtmlPayload(BaseModel):
    html: str


@app.get("/")
def root():
    return {
        "status": "ok",
        "cache": get_cache_info(),
        "endpoints": {
            "calendar": "GET /alcaraz.ics  → suscribir en Google Calendar",
            "matches":  "GET /matches      → ver partidos en JSON",
            "upload":   "POST /upload-html → actualizar HTML de Google",
        },
    }


@app.get("/alcaraz.ics")
def alcaraz_calendar():
    matches = get_alcaraz_matches()
    ics_content = generate_ics(matches)
    return Response(
        content=ics_content,
        media_type="text/calendar",
        headers={"Content-Disposition": 'attachment; filename="alcaraz.ics"'},
    )


@app.get("/matches")
def matches_json():
    return get_alcaraz_matches()


@app.post("/upload-html")
def upload_html(payload: HtmlPayload):
    """
    Actualiza el HTML de Google manualmente.

    Uso desde PowerShell:
        $html = Get-Content google.html -Raw
        Invoke-RestMethod -Uri http://localhost:8000/upload-html `
            -Method POST -ContentType "application/json" `
            -Body (ConvertTo-Json @{html=$html})

    O desde Python:
        import requests, pathlib
        requests.post("http://localhost:8000/upload-html",
                      json={"html": pathlib.Path("google.html").read_text(encoding="utf-8")})
    """
    if len(payload.html) < 1000:
        raise HTTPException(400, "HTML demasiado corto, probablemente incorrecto")
    save_html(payload.html)
    matches = get_alcaraz_matches()
    return {
        "ok": True,
        "html_size_kb": round(len(payload.html) / 1024, 1),
        "matches_found": len(matches),
        "matches": [m["title"] for m in matches],
    }