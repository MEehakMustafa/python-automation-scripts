"""
=============================================================
  SCRIPT 01 — Smart File Organizer
  Part of: 10 Python Automation Scripts Pack
=============================================================
 
  WHAT IT DOES:
    Scans a folder you choose and moves every file into a
    subfolder based on its file type.
    e.g. photo.jpg  →  Images/photo.jpg
         report.pdf →  Documents/report.pdf
         song.mp3   →  Music/song.mp3
 
  HOW TO RUN:
    1. Change the FOLDER_TO_ORGANIZE path below to your folder
    2. Run:  python script_01_file_organizer.py
 
  REQUIREMENTS:
    No installs needed — uses only Python built-in libraries.
 
=============================================================
"""

import os       # for reading folder contents and file paths
import shutil   # for actually moving files
 

 # ─────────────────────────────────────────────
#   SETTINGS — only edit this section
# ─────────────────────────────────────────────
# Path to the folder you want to organize.
# Examples:
#   Windows → r"C:\Users\YourName\Downloads"
#   Mac/Linux → "/home/yourname/Downloads"
FOLDER_TO_ORGANIZE = r"C:\Users\Administrator\Downloads"

# If True  → actually moves the files
# If False → just prints what WOULD happen (safe preview mode)
DRY_RUN = False

# ─────────────────────────────────────────────
#   FILE TYPE CATEGORIES
#   Add or remove extensions as you like
# ─────────────────────────────────────────────
FILE_CATEGORIES = {
    "Images":       [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".ico", ".tiff"],
    "Videos":       [".mp4", ".mov", ".avi", ".mkv", ".wmv", ".flv", ".webm"],
    "Music":        [".mp3", ".wav", ".aac", ".flac", ".ogg", ".m4a"],
    "Documents":    [".pdf", ".docx", ".doc", ".txt", ".rtf", ".odt", ".pages"],
    "Spreadsheets": [".xlsx", ".xls", ".csv", ".ods", ".numbers"],
    "Presentations":[".pptx", ".ppt", ".odp", ".key"],
    "Archives":     [".zip", ".rar", ".tar", ".gz", ".7z", ".bz2"],
    "Code":         [".py", ".js", ".ts", ".html", ".css", ".java", ".cpp", ".c", ".json", ".xml", ".sh"],
    "Executables":  [".exe", ".msi", ".dmg", ".pkg", ".deb", ".apk"],
    "Fonts":        [".ttf", ".otf", ".woff", ".woff2"],
}
 
# ─────────────────────────────────────────────
#   CORE LOGIC — no need to edit below this
# ─────────────────────────────────────────────
def get_category(file_extension):
    """
    Given a file extension like '.jpg',
    returns the category name like 'Images'.
    If no match found, returns 'Other'.
    """
    file_extension = file_extension.lower()  # make it lowercase so .JPG and .jpg both match
 
    for category, extensions in FILE_CATEGORIES.items():
        if file_extension in extensions:
            return category
 
    return "Other"  # anything not in the list goes here


def organize_folder(folder_path, dry_run=True):
    """
    Main function that scans the folder and moves files.
 
    folder_path: the path to the folder we want to organize
    dry_run: if True, only prints what would happen — nothing is moved
    """
 
    # Check that the folder actually exists before doing anything
    if not os.path.exists(folder_path):
        print(f"ERROR: Folder not found → {folder_path}")
        print("Please double-check the path in the SETTINGS section.")
        return
 
    print(f"\n{'=' * 55}")
    print(f"  Smart File Organizer")
    print(f"  Folder: {folder_path}")
    print(f"  Mode:   {'DRY RUN (preview only)' if dry_run else 'LIVE (files will be moved)'}")
    print(f"{'=' * 55}\n")
 
    moved = 0       # count how many files we moved
    skipped = 0     # count how many we skipped
 
    # os.listdir() gives us all items (files AND folders) in the directory
    for filename in os.listdir(folder_path):
 
        # Build the full path to this item
        # e.g. "photo.jpg" → "C:/Downloads/photo.jpg"
        source_path = os.path.join(folder_path, filename)
 
        # Skip if this item is a folder (we only want files)
        if os.path.isdir(source_path):
            print(f"  SKIP (folder)   {filename}")
            skipped += 1
            continue
 
        # Get the file extension — os.path.splitext splits name from extension
        # e.g. ("photo", ".jpg")
        _, extension = os.path.splitext(filename)
 
        # Skip files with no extension (like hidden files)
        if not extension:
            print(f"  SKIP (no ext)   {filename}")
            skipped += 1
            continue
 
        # Figure out which category this file belongs to
        category = get_category(extension)
 
        # Build the path for the destination folder
        # e.g. "C:/Downloads/Images"
        destination_folder = os.path.join(folder_path, category)
 
        # Build the full destination path including filename
        # e.g. "C:/Downloads/Images/photo.jpg"
        destination_path = os.path.join(destination_folder, filename)
 
        if dry_run:
            # In dry run — just print what we WOULD do
            print(f"  WOULD MOVE → [{category}]   {filename}")
        else:
            # In live mode — actually create the folder and move the file
 
            # Create the category folder if it doesn't already exist
            os.makedirs(destination_folder, exist_ok=True)
 
            # Handle duplicate filenames — if a file with same name already exists
            # in the destination, add a number to avoid overwriting it
            if os.path.exists(destination_path):
                base, ext = os.path.splitext(filename)
                counter = 1
                while os.path.exists(destination_path):
                    destination_path = os.path.join(destination_folder, f"{base}_{counter}{ext}")
                    counter += 1
 
            # Move the file
            shutil.move(source_path, destination_path)
            print(f"  MOVED → [{category}]   {filename}")
 
        moved += 1
 
    # Print summary
    print(f"\n{'─' * 55}")
    print(f"  Done!")
    print(f"  Files processed : {moved}")
    print(f"  Skipped         : {skipped}")
    if dry_run:
        print(f"\n  This was a DRY RUN. Nothing was moved.")
        print(f"  To actually move files, set DRY_RUN = False")
    print(f"{'─' * 55}\n")
 
 
# ─────────────────────────────────────────────
#   ENTRY POINT
# ─────────────────────────────────────────────
 
if __name__ == "__main__":
    organize_folder(FOLDER_TO_ORGANIZE, dry_run=DRY_RUN)
 