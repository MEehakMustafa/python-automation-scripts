"""
app.py — Streamlit Demo
Python Automation Scripts Pack
Live demo hosted on Streamlit Cloud
"""

import os
import streamlit as st


# ─────────────────────────────────────────────
#   PAGE CONFIG
# ─────────────────────────────────────────────

st.set_page_config(
    page_title = "Python Automation Scripts",
    page_icon  = "🤖",
    layout     = "centered"
)


# ─────────────────────────────────────────────
#   FILE CATEGORIES (same as Script 01)
# ─────────────────────────────────────────────

FILE_CATEGORIES = {
    "🖼️ Images":       [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp"],
    "🎬 Videos":       [".mp4", ".mov", ".avi", ".mkv", ".wmv", ".flv"],
    "🎵 Music":        [".mp3", ".wav", ".aac", ".flac", ".ogg", ".m4a"],
    "📄 Documents":    [".pdf", ".docx", ".doc", ".txt", ".rtf"],
    "📊 Spreadsheets": [".xlsx", ".xls", ".csv"],
    "📑 Presentations":[".pptx", ".ppt"],
    "🗜️ Archives":     [".zip", ".rar", ".tar", ".gz", ".7z"],
    "💻 Code":         [".py", ".js", ".html", ".css", ".json", ".ts"],
    "⚙️ Executables":  [".exe", ".msi", ".dmg"],
}


def get_category(extension):
    ext = extension.lower()
    for category, extensions in FILE_CATEGORIES.items():
        if ext in extensions:
            return category
    return "📦 Other"


# ─────────────────────────────────────────────
#   HEADER
# ─────────────────────────────────────────────

st.title("🤖 Python Automation Scripts Pack")
st.markdown("**10 ready-to-use Python scripts that automate boring tasks.**")
st.markdown("Try the live demo below, then grab the full pack.")

st.divider()


# ─────────────────────────────────────────────
#   DEMO — SCRIPT 01: FILE ORGANIZER
# ─────────────────────────────────────────────

st.header("📁 Demo: Smart File Organizer")
st.markdown(
    "Upload any files below. The script will show you exactly "
    "which folder each file would be moved into — instantly."
)

# File uploader — accepts any file type, allows multiple uploads
uploaded_files = st.file_uploader(
    "Upload files to see how they'd be organized",
    accept_multiple_files = True,    # let user upload many files at once
    type = None                      # accept all file types
)

if uploaded_files:
    st.markdown(f"**{len(uploaded_files)} file(s) analyzed:**")

    # Group files by category for a clean display
    results = {}

    for uploaded_file in uploaded_files:
        filename  = uploaded_file.name
        _, ext    = os.path.splitext(filename)
        category  = get_category(ext)

        if category not in results:
            results[category] = []
        results[category].append(filename)

    # Display results grouped by category
    for category, files in sorted(results.items()):
        with st.expander(f"{category}  —  {len(files)} file(s)", expanded=True):
            for f in files:
                st.markdown(f"&nbsp;&nbsp;&nbsp;`{f}`")

    # Summary metric
    st.success(
        f"✓ {len(uploaded_files)} files would be sorted into "
        f"{len(results)} folder(s) automatically."
    )

else:
    # Show example when no files uploaded yet
    st.info("👆 Upload some files above to see the organizer in action.")

    st.markdown("**Example — what happens to your Downloads folder:**")
    example = {
        "🖼️ Images":    ["photo1.jpg", "screenshot.png"],
        "📄 Documents": ["resume.pdf", "notes.docx"],
        "🎵 Music":     ["song.mp3"],
        "💻 Code":      ["script.py"],
    }
    for cat, files in example.items():
        with st.expander(cat, expanded=True):
            for f in files:
                st.markdown(f"&nbsp;&nbsp;&nbsp;`{f}`")

st.divider()


# ─────────────────────────────────────────────
#   WHAT'S IN THE PACK
# ─────────────────────────────────────────────

st.header("📦 What's in the full pack?")

scripts = [
    ("01", "📁", "Smart File Organizer",          "Sorts files into folders by type automatically"),
    ("02", "✏️", "Bulk File Renamer",              "Rename hundreds of files at once with patterns"),
    ("03", "📋", "PDF Merger & Splitter",          "Combine or split PDF files in seconds"),
    ("04", "🔍", "PDF Text Extractor",             "Pull all text from any PDF into a .txt file"),
    ("05", "🧹", "CSV Data Cleaner",               "Remove duplicates, fix blanks, clean columns"),
    ("06", "📊", "Excel Sheet Merger",             "Combine multiple Excel files or sheets into one"),
    ("07", "💰", "Price Tracker + Email Alert",    "Track any product price and get emailed on drops"),
    ("08", "🖼️", "Bulk Image Downloader",          "Download hundreds of images from a URL list"),
    ("09", "📧", "Bulk Email Sender",              "Send personalized emails from a CSV contact list"),
    ("10", "📥", "Gmail Attachment Downloader",    "Auto-save all attachments from Gmail to a folder"),
]

for num, icon, name, desc in scripts:
    col1, col2 = st.columns([1, 4])
    with col1:
        st.markdown(f"**{icon} #{num}**")
    with col2:
        st.markdown(f"**{name}**  \n{desc}")

st.divider()


# ─────────────────────────────────────────────
#   WHAT YOU GET
# ─────────────────────────────────────────────

st.header("✅ What you get")

col1, col2 = st.columns(2)
with col1:
    st.markdown("""
- 10 fully working Python scripts
- Every line of code commented
- README for each script
- Works on Windows, Mac, Linux
""")
with col2:
    st.markdown("""
- No monthly subscription
- One-time download
- Instant delivery
- Free updates
""")

st.divider()


# ─────────────────────────────────────────────
#   BUY BUTTON
# ─────────────────────────────────────────────

st.header("🛒 Get the full pack")

col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    st.markdown(
        """
        <div style='text-align: center; padding: 20px;
                    background: #f0f2f6; border-radius: 12px;'>
            <h2 style='margin: 0; color: #333;'>$12</h2>
            <p style='color: #666; margin: 8px 0;'>One-time payment</p>
            <a href='https://gumroad.com/YOUR_LINK_HERE'
               target='_blank'
               style='background: #ff4d4d; color: white; padding: 12px 32px;
                      border-radius: 8px; text-decoration: none;
                      font-weight: bold; font-size: 16px; display: inline-block;
                      margin-top: 8px;'>
               Buy Now →
            </a>
        </div>
        """,
        unsafe_allow_html=True
    )

st.divider()

# Footer
st.markdown(
    "<p style='text-align:center; color:#999; font-size:13px;'>"
    "Built with Python · Instant download after purchase"
    "</p>",
    unsafe_allow_html=True
)