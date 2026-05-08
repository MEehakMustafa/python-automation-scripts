"""
=============================================================
  SCRIPT 07 — Product Price Tracker + Email Alert
  Part of: 10 Python Automation Scripts Pack
=============================================================

  WHAT IT DOES:
    Checks the price of any product on any website and logs it.
    When price drops below your target — emails you automatically.

    Supports all currencies:
      $ USD   £ GBP   € EUR   ¥ JPY
      ₹ INR   Rs. PKR   and more

  HOW TO RUN:
    1. pip install requests beautifulsoup4   (already done)
    2. Set PRODUCT_URL and TARGET_PRICE
    3. Set Gmail + App Password (see setup below)
    4. Run:  python script_07_price_tracker.py

  GMAIL APP PASSWORD SETUP (2 minutes):
    1. Go to myaccount.google.com
    2. Click Security
    3. Enable 2-Step Verification
    4. Search "App Passwords"
    5. Select Mail + Windows Computer → Generate
    6. Copy the 16-character password → paste below

  SCHEDULE DAILY (Windows Task Scheduler):
    1. Task Scheduler → Create Basic Task
    2. Trigger: Daily
    3. Action: Start a program
       Program:   C:\\Python314\\python.exe
       Arguments: C:\\Scripts\\script_07_price_tracker.py
    4. Done — runs every day automatically

  REQUIREMENTS:
    pip install requests beautifulsoup4

=============================================================
"""

import os
import csv
import re
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import requests
from datetime import datetime
from bs4 import BeautifulSoup


# ─────────────────────────────────────────────
#   SETTINGS — only edit this section
# ─────────────────────────────────────────────

# ── PRODUCT ──
PRODUCT_URL  = "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html"
PRODUCT_NAME = "Test Book"

# Your target price — script alerts when price drops BELOW this
# Use whatever currency the site shows — script handles it automatically
TARGET_PRICE = 60.00

# ── CURRENCY DISPLAY ──
# Symbol shown in terminal and email — just for display, doesn't affect logic
# Examples: "$", "Rs.", "£", "€", "₹"
CURRENCY_SYMBOL = "$"

# ── LOGGING ──
LOG_FILE            = "price_log.csv"
SHOW_LAST_N_ENTRIES = 5

# ── EMAIL ALERT ──
ENABLE_EMAIL = True

SENDER_EMAIL        = "youremail@gmail.com"
SENDER_APP_PASSWORD = "xxxx xxxx xxxx xxxx"  # App Password — NOT your Gmail password
RECEIVER_EMAIL      = "youremail@gmail.com"

# True  = only email when price drops below target (recommended)
# False = email every time the script runs
EMAIL_ONLY_ON_ALERT = True

# ── ADVANCED ──
# Leave empty "" for auto-detection
# Or paste a CSS selector if auto-detection fails
# How to find it: right-click price on page → Inspect → right-click element → Copy selector
CUSTOM_PRICE_SELECTOR = ""


# ─────────────────────────────────────────────
#   CURRENCY PATTERNS
#   Matches all common currency formats worldwide
# ─────────────────────────────────────────────

# This pattern matches:
#   Rs. 34,000.00  →  Pakistani/Indian Rupees with text symbol
#   $1,299.99      →  US Dollar
#   £51.77         →  British Pound
#   €25.00         →  Euro
#   ₹999           →  Indian Rupee symbol
#   ¥1200          →  Japanese Yen
CURRENCY_PATTERN = r"(?:Rs\.?\s*|R\s*|[\$£€¥₹₩₺₴₦﷼])\s*[\d,]+(?:\.\d+)?"


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}


# ─────────────────────────────────────────────
#   PRICE EXTRACTION
# ─────────────────────────────────────────────

