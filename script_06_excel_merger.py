"""
=============================================================
  SCRIPT 06 — Excel Sheet Merger
  Part of: 10 Python Automation Scripts Pack
=============================================================

  WHAT IT DOES:
    MODE 1 — MERGE FILES: Combines multiple Excel files
    into one single Excel file.
      e.g. january.xlsx + february.xlsx + march.xlsx
           → combined.xlsx

    MODE 2 — MERGE SHEETS: Combines all sheets inside
    one Excel file into a single sheet.
      e.g. sales.xlsx (Sheet1, Sheet2, Sheet3)
           → sales_merged.xlsx (one sheet with all data)

  HOW TO RUN:
    1. pip install pandas openpyxl   (already done)
    2. Set MODE to "files" or "sheets"
    3. Fill in the settings for your chosen mode
    4. Run:  python script_06_excel_merger.py

  REQUIREMENTS:
    pip install pandas openpyxl

=============================================================
"""

import os
import pandas as pd


# ─────────────────────────────────────────────
#   SETTINGS — only edit this section
# ─────────────────────────────────────────────

# Choose what to do: "files" or "sheets"
MODE = "files"

# ── MODE 1: MERGE FILES settings ──
# Folder containing all the Excel files to merge
FILES_INPUT_FOLDER = r"C:\Users\Administrator\Documents\ExcelFiles"

# Where to save the merged result
FILES_OUTPUT = r"C:\Users\Administrator\Documents\combined.xlsx"

# Only merge files with this extension
# ".xlsx" for modern Excel, ".xls" for old Excel
FILES_EXTENSION = ".xlsx"

# Add a column showing which file each row came from?
# Very useful so you know the source of each row
ADD_SOURCE_COLUMN = True
SOURCE_COLUMN_NAME = "source_file"


# ── MODE 2: MERGE SHEETS settings ──
# The Excel file whose sheets you want to combine
SHEETS_INPUT_FILE = r"C:\Users\Administrator\Documents\sales.xlsx"

# Where to save the result
SHEETS_OUTPUT = r"C:\Users\Administrator\Documents\sales_merged.xlsx"

# Add a column showing which sheet each row came from?
ADD_SHEET_COLUMN = True
SHEET_COLUMN_NAME = "source_sheet"

# Skip sheets by name — useful for ignoring summary/cover sheets
SKIP_SHEETS = []
# Example: SKIP_SHEETS = ["Cover", "Summary", "Instructions"]


# ─────────────────────────────────────────────
#   MERGE FILES FUNCTION
# ─────────────────────────────────────────────

def merge_files(input_folder, output_file, extension, add_source, source_col):
    """
    Finds all Excel files in a folder and combines them
    into one Excel file, row by row.
    """

    if not os.path.exists(input_folder):
        print(f"\nERROR: Folder not found → {input_folder}")
        return

    # Find all Excel files in the folder
    excel_files = sorted([
        f for f in os.listdir(input_folder)
        if f.lower().endswith(extension)
    ])

    if not excel_files:
        print(f"\nERROR: No {extension} files found in {input_folder}")
        return

    print(f"\n{'=' * 55}")
    print(f"  Excel File Merger")
    print(f"  Found {len(excel_files)} files to merge")
    print(f"{'=' * 55}\n")

    # This list will hold each file's DataFrame
    all_dataframes = []

    for filename in excel_files:
        filepath = os.path.join(input_folder, filename)

        try:
            # pd.read_excel() reads an Excel file into a DataFrame
            # Just like pd.read_csv() but for Excel
            df = pd.read_excel(filepath, engine="openpyxl")

            if df.empty:
                print(f"  SKIP (empty)  : {filename}")
                continue

            # Add source column so we know where each row came from
            if add_source:
                # Insert as the first column
                df.insert(0, source_col, filename)

            all_dataframes.append(df)
            print(f"  Loaded : {filename}  ({len(df)} rows × {len(df.columns)} cols)")

        except Exception as e:
            print(f"  ERROR reading {filename}: {e}")
            continue

    if not all_dataframes:
        print("\nERROR: No data could be read from any file.")
        return

    # pd.concat() stacks all DataFrames on top of each other
    # ignore_index=True resets row numbers so they go 0,1,2...
    # instead of repeating 0,1,2 for each file
    combined = pd.concat(all_dataframes, ignore_index=True)

    # Save to Excel
    # index=False = don't write row numbers into the file
    os.makedirs(os.path.dirname(output_file) or ".", exist_ok=True)
    combined.to_excel(output_file, index=False, engine="openpyxl")

    print(f"\n{'─' * 55}")
    print(f"  Done!")
    print(f"  Files merged  : {len(all_dataframes)}")
    print(f"  Total rows    : {len(combined)}")
    print(f"  Total columns : {len(combined.columns)}")
    print(f"  Saved to      : {output_file}")
    print(f"{'─' * 55}\n")


