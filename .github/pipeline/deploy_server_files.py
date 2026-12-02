"""Generates server-side files from GitHub secrets and FTP-uploads them —
none of this is ever committed to the (public) repo:
  - .htaccess (web-reachable topsecretproject folder): noindex header ONLY,
    no auth. The folder is public at its unlisted URL by design — see
    topsecretproject/README.md.
  - config.php (web-reachable, but PHP-executed so never served as text):
    the private-data path and SMTP credentials ask-about-dog.php needs

Also creates the private directory if it doesn't exist yet and verifies,
every run, that it genuinely resolves outside public_html before anything
sensitive (lookup.json) is ever uploaded there — see ensure_private_dir()
in ftp_sync.py. Its absolute path is discovered from the FTP server
itself, not supplied as a secret.

SMTP_HOST/SMTP_PORT default to this site's own Bluehost mailbox over
implicit TLS on port 465 (Bluehost's own documented SMTP settings) unless
overridden — see README for why port 465 needs SMTPS, not STARTTLS.
"""

import json
import os

import ftp_sync
from breeds import TARGET_BREEDS

ftp_sync.require_env(
    "BLUEHOST_FTP_SERVER", "BLUEHOST_FTP_USERNAME", "BLUEHOST_FTP_PASSWORD", "BLUEHOST_FTP_DIR",
)

PUBLIC_REMOTE_DIR = os.environ["BLUEHOST_FTP_DIR"] + "/topsecretproject"
SMTP_HOST = os.environ.get("SMTP_HOST") or "rpmhabitatconservation.org"
SMTP_PORT = int(os.environ.get("SMTP_PORT") or "465")
# Two separate flags, deliberately not one: ask-about-dog.php emails the
# SITE OWNER (needs NOTIFY_EMAIL_TO too), while subscribe.php emails the
# VISITOR who just typed their own address in (never touches
# NOTIFY_EMAIL_TO). Folding both into one MAIL_CONFIGURED meant breed-alert
# signups silently 503'd whenever NOTIFY_EMAIL_TO wasn't set, even with
# working SMTP credentials -- caught 2026-11-23.
SMTP_CONFIGURED = bool(os.environ.get("SMTP_USERNAME") and os.environ.get("SMTP_PASSWORD"))
MAIL_CONFIGURED = SMTP_CONFIGURED and bool(os.environ.get("NOTIFY_EMAIL_TO"))
GITHUB_DISPATCH_TOKEN = os.environ.get("GITHUB_DISPATCH_TOKEN") or ""


def php_str(value: str) -> str:
    return "'" + value.replace("\\", "\\\\").replace("'", "\\'") + "'"


def main():
    private_absolute_path = ftp_sync.ensure_private_dir()

    # Cache-Control on the JSON files specifically: caught 2026-12-02 --
    # dogs.json kept serving a run from days earlier even though later runs
    # genuinely re-uploaded it (confirmed via FTP logs showing the correct
    # server-reported path each time) and even a direct, uncached-looking
    # fetch of the URL still got the stale copy. Apache sends no explicit
    # Cache-Control of its own, so without this, some caching layer between
    # Bluehost and the visitor (exact one unconfirmed) was free to hold onto
    # an old response indefinitely. script.js's `cache: "no-store"` on its
    # own fetch() only governs the browser's own cache, not anything
    # upstream of it, so it already couldn't have fixed this by itself.
    htaccess_content = (
        'Header set X-Robots-Tag "noindex, nofollow"\n'
        '<FilesMatch "\\.json$">\n'
        'Header set Cache-Control "no-store, max-age=0, must-revalidate"\n'
        '</FilesMatch>\n'
    )
    ftp_sync.upload_text(PUBLIC_REMOTE_DIR, ".htaccess", htaccess_content)

    config_lines = [
        "<?php",
        f"define('PRIVATE_DATA_PATH', {php_str(private_absolute_path)});",
        f"define('SMTP_CONFIGURED', {'true' if SMTP_CONFIGURED else 'false'});",
        f"define('MAIL_CONFIGURED', {'true' if MAIL_CONFIGURED else 'false'});",
        f"define('GITHUB_DISPATCH_TOKEN', {php_str(GITHUB_DISPATCH_TOKEN)});",
    ]
    if SMTP_CONFIGURED:
        config_lines += [
            f"define('SMTP_HOST', {php_str(SMTP_HOST)});",
            f"define('SMTP_PORT', {SMTP_PORT});",
            f"define('SMTP_USERNAME', {php_str(os.environ['SMTP_USERNAME'])});",
            f"define('SMTP_PASSWORD', {php_str(os.environ['SMTP_PASSWORD'])});",
        ]
    if MAIL_CONFIGURED:
        config_lines.append(f"define('NOTIFY_EMAIL_TO', {php_str(os.environ['NOTIFY_EMAIL_TO'])});")
    config_lines.append("")
    ftp_sync.upload_text(PUBLIC_REMOTE_DIR, "config.php", "\n".join(config_lines))

    # Published so the "Get notified" form can offer every configured
    # breed, not just ones currently matched by a listed dog -- the whole
    # point is to alert on a breed that ISN'T there yet. subscribe.php
    # also uses this as its server-side allowlist of valid breed names.
    breeds_json = json.dumps(
        {"breeds": [{"code": b["code"], "display": b["display"]} for b in TARGET_BREEDS]},
        indent=2,
    )
    ftp_sync.upload_text(PUBLIC_REMOTE_DIR, "breeds.json", breeds_json)

    if MAIL_CONFIGURED:
        print("Server config deployed (noindex header only, no auth). Email inquiries: configured.")
    elif SMTP_CONFIGURED:
        print(
            "Server config deployed (noindex header only, no auth). Email inquiries: "
            "NOT configured (NOTIFY_EMAIL_TO not set) -- breed alerts still work."
        )
    else:
        print(
            "Server config deployed (noindex header only, no auth). Email inquiries and "
            "breed alerts: NOT configured (BLUEHOST_SMTP_USERNAME/PASSWORD not set) -- "
            "skipping; the dog list still deploys fine."
        )
    print(
        "GitHub Actions dispatch-on-upload: " +
        ("configured." if GITHUB_DISPATCH_TOKEN else
         "NOT configured (GITHUB_DISPATCH_TOKEN not set) -- upload.php will rely on the hourly schedule only.")
    )


if __name__ == "__main__":
    main()
