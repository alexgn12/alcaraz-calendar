from datetime import datetime, timezone, timedelta
from icalendar import Calendar, Event
import uuid


def generate_ics(matches: list[dict]) -> bytes:
    cal = Calendar()
    cal.add("prodid", "-//Alcaraz Calendar//ES")
    cal.add("version", "2.0")
    cal.add("calscale", "GREGORIAN")
    cal.add("method", "PUBLISH")
    cal.add("X-WR-CALNAME", "🎾 Carlos Alcaraz")
    cal.add("X-WR-TIMEZONE", "Europe/Madrid")
    cal.add("REFRESH-INTERVAL;VALUE=DURATION", "PT6H")
    cal.add("X-PUBLISHED-TTL", "PT6H")

    for match in matches:
        event = Event()
        event.add("uid", str(uuid.uuid4()))
        event.add("summary", match.get("title", "Partido de Alcaraz"))

        date = match.get("date")
        if date and isinstance(date, datetime):
            event.add("dtstart", date)
            event.add("dtend", date + timedelta(hours=3))
        else:
            # Sin fecha exacta: evento de día completo (hoy como fallback)
            today = datetime.now(timezone.utc).date()
            event.add("dtstart", today)
            event.add("dtend", today)

        description = f"Torneo: {match.get('tournament', 'N/A')}\n"
        if match.get("opponent"):
            description += f"Rival: {match.get('opponent')}\n"
        description += f"\nFuente: Google Sports"
        event.add("description", description)

        if match.get("tournament"):
            event.add("location", match["tournament"])

        event.add("dtstamp", datetime.now(timezone.utc))
        cal.add_component(event)

    return cal.to_ical()