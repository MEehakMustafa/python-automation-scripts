# 🤖 Python Automation Scripts Pack
### 10 ready-to-use Python scripts that automate boring tasks

**Requirements:** Python 3.8+ · See each script for pip installs  
**Works on:** Windows · Mac · Linux  
**Support:** Read the README for each script before running

---

---

## 📁 Script 01 — Smart File Organizer

**What it does:**  
Scans any folder and automatically moves every file into a subfolder based on its type.

```
Downloads/ (before)          Downloads/ (after)
  photo.jpg                    Images/   → photo.jpg
  report.pdf        →          Documents/→ report.pdf
  song.mp3                     Music/    → song.mp3
  budget.xlsx                  Spreadsheets/ → budget.xlsx
```

**Requirements:**  
No installs needed — uses only Python built-in libraries.

**How to run:**  
1. Open `script_01_file_organizer.py`
2. Change `FOLDER_TO_ORGANIZE` to your folder path:
```python
# Windows
FOLDER_TO_ORGANIZE = r"C:\Users\YourName\Downloads"

# Mac / Linux
FOLDER_TO_ORGANIZE = "/Users/yourname/Downloads"
```
3. Run in dry run mode first (default) — it only prints what would happen:
```
python script_01_file_organizer.py
```
4. When the preview looks correct, set `DRY_RUN = False` and run again

**Settings you can change:**
| Setting | Default | What it does |
|---|---|---|
| `FOLDER_TO_ORGANIZE` | — | Path to the folder you want to organize |
| `DRY_RUN` | `True` | Preview mode — nothing moves until you set this to `False` |
| `FILE_CATEGORIES` | Built-in list | Add or remove file extensions from any category |

**Example output:**
```
  MOVED → [Images]        photo.jpg
  MOVED → [Documents]     report.pdf
  MOVED → [Music]         song.mp3
  MOVED → [Spreadsheets]  budget.xlsx

  Files processed : 4
  Skipped         : 0
```

---

---

## ✏️ Script 02 — Bulk File Renamer

**What it does:**  
Renames hundreds of files at once using simple rules — add prefixes, remove spaces, add numbers, change case. All rules stack together.

```
Before                        After (example settings)
My Photo.JPG          →       vacation_my_photo_001.jpg
hello world.txt       →       vacation_hello_world_002.txt
Resume Final.PDF      →       vacation_resume_final_003.pdf
```

**Requirements:**  
No installs needed — uses only Python built-in libraries.

**How to run:**  
1. Open `script_02_bulk_renamer.py`
2. Set `FOLDER_PATH` to your folder
3. Turn on/off the rules you want in the SETTINGS section
4. Run with `DRY_RUN = True` first to preview:
```
python script_02_bulk_renamer.py
```
5. Set `DRY_RUN = False` to actually rename

**Settings you can change:**
| Setting | Default | What it does |
|---|---|---|
| `FOLDER_PATH` | — | Folder containing files to rename |
| `TARGET_EXTENSIONS` | `[".jpg", ".png"...]` | Only rename these file types. Leave `[]` for all |
| `ADD_PREFIX` | `False` | Add text before every filename |
| `PREFIX` | `"vacation_"` | The prefix text to add |
| `ADD_SUFFIX` | `False` | Add text after every filename (before extension) |
| `FIND_AND_REPLACE` | `True` | Replace spaces with underscores |
| `ADD_NUMBERING` | `False` | Add sequential numbers: `001`, `002`... |
| `LOWERCASE` | `True` | Convert all filenames to lowercase |
| `DRY_RUN` | `True` | Preview only — nothing renamed until `False` |

---

---

## 📋 Script 03 — PDF Merger & Splitter

**What it does:**  
Three tools in one script — merge multiple PDFs into one, split one PDF into individual pages, or extract specific pages into a new file.

```
MERGE:   chapter1.pdf + chapter2.pdf + chapter3.pdf → full_book.pdf
SPLIT:   report.pdf (10 pages) → page_001.pdf ... page_010.pdf
EXTRACT: report.pdf → extract pages 1,3,5 → extracted.pdf
```

**Requirements:**
```
pip install pypdf
```

**How to run:**  
1. Install: `pip install pypdf`
2. Open `script_03_pdf_tool.py`
3. Set `MODE` to `"merge"`, `"split"`, or `"extract"`
4. Fill in the paths for your chosen mode
5. Run:
```
python script_03_pdf_tool.py
```