# ─────────────────────────────────────────────
#   MERGE SHEETS FUNCTION
# ─────────────────────────────────────────────

def merge_sheets(input_file, output_file, add_sheet_col, sheet_col, skip_sheets):
    """
    Reads all sheets in one Excel file and combines them
    into a single sheet in a new file.
    """

    if not os.path.exists(input_file):
        print(f"\nERROR: File not found → {input_file}")
        return

    print(f"\n{'=' * 55}")
    print(f"  Excel Sheet Merger")
    print(f"  File : {os.path.basename(input_file)}")
    print(f"{'=' * 55}\n")

    # pd.ExcelFile lets us inspect the file before reading
    # sheet_names gives us a list of all sheet names
    excel_file = pd.ExcelFile(input_file, engine="openpyxl")
    all_sheets = excel_file.sheet_names

    print(f"  Sheets found : {all_sheets}\n")

    all_dataframes = []

    for sheet_name in all_sheets:

        # Skip sheets the user wants to ignore
        if sheet_name in skip_sheets:
            print(f"  SKIP          : {sheet_name}")
            continue

        # Read this specific sheet into a DataFrame
        df = pd.read_excel(input_file, sheet_name=sheet_name, engine="openpyxl")

        if df.empty:
            print(f"  SKIP (empty)  : {sheet_name}")
            continue

        # Add a column showing which sheet this row came from
        if add_sheet_col:
            df.insert(0, sheet_col, sheet_name)

        all_dataframes.append(df)
        print(f"  Loaded : {sheet_name}  ({len(df)} rows × {len(df.columns)} cols)")

    if not all_dataframes:
        print("\nERROR: No data found in any sheet.")
        return

    # Stack all sheets into one DataFrame
    combined = pd.concat(all_dataframes, ignore_index=True)

    # Save result
    os.makedirs(os.path.dirname(output_file) or ".", exist_ok=True)
    combined.to_excel(output_file, index=False, engine="openpyxl")

    print(f"\n{'─' * 55}")
    print(f"  Done!")
    print(f"  Sheets merged : {len(all_dataframes)}")
    print(f"  Total rows    : {len(combined)}")
    print(f"  Total columns : {len(combined.columns)}")
    print(f"  Saved to      : {output_file}")
    print(f"{'─' * 55}\n")


# ─────────────────────────────────────────────
#   ENTRY POINT
# ─────────────────────────────────────────────

if __name__ == "__main__":

    if MODE == "files":
        merge_files(
            input_folder = FILES_INPUT_FOLDER,
            output_file  = FILES_OUTPUT,
            extension    = FILES_EXTENSION,
            add_source   = ADD_SOURCE_COLUMN,
            source_col   = SOURCE_COLUMN_NAME
        )

    elif MODE == "sheets":
        merge_sheets(
            input_file    = SHEETS_INPUT_FILE,
            output_file   = SHEETS_OUTPUT,
            add_sheet_col = ADD_SHEET_COLUMN,
            sheet_col     = SHEET_COLUMN_NAME,
            skip_sheets   = SKIP_SHEETS
        )

    else:
        print(f"ERROR: Unknown MODE '{MODE}'")
        print("Please set MODE to either 'files' or 'sheets'")