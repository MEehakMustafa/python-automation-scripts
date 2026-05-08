"""
=============================================================
  SCRIPT 04 — PDF Text Extractor
  Part of: 10 Python Automation Scripts Pack
=============================================================
 
  WHAT IT DOES:
    Pulls all the text out of a PDF and saves it as a
    clean .txt file that you can read, search, edit or
    feed into another program.
 
    Works on:
      - Contracts, reports, invoices
      - eBooks and research papers
      - Any PDF with real text (not scanned images)
 
    e.g. report.pdf (50 pages of text)
         → report.txt (all text, page by page)
 
  HOW TO RUN:
    1. pip install pypdf   (already done from script 03)
    2. Set INPUT_PDF to your PDF file path
    3. Run:  python script_04_pdf_extractor.py
 
  REQUIREMENTS:
    pip install pypdf
 
  NOTE:
    This works on PDFs with real selectable text.
    Scanned PDFs (photos of documents) need OCR —
    that's a different tool (tesseract). Most modern
    PDFs have real text and will work perfectly here.
 
=============================================================
"""
import os
from pypdf import PdfReader  # for reading PDF files and extracting text


# ─────────────────────────────────────────────
#   SETTINGS — only edit this section
# ─────────────────────────────────────────────
 
# Path to the PDF you want to extract text from
# Windows  → r"C:\Users\YourName\Documents\report.pdf"
# Mac/Linux → "/Users/yourname/Documents/report.pdf"
INPUT_PDF = r"C:\Users\YourName\Documents\report.pdf"
 
# Where to save the extracted text file
# Leave as "" to auto-save next to the original PDF
OUTPUT_TXT = ""
# Example: r"C:\Users\YourName\Documents\report.txt"
 
# Add a page separator between pages in the output?
# Makes it easy to see where one page ends and next begins
ADD_PAGE_SEPARATORS = True
 
# Only extract specific pages? (1-based page numbers)
# Leave as [] to extract ALL pages
EXTRACT_ONLY_PAGES = []
# Example: [1, 2, 5] extracts only pages 1, 2 and 5
 
# Remove extra blank lines from extracted text?
CLEAN_WHITESPACE = True
 
 
# ─────────────────────────────────────────────
#   CORE LOGIC
# ─────────────────────────────────────────────
 
def extract_text_from_pdf(input_pdf, output_txt, add_separators,
                           only_pages, clean_whitespace):
    """
    Opens a PDF, reads every page, extracts the text,
    and saves it all to a .txt file.
    """
 
    # Check file exists
    if not os.path.exists(input_pdf):
        print(f"ERROR: PDF not found → {input_pdf}")
        return
 
    # Auto-generate output path if not specified
    # Takes the PDF path and swaps .pdf for .txt
    if not output_txt:
        base = os.path.splitext(input_pdf)[0]   # remove .pdf extension
        output_txt = base + ".txt"              # add .txt extension
    # e.g. "C:/Documents/report.pdf" → "C:/Documents/report.txt"
 
    # Open the PDF
    reader = PdfReader(input_pdf)
    total_pages = len(reader.pages)
 
    print(f"\n{'=' * 55}")
    print(f"  PDF Text Extractor")
    print(f"  File  : {os.path.basename(input_pdf)}")
    print(f"  Pages : {total_pages}")
    print(f"{'=' * 55}\n")
 
    # Decide which pages to process
    if only_pages:
        # User specified specific pages — convert to 0-based index
        pages_to_extract = [p - 1 for p in only_pages if 1 <= p <= total_pages]
        print(f"  Extracting pages: {only_pages}\n")
    else:
        # Extract all pages
        pages_to_extract = list(range(total_pages))
        print(f"  Extracting all {total_pages} pages...\n")
 
    # This list will hold the text from each page
    all_text = []
    empty_pages = []
 
    for index in pages_to_extract:
        page = reader.pages[index]          # get the page object
        page_num = index + 1                # convert back to 1-based for display
 
        # .extract_text() is the pypdf method that pulls text from a page
        # It returns a string, or None if the page has no text
        text = page.extract_text()
 
        if not text or text.strip() == "":
            # Page had no extractable text (might be an image/scan)
            empty_pages.append(page_num)
            text = "[No text found on this page — may be a scanned image]"
            print(f"  Page {page_num:>4} : (empty — possibly scanned)")
        else:
            char_count = len(text.strip())
            print(f"  Page {page_num:>4} : {char_count} characters extracted")
 
        # Clean up extra whitespace if enabled
        if clean_whitespace:
            # Split into lines, strip each line, remove blank duplicates
            lines = text.splitlines()
            cleaned_lines = []
            prev_blank = False
            for line in lines:
                stripped = line.strip()
                if stripped == "":
                    if not prev_blank:          # allow max one blank line in a row
                        cleaned_lines.append("")
                    prev_blank = True
                else:
                    cleaned_lines.append(stripped)
                    prev_blank = False
            text = "\n".join(cleaned_lines)
 
        # Add page separator if enabled
        if add_separators:
            separator = f"\n\n{'─' * 50}\n  PAGE {page_num} of {total_pages}\n{'─' * 50}\n\n"
            all_text.append(separator + text)
        else:
            all_text.append(text)
 
    # Join all pages into one big string
    full_text = "\n\n".join(all_text)
 
    # Add a header at the top of the file
    header = (
        f"Extracted from: {os.path.basename(input_pdf)}\n"
        f"Total pages   : {total_pages}\n"
        f"Pages extracted: {len(pages_to_extract)}\n"
        f"{'=' * 50}\n\n"
    )
 
    final_output = header + full_text
 
    # Make sure output directory exists
    output_dir = os.path.dirname(output_txt)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
 
    # Write to the .txt file
    # encoding="utf-8" handles special characters, accents, symbols
    with open(output_txt, "w", encoding="utf-8") as f:
        f.write(final_output)
 
    # Summary
    print(f"\n{'─' * 55}")
    print(f"  Done!")
    print(f"  Pages extracted : {len(pages_to_extract)}")
    if empty_pages:
        print(f"  Empty pages     : {empty_pages} (likely scanned)")
    print(f"  Output size     : {len(final_output):,} characters")
    print(f"  Saved to        : {output_txt}")
    print(f"{'─' * 55}\n")
 
 
# ─────────────────────────────────────────────
#   ENTRY POINT
# ─────────────────────────────────────────────
 
if __name__ == "__main__":
    extract_text_from_pdf(
        input_pdf        = INPUT_PDF,
        output_txt       = OUTPUT_TXT,
        add_separators   = ADD_PAGE_SEPARATORS,
        only_pages       = EXTRACT_ONLY_PAGES,
        clean_whitespace = CLEAN_WHITESPACE
    )
 