**Settings you can change:**
| Setting | Default | What it does |
|---|---|---|
| `MODE` | `"merge"` | Which tool to use: `"merge"` / `"split"` / `"extract"` |
| `MERGE_INPUT_FOLDER` | — | Folder with PDFs to merge |
| `MERGE_OUTPUT_FILE` | — | Where to save merged PDF |
| `MERGE_FILE_ORDER` | `[]` | Custom order for merging. Leave `[]` for alphabetical |
| `SPLIT_INPUT_FILE` | — | PDF to split into pages |
| `SPLIT_OUTPUT_FOLDER` | — | Where to save the split pages |
| `EXTRACT_INPUT_FILE` | — | PDF to extract pages from |
| `EXTRACT_OUTPUT_FILE` | — | Where to save extracted pages |
| `EXTRACT_PAGES` | `[1, 3, 5]` | Which page numbers to extract (starts at 1) |

---

---

## 🔍 Script 04 — PDF Text Extractor

**What it does:**  
Pulls all the text out of any PDF and saves it as a clean `.txt` file you can read, search, or edit.

```
report.pdf (50 pages)  →  report.txt (all text, page by page)
```

> **Note:** Works on PDFs with real selectable text. Scanned PDFs (photos of documents) need OCR software — this script cannot read those.

**Requirements:**
```
pip install pypdf
```

**How to run:**  
1. Install: `pip install pypdf` (already done if you ran Script 03)
2. Open `script_04_pdf_extractor.py`
3. Set `INPUT_PDF` to your PDF file
4. Run:
```
python script_04_pdf_extractor.py
```
The `.txt` file saves automatically next to your PDF.

**Settings you can change:**
| Setting | Default | What it does |
|---|---|---|
| `INPUT_PDF` | — | Path to the PDF you want to extract |
| `OUTPUT_TXT` | `""` | Where to save the text. Leave `""` to auto-save next to the PDF |
| `ADD_PAGE_SEPARATORS` | `True` | Add a divider line between each page in the output |
| `EXTRACT_ONLY_PAGES` | `[]` | Extract specific pages only. Leave `[]` for all pages |
| `CLEAN_WHITESPACE` | `True` | Remove extra blank lines from output |

---

---

## 🧹 Script 05 — CSV Data Cleaner

**What it does:**  
Takes a messy CSV file and fixes it automatically — removes duplicates, trims spaces, cleans column names, flags empty cells. Saves a clean copy without touching the original.

```
messy_data.csv  →  messy_data_cleaned.csv
```

**Requirements:**
```
pip install pandas chardet
```

**How to run:**  
1. Install: `pip install pandas chardet`
2. Open `script_05_csv_cleaner.py`
3. Set `INPUT_CSV` to your `.csv` file (not `.xlsx` — use Script 06 for Excel files)
4. Run:
```
python script_05_csv_cleaner.py
```

**Settings you can change:**
| Setting | Default | What it does |
|---|---|---|
| `INPUT_CSV` | — | Path to your messy CSV file |
| `OUTPUT_CSV` | `""` | Where to save cleaned file. Leave `""` to auto-save |
| `REMOVE_DUPLICATES` | `True` | Remove identical rows |
| `TRIM_WHITESPACE` | `True` | Strip spaces from text cells |
| `CLEAN_COLUMN_NAMES` | `True` | Lowercase + underscores in headers |
| `REMOVE_EMPTY_ROWS` | `True` | Delete rows where every column is empty |
| `REMOVE_EMPTY_COLUMNS` | `True` | Delete columns where every row is empty |
| `EMPTY_CELL_ACTION` | `"flag"` | What to do with empty cells: `"flag"` / `"fill"` / `"leave"` |
| `FILL_VALUE` | `"N/A"` | Value to fill empty cells with (only if `EMPTY_CELL_ACTION = "fill"`) |
| `CAPITALIZE_COLUMNS` | `[]` | Column names to title-case. e.g. `["name", "city"]` |

---

---

## 📊 Script 06 — Excel Sheet Merger

**What it does:**  
Two tools in one — combine multiple Excel files into one, or merge all sheets inside one Excel file into a single sheet.

```
MODE files:  january.xlsx + february.xlsx + march.xlsx → combined.xlsx
MODE sheets: sales.xlsx (Sheet1, Sheet2, Sheet3) → sales_merged.xlsx
```

**Requirements:**
```
pip install pandas openpyxl
```

**How to run:**  
1. Install: `pip install pandas openpyxl` (already done if you ran Script 05)
2. Open `script_06_excel_merger.py`
3. Set `MODE` to `"files"` or `"sheets"`
4. Fill in the paths for your chosen mode
5. Run:
```
python script_06_excel_merger.py
```

