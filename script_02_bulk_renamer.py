"""
=============================================================
  SCRIPT 02 — Bulk File Renamer
  Part of: 10 Python Automation Scripts Pack
=============================================================
 
  WHAT IT DOES:
    Renames hundreds of files at once using simple rules.
    You can:
      - Add a prefix        →  photo.jpg       becomes  vacation_photo.jpg
      - Add a number        →  photo.jpg       becomes  photo_001.jpg
      - Replace text        →  my photo.jpg    becomes  my_photo.jpg
      - Change case         →  Photo.JPG       becomes  photo.jpg
      - All of the above at once!
 
  HOW TO RUN:
    1. Set FOLDER_PATH to your folder
    2. Choose which rename rules you want (True/False)
    3. Run:  python script_02_bulk_renamer.py
 
  REQUIREMENTS:
    No installs needed — uses only Python built-in libraries.
 
=============================================================
"""

import os      # for reading folder contents and file paths
import re      # for regular expressions (text replacement)

# ─────────────────────────────────────────────
#   SETTINGS — only edit this section
# ─────────────────────────────────────────────
 
# Folder containing the files you want to rename
# Windows  → r"C:\Users\YourName\Photos"
# Mac/Linux → "/Users/yourname/Photos"
FOLDER_PATH = r"C:\Users\YourName\Downloads\TestFolder"


 
# Only rename files with these extensions
# Leave empty [] to rename ALL files in the folder
TARGET_EXTENSIONS = [".jpg", ".jpeg", ".png", ".txt", ".pdf", ".docx"]

# ── RULE 1: Add a prefix to every filename ──
ADD_PREFIX = False
PREFIX = "vacation_"


# ── RULE 2: Add a suffix (before the extension) ──
ADD_SUFFIX = False
SUFFIX = "_edited"
# photo.jpg → photo_edited.jpg

# ── RULE 3: Replace a word or character in the filename ──
FIND_AND_REPLACE = True
FIND_TEXT = " "          # text to find — here we find spaces
REPLACE_WITH = "_"       # what to replace it with — here we use underscore
# "my photo.jpg" → "my_photo.jpg"

# ── RULE 4: Add sequential numbers to filenames ──
ADD_NUMBERING = False
NUMBER_PREFIX = "img_"   # prefix before the number
PADDING = 3              # how many digits: 3 → 001, 002 ... 4 → 0001, 0002
# photo.jpg → img_001.jpg, img_002.jpg ...
 

 # ── RULE 5: Convert filename to lowercase ──
LOWERCASE = True
# Photo.JPG → photo.jpg
 
# Preview mode — if True, only prints what WOULD happen
DRY_RUN = True





 
# ─────────────────────────────────────────────
#   CORE LOGIC — no need to edit below this
# ─────────────────────────────────────────────
 
def build_new_name(filename, index):
    """
    Takes an original filename and applies all the enabled rules.
    Returns the new filename.
 
    filename: the original name e.g. "My Photo.JPG"
    index: position in the file list (used for numbering)
    """
 
    # Split filename into name part and extension
    # "My Photo.JPG" → name="My Photo", ext=".JPG"
    name, ext = os.path.splitext(filename)
 
    # ── Apply Rule 5 first: lowercase ──
    # Do this early so other rules work with clean names
    if LOWERCASE:
        name = name.lower()
        ext = ext.lower()
    # "My Photo", ".JPG" → "my photo", ".jpg"
 
    # ── Apply Rule 3: find and replace ──
    if FIND_AND_REPLACE:
        name = name.replace(FIND_TEXT, REPLACE_WITH)
    # "my photo" → "my_photo"
 
    # ── Apply Rule 4: sequential numbering ──
    # If numbering is on, we completely replace the name with a number
    if ADD_NUMBERING:
        number = str(index + 1).zfill(PADDING)  # zfill pads with zeros: 1 → "001"
        name = f"{NUMBER_PREFIX}{number}"
    # name → "img_001"
 
    # ── Apply Rule 1: add prefix ──
    if ADD_PREFIX:
        name = PREFIX + name
    # "my_photo" → "vacation_my_photo"
 
    # ── Apply Rule 2: add suffix ──
    if ADD_SUFFIX:
        name = name + SUFFIX
    # "my_photo" → "my_photo_edited"
 
    # Put name and extension back together
    new_filename = name + ext
    # "my_photo" + ".jpg" → "my_photo.jpg"
 
    return new_filename
 
 
def rename_files(folder_path, dry_run=True):
    """
    Main function — scans the folder and renames files.
    """
 
    # Check folder exists
    if not os.path.exists(folder_path):
        print(f"ERROR: Folder not found → {folder_path}")
        return
 
    print(f"\n{'=' * 60}")
    print(f"  Bulk File Renamer")
    print(f"  Folder : {folder_path}")
    print(f"  Mode   : {'DRY RUN (preview only)' if dry_run else 'LIVE (files will be renamed)'}")
    print(f"{'=' * 60}\n")
 
    # Collect all files that match our target extensions
    files_to_rename = []
 
    for filename in sorted(os.listdir(folder_path)):  # sorted so numbering is predictable
        full_path = os.path.join(folder_path, filename)
 
        # Skip folders
        if os.path.isdir(full_path):
            continue
 
        # Get extension
        _, ext = os.path.splitext(filename)
 
        # If TARGET_EXTENSIONS is set, only include matching files
        if TARGET_EXTENSIONS and ext.lower() not in TARGET_EXTENSIONS:
            print(f"  SKIP (not in target extensions)   {filename}")
            continue
 
        files_to_rename.append(filename)
 
    if not files_to_rename:
        print("  No files found matching your settings.")
        return
 
    # Now rename each file
    renamed = 0
    skipped = 0
 
    for index, filename in enumerate(files_to_rename):
        old_path = os.path.join(folder_path, filename)
        new_filename = build_new_name(filename, index)
        new_path = os.path.join(folder_path, new_filename)
 
        # If the name didn't change, skip it
        if filename == new_filename:
            print(f"  UNCHANGED   {filename}")
            skipped += 1
            continue
 
        if dry_run:
            # Just print what would happen
            print(f"  WOULD RENAME   {filename}  →  {new_filename}")
        else:
            # Handle conflicts — if the new name already exists
            if os.path.exists(new_path):
                base, ext = os.path.splitext(new_filename)
                counter = 1
                while os.path.exists(new_path):
                    new_path = os.path.join(folder_path, f"{base}_{counter}{ext}")
                    counter += 1
 
            # Actually rename the file
            os.rename(old_path, new_path)
            print(f"  RENAMED   {filename}  →  {os.path.basename(new_path)}")
 
        renamed += 1
 
    # Summary
    print(f"\n{'─' * 60}")
    print(f"  Done!")
    print(f"  Files renamed  : {renamed}")
    print(f"  Files skipped  : {skipped}")
    if dry_run:
        print(f"\n  This was a DRY RUN. Nothing was changed.")
        print(f"  To actually rename files, set DRY_RUN = False")
    print(f"{'─' * 60}\n")
 
 
# ─────────────────────────────────────────────
#   ENTRY POINT
# ─────────────────────────────────────────────
 
if __name__ == "__main__":
    rename_files(FOLDER_PATH, dry_run=DRY_RUN)