def fetch_page(url):
    """Downloads and parses a webpage. Returns BeautifulSoup or None."""
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()
        return BeautifulSoup(response.text, "html.parser")
    except requests.exceptions.ConnectionError:
        print("  ERROR: No internet connection.")
    except requests.exceptions.Timeout:
        print("  ERROR: Request timed out.")
    except requests.exceptions.HTTPError as e:
        print(f"  ERROR: HTTP {e}")
    except Exception as e:
        print(f"  ERROR: {e}")
    return None


def clean_price_text(price_text):
    """
    Converts any price string to a float.
    Handles commas, currency symbols, spaces, Rs. prefix — everything.

    Examples:
      'Rs. 34,000.00' → 34000.0
      '$1,299.99'     → 1299.99
      '£51.77'        → 51.77
      '1.299,00'      → 1299.0  (European format)
    """
    if not price_text:
        return None

    # Remove currency symbols and text prefixes
    # This handles Rs., R, $, £, €, ₹ and all others
    cleaned = re.sub(r"[^\d.,]", "", price_text)

    if not cleaned:
        return None

    # Handle European format: 1.299,00 → 1299.00
    # If last separator is comma and there are exactly 2 digits after it
    if re.search(r",\d{2}$", cleaned) and "." in cleaned:
        cleaned = cleaned.replace(".", "").replace(",", ".")
    else:
        # Standard format: just remove commas
        # 34,000.00 → 34000.00
        cleaned = cleaned.replace(",", "")

    try:
        return float(cleaned)
    except ValueError:
        return None


def extract_price(soup, custom_selector=""):
    """
    Finds the price on a page using multiple strategies.
    Returns a float or None.
    """
    price_text = None

    # Strategy 1 — Use custom selector if provided
    if custom_selector:
        el = soup.select_one(custom_selector)
        if el:
            price_text = el.get_text(strip=True)
            print(f"  Found via custom selector: '{price_text}'")

    # Strategy 2 — Try common price CSS selectors
    if not price_text:
        common_selectors = [
            ".price_color",                   # books.toscrape.com
            ".a-price .a-offscreen",          # Amazon
            ".price",                         # generic
            ".product-price",                 # generic
            ".offer-price",                   # generic
            ".sale-price",                    # generic
            ".woocommerce-Price-amount",       # WooCommerce
            "[itemprop='price']",             # schema.org
            ".price-box .price",              # Magento stores
            ".product__price",                # Shopify
            ".ProductPrice",                  # Shopify alt
        ]
        for sel in common_selectors:
            el = soup.select_one(sel)
            if el:
                price_text = el.get_text(strip=True)
                # verify it actually looks like a price
                if re.search(r"[\d,]+\.?\d*", price_text):
                    print(f"  Found via '{sel}': '{price_text}'")
                    break
                else:
                    price_text = None

    # Strategy 3 — Scan all text for currency patterns
    if not price_text:
        all_text = soup.get_text()
        matches = re.findall(CURRENCY_PATTERN, all_text)
        if matches:
            price_text = matches[0]
            print(f"  Found via text scan: '{price_text}'")

    if not price_text:
        return None

    # Clean and convert to float
    price = clean_price_text(price_text)

    if price is None:
        print(f"  ERROR: Could not parse '{price_text}' as a number.")

    return price


# ─────────────────────────────────────────────
#   LOGGING
# ─────────────────────────────────────────────

