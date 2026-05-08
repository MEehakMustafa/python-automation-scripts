"""
=============================================================
  SCRIPT 10 — Gmail Attachment Downloader
  Part of: 10 Python Automation Scripts Pack
=============================================================

  WHAT IT DOES:
    Connects to your Gmail account and automatically downloads
    all attachments from emails matching your search criteria.

    Filter by:
      - Sender email address
      - Subject keyword
      - Date range
      - File type (only PDFs, only images, etc.)

    e.g. Every Monday your boss sends reports as PDF attachments.
         Run this script → all PDFs saved to a folder instantly.
         No more opening each email and clicking download.

  HOW TO RUN:
    1. No pip installs needed — uses Python built-in imaplib
    2. Enable IMAP in Gmail settings (see below)
    3. Set your Gmail + App Password
    4. Set your search filters
    5. Run:  python script_10_gmail_downloader.py

  GMAIL IMAP SETUP (one time, takes 1 minute):
    1. Open Gmail in browser
    2. Click Settings (gear icon) → See all settings
    3. Click "Forwarding and POP/IMAP" tab
    4. Under IMAP Access → select "Enable IMAP"
    5. Click Save Changes

  GMAIL APP PASSWORD:
    Same as Scripts 07 and 09.
    myaccount.google.com → Security → App Passwords → Generate

  REQUIREMENTS:
    No installs needed — imaplib, email are built into Python.

=============================================================
"""

import os
import imaplib      # built-in — connects to Gmail via IMAP protocol
import email        # built-in — parses raw email messages
import email.header # built-in — decodes email headers
from datetime import datetime, timedelta


# ─────────────────────────────────────────────
#   SETTINGS — only edit this section
# ─────────────────────────────────────────────

# ── YOUR GMAIL ──
GMAIL_ADDRESS  = "youremail@gmail.com"
APP_PASSWORD   = "xxxx xxxx xxxx xxxx"    # App Password — not your Gmail password

# ── WHERE TO SAVE ATTACHMENTS ──
DOWNLOAD_FOLDER = r"C:\Users\Administrator\Downloads\gmail_attachments"

# ── SEARCH FILTERS ──
# Leave as "" to skip that filter — all fields are optional

# Only download from this sender
FILTER_FROM = ""
# Example: FILTER_FROM = "boss@company.com"

# Only download emails with this word in the subject
FILTER_SUBJECT = ""
# Example: FILTER_SUBJECT = "Monthly Report"

# Only download emails newer than this many days
# Set to 0 to download from all time (can be slow)
FILTER_LAST_N_DAYS = 30

# Only download these file types
# Leave as [] to download ALL attachment types
FILTER_EXTENSIONS = []
# Example: FILTER_EXTENSIONS = [".pdf", ".xlsx", ".docx"]

# ── OPTIONS ──

# Skip files that already exist in the download folder?
SKIP_EXISTING = True

# Maximum file size to download in MB (0 = no limit)
MAX_FILE_SIZE_MB = 25

# How many emails to scan (0 = scan all matching emails)
# Set a limit while testing so it doesn't take forever
MAX_EMAILS_TO_SCAN = 50


# ─────────────────────────────────────────────
#   CORE LOGIC
# ─────────────────────────────────────────────

def decode_header_value(value):
    """
    Email headers are sometimes encoded in weird formats.
    This function decodes them to normal readable text.

    e.g. "=?utf-8?b?SGVsbG8gV29ybGQ=?=" → "Hello World"
    """
    if not value:
        return ""

    # email.header.decode_header returns a list of (bytes, encoding) tuples
    decoded_parts = email.header.decode_header(value)
    result = []

    for part, encoding in decoded_parts:
        if isinstance(part, bytes):
            # Decode bytes to string using the specified encoding
            # Fall back to utf-8 or latin-1 if encoding is unknown
            try:
                result.append(part.decode(encoding or "utf-8"))
            except (UnicodeDecodeError, LookupError):
                result.append(part.decode("latin-1"))
        else:
            result.append(part)

    return "".join(result)


