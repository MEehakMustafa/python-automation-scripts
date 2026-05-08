"""
=============================================================
  SCRIPT 08 — Bulk Image Downloader
  Part of: 10 Python Automation Scripts Pack
=============================================================

  WHAT IT DOES:
    Reads a text file containing image URLs (one per line)
    and downloads all of them into a folder automatically.
    Images are renamed and numbered cleanly.

    e.g. urls.txt with 50 image links
         → Downloads/images/image_001.jpg
            Downloads/images/image_002.png
            Downloads/images/image_003.jpg
            ... and so on

  HOW TO RUN:
    1. pip install requests   (already done)
    2. Create a .txt file with one image URL per line
    3. Set URLS_FILE to that text file
    4. Set OUTPUT_FOLDER to where you want images saved
    5. Run:  python script_08_image_downloader.py

  REQUIREMENTS:
    pip install requests

=============================================================
"""

import os
import time
import requests
from urllib.parse import urlparse    # built-in — parses URLs into parts


# ─────────────────────────────────────────────
#   SETTINGS — only edit this section
# ─────────────────────────────────────────────

# Path to your text file containing image URLs
# One URL per line — blank lines and # comments are ignored
URLS_FILE = r"C:\Users\Administrator\Documents\urls.txt"

# Folder where downloaded images will be saved
OUTPUT_FOLDER = r"C:\Users\Administrator\Downloads\downloaded_images"

# Prefix for saved filenames
# image_001.jpg, image_002.jpg ...
FILE_PREFIX = "image_"

# How many digits to pad numbers with
# 3 → 001, 002 ... 999
# 4 → 0001, 0002 ... 9999
PADDING = 3

# Skip downloading if the file already exists?
# True  = don't re-download (good for resuming interrupted downloads)
# False = always overwrite
SKIP_EXISTING = True

# Delay between downloads in seconds
# Avoids hammering servers and getting blocked
DELAY_SECONDS = 0.5

# Max file size to download in MB — skips anything larger
# Set to 0 to disable the limit
MAX_SIZE_MB = 50

# Only download these image types — leave empty [] for all
ALLOWED_EXTENSIONS = [".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".svg"]


# ─────────────────────────────────────────────
#   CORE LOGIC
# ─────────────────────────────────────────────

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}


