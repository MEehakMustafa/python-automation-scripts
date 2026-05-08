"""
=============================================================
  SCRIPT 03 — PDF Merger & Splitter
  Part of: 10 Python Automation Scripts Pack
=============================================================
 
  WHAT IT DOES:
    MODE 1 — MERGE: Combines multiple PDF files into one.
      e.g. chapter1.pdf + chapter2.pdf + chapter3.pdf
           → full_book.pdf
 
    MODE 2 — SPLIT: Breaks one PDF into individual pages.
      e.g. report.pdf (10 pages)
           → page_001.pdf, page_002.pdf ... page_010.pdf
 
    MODE 3 — EXTRACT: Pull out specific pages from a PDF.
      e.g. report.pdf → extract pages 2, 5, 7
           → extracted.pdf (just those 3 pages)
 
  HOW TO RUN:
    1. pip install pypdf
    2. Set MODE to "merge", "split", or "extract"
    3. Fill in the settings for your chosen mode
    4. Run:  python script_03_pdf_tool.py
 
  REQUIREMENTS:
    pip install pypdf
 
=============================================================
"""
import os
from pypdf import PdfReader, PdfWriter  #pydf handles all PDF reading/writing tasks

 
# ─────────────────────────────────────────────
#   SETTINGS — only edit this section
# ─────────────────────────────────────────────
 
# Choose what to do: "merge" | "split" | "extract"

MODE = "merge"

# ── MERGE SETTINGS ──
# List of PDF files to combine, in the order you want them
# They must all be in the same folder, or use full paths
MERGE_INPUT_FOLDER = r"C:\Users\YourName\Documents\PDFs"
MERGE_OUTPUT_FILE  = r"C:\Users\YourName\Documents\merged_output.pdf"
# All PDFs in the folder will be merged alphabetically
# Want a specific order? Use MERGE_FILE_ORDER below (leave empty [] for alphabetical)
MERGE_FILE_ORDER = []
# Example: MERGE_FILE_ORDER = ["intro.pdf", "chapter1.pdf", "chapter2.pdf"]
 
 
# ── SPLIT SETTINGS ──
SPLIT_INPUT_FILE   = r"C:\Users\YourName\Documents\report.pdf"
SPLIT_OUTPUT_FOLDER = r"C:\Users\YourName\Documents\SplitPages"
# Each page becomes its own file: page_001.pdf, page_002.pdf ...
 
 
# ── EXTRACT SETTINGS ──
EXTRACT_INPUT_FILE   = r"C:\Users\YourName\Documents\report.pdf"
EXTRACT_OUTPUT_FILE  = r"C:\Users\YourName\Documents\extracted.pdf"
# Which pages to extract? (page numbers start at 1, not 0)
EXTRACT_PAGES = [1, 3, 5]
# e.g. [1, 3, 5] extracts pages 1, 3, and 5




# ─────────────────────────────────────────────
#   MERGE FUNCTION
# ─────────────────────────────────────────────
 
def merge_pdfs(input_folder, output_file, file_order):
    """
    Merges all PDFs in a folder into one output PDF.
 
    input_folder: folder containing the PDFs to merge
    output_file:  path to save the merged PDF
    file_order:   optional list of filenames to control merge order
    """
 
    if not os.path.exists(input_folder):
        print(f"ERROR: Folder not found → {input_folder}")
        return
 
    # If no custom order given, grab all PDFs alphabetically
    if file_order:
        pdf_files = file_order
    else:
        # os.listdir gives all files — we filter for .pdf only
        pdf_files = sorted([
            f for f in os.listdir(input_folder)
            if f.lower().endswith(".pdf")
        ])
 
    if not pdf_files:
        print("ERROR: No PDF files found in the folder.")
        return
 
    print(f"\n{'=' * 55}")
    print(f"  PDF Merger")
    print(f"  Merging {len(pdf_files)} files...")
    print(f"{'=' * 55}\n")
 
    # PdfWriter is the object that builds our new PDF
    writer = PdfWriter()
 
    for filename in pdf_files:
        filepath = os.path.join(input_folder, filename)
 
        if not os.path.exists(filepath):
            print(f"  WARNING: File not found, skipping → {filename}")
            continue
 
        # PdfReader opens an existing PDF so we can read its pages
        reader = PdfReader(filepath)
        total_pages = len(reader.pages)
 
        print(f"  Adding: {filename} ({total_pages} pages)")
 
        # Loop through every page and add it to our writer
        for page in reader.pages:
            writer.add_page(page)
 
    # Make sure the output folder exists
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
 
    # Write the combined PDF to disk
    with open(output_file, "wb") as output:   # "wb" = write binary (PDFs are binary files)
        writer.write(output)
 
    total = sum(len(PdfReader(os.path.join(input_folder, f)).pages)
                for f in pdf_files if os.path.exists(os.path.join(input_folder, f)))
 
    print(f"\n{'─' * 55}")
    print(f"  Done! Merged {len(pdf_files)} PDFs ({total} total pages)")
    print(f"  Saved to: {output_file}")
    print(f"{'─' * 55}\n")
 
 