**Settings you can change:**
| Setting | Default | What it does |
|---|---|---|
| `MODE` | `"files"` | `"files"` to merge multiple Excel files / `"sheets"` to merge sheets in one file |
| `FILES_INPUT_FOLDER` | — | Folder containing Excel files to merge |
| `FILES_OUTPUT` | — | Path to save the combined Excel file |
| `ADD_SOURCE_COLUMN` | `True` | Add a column showing which file each row came from |
| `SHEETS_INPUT_FILE` | — | Excel file whose sheets you want to combine |
| `SHEETS_OUTPUT` | — | Path to save the merged sheet file |
| `ADD_SHEET_COLUMN` | `True` | Add a column showing which sheet each row came from |
| `SKIP_SHEETS` | `[]` | Sheet names to ignore. e.g. `["Cover", "Summary"]` |

---

---

## 💰 Script 07 — Product Price Tracker + Email Alert

**What it does:**  
Checks the price of any product on any website, logs it with a timestamp, and emails you automatically when the price drops below your target. Works with all currencies.

```
Run daily → price logged → price drops → email alert sent to you
```

**Requirements:**
```
pip install requests beautifulsoup4
```

**Gmail App Password setup (required):**
1. Go to myaccount.google.com
2. Click Security → enable 2-Step Verification
3. Search "App Passwords" → Select Mail + Windows Computer → Generate
4. Copy the 16-character password → paste into `SENDER_APP_PASSWORD`

**How to run:**  
1. Install: `pip install requests beautifulsoup4`
2. Open `script_07_price_tracker.py`
3. Set your product URL, target price, Gmail and App Password
4. Run:
```
python script_07_price_tracker.py
```
5. To run daily automatically: add to Windows Task Scheduler (instructions inside script)

**Settings you can change:**
| Setting | Default | What it does |
|---|---|---|
| `PRODUCT_URL` | Test site | URL of the product page to track |
| `PRODUCT_NAME` | `"Test Book"` | Your label for this product in the log |
| `TARGET_PRICE` | `60.00` | Alert when price drops below this |
| `CURRENCY_SYMBOL` | `"$"` | Display symbol — `"$"`, `"Rs."`, `"£"` etc. |
| `ENABLE_EMAIL` | `True` | Turn email alerts on or off |
| `SENDER_EMAIL` | — | Your Gmail address |
| `SENDER_APP_PASSWORD` | — | Gmail App Password (not your normal password) |
| `RECEIVER_EMAIL` | — | Where to send the alert |
| `EMAIL_ONLY_ON_ALERT` | `True` | Only email when price drops. Set `False` to email every run |
| `CUSTOM_PRICE_SELECTOR` | `""` | CSS selector for the price element. Leave `""` for auto-detection |

> **Tip:** Amazon blocks scrapers. Use this script on simpler product pages or local e-commerce sites.

---

---

## 🖼️ Script 08 — Bulk Image Downloader

**What it does:**  
Reads a `.txt` file with image URLs (one per line) and downloads all of them into a folder, renamed and numbered automatically.

```
urls.txt (50 image links)  →  downloaded_images/image_001.jpg
                               downloaded_images/image_002.png
                               ...
```

**Requirements:**
```
pip install requests
```

**How to run:**  
1. Create a `.txt` file with one direct image URL per line:
```
https://example.com/photo1.jpg
https://example.com/photo2.png
# lines starting with # are ignored
https://example.com/photo3.jpg
```
2. Set `URLS_FILE` and `OUTPUT_FOLDER` in the script
3. Run:
```
python script_08_image_downloader.py
```

**Settings you can change:**
| Setting | Default | What it does |
|---|---|---|
| `URLS_FILE` | — | Path to your `.txt` file of image URLs |
| `OUTPUT_FOLDER` | — | Where to save downloaded images |
| `FILE_PREFIX` | `"image_"` | Prefix for saved files: `image_001.jpg` |
| `PADDING` | `3` | Number digits: `3` → `001`, `4` → `0001` |
| `SKIP_EXISTING` | `True` | Skip files already downloaded (good for resuming) |
| `DELAY_SECONDS` | `0.5` | Pause between downloads — be polite to servers |
| `MAX_SIZE_MB` | `50` | Skip files larger than this. Set `0` for no limit |
| `ALLOWED_EXTENSIONS` | `[".jpg", ".png"...]` | Only download these types. Leave `[]` for all |

> **Important:** Use direct image URLs ending in `.jpg`, `.png` etc. Google image URLs and CDN thumbnail URLs will be skipped automatically.

---

---

## 📧 Script 09 — Bulk Personalized Email Sender

**What it does:**  
Reads a CSV of names and emails, fills in a personalized template for each person, and sends them all via Gmail. Includes a test email step so you can preview before sending to everyone.

