"""
=============================================================
  SCRIPT 09 — Bulk Personalized Email Sender
  Part of: 10 Python Automation Scripts Pack
=============================================================

  WHAT IT DOES:
    Reads a CSV file with names and email addresses,
    fills in a personalized email template for each person,
    and sends them all via Gmail automatically.

    No mail merge tool needed. No paid service needed.
    Just Python + your Gmail account.

    e.g. contacts.csv has 200 rows:
         name, email
         Ahmed, ahmed@email.com
         Sara,  sara@email.com
         ...

         Each person gets:
         "Hi Ahmed, ..."
         "Hi Sara, ..."

  HOW TO RUN:
    1. Create your contacts CSV (see format below)
    2. Set your Gmail + App Password
    3. Write your email template below
    4. Run:  python script_09_email_sender.py

  CSV FORMAT:
    Your CSV must have at least these two columns:
      name     → used to personalize the email
      email    → where to send it

    You can add extra columns and use them in the template:
      name, email, company, discount_code
      Ahmed, ahmed@email.com, TechCorp, SAVE20

    Then in your template use {company} or {discount_code}

  GMAIL APP PASSWORD:
    Same as Script 07 — you need an App Password.
    myaccount.google.com → Security → App Passwords → Generate

  REQUIREMENTS:
    pip install pandas chardet   (already done)
    smtplib and email are built into Python — no install needed

=============================================================
"""

import os
import csv
import time
import smtplib
import chardet
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime


# ─────────────────────────────────────────────
#   SETTINGS — only edit this section
# ─────────────────────────────────────────────

# ── YOUR CONTACTS FILE ──
# CSV with at least 'name' and 'email' columns
CONTACTS_CSV = r"C:\Users\Administrator\Documents\emails.csv"

# ── YOUR GMAIL ──
SENDER_NAME     = "Your Name"
SENDER_EMAIL    = "youremail@gmail.com"
SENDER_PASSWORD = "xxxx xxxx xxxx xxxx"   # App Password — not your Gmail password

# ── EMAIL CONTENT ──
EMAIL_SUBJECT = "Hi {name}, here is something for you!"

# Your email body — use {name}, {email}, or any column from your CSV
# This is the plain text version
EMAIL_BODY = """
Hi {name},

I hope this message finds you well.

I wanted to reach out personally because I think you would find
this really useful.

[Write your actual message here]

Best regards,
{sender_name}
""".strip()

# ── OPTIONS ──

# Send a test email to yourself first before sending to everyone?
# True = sends one test email to SENDER_EMAIL, then asks you to confirm
SEND_TEST_FIRST = True

# Delay between each email in seconds
# Keep this at 1-2 to avoid Gmail rate limits
DELAY_SECONDS = 1.5

# Save a log of sent/failed emails?
SAVE_LOG = True
LOG_FILE = "email_log.csv"

# Skip email addresses that already appear in the log?
# Useful for resuming if the script was interrupted
SKIP_ALREADY_SENT = True


# ─────────────────────────────────────────────
#   CORE LOGIC
# ─────────────────────────────────────────────

def detect_encoding(filepath):
    """Auto-detects file encoding so it works on any machine."""
    with open(filepath, "rb") as f:
        raw = f.read()
    result = chardet.detect(raw)
    return result["encoding"] or "utf-8"


def load_contacts(csv_path):
    """
    Reads the contacts CSV and returns a list of dicts.
    Each dict is one row: {'name': 'Ahmed', 'email': 'ahmed@...', ...}
    """
    if not os.path.exists(csv_path):
        print(f"ERROR: Contacts file not found → {csv_path}")
        return []

    encoding = detect_encoding(csv_path)

    contacts = []
    with open(csv_path, "r", encoding=encoding) as f:
        # DictReader reads each row as a dictionary
        # Keys = column headers, Values = cell values
        reader = csv.DictReader(f)

        # Normalize column names — strip spaces and lowercase
        # So "Name " and "name" and "NAME" all work
        reader.fieldnames = [h.strip().lower() for h in reader.fieldnames]

        for row in reader:
            # Clean each value — strip whitespace
            clean_row = {k: v.strip() for k, v in row.items()}

            # Skip rows with no email
            if not clean_row.get("email"):
                continue

            # Skip rows with no name — use email as fallback
            if not clean_row.get("name"):
                clean_row["name"] = clean_row["email"].split("@")[0]

            contacts.append(clean_row)

    return contacts