def load_log(log_file):
    if not os.path.exists(log_file):
        return []
    with open(log_file, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def save_to_log(log_file, product_name, url, price, currency):
    file_exists = os.path.exists(log_file)
    with open(log_file, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["datetime", "product", "price", "currency", "url"])
        if not file_exists:
            writer.writeheader()
        writer.writerow({
            "datetime": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "product":  product_name,
            "price":    price,
            "currency": currency,
            "url":      url
        })


def show_price_history(entries, n, currency):
    if not entries:
        print("  No previous entries yet.")
        return
    print(f"  Last {min(n, len(entries))} checks:\n")
    for e in entries[-n:]:
        sym = e.get("currency", currency)
        print(f"    {e['datetime']}  →  {sym}{e['price']}")


# ─────────────────────────────────────────────
#   EMAIL
# ─────────────────────────────────────────────

def send_email_alert(sender, password, receiver, product_name,
                     current_price, target_price, product_url,
                     is_alert, currency):
    """Sends a formatted HTML email via Gmail SMTP."""
    try:
        msg = MIMEMultipart("alternative")
        msg["From"]    = sender
        msg["To"]      = receiver
        msg["Subject"] = (
            f"🚨 Price Alert: {product_name} is now {currency}{current_price:,.2f}!"
            if is_alert else
            f"📊 Price Check: {product_name} — {currency}{current_price:,.2f}"
        )

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        header_color = "#e53935" if is_alert else "#1e88e5"
        header_title = "🚨 Price Drop Alert!" if is_alert else "📊 Daily Price Check"

        if is_alert:
            row3_label = "You Save"
            row3_value = f"{currency}{target_price - current_price:,.2f}"
            row3_color = "#2e7d32"
            button_html = f"""
            <div style="text-align:center; margin-top:24px;">
              <a href="{product_url}"
                 style="background:{header_color}; color:white; padding:14px 32px;
                        border-radius:6px; text-decoration:none; font-weight:bold;
                        font-size:16px; display:inline-block;">
                Buy Now →
              </a>
            </div>"""
        else:
            row3_label  = "Still needs to drop"
            row3_value  = f"{currency}{current_price - target_price:,.2f}"
            row3_color  = "#e65100"
            button_html = ""

        # Plain text fallback
        text = (
            f"{'PRICE DROP ALERT!' if is_alert else 'Price Check Update'}\n\n"
            f"Product : {product_name}\n"
            f"Current : {currency}{current_price:,.2f}\n"
            f"Target  : {currency}{target_price:,.2f}\n"
            f"{'You save: ' + currency + str(round(target_price-current_price,2)) if is_alert else 'Gap: ' + currency + str(round(current_price-target_price,2)) + ' above target'}\n\n"
            f"URL: {product_url}\n"
            f"Checked: {now}"
        )

        # HTML email
        html = f"""
<html>
<body style="font-family:Arial,sans-serif;max-width:520px;margin:0 auto;padding:20px;color:#333;">
  <div style="background:{header_color};color:white;padding:24px;
              border-radius:10px 10px 0 0;text-align:center;">
    <h1 style="margin:0;font-size:26px;">{header_title}</h1>
  </div>
  <div style="background:#fafafa;padding:24px;border:1px solid #eee;
              border-top:none;border-radius:0 0 10px 10px;">
    <h2 style="margin-top:0;font-size:20px;">{product_name}</h2>
    <table style="width:100%;border-collapse:collapse;font-size:15px;">
      <tr style="background:#fff;">
        <td style="padding:12px;color:#666;border-bottom:1px solid #eee;">Current Price</td>
        <td style="padding:12px;font-size:22px;font-weight:bold;
                   color:{header_color};border-bottom:1px solid #eee;">
          {currency}{current_price:,.2f}
        </td>
      </tr>
      <tr>
        <td style="padding:12px;color:#666;border-bottom:1px solid #eee;">Your Target</td>
        <td style="padding:12px;font-weight:bold;border-bottom:1px solid #eee;">
          {currency}{target_price:,.2f}
        </td>
      </tr>
      <tr style="background:#fff;">
        <td style="padding:12px;color:#666;">{row3_label}</td>
        <td style="padding:12px;font-weight:bold;color:{row3_color};">{row3_value}</td>
      </tr>
    </table>
    {button_html}
    <p style="color:#aaa;font-size:12px;margin-top:24px;text-align:center;">
      Checked at {now} · Price Tracker Script
    </p>
  </div>
</body>
</html>""".strip()

        msg.attach(MIMEText(text, "plain"))
        msg.attach(MIMEText(html, "html"))

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender, password)
            server.sendmail(sender, receiver, msg.as_string())

        print(f"  ✓ Email sent → {receiver}")
        return True

    except smtplib.SMTPAuthenticationError:
        print("  ✗ Email failed: Wrong email or App Password.")
        print("    See Gmail setup instructions at top of script.")
        return False
    except Exception as e:
        print(f"  ✗ Email error: {e}")
        return False


