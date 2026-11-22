"""Breed-alert emails: when a dog newly appears in the published list
(this run's new_lookup has a reference code the previous run's didn't),
email every confirmed subscriber whose chosen breed is anywhere in that
dog's looks_like matches.

Subscriptions are collected by topsecretproject/subscribe.php (double
opt-in -- nothing sends until the subscriber clicks the confirmation
link) and stored as subscriptions.json in the private directory, never
public, never committed. This module only reads that file; it never
writes it -- manage-subscription.php (confirm/unsubscribe) is the only
writer.

Stdlib only (smtplib), consistent with ftp_sync.py -- no new dependency
for this. Same Bluehost port convention as the PHP side: 465 is implicit
TLS (SMTPS), anything else uses STARTTLS.
"""

import logging
import smtplib
from email.message import EmailMessage

log = logging.getLogger("notify")


def send_breed_alerts(newly_appeared_dogs, subscriptions, smtp_host, smtp_port, smtp_username, smtp_password):
    """newly_appeared_dogs: list of public_dogs-shaped dicts (at least
    reference_code, listing_url, looks_like) that are new this run.
    subscriptions: subscriptions.json contents (token -> {email, breed,
    confirmed}), or {}. Returns the number of emails actually sent."""
    if not newly_appeared_dogs or not subscriptions:
        return 0

    confirmed = [s for s in subscriptions.values() if s.get("confirmed") and s.get("email") and s.get("breed")]
    if not confirmed:
        return 0

    sent = 0
    for dog in newly_appeared_dogs:
        matched_breeds = {m.get("display") for m in dog.get("looks_like", [])}
        for sub in confirmed:
            if sub["breed"] not in matched_breeds:
                continue
            try:
                _send_one(smtp_host, smtp_port, smtp_username, smtp_password, sub["email"], dog, sub["breed"])
                sent += 1
            except Exception as e:
                log.warning("Could not send a breed-alert email (skipping it): %s", e)
    return sent


def _send_one(smtp_host, smtp_port, smtp_username, smtp_password, to_addr, dog, breed):
    msg = EmailMessage()
    msg["Subject"] = f"A {breed} just showed up at Cincinnati Animal CARE"
    msg["From"] = smtp_username
    msg["To"] = to_addr
    listing_url = dog.get("listing_url") or "(no link available)"
    msg.set_content(
        f"A dog matching {breed} was just listed:\n\n{listing_url}\n\n"
        "Breed guesses come from photos and are often wrong, especially for "
        "mixed breeds -- check with the shelter directly before making plans.\n\n"
        "You're getting this because you subscribed to alerts for this breed. "
        "To stop, use the unsubscribe link from your confirmation email.\n"
    )
    if smtp_port == 465:
        with smtplib.SMTP_SSL(smtp_host, smtp_port, timeout=20) as server:
            server.login(smtp_username, smtp_password)
            server.send_message(msg)
    else:
        with smtplib.SMTP(smtp_host, smtp_port, timeout=20) as server:
            server.starttls()
            server.login(smtp_username, smtp_password)
            server.send_message(msg)