def build_imap_search_query(filter_from, filter_subject, filter_days):
    """
    Builds the IMAP search query string from our filters.

    IMAP has its own search syntax:
      FROM "someone@email.com"
      SUBJECT "report"
      SINCE 01-Jan-2024

    We combine multiple filters with spaces (implicit AND).
    """
    criteria = []

    if filter_from:
        criteria.append(f'FROM "{filter_from}"')

    if filter_subject:
        criteria.append(f'SUBJECT "{filter_subject}"')

    if filter_days > 0:
        # Calculate the date N days ago
        since_date = datetime.now() - timedelta(days=filter_days)
        # IMAP date format: DD-Mon-YYYY  e.g. "01-Jan-2024"
        date_str = since_date.strftime("%d-%b-%Y")
        criteria.append(f'SINCE {date_str}')

    # If no filters, search ALL emails
    if not criteria:
        return "ALL"

    # Join all criteria — IMAP treats them as AND
    return " ".join(criteria)


def sanitize_filename(filename):
    """
    Removes characters from a filename that Windows/Mac don't allow.
    e.g. "report: Q1/2024.pdf" → "report Q1-2024.pdf"
    """
    invalid_chars = r'\/:*?"<>|'
    for char in invalid_chars:
        filename = filename.replace(char, "-")
    # Remove leading/trailing spaces and dots
    filename = filename.strip(". ")
    return filename or "attachment"


def get_unique_path(folder, filename):
    """
    If a file already exists, adds a number to avoid overwriting.
    e.g. report.pdf → report_1.pdf → report_2.pdf
    """
    path = os.path.join(folder, filename)
    if not os.path.exists(path):
        return path

    base, ext = os.path.splitext(filename)
    counter = 1
    while os.path.exists(path):
        path = os.path.join(folder, f"{base}_{counter}{ext}")
        counter += 1
    return path


