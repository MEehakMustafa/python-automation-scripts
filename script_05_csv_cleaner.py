"""
=============================================================
  SCRIPT 05 — CSV Data Cleaner
  Part of: 10 Python Automation Scripts Pack
=============================================================

  WHAT IT DOES:
    Takes a messy CSV file and cleans it automatically:
      - Removes duplicate rows
      - Trims extra spaces from text
      - Standardizes column names (lowercase, underscores)
      - Flags or fills empty/missing cells
      - Removes completely empty rows and columns
      - Saves a clean copy — never touches the original

    e.g. messy_data.csv  →  messy_data_cleaned.csv

  HOW TO RUN:
    1. pip install pandas chardet
    2. Set INPUT_CSV to your .csv file path
    3. Run:  python script_05_csv_cleaner.py

  REQUIREMENTS:
    pip install pandas chardet

=============================================================
"""

import os
import chardet          # auto-detects file encoding so it works on ANY machine
import pandas as pd


# ─────────────────────────────────────────────
#   SETTINGS — only edit this section
# ─────────────────────────────────────────────

# !! Point this at a .csv file — NOT an .xlsx file !!
# Windows  → r"C:\Users\YourName\Downloads\data.csv"
# Mac/Linux → "/Users/yourname/Downloads/data.csv"
INPUT_CSV = r"C:\Users\Administrator\Downloads\data.csv"

# Where to save the cleaned file
# Leave as "" to auto-save as original_name_cleaned.csv
OUTPUT_CSV = ""

# ── CLEANING RULES — turn on/off as needed ──

REMOVE_DUPLICATES    = True
TRIM_WHITESPACE      = True
CLEAN_COLUMN_NAMES   = True
REMOVE_EMPTY_ROWS    = True
REMOVE_EMPTY_COLUMNS = True

# "flag"  → mark empty cells as [MISSING]
# "fill"  → fill with FILL_VALUE
# "leave" → do nothing
EMPTY_CELL_ACTION = "flag"
FILL_VALUE = "N/A"

CAPITALIZE_COLUMNS = []   # e.g. ["name", "city"]


# ─────────────────────────────────────────────
#   CORE LOGIC
# ─────────────────────────────────────────────

def detect_encoding(filepath):
    """
    Reads the raw bytes of a file and guesses its encoding.
    This means the script works on files from ANY operating system.
    """
    with open(filepath, "rb") as f:       # "rb" = read raw bytes, not text
        raw = f.read()
    result = chardet.detect(raw)
    encoding = result["encoding"]
    confidence = result["confidence"]
    print(f"  Detected encoding : {encoding} (confidence: {confidence:.0%})")
    return encoding


def clean_csv(input_csv, output_csv):

    # ── Check file exists ──
    if not os.path.exists(input_csv):
        print(f"\nERROR: File not found → {input_csv}")
        print("Please check the INPUT_CSV path in the SETTINGS section.")
        return

    # ── Check it's actually a CSV ──
    if not input_csv.lower().endswith(".csv"):
        print(f"\nERROR: This script only works on .csv files.")
        print(f"You pointed it at: {os.path.basename(input_csv)}")
        print("For .xlsx files use Script 06 — Excel Sheet Merger.")
        return

    # ── Auto output path ──
    if not output_csv:
        base, ext = os.path.splitext(input_csv)
        output_csv = base + "_cleaned" + ext

    print(f"\n{'=' * 55}")
    print(f"  CSV Data Cleaner")
    print(f"  File : {os.path.basename(input_csv)}")
    print(f"{'=' * 55}\n")

    # ── Auto-detect encoding then load ──
    encoding = detect_encoding(input_csv)
    try:
        df = pd.read_csv(input_csv, encoding=encoding)
    except Exception:
        # Last resort fallback — latin-1 never crashes
        print("  Falling back to latin-1 encoding...")
        df = pd.read_csv(input_csv, encoding="latin-1")

    original_rows = len(df)
    original_cols = len(df.columns)
    print(f"  Loaded : {original_rows} rows × {original_cols} columns")
    print(f"  Columns: {list(df.columns)}\n")

    # ── Rule: Clean column names ──
    if CLEAN_COLUMN_NAMES:
        old_columns = list(df.columns)
        df.columns = (
            df.columns
            .str.strip()
            .str.lower()
            .str.replace(" ", "_", regex=False)
            .str.replace(r"[^\w]", "", regex=True)
        )
        new_columns = list(df.columns)
        changes = [(o, n) for o, n in zip(old_columns, new_columns) if o != n]
        if changes:
            print(f"  ✓ Column names cleaned:")
            for old, new in changes:
                print(f"      '{old}'  →  '{new}'")
        else:
            print(f"  ✓ Column names already clean")

    # ── Rule: Remove empty rows ──
    if REMOVE_EMPTY_ROWS:
        before = len(df)
        df.dropna(how="all", inplace=True)
        print(f"  ✓ Empty rows removed     : {before - len(df)}")

    # ── Rule: Remove empty columns ──
    if REMOVE_EMPTY_COLUMNS:
        before = len(df.columns)
        df.dropna(axis=1, how="all", inplace=True)
        print(f"  ✓ Empty columns removed  : {before - len(df.columns)}")

    # ── Rule: Trim whitespace ──
    if TRIM_WHITESPACE:
        text_cols = df.select_dtypes(include="object").columns
        df[text_cols] = df[text_cols].apply(lambda col: col.str.strip())
        print(f"  ✓ Whitespace trimmed in {len(text_cols)} text columns")

    # ── Rule: Remove duplicates ──
    if REMOVE_DUPLICATES:
        before = len(df)
        df.drop_duplicates(inplace=True)
        print(f"  ✓ Duplicate rows removed : {before - len(df)}")

    # ── Rule: Handle empty cells ──
    empty_count = int(df.isnull().sum().sum())
    if EMPTY_CELL_ACTION == "flag":
        df.fillna("[MISSING]", inplace=True)
        print(f"  ✓ Empty cells flagged    : {empty_count} cells marked [MISSING]")
    elif EMPTY_CELL_ACTION == "fill":
        df.fillna(FILL_VALUE, inplace=True)
        print(f"  ✓ Empty cells filled     : {empty_count} cells → '{FILL_VALUE}'")
    else:
        print(f"  ✓ Empty cells left as-is : {empty_count} empty cells remain")

    # ── Rule: Capitalize columns ──
    for col in CAPITALIZE_COLUMNS:
        if col in df.columns:
            df[col] = df[col].str.title()
            print(f"  ✓ Capitalized column     : {col}")

    # ── Save ──
    df.to_csv(output_csv, index=False, encoding="utf-8")

    print(f"\n{'─' * 55}")
    print(f"  Done!")
    print(f"  Before  : {original_rows} rows × {original_cols} columns")
    print(f"  After   : {len(df)} rows × {len(df.columns)} columns")
    print(f"  Saved to: {output_csv}")
    print(f"{'─' * 55}\n")


# ─────────────────────────────────────────────
#   ENTRY POINT
# ─────────────────────────────────────────────

if __name__ == "__main__":
    clean_csv(INPUT_CSV, OUTPUT_CSV)