# ─────────────────────────────────────────────
#   MAIN
# ─────────────────────────────────────────────

def track_price(url, product_name, target_price, currency, log_file,
                show_last, custom_selector, enable_email,
                sender, password, receiver, email_only_on_alert):

    print(f"\n{'=' * 55}")
    print(f"  Product Price Tracker + Email Alert")
    print(f"  Product  : {product_name}")
    print(f"  URL      : {url[:50]}...")
    print(f"  Target   : {currency}{target_price:,.2f}")
    print(f"  Email    : {'ON' if enable_email else 'OFF'}")
    print(f"{'=' * 55}\n")

    # Fetch page
    print("  Fetching page...")
    soup = fetch_page(url)
    if not soup:
        print("  Could not load page. Check URL and internet connection.")
        return

    # Extract price
    print("  Extracting price...")
    current_price = extract_price(soup, custom_selector)

    if current_price is None:
        print("\n  Could not find the price on this page.")
        print("  Try setting CUSTOM_PRICE_SELECTOR:")
        print("    1. Open the product page in Chrome")
        print("    2. Right-click the price → Inspect")
        print("    3. Right-click the highlighted HTML → Copy → Copy selector")
        print("    4. Paste it into CUSTOM_PRICE_SELECTOR above")
        return

    print(f"\n  Current price  : {currency}{current_price:,.2f}")

    # Log it
    save_to_log(log_file, product_name, url, current_price, currency)
    print(f"  Logged to      : {log_file}")

    # Show history
    entries = load_log(log_file)
    print(f"\n{'─' * 55}")
    show_price_history(entries, show_last, currency)

    # Check alert
    is_alert = current_price <= target_price
    print(f"{'─' * 55}")

    if is_alert:
        print(f"\n  🚨 PRICE ALERT!")
        print(f"     Current : {currency}{current_price:,.2f}")
        print(f"     Target  : {currency}{target_price:,.2f}")
        print(f"     You save: {currency}{target_price - current_price:,.2f}")
        print(f"     Buy now : {url}\n")
    else:
        gap = current_price - target_price
        print(f"\n  {currency}{gap:,.2f} above target. No alert yet.\n")

    # Send email
    if enable_email:
        if is_alert or not email_only_on_alert:
            print(f"  Sending email to {receiver}...")
            send_email_alert(sender, password, receiver, product_name,
                             current_price, target_price, url, is_alert, currency)
        else:
            print("  No email — price has not hit target yet.")
    else:
        print("  Email OFF. Set ENABLE_EMAIL = True to activate.")

    print(f"\n{'─' * 55}")
    print(f"  Tip: Add to Windows Task Scheduler to run daily automatically.")
    print(f"  Log : {log_file}")
    print(f"{'─' * 55}\n")


# ─────────────────────────────────────────────
#   ENTRY POINT
# ─────────────────────────────────────────────

if __name__ == "__main__":
    track_price(
        url                 = PRODUCT_URL,
        product_name        = PRODUCT_NAME,
        target_price        = TARGET_PRICE,
        currency            = CURRENCY_SYMBOL,
        log_file            = LOG_FILE,
        show_last           = SHOW_LAST_N_ENTRIES,
        custom_selector     = CUSTOM_PRICE_SELECTOR,
        enable_email        = ENABLE_EMAIL,
        sender              = SENDER_EMAIL,
        password            = SENDER_APP_PASSWORD,
        receiver            = RECEIVER_EMAIL,
        email_only_on_alert = EMAIL_ONLY_ON_ALERT
    )