# ─────────────────────────────────────────────
#   SPLIT FUNCTION
# ─────────────────────────────────────────────
 
def split_pdf(input_file, output_folder):
    """
    Splits a PDF into individual pages — one file per page.
 
    input_file:    path to the PDF to split
    output_folder: folder to save the individual page files
    """
 
    if not os.path.exists(input_file):
        print(f"ERROR: File not found → {input_file}")
        return
 
    # Open the PDF
    reader = PdfReader(input_file)
    total_pages = len(reader.pages)
 
    print(f"\n{'=' * 55}")
    print(f"  PDF Splitter")
    print(f"  File  : {os.path.basename(input_file)}")
    print(f"  Pages : {total_pages}")
    print(f"{'=' * 55}\n")
 
    # Create output folder
    os.makedirs(output_folder, exist_ok=True)
 
    # Loop through each page by index
    for i, page in enumerate(reader.pages):
        # Create a fresh writer for each page
        writer = PdfWriter()
        writer.add_page(page)
 
        # Build output filename: page_001.pdf, page_002.pdf ...
        page_number = str(i + 1).zfill(len(str(total_pages)))  # smart padding based on total
        output_filename = f"page_{page_number}.pdf"
        output_path = os.path.join(output_folder, output_filename)
 
        # Save this single page as its own PDF
        with open(output_path, "wb") as output_file:
            writer.write(output_file)
 
        print(f"  Saved: {output_filename}")
 
    print(f"\n{'─' * 55}")
    print(f"  Done! Split into {total_pages} individual pages.")
    print(f"  Saved to: {output_folder}")
    print(f"{'─' * 55}\n")
 
 
# ─────────────────────────────────────────────
#   EXTRACT FUNCTION
# ─────────────────────────────────────────────
 
def extract_pages(input_file, output_file, pages):
    """
    Extracts specific pages from a PDF into a new file.
 
    input_file:  path to the source PDF
    output_file: path to save the extracted pages
    pages:       list of page numbers to extract (1-based, e.g. [1, 3, 5])
    """
 
    if not os.path.exists(input_file):
        print(f"ERROR: File not found → {input_file}")
        return
 
    reader = PdfReader(input_file)
    total_pages = len(reader.pages)
 
    print(f"\n{'=' * 55}")
    print(f"  PDF Page Extractor")
    print(f"  Source  : {os.path.basename(input_file)} ({total_pages} pages)")
    print(f"  Extract : pages {pages}")
    print(f"{'=' * 55}\n")
 
    writer = PdfWriter()
 
    for page_num in pages:
        # Convert from 1-based (human) to 0-based (Python list index)
        index = page_num - 1
 
        # Check page number is valid
        if index < 0 or index >= total_pages:
            print(f"  WARNING: Page {page_num} doesn't exist (PDF has {total_pages} pages) — skipping")
            continue
 
        # Add this page to writer
        writer.add_page(reader.pages[index])
        print(f"  Extracted page {page_num}")
 
    # Save output
    os.makedirs(os.path.dirname(output_file) or ".", exist_ok=True)
 
    with open(output_file, "wb") as out:
        writer.write(out)
 
    print(f"\n{'─' * 55}")
    print(f"  Done! Extracted {len(pages)} pages.")
    print(f"  Saved to: {output_file}")
    print(f"{'─' * 55}\n")
 
 
# ─────────────────────────────────────────────
#   ENTRY POINT — runs the chosen mode
# ─────────────────────────────────────────────
 
if __name__ == "__main__":
 
    if MODE == "merge":
        merge_pdfs(MERGE_INPUT_FOLDER, MERGE_OUTPUT_FILE, MERGE_FILE_ORDER)
 
    elif MODE == "split":
        split_pdf(SPLIT_INPUT_FILE, SPLIT_OUTPUT_FOLDER)
 
    elif MODE == "extract":
        extract_pages(EXTRACT_INPUT_FILE, EXTRACT_OUTPUT_FILE, EXTRACT_PAGES)
 
    else:
        print(f"ERROR: Unknown MODE '{MODE}'")
        print("Please set MODE to one of: 'merge', 'split', 'extract'")