def load_already_sent(log_file):
    """
    Reads the log file and returns a set of emails already sent to.
    Used to skip contacts if resuming an interrupted send.
    """
    if not os.path.exists(log_file):
        return set()

    sent = set()
    with open(log_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row.get("status") == "sent":
                sent.add(row["email"].lower())
    return sent


def log_result(log_file, name, email, status, reason=""):
    """Appends one result line to the log CSV."""
    file_exists = os.path.exists(log_file)
    with open(log_file, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["datetime", "name", "email", "status", "reason"])
        if not file_exists:
            writer.writeheader()
        writer.writerow({
            "datetime": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "name":     name,
            "email":    email,
            "status":   status,
            "reason":   reason
        })


def build_email(contact, subject_template, body_template, sender_name):
    """
    Fills in the email template with this contact's data.

    contact: dict like {'name': 'Ahmed', 'email': '...', 'company': '...'}
    Returns: (subject string, body string)

    Uses Python's str.format_map() which fills {placeholders}
    with values from the contact dict.
    """
    # Add sender_name to the contact dict so it can be used in template
    data = {**contact, "sender_name": sender_name}

    try:
        # format_map fills {name}, {email}, {company} etc from the dict
        subject = subject_template.format_map(data)
        body    = body_template.format_map(data)
    except KeyError as e:
        # Template has a {placeholder} that doesn't exist in the CSV
        print(f"  WARNING: Template uses {e} but CSV has no column with that name.")
        print(f"           Leaving placeholder as-is for {contact['email']}")
        subject = subject_template
        body    = body_template

    return subject, body


def send_single_email(smtp_server, sender_email, sender_name,
                      receiver_email, subject, body):
    """
    Sends one email using an already-open SMTP connection.
    Returns True if successful, False if failed.
    """
    try:
        msg = MIMEMultipart("alternative")
        msg["From"]    = f"{sender_name} <{sender_email}>"
        msg["To"]      = receiver_email
        msg["Subject"] = subject

        # Attach plain text body
        msg.attach(MIMEText(body, "plain"))

        # Also create a simple HTML version with line breaks
        html_body = body.replace("\n", "<br>")
        html = f"""
<html>
<body style="font-family: Arial, sans-serif; font-size: 15px;
             line-height: 1.7; color: #333; max-width: 600px;
             margin: 0 auto; padding: 20px;">
  {html_body}
</body>
</html>""".strip()
        msg.attach(MIMEText(html, "html"))

        smtp_server.sendmail(sender_email, receiver_email, msg.as_string())
        return True

    except smtplib.SMTPRecipientsRefused:
        return False, "Invalid email address"
    except Exception as e:
        return False, str(e)


def send_bulk_emails(contacts_csv, sender_name, sender_email, sender_password,
                     subject_template, body_template, send_test,
                     delay, save_log, log_file, skip_already_sent):
    """
    Main function — loads contacts, connects to Gmail,
    sends personalized emails one by one.
    """

    # ── Load contacts ──
    print(f"\n{'=' * 55}")
    print(f"  Bulk Personalized Email Sender")
    print(f"  From   : {sender_name} <{sender_email}>")
    print(f"{'=' * 55}\n")

    contacts = load_contacts(contacts_csv)

    if not contacts:
        print("  No contacts loaded. Check your CSV file.")
        return

    print(f"  Contacts loaded : {len(contacts)}")

    # ── Load already sent (for resume) ──
    already_sent = set()
    if skip_already_sent and save_log:
        already_sent = load_already_sent(log_file)
        if already_sent:
            print(f"  Already sent    : {len(already_sent)} (will be skipped)")

    # Filter out already sent
    to_send = [c for c in contacts if c["email"].lower() not in already_sent]
    print(f"  Will send to    : {len(to_send)} contacts\n")

    if not to_send:
        print("  Nothing to send — all contacts already received this email.")
        return

    # ── Connect to Gmail ──
    print(f"  Connecting to Gmail...")
    try:
        # Open one SMTP connection and reuse it for all emails
        # Much faster than opening a new connection for each email
        smtp = smtplib.SMTP_SSL("smtp.gmail.com", 465)
        smtp.login(sender_email, sender_password)
        print(f"  Connected ✓\n")
    except smtplib.SMTPAuthenticationError:
        print("  ERROR: Gmail login failed.")
        print("  Make sure you're using an App Password, not your Gmail password.")
        print("  See setup instructions at the top of this script.")
        return
    except Exception as e:
        print(f"  ERROR: Could not connect to Gmail — {e}")
        return

    # ── Send test email first ──
    if send_test:
        print(f"{'─' * 55}")
        print(f"  SENDING TEST EMAIL to {sender_email}...")

        # Use a fake contact with your own email to preview
        test_contact = {**to_send[0], "email": sender_email}
        test_subject, test_body = build_email(test_contact, subject_template,
                                              body_template, sender_name)

        result = send_single_email(smtp, sender_email, sender_name,
                                   sender_email, test_subject, test_body)

        if result is True:
            print(f"  Test email sent! Check your inbox: {sender_email}")
            print(f"\n  Does the email look correct?")
            confirm = input("  Type 'yes' to send to all contacts, anything else to cancel: ")

            if confirm.strip().lower() != "yes":
                print("\n  Cancelled. No emails sent.")
                smtp.quit()
                return
        else:
            print(f"  Test email failed: {result[1]}")
            smtp.quit()
            return

    # ── Send to all contacts ──
    print(f"\n{'─' * 55}")
    print(f"  Sending emails...\n")

    sent_count   = 0
    failed_count = 0
    skipped      = 0

    for index, contact in enumerate(to_send):
        name  = contact["name"]
        email = contact["email"]

        # Basic email validation
        if "@" not in email or "." not in email.split("@")[-1]:
            print(f"  [{index+1}/{len(to_send)}] SKIP (invalid email)  {email}")
            if save_log:
                log_result(log_file, name, email, "skipped", "invalid email")
            skipped += 1
            continue

        # Build personalized subject and body
        subject, body = build_email(contact, subject_template,
                                    body_template, sender_name)

        # Send it
        result = send_single_email(smtp, sender_email, sender_name,
                                   email, subject, body)

        if result is True:
            print(f"  [{index+1}/{len(to_send)}] ✓ Sent → {name} <{email}>")
            if save_log:
                log_result(log_file, name, email, "sent")
            sent_count += 1
        else:
            reason = result[1] if isinstance(result, tuple) else "unknown error"
            print(f"  [{index+1}/{len(to_send)}] ✗ Failed → {email}  ({reason})")
            if save_log:
                log_result(log_file, name, email, "failed", reason)
            failed_count += 1

        # Delay between sends — avoids Gmail rate limiting
        if delay > 0 and index < len(to_send) - 1:
            time.sleep(delay)

    # ── Close connection ──
    smtp.quit()

    # ── Summary ──
    print(f"\n{'─' * 55}")
    print(f"  Done!")
    print(f"  Sent    : {sent_count}")
    print(f"  Failed  : {failed_count}")
    print(f"  Skipped : {skipped}")
    if save_log:
        print(f"  Log     : {log_file}")
    print(f"{'─' * 55}\n")


# ─────────────────────────────────────────────
#   ENTRY POINT
# ─────────────────────────────────────────────

if __name__ == "__main__":
    send_bulk_emails(
        contacts_csv      = CONTACTS_CSV,
        sender_name       = SENDER_NAME,
        sender_email      = SENDER_EMAIL,
        sender_password   = SENDER_PASSWORD,
        subject_template  = EMAIL_SUBJECT,
        body_template     = EMAIL_BODY,
        send_test         = SEND_TEST_FIRST,
        delay             = DELAY_SECONDS,
        save_log          = SAVE_LOG,
        log_file          = LOG_FILE,
        skip_already_sent = SKIP_ALREADY_SENT
    )