def download_attachments(gmail_address, app_password, download_folder,
                         filter_from, filter_subject, filter_days,
                         filter_extensions, skip_existing,
                         max_size_mb, max_emails):
    """
    Main function:
    1. Connects to Gmail via IMAP
    2. Searches for matching emails
    3. Downloads attachments from each email
    """

    print(f"\n{'=' * 55}")
    print(f"  Gmail Attachment Downloader")
    print(f"  Account : {gmail_address}")
    print(f"  Save to : {download_folder}")
    if filter_from:    print(f"  From    : {filter_from}")
    if filter_subject: print(f"  Subject : {filter_subject}")
    if filter_days:    print(f"  Last    : {filter_days} days")
    if filter_extensions: print(f"  Types   : {filter_extensions}")
    print(f"{'=' * 55}\n")

    # ── Create download folder ──
    os.makedirs(download_folder, exist_ok=True)

    # ── Connect to Gmail IMAP ──
    print("  Connecting to Gmail...")
    try:
        # imaplib.IMAP4_SSL creates an encrypted connection to Gmail
        # imap.gmail.com is Gmail's IMAP server address
        # Port 993 is the standard IMAP SSL port
        mail = imaplib.IMAP4_SSL("imap.gmail.com", 993)

        # Login with email and App Password
        mail.login(gmail_address, app_password)
        print("  Connected ✓")

    except imaplib.IMAP4.error as e:
        print(f"  ERROR: Could not connect — {e}")
        print("  Check your App Password and make sure IMAP is enabled in Gmail.")
        return

    # ── Select inbox ──
    # mail.select() opens a mailbox folder
    # "INBOX" is the main inbox — you could also use "[Gmail]/Sent Mail" etc.
    mail.select("INBOX")

    # ── Build and run search ──
    search_query = build_imap_search_query(filter_from, filter_subject, filter_days)
    print(f"\n  Search query: {search_query}")

    # mail.search() returns a list of email IDs matching our query
    # "None" means no special charset — required by IMAP spec
    status, messages = mail.search(None, search_query)

    if status != "OK":
        print("  ERROR: Search failed.")
        mail.logout()
        return

    # messages[0] is a space-separated string of email IDs
    # e.g. b"1 2 3 45 67"
    email_ids = messages[0].split()

    if not email_ids:
        print("  No emails found matching your filters.")
        mail.logout()
        return

    total_found = len(email_ids)
    print(f"  Emails found: {total_found}")

    # Limit how many we scan (most recent first)
    if max_emails > 0:
        email_ids = email_ids[-max_emails:]    # take the last N (most recent)
        print(f"  Scanning last: {len(email_ids)} emails\n")
    else:
        print(f"  Scanning all: {total_found} emails\n")

    # ── Process each email ──
    total_downloaded = 0
    total_skipped    = 0
    total_failed     = 0
    emails_with_attachments = 0

    for idx, email_id in enumerate(reversed(email_ids)):   # newest first
        try:
            # mail.fetch() downloads one email by ID
            # "(RFC822)" means get the full raw email
            status, msg_data = mail.fetch(email_id, "(RFC822)")

            if status != "OK":
                continue

            # Parse the raw email bytes into a Python email object
            raw_email = msg_data[0][1]
            msg = email.message_from_bytes(raw_email)

            # Get email metadata for display
            subject = decode_header_value(msg.get("Subject", "(no subject)"))
            sender  = decode_header_value(msg.get("From", "unknown"))
            date    = msg.get("Date", "unknown date")

            # ── Walk through all parts of the email ──
            # Emails can have multiple parts: text, html, attachments
            # .walk() iterates through all of them
            attachments_in_this_email = 0

            for part in msg.walk():

                # get_content_disposition() tells us if this part is an attachment
                # "attachment" = file attached to email
                # "inline" = embedded image in email body
                # None = text or html body
                disposition = part.get_content_disposition()

                if disposition not in ("attachment", "inline"):
                    continue    # skip — this is the email body, not a file

                # Get the filename
                filename = part.get_filename()
                if not filename:
                    continue    # skip parts with no filename

                # Decode filename (can be encoded same as headers)
                filename = decode_header_value(filename)
                filename = sanitize_filename(filename)

                # Get extension
                _, ext = os.path.splitext(filename)
                ext = ext.lower()

                # Filter by extension if specified
                if filter_extensions and ext not in filter_extensions:
                    continue

                # Get the actual file data
                file_data = part.get_payload(decode=True)
                if not file_data:
                    continue

                # Check file size
                size_mb = len(file_data) / (1024 * 1024)
                if max_size_mb > 0 and size_mb > max_size_mb:
                    print(f"    SKIP (too large: {size_mb:.1f}MB)  {filename}")
                    total_skipped += 1
                    continue

                # Build save path
                if skip_existing:
                    save_path = os.path.join(download_folder, filename)
                    if os.path.exists(save_path):
                        print(f"    EXISTS  {filename}")
                        total_skipped += 1
                        continue
                else:
                    save_path = get_unique_path(download_folder, filename)

                # Save the file
                with open(save_path, "wb") as f:
                    f.write(file_data)

                print(f"    ✓ Saved  {filename}  ({size_mb:.2f} MB)")
                total_downloaded += 1
                attachments_in_this_email += 1

            if attachments_in_this_email > 0:
                emails_with_attachments += 1
                print(f"  [{idx+1}/{len(email_ids)}] {subject[:45]}  — {sender[:30]}")
                print(f"       {attachments_in_this_email} attachment(s) downloaded\n")

        except Exception as e:
            print(f"  ERROR processing email {email_id}: {e}")
            total_failed += 1
            continue

    # ── Logout ──
    mail.logout()

    # ── Summary ──
    print(f"\n{'─' * 55}")
    print(f"  Done!")
    print(f"  Emails scanned          : {len(email_ids)}")
    print(f"  Emails with attachments : {emails_with_attachments}")
    print(f"  Files downloaded        : {total_downloaded}")
    print(f"  Files skipped           : {total_skipped}")
    print(f"  Errors                  : {total_failed}")
    print(f"  Saved to                : {download_folder}")
    print(f"{'─' * 55}\n")


# ─────────────────────────────────────────────
#   ENTRY POINT
# ─────────────────────────────────────────────

if __name__ == "__main__":
    download_attachments(
        gmail_address    = GMAIL_ADDRESS,
        app_password     = APP_PASSWORD,
        download_folder  = DOWNLOAD_FOLDER,
        filter_from      = FILTER_FROM,
        filter_subject   = FILTER_SUBJECT,
        filter_days      = FILTER_LAST_N_DAYS,
        filter_extensions = FILTER_EXTENSIONS,
        skip_existing    = SKIP_EXISTING,
        max_size_mb      = MAX_FILE_SIZE_MB,
        max_emails       = MAX_EMAILS_TO_SCAN
    )