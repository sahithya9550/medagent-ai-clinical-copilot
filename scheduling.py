"""Find appointment overlap and generate invitations without clinical data."""
from datetime import UTC, datetime, timedelta
from email.message import EmailMessage
import re
import smtplib
import ssl
from uuid import uuid4
from zoneinfo import ZoneInfo


def local_time(day, wall_clock, zone):
    wall = datetime.combine(day, wall_clock)
    tz = ZoneInfo(zone)
    candidates = {
        possible.astimezone(UTC)
        for fold in (0, 1)
        if (possible := wall.replace(tzinfo=tz, fold=fold)).astimezone(UTC).astimezone(tz).replace(tzinfo=None) == wall
    }
    if len(candidates) != 1:
        raise ValueError("An entered time is ambiguous or unavailable because of a clock change. Choose another time.")
    return candidates.pop()


def openings(doctor, patient, duration, busy=(), now=None):
    start, end = max(doctor[0], patient[0]), min(doctor[1], patient[1])
    if doctor[0] >= doctor[1] or patient[0] >= patient[1]:
        raise ValueError("Each availability window must end after it starts.")
    now = now or datetime.now(UTC)
    start = max(start, now)
    take = timedelta(minutes=duration)
    seconds = int(start.timestamp())
    cursor = datetime.fromtimestamp(((seconds + 899) // 900) * 900, UTC)
    if cursor < start:
        cursor += timedelta(minutes=15)
    result = []
    while cursor + take <= end and len(result) < 96:
        if not any(cursor < blocked_end and blocked_start < cursor + take for blocked_start, blocked_end in busy):
            result.append(cursor)
        cursor += timedelta(minutes=15)
    return result


def email_address(address):
    address = address.strip()
    if len(address) > 100 or not re.fullmatch(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", address):
        raise ValueError("Enter a valid email address for each attendee.")
    return address


def invitation(start, minutes, organizer, attendees, uid=None):
    organizer = email_address(organizer)
    attendees = [email_address(address) for address in attendees]
    if len({address.lower() for address in attendees}) != 2:
        raise ValueError("Doctor and patient must have two different email addresses.")
    uid = uid or f"{uuid4().hex}@medagent"
    stamp = lambda value: value.astimezone(UTC).strftime("%Y%m%dT%H%M%SZ")
    lines = [
        "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//MedAgent//Appointment Scheduler//EN",
        "METHOD:REQUEST", "BEGIN:VEVENT", f"UID:{uid}", f"DTSTAMP:{stamp(datetime.now(UTC))}",
        f"DTSTART:{stamp(start)}", f"DTEND:{stamp(start + timedelta(minutes=minutes))}",
        "SEQUENCE:0", "SUMMARY:Appointment", "CLASS:PRIVATE", "STATUS:CONFIRMED",
        f"ORGANIZER:mailto:{organizer}",
        *[f"ATTENDEE;PARTSTAT=NEEDS-ACTION;RSVP=TRUE:mailto:{address}" for address in attendees],
        "END:VEVENT", "END:VCALENDAR",
    ]
    folded = [line[:75] + "".join("\r\n " + line[i:i+74] for i in range(75, len(line), 74)) for line in lines]
    return uid, "\r\n".join([*folded, ""])


def send_calendar(host, port, sender, password, attendees, payload):
    message = EmailMessage()
    message["From"] = email_address(sender)
    message["To"] = ", ".join(email_address(address) for address in attendees)
    message["Subject"] = "Appointment invitation"
    message.set_content("Please accept or decline the appointment using your calendar.")
    message.add_alternative(payload, subtype="calendar", params={"method": "REQUEST"})
    with smtplib.SMTP_SSL(host, port, timeout=10, context=ssl.create_default_context()) as smtp:
        smtp.login(sender, password)
        return smtp.send_message(message)