def load_urls(urls_file):
    """
    Reads the text file and returns a clean list of URLs.
    Skips blank lines and lines starting with #
    """
    if not os.path.exists(urls_file):
        print(f"ERROR: URLs file not found → {urls_file}")
        return []

    urls = []
    with open(urls_file, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()         # remove spaces and newlines
            if not line:                # skip blank lines
                continue
            if line.startswith("#"):    # skip comment lines
                continue
            urls.append(line)

    return urls


def get_extension(url):
    """
    Extracts the file extension from a URL.
    e.g. "https://example.com/photo.jpg?size=large" → ".jpg"
    """
    # urlparse breaks URL into parts: scheme, netloc, path, params...
    parsed = urlparse(url)

    # os.path.splitext on the path part gives us the extension
    _, ext = os.path.splitext(parsed.path)

    # Lowercase it so .JPG and .jpg are treated the same
    return ext.lower()


def is_allowed(extension):
    """
    Checks if the file extension is in our allowed list.
    If ALLOWED_EXTENSIONS is empty, all types are allowed.
    """
    if not ALLOWED_EXTENSIONS:
        return True
    return extension in ALLOWED_EXTENSIONS


def download_image(url, save_path, max_size_mb):
    """
    Downloads a single image from a URL and saves it.

    url:        the image URL
    save_path:  where to save it on disk
    max_size_mb: skip if file is larger than this

    Returns: "success", "skipped", or "failed"
    """
    try:
        # stream=True means download in chunks, not all at once
        # This lets us check file size before downloading everything
        response = requests.get(url, headers=HEADERS, timeout=15, stream=True)
        response.raise_for_status()

        # Check file size from Content-Length header if available
        if max_size_mb > 0:
            content_length = response.headers.get("Content-Length")
            if content_length:
                size_mb = int(content_length) / (1024 * 1024)  # bytes → MB
                if size_mb > max_size_mb:
                    return "skipped", f"too large ({size_mb:.1f}MB > {max_size_mb}MB limit)"

        # Write file in chunks of 8KB
        # This is memory-efficient for large files
        with open(save_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:               # filter out keep-alive empty chunks
                    f.write(chunk)

        # Verify the file actually has content
        if os.path.getsize(save_path) == 0:
            os.remove(save_path)        # delete the empty file
            return "failed", "downloaded file was empty"

        return "success", None

    except requests.exceptions.ConnectionError:
        return "failed", "connection error"
    except requests.exceptions.Timeout:
        return "failed", "request timed out"
    except requests.exceptions.HTTPError as e:
        return "failed", f"HTTP {e.response.status_code}"
    except Exception as e:
        return "failed", str(e)


def bulk_download(urls_file, output_folder, prefix, padding,
                  skip_existing, delay, max_size_mb):
    """
    Main function — loads URLs, downloads each image, reports results.
    """

    # Load URLs from file
    urls = load_urls(urls_file)

    if not urls:
        print("No URLs to download. Check your urls.txt file.")
        return

    print(f"\n{'=' * 55}")
    print(f"  Bulk Image Downloader")
    print(f"  URLs loaded   : {len(urls)}")
    print(f"  Save folder   : {output_folder}")
    print(f"{'=' * 55}\n")

    # Create output folder
    os.makedirs(output_folder, exist_ok=True)

    # Counters
    success = 0
    skipped = 0
    failed  = 0
    skipped_existing = 0

    for index, url in enumerate(urls):

        # Build the filename: image_001.jpg
        ext = get_extension(url)

        # If no extension found or not allowed, skip
        if not ext:
            print(f"  [{index+1}/{len(urls)}] SKIP (no extension)  {url[:60]}")
            skipped += 1
            continue

        if not is_allowed(ext):
            print(f"  [{index+1}/{len(urls)}] SKIP (not allowed type: {ext})  {url[:50]}")
            skipped += 1
            continue

        # Build numbered filename
        number = str(index + 1).zfill(padding)
        filename = f"{prefix}{number}{ext}"
        save_path = os.path.join(output_folder, filename)

        # Skip if already downloaded
        if skip_existing and os.path.exists(save_path):
            print(f"  [{index+1}/{len(urls)}] EXISTS  {filename}")
            skipped_existing += 1
            continue

        # Download it
        print(f"  [{index+1}/{len(urls)}] Downloading  {filename}  ← {url[:45]}...")

        status, reason = download_image(url, save_path, max_size_mb)

        if status == "success":
            size_kb = os.path.getsize(save_path) / 1024
            print(f"             ✓ Saved ({size_kb:.1f} KB)")
            success += 1
        elif status == "skipped":
            print(f"             ⚠ Skipped — {reason}")
            skipped += 1
        else:
            print(f"             ✗ Failed — {reason}")
            failed += 1

        # Polite delay between requests
        if delay > 0 and index < len(urls) - 1:
            time.sleep(delay)

    # Summary
    print(f"\n{'─' * 55}")
    print(f"  Done!")
    print(f"  Downloaded  : {success}")
    print(f"  Already had : {skipped_existing}")
    print(f"  Skipped     : {skipped}")
    print(f"  Failed      : {failed}")
    print(f"  Saved to    : {output_folder}")
    print(f"{'─' * 55}\n")


# ─────────────────────────────────────────────
#   ENTRY POINT
# ─────────────────────────────────────────────

if __name__ == "__main__":
    bulk_download(
        urls_file     = URLS_FILE,
        output_folder = OUTPUT_FOLDER,
        prefix        = FILE_PREFIX,
        padding       = PADDING,
        skip_existing = SKIP_EXISTING,
        delay         = DELAY_SECONDS,
        max_size_mb   = MAX_SIZE_MB
    )