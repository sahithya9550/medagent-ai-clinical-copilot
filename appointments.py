from datetime import datetime, time, timedelta
import hmac
import os
import smtplib
from zoneinfo import ZoneInfo

import streamlit as st

from scheduling import email_address, invitation, local_time, openings, send_calendar

ZONES = ["America/Chicago", "America/New_York", "America/Denver", "America/Los_Angeles", "UTC", "Asia/Kolkata"]


def participant(label):
    with st.container(border=True):
        st.subheader(f"{label} availability")
        zone = st.selectbox("Time zone", ZONES, key=f"{label}-zone")
        day = st.date_input("Local date", datetime.now(ZoneInfo(zone)).date() + timedelta(days=1), key=f"{label}-date")
        a, b = st.columns(2)
        start = a.time_input("Available from", time(9), key=f"{label}-start")
        end = b.time_input("Available until", time(17), key=f"{label}-end")
        blocked = []
        if st.checkbox("There is a conflicting booking", key=f"{label}-busy"):
            a, b = st.columns(2)
            busy_start = a.time_input("Busy from", time(12), key=f"{label}-busy-start")
            busy_end = b.time_input("Busy until", time(13), key=f"{label}-busy-end")
            blocked_start, blocked_end = local_time(day, busy_start, zone), local_time(day, busy_end, zone)
            if blocked_start >= blocked_end:
                raise ValueError("Busy time must end after it starts.")
            blocked.append((blocked_start, blocked_end))
    return (local_time(day, start, zone), local_time(day, end, zone)), blocked, zone


def slot_label(start, zone):
    return start.astimezone(ZoneInfo(zone)).strftime("%a %b %d · %I:%M %p %Z")


def render():
    st.markdown('<section class="pf-hero"><div><strong>MedAgent Scheduling</strong><h1>Find a time that works for both</h1><p>Compare availability in two time zones and create one appointment invite.</p></div><span class="pf-art folio" aria-hidden="true"></span></section>', unsafe_allow_html=True)
    st.caption("Use only contact emails and availability. Invitations use the private title “Appointment”.")
    left, right = st.columns(2)
    try:
        with left:
            doctor, doctor_busy, doctor_zone = participant("Doctor")
        with right:
            patient, patient_busy, patient_zone = participant("Patient")
        duration = st.select_slider("Appointment duration", [15, 30, 45, 60], value=30)
        slots = openings(doctor, patient, duration, [*doctor_busy, *patient_busy])
    except ValueError as error:
        st.error(str(error))
        return
    if not slots:
        st.info("No future slot fits both windows. Try a different date, a wider window, or a shorter appointment.")
        return
    st.metric("Available appointment times", len(slots))
    selected = st.selectbox("Choose an overlapping slot", slots, format_func=lambda start: f"{slot_label(start, doctor_zone)} / {slot_label(start, patient_zone)}")
    st.caption(f"{duration} minutes · Doctor: {slot_label(selected, doctor_zone)} · Patient: {slot_label(selected, patient_zone)}")
    token = os.getenv("MEDAGENT_SCHEDULER_TOKEN")
    sender = os.getenv("MEDAGENT_SMTP_SENDER")
    smtp_host = os.getenv("MEDAGENT_SMTP_HOST")
    password = os.getenv("MEDAGENT_SMTP_PASSWORD")
    mail_enabled = bool(token and sender and smtp_host and password)
    access_token = st.text_input("Private scheduling access token", type="password") if mail_enabled else ""
    if not mail_enabled:
        st.info("Calendar file mode. Download the invitation and open it in your calendar. Email delivery can be enabled on a private deployment.")
    with st.form("calendar_invite"):
        l, r = st.columns(2)
        doctor_email = l.text_input("Doctor email")
        patient_email = r.text_input("Patient email")
        organizer = sender if mail_enabled else st.text_input("Organizer email")
        prepare = st.form_submit_button("Create calendar invitation", type="primary")
    if prepare:
        try:
            attendees = [email_address(doctor_email), email_address(patient_email)]
            organizer = email_address(organizer or "")
            identity = (selected, duration, organizer, *sorted(a.lower() for a in attendees))
            invites = st.session_state.setdefault("appointments", {})
            if identity not in invites:
                uid, payload = invitation(selected, duration, organizer, attendees)
                invites[identity] = {"payload": payload, "pending": attendees}
            st.session_state.active_appointment = identity
        except ValueError as error:
            st.error(str(error))
            return
    identity = st.session_state.get("active_appointment")
    if identity and identity[:2] == (selected, duration):
        entry = st.session_state.appointments[identity]
        st.download_button("Download Calendar Invite (.ics)", entry["payload"], "appointment.ics", "text/calendar")
        if mail_enabled and hmac.compare_digest(access_token, token):
            if not entry["pending"]:
                st.success("Both invites were accepted for delivery. Attendees can RSVP from their calendars.")
            elif st.button("Send calendar invitations to both attendees", type="primary"):
                try:
                    refused = send_calendar(smtp_host, int(os.getenv("MEDAGENT_SMTP_PORT", "465")), sender, password,
                                            entry["pending"], entry["payload"])
                    entry["pending"] = list(refused)
                    if refused:
                        st.warning("At least one address was refused. A retry will target only the refused addresses.")
                    else:
                        st.success("Both invites were accepted for delivery. Attendees can RSVP from their calendars.")
                except (OSError, smtplib.SMTPException, ValueError):
                    st.error("The mail server could not complete delivery. Check the private mail settings.")