```
contacts.csv (200 rows)  →  200 personalized emails sent automatically
```

**Requirements:**  
No new installs — uses `smtplib` and `csv` which are built into Python.

**CSV format:**  
Your file must have at least `name` and `email` columns:
```
name,email,company
Ahmed,ahmed@email.com,TechCorp
Sara,sara@email.com,DesignStudio
```
You can add any extra columns and use them in your template as `{column_name}`.

**Gmail App Password setup:**  
Same as Script 07 — see instructions above.

**How to run:**  
1. Create your `contacts.csv`
2. Open `script_09_email_sender.py`
3. Set your Gmail, App Password, and email template
4. Run:
```
python script_09_email_sender.py
```
5. A test email sends to you first — type `yes` to confirm and send to everyone

**Settings you can change:**
| Setting | Default | What it does |
|---|---|---|
| `CONTACTS_CSV` | — | Path to your contacts CSV file |
| `SENDER_NAME` | — | Your name shown in the From field |
| `SENDER_EMAIL` | — | Your Gmail address |
| `SENDER_PASSWORD` | — | Gmail App Password |
| `EMAIL_SUBJECT` | — | Subject line — use `{name}` etc for personalization |
| `EMAIL_BODY` | — | Email body — use `{name}`, `{company}` etc |
| `SEND_TEST_FIRST` | `True` | Send preview email to yourself before bulk send |
| `DELAY_SECONDS` | `1.5` | Pause between sends — prevents Gmail rate limits |
| `SAVE_LOG` | `True` | Save a log of sent/failed emails |
| `SKIP_ALREADY_SENT` | `True` | Skip contacts already in the log — safe to resume |

> **Gmail limits:** Free Gmail allows roughly 500 emails per day. For larger lists use Google Workspace.

---

---

## 📥 Script 10 — Gmail Attachment Downloader

**What it does:**  
Connects to your Gmail, searches for emails matching your filters, and downloads all attachments to a folder automatically. No more opening each email and clicking download one by one.

```
Gmail inbox  →  filter by sender / subject / date  →  all attachments saved to folder
```

**Requirements:**  
No installs needed — `imaplib` and `email` are built into Python.

**Gmail IMAP setup (one time):**
1. Open Gmail in browser
2. Settings (gear icon) → See all settings
3. Click "Forwarding and POP/IMAP" tab
4. Under IMAP Access → Enable IMAP → Save Changes

**Gmail App Password setup:**  
Same as Scripts 07 and 09 — see instructions above.

**How to run:**  
1. Enable IMAP in Gmail (see above)
2. Open `script_10_gmail_downloader.py`
3. Set your Gmail address and App Password
4. Set your search filters (all optional)
5. Run:
```
python script_10_gmail_downloader.py
```

**Settings you can change:**
| Setting | Default | What it does |
|---|---|---|
| `GMAIL_ADDRESS` | — | Your Gmail address |
| `APP_PASSWORD` | — | Gmail App Password |
| `DOWNLOAD_FOLDER` | — | Where to save attachments |
| `FILTER_FROM` | `""` | Only download from this sender. Leave `""` for all |
| `FILTER_SUBJECT` | `""` | Only download emails with this subject keyword |
| `FILTER_LAST_N_DAYS` | `30` | Only scan emails from the last N days. Set `0` for all time |
| `FILTER_EXTENSIONS` | `[]` | Only download these file types. Leave `[]` for all |
| `SKIP_EXISTING` | `True` | Skip files already downloaded |
| `MAX_FILE_SIZE_MB` | `25` | Skip attachments larger than this |
| `MAX_EMAILS_TO_SCAN` | `50` | Limit emails scanned. Set `0` for all matching emails |

---

---

## 📦 Full pip install reference

Run this one command to install everything needed for all 10 scripts:

```
pip install pypdf pandas openpyxl requests beautifulsoup4 chardet
```

`smtplib`, `imaplib`, `email`, `os`, `csv`, `re` — all built into Python, no install needed.

---

## 🔑 Gmail App Password — quick reference

Scripts 07, 09, and 10 all need a Gmail App Password. Here's how to get one:

1. Go to **myaccount.google.com**
2. Click **Security**
3. Enable **2-Step Verification** if not already on
4. Search **"App Passwords"** in the search bar
5. Select **Mail** + **Windows Computer** → click **Generate**
6. Copy the 16-character password (format: `xxxx xxxx xxxx xxxx`)
7. Paste it into the script — **not** your normal Gmail password

---

*Python Automation Scripts Pack — built with Python 3.8+*