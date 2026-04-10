from pypdf import PdfReader
from pathlib import Path
import sys

def extract_text(pdf_path):
    print(f"--- Extracting {pdf_path.name} ---")
    try:
        reader = PdfReader(pdf_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        print(text.encode('utf-8', errors='replace').decode('utf-8'))
        print("-" * 40)
    except Exception as e:
        print(f"Error reading {pdf_path}: {e}")

folder = Path(r"c:\Users\samka\OneDrive\Desktop\DAIDP")
# Set the standard output to handle utf-8 characters properly
sys.stdout.reconfigure(encoding='utf-8')

for file in folder.glob("*.pdf"):
    extract_text(file)
