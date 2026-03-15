# 🎾 Alcaraz Calendar API

API que genera un calendario `.ics` con los próximos partidos de Carlos Alcaraz, listo para suscribirse en Google Calendar.

## Instalación local

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

## Endpoints

| Endpoint           | Descripción                          |
| ------------------ | ------------------------------------ |
| `GET /alcaraz.ics` | Calendario iCal para Google Calendar |
| `GET /matches`     | Ver partidos en JSON (debug)         |

## Añadir a Google Calendar

1. Copia la URL pública de tu servidor: `https://tu-servidor.com/alcaraz.ics`
2. En Google Calendar → `+` → **Desde URL**
3. Pega la URL y haz clic en **Añadir calendario**
4. Google Calendar refresca automáticamente cada ~6 horas

## Deploy gratuito en Render

1. Sube el proyecto a GitHub
2. En [render.com](https://render.com) → New Web Service → conecta tu repo
3. Build command: `pip install -r requirements.txt`
4. Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Copia la URL pública y úsala en Google Calendar

## Deploy gratuito en Railway

```bash
# Instala Railway CLI
npm install -g @railway/cli
railway login
railway init
railway up
```

## Notas

- El scraper busca en Google Sports y ATP Tour
- Si Google bloquea el scraping, el fallback es la web de ATP
- Los eventos se crean con duración de 3 horas por defecto
- La hora es UTC; Google Calendar convierte a tu zona horaria
